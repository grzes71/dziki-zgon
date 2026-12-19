import pytest
from pathlib import Path
import subprocess
from py65.devices.mpu6502 import MPU

def compile_harness():
    tests_dir = Path(__file__).parent
    asm_file = tests_dir / "world_renderer_test.asm"
    out_xex = tests_dir / "world_renderer_test.xex"
    out_lab = tests_dir / "world_renderer_test.lab"
    
    mads_exe = "c:/Apps/Mad-Assembler-2.1.6/bin/windows_x86_64/mads.exe"
    subprocess.run([mads_exe, str(asm_file), f"-o:{out_xex}", f"-t:{out_lab}"], check=True)
    return out_xex, out_lab

def load_xex(filename, memory):
    with open(filename, "rb") as f:
        data = f.read()
    
    i = 0
    while i < len(data):
        if data[i] == 0xFF and data[i+1] == 0xFF:
            i += 2
            if i >= len(data): break
        
        if i + 3 >= len(data): break
        start = data[i] | (data[i+1] << 8)
        i += 2
        end = data[i] | (data[i+1] << 8)
        i += 2
        
        length = end - start + 1
        if i + length > len(data): break
        chunk = data[i:i+length]
        
        for j, byte in enumerate(chunk):
            memory[start + j] = byte
            
        i += length

def load_labels(lab_file):
    labels = {}
    with open(lab_file, "r") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 3:
                try:
                    addr = int(parts[1], 16)
                    name = parts[2]
                    labels[name.upper()] = addr
                except ValueError:
                    pass
    return labels

@pytest.fixture(scope="module")
def harness():
    xex, lab = compile_harness()
    labels = load_labels(lab)
    return xex, labels

def test_build_screen_single_tile(harness):
    xex_file, labels = harness
    cpu = MPU()
    load_xex(xex_file, cpu.memory)
    
    # Adresy
    SCREEN_PTR_Z = labels["SCREEN_PTR"]
    GAME_SCREEN_ID_Z = labels["GAME_SCREEN_ID"]
    SCREEN_POINTERS_LO = labels["SCREEN_POINTERS_LO"]
    SCREEN_POINTERS_HI = labels["SCREEN_POINTERS_HI"]
    OBJ_SIZE = labels["OBJ_SIZE"]
    OBJ_TILES_LO = labels["OBJ_TILES_LO"]
    OBJ_TILES_HI = labels["OBJ_TILES_HI"]
    GAME_SCREEN_A5 = labels["GAME_SCREEN_A5"]
    SCREEN_DATA = labels["SCREEN_DATA"]
    TILES_DATA = labels["TILES_DATA"]
    
    # Wyczyść VRAM (480 bajtów dla ANTIC 5)
    for i in range(480):
        cpu.memory[GAME_SCREEN_A5 + i] = 0
        
    # GAME_SCREEN_ID = 0
    cpu.memory[GAME_SCREEN_ID_Z] = 0
    
    # Setup SCREEN_POINTERS dla mapy 0 na adres SCREEN_DATA
    cpu.memory[SCREEN_POINTERS_LO] = SCREEN_DATA & 0xFF
    cpu.memory[SCREEN_POINTERS_HI] = (SCREEN_DATA >> 8) & 0xFF
    
    # Setup SCREEN_DATA: 1 obiekt (kod=1, x=2, y=2)
    cpu.memory[SCREEN_DATA] = 1     # Liczba obiektów
    cpu.memory[SCREEN_DATA+1] = 1   # Kod obiektu
    cpu.memory[SCREEN_DATA+2] = 21  # packed_xy = y_half * 20 + x_half = 1 * 20 + 1
    
    # Setup OBJ_SIZE: (W-1)<<4 | (H-1) -> 0x00 dla rozmiaru 1x1
    cpu.memory[OBJ_SIZE + 1] = 0x00
    
    # Setup OBJ_TILES wskaźnik kafelków dla kodu 1
    cpu.memory[OBJ_TILES_LO + 1] = TILES_DATA & 0xFF
    cpu.memory[OBJ_TILES_HI + 1] = (TILES_DATA >> 8) & 0xFF
    
    # Setup TILES_DATA: kafelek = 42
    cpu.memory[TILES_DATA] = 42
    
    # Wywołanie (sp reset na dół stosu by zapobiec błędom)
    cpu.sp = 0xFF
    cpu.pc = labels["START_TEST"]
    
    max_steps = 1000
    steps = 0
    while steps < max_steps:
        if cpu.memory[cpu.pc] == 0x00: # BRK (koniec harnessu)
            break
        cpu.step()
        steps += 1
        
    assert steps < max_steps, "Nieskończona pętla w 6502!"
    
    # Asercja wirtualnego VRAMu (Szerokość 40. Y=2, X=2 -> indeks 82)
    assert cpu.memory[GAME_SCREEN_A5 + 82] == 42, "Brak kafelka na właściwej pozycji VRAM"
    # Sprawdzenie czy dookoła nic nie ma
    assert cpu.memory[GAME_SCREEN_A5 + 81] == 0
    assert cpu.memory[GAME_SCREEN_A5 + 83] == 0

