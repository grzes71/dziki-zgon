"""Tests for scripts/memory_layout.py and the .ds-aware free RAM accounting."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.check_memory import build_layout, check_ds_collisions, render_free_section
from scripts.memory_layout import (
    Region,
    _eval_size,
    free_gaps,
    parse_lab,
    parse_listing,
)
from scripts.check_memory import parse_xex_segments

XEX = Path("dziki_zgon.xex")
LAB = Path("gen/game.lab")
LST = Path("gen/game.lst")


def test_eval_size_expressions():
    syms = {"MAX_ACTORS": 4, "SCREEN_COUNT": 38}
    assert _eval_size("36", syms) == 36
    assert _eval_size("$10", syms) == 16
    assert _eval_size("MAX_ACTORS", syms) == 4
    assert _eval_size("SCREEN_COUNT*2", syms) == 76
    assert _eval_size("MAX_ACTORS+1", syms) == 5
    assert _eval_size("UNKNOWN", syms) is None


def test_free_gaps_merges_and_clips():
    gaps = free_gaps([(0x0600, 0x0FFF), (0x1000, 0x10FF), (0x2000, 0x2FFF)], lo=0x0600, hi=0x3FFF)
    assert gaps == [(0x1100, 0x1FFF, 0x0F00), (0x3000, 0x3FFF, 0x1000)]


def test_ds_collision_detected():
    segments = [(0x2000, 0x20FF, 0x100)]
    ds = [Region(0x2080, 0x2083, "ACTOR_X", "RAM (Bufor .ds)")]
    errors = check_ds_collisions(segments, ds, [])
    assert errors and "ACTOR_X" in errors[0]


def test_vram_arena_may_hold_loaded_data():
    segments = [(0x4000, 0x40FF, 0x100)]
    rt = [Region(0x4000, 0x5E0F, "VRAM_ARENA", "VRAM / Bufor")]
    assert check_ds_collisions(segments, [], rt) == []


def test_free_section_summary_format():
    text = render_free_section([(0x9B2D, 0x9D1F, 499), (0xBD86, 0xBFFF, 634)])
    assert "**1 133 B**" in text
    assert "`$9B2D` – `$9D1F` (499 B)" in text


@pytest.mark.skipif(not (XEX.is_file() and LAB.is_file() and LST.is_file()), reason="build binary first")
def test_built_binary_ds_buffers_are_not_free():
    segments = parse_xex_segments(XEX)
    symbols = parse_lab(LAB)
    runs, ds, rt, gaps = build_layout(segments, symbols, LST)

    ds_names = " ".join(r.description for r in ds)
    for name in ("COLLISION_GRID", "ACTOR_X", "SECRET_COLLECTED_FLAGS", "INTERACTIVE_OBJ_COMPLETE"):
        assert name in ds_names, f"{name} not recognised as a .ds buffer"

    # No free gap may overlap a .ds buffer or a runtime region.
    for gs, ge, _ in gaps:
        for r in ds + rt:
            assert not (gs <= r.end and r.start <= ge), f"free gap ${gs:04X}-${ge:04X} overlaps {r.name}"

    # Every loaded byte is attributed to exactly one module.
    loaded = sum(e - s + 1 for s, e, size in segments if s not in (0x02E0, 0x02E2) and not (s == 0x2000 and size <= 16))
    assert sum(r.size for r in runs) == loaded
    assert check_ds_collisions(segments, ds, rt) == []


@pytest.mark.skipif(not (XEX.is_file() and LAB.is_file() and LST.is_file()), reason="build binary first")
def test_listing_attributes_inserted_title_image():
    segments = parse_xex_segments(XEX)
    runs, _ = parse_listing(LST, parse_lab(LAB), segments)
    assert any(r.name == "title.rle" and r.start == 0x0600 for r in runs)
