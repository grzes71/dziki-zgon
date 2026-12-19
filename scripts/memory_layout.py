#!/usr/bin/env python3
"""Memory layout analysis for Dziki Zgon, built from the MADS listing.

The XEX file only describes what is *loaded*. Runtime buffers reserved with
``.ds`` (actor tables, collision grid, message buffers, flags) are not part of
any XEX segment, so the gaps between segments are NOT all free RAM. This module
reads the MADS listing (``gen/game.lst``) and label table (``gen/game.lab``) to
recover:

* per-module byte ranges (which source file produced which bytes),
* ``.ds`` reservations (BSS),
* fixed runtime regions (VRAM arena, text footer, PMG, ...),
* the real free gaps in user RAM.

It is the single source for the generated table in ``MEMORY_USAGE.md``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# Lowest address considered user RAM (OS uses $0000-$05FF).
USER_RAM_START = 0x0600
# OS ROM starts here; nothing may be placed at or above it.
USER_RAM_END = 0xBFFF

# Listing line that emits bytes:  "   123 3B77 A9 00 ..." or with a segment header
# "   12 FFFF> 2000-2007> A9 FF ...".
_EMIT_RE = re.compile(
    r"^\s*\d+\s+(?:FFFF> )?([0-9A-F]{4})(?:-[0-9A-F]{4}>)?\s+[0-9A-F]{2}(?:\s|$)"
)
# Listing line for a ".ds" reservation: "     9 = 21D1   .ds MAX_ACTORS".
_DS_RE = re.compile(r"^\s*\d+\s+=\s+([0-9A-F]{4})\s+(?:(\S+)\s+)?\.ds\s+([^;]+)", re.IGNORECASE)
_HDR_RE = re.compile(r"^\s*\d+\s+(?:FFFF> )?([0-9A-F]{4})-([0-9A-F]{4})>")
_INS_RE = re.compile(r'\bins\s+"([^"]+)"', re.IGNORECASE)


@dataclass(frozen=True)
class Region:
    start: int
    end: int
    name: str
    kind: str
    description: str = ""

    @property
    def size(self) -> int:
        return self.end - self.start + 1


# Fixed runtime regions that are not loaded from the XEX and not declared with
# ".ds". Each entry: (label in .lab or None, default start, end, name, kind, description).
_RUNTIME_REGIONS: Sequence[Tuple[Optional[str], int, int, str, str, str]] = (
    (None, 0x4000, 0x5E0F, "VRAM_ARENA", "VRAM / Bufor",
     "Współdzielona arena wideo (title, game, gameover, travel)."),
    ("FOOTER_ADDR", 0x5E10, 0x5F4F, "FOOTER_ADDR", "VRAM / Bufor",
     "Tekst stopki tytułowej / tekst Story / tekst GameOver."),
    ("SECRET_MSG_BUF", 0x5F50, 0x5F73, "SECRET_MSG_BUF", "RAM (Bufor)",
     "Bufor roboczy na sklejony komunikat podniesienia sekretu."),
    ("ICON_ADDR", 0x5F74, 0x5FEB, "ICON_ADDR", "RAM (Bufor)",
     "Bufor nagłówka z ikonami dla ekranów tekstowych."),
    (None, 0xA000, 0xA7FF, "PMG", "Pamięć PMG",
     "Player/Missile Graphics (PMBASE=$A0, rozdzielczość jednoliniowa)."),
)


def parse_lab(lab_file: str | Path) -> Dict[str, int]:
    symbols: Dict[str, int] = {}
    p = Path(lab_file)
    if not p.is_file():
        return symbols
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 3:
            try:
                symbols[parts[2]] = int(parts[1], 16)
            except ValueError:
                pass
    return symbols


def _eval_size(expr: str, symbols: Dict[str, int]) -> Optional[int]:
    """Evaluate a simple ``.ds`` size expression (number, $hex, symbol, a*b, a+b)."""
    expr = expr.strip()
    tokens = re.split(r"([*+-])", expr)
    values: List[int] = []
    ops: List[str] = []
    for tok in tokens:
        tok = tok.strip()
        if tok in ("*", "+", "-"):
            ops.append(tok)
            continue
        if not tok:
            return None
        if tok.startswith("$"):
            values.append(int(tok[1:], 16))
        elif tok.isdigit():
            values.append(int(tok))
        elif tok in symbols:
            values.append(symbols[tok])
        else:
            return None
    if len(values) != len(ops) + 1:
        return None
    # Left-to-right with '*' precedence.
    stack = [values[0]]
    for op, val in zip(ops, values[1:]):
        if op == "*":
            stack[-1] *= val
        elif op == "+":
            stack.append(val)
        else:
            stack.append(-val)
    return sum(stack)


def parse_listing(
    lst_file: str | Path,
    symbols: Dict[str, int],
    segments: Sequence[Tuple[int, int, int]],
) -> Tuple[List[Region], List[Region]]:
    """Return (module_runs, ds_regions) recovered from a MADS listing.

    Module runs attribute every loaded byte to the source file that emitted it
    (``ins "file"`` lines are attributed to the inserted file). Only bytes inside
    real XEX segments are counted, so ``org`` jumps never inflate a module.
    """
    seg_ranges = loaded_segments(segments)

    def seg_of(addr: int) -> Optional[Tuple[int, int]]:
        for s, e in seg_ranges:
            if s <= addr <= e:
                return (s, e)
        return None

    emits: List[Tuple[int, str]] = []
    ds_raw: List[Tuple[int, Optional[str], Optional[int]]] = []
    current = "?"
    skipping = False  # inside a segment that is not loaded data (e.g. the INITAD loader)
    loaded = set(seg_ranges)
    p = Path(lst_file)
    if not p.is_file():
        return [], []
    for line in p.read_text(encoding="latin-1").splitlines():
        if line.startswith("Source:"):
            current = line.split(":", 1)[1].strip()
            continue
        m = _DS_RE.match(line)
        if m:
            ds_raw.append((int(m.group(1), 16), m.group(2), _eval_size(m.group(3), symbols)))
            continue
        h = _HDR_RE.match(line)
        if h:
            skipping = (int(h.group(1), 16), int(h.group(2), 16)) not in loaded
        m = _EMIT_RE.match(line)
        if m and not skipping:
            ins = _INS_RE.search(line)
            module = Path(ins.group(1)).name if ins else current
            emits.append((int(m.group(1), 16), module))

    # Attribute bytes between consecutive emit addresses to the earlier line,
    # as long as both lie in the same XEX segment; the last line of a segment
    # runs to the end of that segment.
    byte_owner: Dict[int, str] = {}
    for idx, (addr, module) in enumerate(emits):
        seg = seg_of(addr)
        if seg is None:
            continue
        nxt = emits[idx + 1][0] if idx + 1 < len(emits) else None
        if nxt is not None and seg_of(nxt) == seg and nxt > addr:
            end = nxt - 1
        else:
            end = seg[1]
        for a in range(addr, end + 1):
            byte_owner.setdefault(a, module)

    runs: List[Region] = []
    for a in sorted(byte_owner):
        mod = byte_owner[a]
        if runs and runs[-1].name == mod and runs[-1].end + 1 == a:
            last = runs[-1]
            runs[-1] = Region(last.start, a, mod, last.kind)
        else:
            runs.append(Region(a, a, mod, classify_module(mod)))

    # .ds regions: label is the symbol on the line, or the nearest label at that address.
    addr_to_label: Dict[int, str] = {}
    for name, addr in sorted(symbols.items(), key=lambda kv: kv[0]):
        addr_to_label.setdefault(addr, name)
    ds_regions: List[Region] = []
    ds_sorted = sorted(ds_raw, key=lambda t: t[0])
    for i, (addr, label, size) in enumerate(ds_sorted):
        if size is None or size <= 0:
            # Unknown size: conservatively reserve up to the next .ds or segment.
            limits = [d[0] for d in ds_sorted[i + 1:]] + [s for s, _ in seg_ranges if s > addr]
            end = (min(limits) - 1) if limits else addr
        else:
            end = addr + size - 1
        name = label or addr_to_label.get(addr, f"ds_{addr:04X}")
        ds_regions.append(Region(addr, end, name, "RAM (Bufor .ds)", "Bufor runtime zarezerwowany przez .ds"))
    return runs, merge_named(ds_regions)


def merge_named(regions: Iterable[Region]) -> List[Region]:
    """Merge touching .ds regions into one row per contiguous block, keeping the first name
    and listing the following names in the description."""
    out: List[Region] = []
    names: List[List[str]] = []
    for r in sorted(regions, key=lambda r: r.start):
        if out and r.start <= out[-1].end + 1:
            last = out[-1]
            out[-1] = Region(last.start, max(last.end, r.end), last.name, last.kind, last.description)
            names[-1].append(r.name)
        else:
            out.append(r)
            names.append([r.name])
    result = []
    for r, ns in zip(out, names):
        desc = "Bufory runtime (.ds): " + ", ".join(dict.fromkeys(ns)) + "."
        label = ns[0] if len(ns) == 1 else f"{ns[0]} (+{len(set(ns)) - 1})"
        result.append(Region(r.start, r.end, label, r.kind, desc))
    return result


def classify_module(module: str) -> str:
    m = module.lower()
    if m.endswith(".rle") or m.endswith(".bin"):
        return "Dane (Grafika)"
    if "_text" in m or m.startswith("header-") or m.startswith("contents-"):
        return "Dane (Teksty)"
    if m.startswith("music_"):
        return "Dane (Muzyka)"
    if m.endswith(".sprite.asm") or m in ("moon.asm", "dziki-zgon.asm"):
        return "Dane (Sprites)"
    if m in ("font.asm", "game_font.asm"):
        return "Dane (Charset)"
    if m in ("objects.asm", "regions.asm", "screens.asm", "exits.asm",
             "interactive_objects.asm", "secret_objects.asm", "world.inc"):
        return "Dane (World)"
    if "displaylist" in m or m == "rept":
        return "Display Lists"
    if m in ("animated_chars.asm", "rotated_chars_global.asm", "title_colors.asm"):
        return "Dane (Tabele)"
    return "Kod programu"


def runtime_regions(symbols: Dict[str, int]) -> List[Region]:
    out = []
    for label, start, end, name, kind, desc in _RUNTIME_REGIONS:
        if label and label in symbols:
            size = end - start
            start = symbols[label]
            end = start + size
        out.append(Region(start, end, name, kind, desc))
    return out


def loaded_segments(segments: Sequence[Tuple[int, int, int]]) -> List[Tuple[int, int]]:
    """XEX data segments, without RUNAD/INITAD vectors and the transient BASIC-off loader."""
    out = []
    for s, e, size in segments:
        if s in (0x02E0, 0x02E2):
            continue
        if s == 0x2000 and size <= 16:
            continue  # INITAD loader, overwritten by the main code segment
        out.append((s, e))
    return out


def free_gaps(occupied: Iterable[Tuple[int, int]],
              lo: int = USER_RAM_START, hi: int = USER_RAM_END) -> List[Tuple[int, int, int]]:
    merged: List[List[int]] = []
    for s, e in sorted(occupied):
        if merged and s <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    gaps = []
    cur = lo
    for s, e in merged:
        if e < lo:
            continue
        if s > cur:
            gaps.append((cur, min(s - 1, hi), min(s - 1, hi) - cur + 1))
        cur = max(cur, e + 1)
        if cur > hi:
            break
    if cur <= hi:
        gaps.append((cur, hi, hi - cur + 1))
    return gaps


def overlaps(a: Tuple[int, int], b: Tuple[int, int]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]
