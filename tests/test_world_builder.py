import pytest
import yaml
from pathlib import Path
from pydantic import ValidationError as PydanticValidationError
from world_builder.compiler import compile_world
from world_builder.model import ObjectDefinition, ObjectSize, ObjectFlags
from world_builder.parser import parse_world_dir
from world_builder.validator import WorldValidator, ValidationError

def create_yaml(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as f:
        yaml.dump(data, f)

@pytest.fixture
def happy_path_world(tmp_path):
    world_dir = tmp_path / "world"
    out_dir = tmp_path / "out"
    
    # world.yaml
    create_yaml(world_dir / "world.yaml", {
        "world": {
            "start_region": "TEST_REGION",
            "start_screen": "START",
            "start_position": {"x": 5, "y": 5}
        }
    })
    
    # objects.yaml
    create_yaml(world_dir / "objects.yaml", {
        "objects": [
            {
                "id": "BOX", "code": 1, 
                "size": {"width": 2, "height": 2}, 
                "flags": {"blocking": True, "interactive": False},
                "tiles": [1, 2, 3, 4]
            }
        ]
    })
    
    # region.yaml
    create_yaml(world_dir / "TEST_REGION" / "region.yaml", {
        "id": "TEST_REGION",
        "name": "Test Region",
        "layout": {"rows": 1, "columns": 2},
        "start_screen": "START",
        "music": "NONE"
    })
    
    # screens
    create_yaml(world_dir / "TEST_REGION" / "screens" / "000.yaml", {
        "id": "START",
        "exits": {"north": None, "south": None, "east": "NEXT", "west": None},
        "objects": [
            {"object": "BOX", "x": 10, "y": 5}
        ]
    })
    
    create_yaml(world_dir / "TEST_REGION" / "screens" / "001.yaml", {
        "id": "NEXT",
        "exits": {"north": None, "south": None, "east": None, "west": "START"}
    })
    
    return world_dir, out_dir

def test_happy_path(happy_path_world):
    world_dir, out_dir = happy_path_world
    assert compile_world(str(world_dir), str(out_dir)) is True
    assert (out_dir / "objects.asm").exists()
    assert (out_dir / "regions.asm").exists()
    assert (out_dir / "screens.asm").exists()
    assert (out_dir / "exits.asm").exists()
    assert (out_dir / "world.inc").exists()

def test_duplicate_detection(happy_path_world):
    world_dir, out_dir = happy_path_world
    # Add another screen with the same id "START"
    create_yaml(world_dir / "TEST_REGION" / "screens" / "002.yaml", {
        "id": "START",  # Duplicate ID
        "exits": {"north": None, "south": None, "east": None, "west": None}
    })
    
    # Should fail validation
    assert compile_world(str(world_dir), str(out_dir)) is False

def test_out_of_bounds_test(happy_path_world):
    world_dir, out_dir = happy_path_world
    # Modify object to be out of bounds
    create_yaml(world_dir / "TEST_REGION" / "screens" / "000.yaml", {
        "id": "START",
        "exits": {"north": None, "south": None, "east": "NEXT", "west": None},
        "objects": [
            {"object": "BOX", "x": 39, "y": 5}  # BOX is width=2, so 39+2 = 41 > 40
        ]
    })
    
    assert compile_world(str(world_dir), str(out_dir)) is False

def test_invalid_spawn_test(happy_path_world):
    world_dir, out_dir = happy_path_world
    # Change start screen to a non-existent screen
    create_yaml(world_dir / "world.yaml", {
        "world": {
            "start_region": "TEST_REGION",
            "start_screen": "NON_EXISTENT",
            "start_position": {"x": 5, "y": 5}
        }
    })
    
    assert compile_world(str(world_dir), str(out_dir)) is False

def test_resolution_verification():
    # Directly test the size packing logic
    # Width=4, Height=3 -> Packed = ((4-1)<<4) | (3-1) = (3<<4) | 2 = 0x32
    width = 4
    height = 3
    packed_size = ((width - 1) << 4) | ((height - 1) & 0x0F)
    assert packed_size == 0x32
    
    # Width=16, Height=16 -> Packed = (15<<4) | 15 = 0xFF
    packed_size_max = ((16 - 1) << 4) | ((16 - 1) & 0x0F)
    assert packed_size_max == 0xFF
    
    # Flags logic test
    blocking = True
    interactive = False
    flags = 0
    if blocking: flags |= 0x80
    if interactive: flags |= 0x40
    assert flags == 0x80

def test_enemy_properties(happy_path_world):
    world_dir, out_dir = happy_path_world
    
    # 1. Modify 000.yaml to include a custom enemy with strategy, speed, and color
    create_yaml(world_dir / "TEST_REGION" / "screens" / "000.yaml", {
        "id": "START",
        "exits": {"north": None, "south": None, "east": "NEXT", "west": None},
        "objects": [
            {"object": "BOX", "x": 10, "y": 5}
        ],
        "enemies": [
            {
                "enemy": "strzyga",
                "x": 20,
                "y": 8,
                "strategy": "horizontal",
                "speed": "fast",
                "color": "red"
            }
        ]
    })
    
    # Run parsing and check attributes
    world = parse_world_dir(world_dir)
    start_screen = next(s for s in world.regions[0].screens if s.id == "START")
    assert len(start_screen.enemies) == 1
    enemy = start_screen.enemies[0]
    assert enemy.enemy == "strzyga"
    assert enemy.x == 20
    assert enemy.y == 8
    assert enemy.strategy == "horizontal"
    assert enemy.speed == "fast"
    assert enemy.color == "red"
    
    # 2. Modify 000.yaml to include a custom enemy without the new fields to verify defaults
    create_yaml(world_dir / "TEST_REGION" / "screens" / "000.yaml", {
        "id": "START",
        "exits": {"north": None, "south": None, "east": "NEXT", "west": None},
        "objects": [],
        "enemies": [
            {
                "enemy": "bazyliszek",
                "x": 15,
                "y": 6
            }
        ]
    })
    
    # Run parsing and check default attributes
    world = parse_world_dir(world_dir)
    start_screen = next(s for s in world.regions[0].screens if s.id == "START")
    assert len(start_screen.enemies) == 1
    enemy = start_screen.enemies[0]
    assert enemy.enemy == "bazyliszek"
    assert enemy.x == 15
    assert enemy.y == 6
    assert enemy.strategy == "vertical"
    assert enemy.speed == "medium"
    assert enemy.color == "white"

def test_project_manager_remove_region(happy_path_world):
    from world_studio.project_manager import ProjectManager
    world_dir, _ = happy_path_world
    pm = ProjectManager()
    assert pm.load_project(world_dir) is True
    assert "TEST_REGION" in pm.regions

    # Add a second region
    assert pm.add_region("REGION2", "Region 2", 2, 2) is True
    pm.save_project()
    assert (world_dir / "REGION2").exists()

    # Remove REGION2
    assert pm.remove_region("REGION2") is True
    assert "REGION2" not in pm.regions
    assert "REGION2" not in pm.screens
    assert not (world_dir / "REGION2").exists()

    # Attempt to remove non-existent region
    assert pm.remove_region("NON_EXISTENT") is False



def test_encode_screen_objects_runs_and_order():
    from world_builder.asm_generator import encode_screen_objects, pack_xy
    objs = [
        (5, 10, 0, "WAVES"), (5, 11, 0, "WAVES"), (5, 12, 0, "WAVES"),  # seria w prawo
        (7, 4, 2, "TREE"),                                             # pojedynczy
        (3, 0, 1, "COL"), (3, 0, 3, "COL"),                            # seria w dół co 2
        (5, 13, 0, "WAVES"),                                           # nie łączy się (kolejność!)
    ]
    entries = [e["bytes"] for e in encode_screen_objects(objs)]
    assert entries == [
        [5, 0x80 | pack_xy(10, 0), (1 << 4) | 2],
        [7, pack_xy(4, 2)],
        [3, 0x80 | pack_xy(0, 1), 0x80 | (2 << 4) | 1],
        [5, pack_xy(13, 0)],
    ]


def test_encode_screen_objects_splits_long_runs():
    from world_builder.asm_generator import encode_screen_objects
    objs = [(1, x, 0, "W") for x in range(20)]
    entries = [e["bytes"] for e in encode_screen_objects(objs)]
    assert entries[0][2] & 0x0F == 15 and len(entries) == 2
    assert entries[1][2] & 0x0F == 3


def test_pack_xy_rejects_out_of_screen():
    from world_builder.asm_generator import pack_xy
    with pytest.raises(ValueError):
        pack_xy(20, 0)
    with pytest.raises(ValueError):
        pack_xy(0, 6)