def test_build_screen_blocking_with_empty_tiles(harness):
    xex_file, labels = harness
    cpu = MPU()
    load_xex(xex_file, cpu.memory)
    
    # Adresy
    SCREEN_PTR_Z = labels["SCREEN_PTR"]
    GAME_SCREEN_ID_Z = labels["GAME_SCREEN_ID"]
    SCREEN_POINTERS_LO = labels["SCREEN_POINTERS_LO"]
    SCREEN_POINTERS_HI = labels["SCREEN_POINTERS_HI"]
    OBJ_SIZE = labels["OBJ_SIZE"]
    OBJ_FLAGS = labels["OBJ_FLAGS"]
    COLLISION_GRID = labels["COLLISION_GRID"]
    OBJ_TILES_LO = labels["OBJ_TILES_LO"]
    OBJ_TILES_HI = labels["OBJ_TILES_HI"]
    GAME_SCREEN_A5 = labels["GAME_SCREEN_A5"]
    SCREEN_DATA = labels["SCREEN_DATA"]
    TILES_DATA = labels["TILES_DATA"]
    
    # Wyczyść VRAM (480 bajtów dla ANTIC 5)
    for i in range(480):
        cpu.memory[GAME_SCREEN_A5 + i] = 0
        
    # Wyczyść COLLISION_GRID (60 bajtów)
    for i in range(60):
        cpu.memory[COLLISION_GRID + i] = 0
        
    # GAME_SCREEN_ID = 0
    cpu.memory[GAME_SCREEN_ID_Z] = 0
    
    # Setup SCREEN_POINTERS dla mapy 0 na adres SCREEN_DATA
    cpu.memory[SCREEN_POINTERS_LO] = SCREEN_DATA & 0xFF
    cpu.memory[SCREEN_POINTERS_HI] = (SCREEN_DATA >> 8) & 0xFF
    
    # Setup SCREEN_DATA: 1 obiekt (kod=1, x=4, y=2)
    cpu.memory[SCREEN_DATA] = 1     # Liczba obiektów
    cpu.memory[SCREEN_DATA+1] = 1   # Kod obiektu
    cpu.memory[SCREEN_DATA+2] = 22  # packed_xy = 1 * 20 + 2
    
    # Setup OBJ_SIZE: (W-1)<<4 | (H-1) -> W=2, H=2 -> (2-1)<<4 | (2-1) = 0x11
    cpu.memory[OBJ_SIZE + 1] = 0x11
    
    # Setup OBJ_FLAGS: blocking (bit 7) -> 0x80
    cpu.memory[OBJ_FLAGS + 1] = 0x80
    
    # Setup OBJ_TILES wskaźnik kafelków dla kodu 1
    cpu.memory[OBJ_TILES_LO + 1] = TILES_DATA & 0xFF
    cpu.memory[OBJ_TILES_HI + 1] = (TILES_DATA >> 8) & 0xFF
    
    # Setup TILES_DATA: kafelek = [0, 42, 43, 0]
    cpu.memory[TILES_DATA] = 0
    cpu.memory[TILES_DATA+1] = 42
    cpu.memory[TILES_DATA+2] = 43
    cpu.memory[TILES_DATA+3] = 0
    
    # Wywołanie (sp reset na dół stosu by zapobiec błędom)
    cpu.sp = 0xFF
    cpu.pc = labels["START_TEST"]
    
    max_steps = 2000
    steps = 0
    while steps < max_steps:
        if cpu.memory[cpu.pc] == 0x00: # BRK
            break
        cpu.step()
        steps += 1
        
    assert steps < max_steps, "Nieskończona pętla w 6502!"
    
    # Asercja wirtualnego VRAMu
    # Row 2, Col 4 -> 2 * 40 + 4 = 84
    # Row 2, Col 5 -> 2 * 40 + 5 = 85
    # Row 3, Col 4 -> 3 * 40 + 4 = 124
    # Row 3, Col 5 -> 3 * 40 + 5 = 125
    assert cpu.memory[GAME_SCREEN_A5 + 84] == 0
    assert cpu.memory[GAME_SCREEN_A5 + 85] == 42
    assert cpu.memory[GAME_SCREEN_A5 + 124] == 43
    assert cpu.memory[GAME_SCREEN_A5 + 125] == 0
    
    # Asercja COLLISION_GRID
    def is_blocking(x, y):
        byte_offset = y * 5 + x // 8
        bit_index = x % 8
        mask = 0x80 >> bit_index
        return bool(cpu.memory[COLLISION_GRID + byte_offset] & mask)
        
    assert is_blocking(4, 2) is False, "Empty tile (4,2) should not block"
    assert is_blocking(5, 2) is True, "Non-empty tile (5,2) should block"
    assert is_blocking(4, 3) is True, "Non-empty tile (4,3) should block"
    assert is_blocking(5, 3) is False, "Empty tile (5,3) should not block"
    
    # Sprawdzenie czy dookoła nic nie jest zablokowane
    assert is_blocking(3, 2) is False
    assert is_blocking(6, 2) is False
    assert is_blocking(4, 1) is False
    assert is_blocking(4, 4) is False



