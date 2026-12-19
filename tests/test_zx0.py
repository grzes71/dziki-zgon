"""ZX0 compressor (scripts/zx0.py) and 6502 depacker (lib/zx0.asm) tests."""

from __future__ import annotations

import os
import random
from pathlib import Path

import pytest
from py65.devices.mpu6502 import MPU

from scripts import zx0
from test_state_transitions import build_main_binary, load_labels, load_xex

ROOT = Path(__file__).resolve().parents[1]
SRC_ADDR = 0xC000  # test-only: py65 has flat RAM, so the area under the OS ROM is free here
DST_ADDR = 0x4000
STUB = 0x0580


@pytest.mark.parametrize(
    "data",
    [
        b"A",
        b"hello hello hello!",
        bytes(300),
        bytes(1000) + b"x" + bytes(1000),
        b"abcabcabcXabcabc" * 20,
        bytes(range(256)) * 3,
    ],
)
def test_python_roundtrip(data: bytes) -> None:
    packed = zx0.compress(data)
    assert zx0.decompress(packed) == data


def test_python_roundtrip_random() -> None:
    rnd = random.Random(1234)
    for _ in range(200):
        data = bytes(rnd.choice(b"ab\0\xff") for _ in range(rnd.randint(1, 400)))
        assert zx0.decompress(zx0.compress(data)) == data
    noise = os.urandom(700)
    assert zx0.decompress(zx0.compress(noise)) == noise


def test_compression_beats_rle_on_repetitive_data() -> None:
    data = (bytes(40) + b"\x55\xAA" * 20) * 40
    assert len(zx0.compress(data)) < len(data) // 10


@pytest.fixture(scope="module")
def game() -> tuple[Path, dict[str, int]]:
    xex, lab = build_main_binary()
    return xex, load_labels(lab)


def _depack_6502(game, packed: bytes, out_len: int) -> tuple[bytes, int]:
    xex, labels = game
    cpu = MPU()
    load_xex(xex, cpu.memory)
    mem = cpu.memory
    mem[SRC_ADDR:SRC_ADDR + len(packed)] = list(packed)
    mem[0x82], mem[0x83] = SRC_ADDR & 0xFF, SRC_ADDR >> 8  # SRC_PTR
    mem[0x84], mem[0x85] = DST_ADDR & 0xFF, DST_ADDR >> 8  # DST_PTR
    sub = labels["ZX0_DEPACK"]
    mem[STUB:STUB + 4] = [0x20, sub & 0xFF, sub >> 8, 0x00]
    cpu.sp, cpu.pc = 0xFF, STUB
    steps = 0
    while cpu.pc != STUB + 3:
        cpu.step()
        steps += 1
        assert steps < 1_000_000, "ZX0_Depack did not return"
    # SRC_PTR must end exactly after the stream (end marker consumed)
    assert mem[0x82] | (mem[0x83] << 8) == SRC_ADDR + len(packed)
    assert mem[0x84] | (mem[0x85] << 8) == DST_ADDR + out_len
    return bytes(mem[DST_ADDR:DST_ADDR + out_len]), steps


@pytest.mark.parametrize(
    "data",
    [
        b"A",
        b"hello hello hello!",
        bytes(300),
        bytes(600) + b"\x01" * 300,  # lengths > 255 (page copy path)
        b"abcabcabcXabcabc" * 20,  # repeat-offset matches
        bytes(range(256)) * 3,  # offsets >= 128 (MSB > 1)
    ],
)
def test_6502_depacker_matches_python(game, data: bytes) -> None:
    out, _ = _depack_6502(game, zx0.compress(data), len(data))
    assert out == data


def test_6502_depacker_random(game) -> None:
    rnd = random.Random(99)
    for _ in range(15):
        data = bytes(rnd.choice(b"\0\0\x11\x22") for _ in range(rnd.randint(1, 1500)))
        out, _ = _depack_6502(game, zx0.compress(data), len(data))
        assert out == data


def test_6502_depacker_title_image(game) -> None:
    packed = (ROOT / "gen" / "title.zx0").read_bytes()
    raw = zx0.decompress(packed)
    assert len(raw) == 7696
    out, steps = _depack_6502(game, packed, len(raw))
    assert out == raw
    assert steps < 250_000  # ~0.3 s on a real Atari with DMA off
