"""Every real game screen, drawn by build_screen in the full game binary,
must match a reference rendering of the world YAML (objects drawn in order).

Guards the screen-object encoding (single objects and runs) in
world_builder/asm_generator.py and lib/world_renderer.asm.
"""
from pathlib import Path

import pytest
from py65.devices.mpu6502 import MPU

from test_state_transitions import build_main_binary, load_labels, load_xex, run_subroutine
from world_builder.asm_generator import AsmGenerator
from world_builder.parser import parse_world_dir

ROOT_DIR = Path(__file__).parent.parent
WIDTH, HEIGHT = 40, 12


@pytest.fixture(scope="module")
def game():
    xex_path, lab_path = build_main_binary()
    world = parse_world_dir(ROOT_DIR / "world")
    gen = AsmGenerator(world, ROOT_DIR / "gen" / "world")
    return xex_path, load_labels(lab_path), world, gen.screens_sorted


def reference_vram(world, screen):
    objects_by_id = {o.id: o for o in world.objects}
    vram = [0] * (WIDTH * HEIGHT)
    for inst in screen.objects:
        obj = objects_by_id[inst.object]
        w, h = obj.size.width, obj.size.height
        x0, y0 = (inst.x // 2) * 2, (inst.y // 2) * 2
        for ty in range(h):
            for tx in range(w):
                vram[(y0 + ty) * WIDTH + x0 + tx] = obj.tiles[ty * w + tx]
    return vram


def test_all_screens_match_reference(game):
    xex_path, labels, world, screens = game
    base = MPU()
    load_xex(xex_path, base.memory)
    vram_addr = labels["GAME_SCREEN_A5"]
    mismatched = []
    for sid, screen in enumerate(screens):
        cpu = MPU()
        cpu.memory[:] = base.memory[:]
        for i in range(WIDTH * HEIGHT):
            cpu.memory[vram_addr + i] = 0
        cpu.memory[labels["GAME_SCREEN_ID"]] = sid
        run_subroutine(cpu, labels["BUILD_SCREEN"], max_steps=2_000_000)
        got = list(cpu.memory[vram_addr:vram_addr + WIDTH * HEIGHT])
        if got != reference_vram(world, screen):
            mismatched.append(screen.id)
    assert not mismatched, f"Ekrany różne od referencji YAML: {mismatched}"