def _run_build_screen(labels, xex_file, screen_bytes, size=0x00, tiles=(42,), setup=None):
    """Uruchamia build_screen dla ekranu 0 z podanymi bajtami danych; zwraca CPU."""
    cpu = MPU()
    load_xex(xex_file, cpu.memory)
    vram = labels["GAME_SCREEN_A5"]
    for i in range(480):
        cpu.memory[vram + i] = 0
    cpu.memory[labels["GAME_SCREEN_ID"]] = 0
    data = labels["SCREEN_DATA"]
    cpu.memory[labels["SCREEN_POINTERS_LO"]] = data & 0xFF
    cpu.memory[labels["SCREEN_POINTERS_HI"]] = (data >> 8) & 0xFF
    for i, b in enumerate(screen_bytes):
        cpu.memory[data + i] = b
    cpu.memory[labels["OBJ_SIZE"] + 1] = size
    tiles_addr = labels["TILES_DATA"]
    cpu.memory[labels["OBJ_TILES_LO"] + 1] = tiles_addr & 0xFF
    cpu.memory[labels["OBJ_TILES_HI"] + 1] = (tiles_addr >> 8) & 0xFF
    for i, t in enumerate(tiles):
        cpu.memory[tiles_addr + i] = t
    if setup:
        setup(cpu)
    cpu.sp = 0xFF
    cpu.pc = labels["START_TEST"]
    for _ in range(20000):
        if cpu.memory[cpu.pc] == 0x00:
            break
        cpu.step()
    else:
        pytest.fail("Nieskończona pętla w 6502!")
    return cpu


def _drawn_cells(cpu, labels):
    vram = labels["GAME_SCREEN_A5"]
    return {(i % 40, i // 40) for i in range(480) if cpu.memory[vram + i]}


def test_build_screen_horizontal_run(harness):
    xex_file, labels = harness
    # Seria: kod 1, start (x=4, y=2), 4 kopie co 2 znaki w prawo
    # packed = $80 | (1 * 20 + 2), param = step 1 << 4 | (4 - 1)
    cpu = _run_build_screen(labels, xex_file, [1, 1, 0x80 | 22, 0x13])
    assert _drawn_cells(cpu, labels) == {(4, 2), (6, 2), (8, 2), (10, 2)}


def test_build_screen_vertical_run_then_single(harness):
    xex_file, labels = harness
    # Wpis 1: seria pionowa kod 1 od (x=0, y=0), 3 kopie co 4 wiersze
    # Wpis 2: pojedynczy obiekt kod 1 na (x=38, y=10)
    data = [2, 1, 0x80 | 0, 0x80 | (2 << 4) | 2, 1, 5 * 20 + 19]
    cpu = _run_build_screen(labels, xex_file, data)
    assert _drawn_cells(cpu, labels) == {(0, 0), (0, 4), (0, 8), (38, 10)}
    # Wskaźnik ekranu musi stać na ostatnim bajcie obiektów (dla Load_Screen_Enemies)
    ptr = cpu.memory[labels["SCREEN_PTR"]] | (cpu.memory[labels["SCREEN_PTR"] + 1] << 8)
    assert ptr == labels["SCREEN_DATA"] + len(data) - 1


def test_build_screen_run_skips_collected_secret(harness):
    xex_file, labels = harness

    def setup(cpu):
        slot_tab = labels["SECRET_OBJ_SLOT"]
        cpu.memory[slot_tab + 0] = 0
        cpu.memory[labels["SECRET_COLLECTED_FLAGS"]] = 1
        cpu.memory[labels["SECRET_OBJ_CODE"]] = 1
        cpu.memory[labels["SECRET_OBJ_X"]] = 6
        cpu.memory[labels["SECRET_OBJ_Y"]] = 2

    cpu = _run_build_screen(labels, xex_file, [1, 1, 0x80 | 22, 0x12], setup=setup)
    # Środkowa kopia serii (x=6) to zebrany sekret -> nie jest rysowana
    assert _drawn_cells(cpu, labels) == {(4, 2), (8, 2)}
