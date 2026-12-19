#!/usr/bin/env python3
"""ZX0 (v2, forward) compressor and reference decompressor.

Pure-Python implementation of the ZX0 format by Einar Saukas
(https://github.com/einar-saukas/ZX0, BSD-3-Clause), written from the format
description so the build has no native dependency. Output is compatible with
the standard forward ZX0 v2 decoders and with ``lib/zx0.asm``.

Bitstream summary (forward, v2):

* literals:        [0] gamma(len) bytes...      (the very first block omits the 0 flag)
* repeat offset:   [0] gamma(len)               (only directly after literals)
* new offset:      [1] gamma~(msb) lsb gamma(len-1)
                   msb = (offset-1) // 128 + 1, lsb = (127 - (offset-1) % 128) << 1,
                   the first bit of gamma(len-1) is stored in bit 0 of lsb
* end marker:      [1] gamma~(256)

gamma(v) is interlaced Elias gamma: for every bit below the MSB emit 0 and the
bit, then a terminating 1. gamma~ stores the data bits inverted.

The optimiser is the ZX0 optimal parser restricted to offsets where a match
actually exists, so it stays fast enough in Python for screens of a few KB.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional

INITIAL_OFFSET = 1
MAX_OFFSET = 32640


def _gamma_bits(value: int) -> int:
    bits = 1
    while value > 1:
        bits += 2
        value >>= 1
    return bits


class _Block:
    __slots__ = ("bits", "index", "offset", "chain")

    def __init__(self, bits: int, index: int, offset: int, chain: Optional["_Block"]):
        self.bits = bits
        self.index = index
        self.offset = offset
        self.chain = chain


def _optimize(data: bytes, offset_limit: int) -> _Block:
    """ZX0-style optimal parse.

    Per offset we keep the most recent match block (``last_match``) and the
    literal run that follows it (``last_literal``, built lazily when a new match
    run at that offset starts), exactly like the reference optimiser. Literal
    runs are costed against the cheapest match block seen so far, which avoids
    the reference's O(n * offsets) loop over non-matching offsets.
    """
    n = len(data)
    start = _Block(-1, -1, INITIAL_OFFSET, None)
    optimal: List[Optional[_Block]] = [None] * (n + 1)  # optimal[i+1] covers data[0..i]
    optimal[0] = start
    match_at: List[Optional[_Block]] = [None] * (n + 1)  # best match block ending at i (index i+1)
    match_at[0] = start
    last_match: Dict[int, _Block] = {INITIAL_OFFSET: start}
    last_literal: Dict[int, _Block] = {}
    match_length: Dict[int, int] = {}
    match_seen: Dict[int, int] = {}
    best_length = [0, 0, 2]
    best_length_size = 2
    positions: Dict[int, List[int]] = {}
    # Literal sources: best (bits - 8 * index) over match blocks, plus a short
    # window of recent ones so the gamma term is respected for short runs.
    lit_best: Optional[_Block] = start
    WINDOW = 24

    def opt(i: int) -> _Block:
        blk = optimal[i + 1]
        assert blk is not None
        return blk

    for index in range(n):
        plist = positions.setdefault(data[index], [])
        lo = index - min(index, offset_limit)
        best: Optional[_Block] = None
        best_match: Optional[_Block] = None

        for k in range(len(plist) - 1, -1, -1):
            p = plist[k]
            if p < lo:
                break
            offset = index - p

            if match_seen.get(offset) != index - 1:
                # A new run of matches at this offset starts here; the previous
                # byte was a literal for this offset.
                match_length[offset] = 0
                lm = last_match.get(offset)
                if lm is not None and lm.index < index - 1:
                    length = index - 1 - lm.index
                    bits = lm.bits + 1 + _gamma_bits(length) + length * 8
                    last_literal[offset] = _Block(bits, index - 1, 0, lm)
                else:
                    last_literal.pop(offset, None)
            match_seen[offset] = index

            # copy from last offset (only directly after a literal run)
            ll = last_literal.get(offset)
            if ll is not None:
                length = index - ll.index
                bits = ll.bits + 1 + _gamma_bits(length)
                blk = _Block(bits, index, offset, ll)
                last_match[offset] = blk
                if best_match is None or best_match.bits > bits:
                    best_match = blk

            # copy from new offset
            ml = match_length[offset] + 1
            match_length[offset] = ml
            if ml > 1:
                if best_length_size < ml:
                    bits = opt(index - best_length[best_length_size]).bits + _gamma_bits(best_length[best_length_size] - 1)
                    while best_length_size < ml:
                        best_length_size += 1
                        bits2 = opt(index - best_length_size).bits + _gamma_bits(best_length_size - 1)
                        if bits2 <= bits:
                            best_length.append(best_length_size)
                            bits = bits2
                        else:
                            best_length.append(best_length[best_length_size - 1])
                length = best_length[ml]
                prev = opt(index - length)
                bits = prev.bits + 8 + _gamma_bits((offset - 1) // 128 + 1) + _gamma_bits(length - 1)
                lm = last_match.get(offset)
                if lm is None or lm.index != index or lm.bits > bits:
                    blk = _Block(bits, index, offset, prev)
                    last_match[offset] = blk
                    if best_match is None or best_match.bits > bits:
                        best_match = blk

        # literal run ending at index, following some match block
        sources = [lit_best] + [match_at[j + 1] for j in range(max(-1, index - WINDOW), index)]
        for src in sources:
            if src is None or src.index >= index:
                continue
            length = index - src.index
            bits = src.bits + 1 + _gamma_bits(length) + length * 8
            if best is None or best.bits > bits:
                best = _Block(bits, index, 0, src)

        if best_match is not None:
            match_at[index + 1] = best_match
            if lit_best is None or best_match.bits - 8 * best_match.index < lit_best.bits - 8 * lit_best.index:
                lit_best = best_match
            if best is None or best_match.bits <= best.bits:
                best = best_match
        optimal[index + 1] = best
        plist.append(index)

    result = optimal[n]
    assert result is not None
    return result


class _BitWriter:
    def __init__(self) -> None:
        self.out = bytearray()
        self.bit_mask = 0
        self.bit_index = 0
        self.backtrack = False

    def byte(self, value: int) -> None:
        self.out.append(value & 0xFF)

    def bit(self, value: int) -> None:
        if self.backtrack:
            if value:
                self.out[-1] |= 1
            self.backtrack = False
            return
        if not self.bit_mask:
            self.bit_mask = 128
            self.bit_index = len(self.out)
            self.out.append(0)
        if value:
            self.out[self.bit_index] |= self.bit_mask
        self.bit_mask >>= 1

    def gamma(self, value: int, invert: bool = False) -> None:
        i = 2
        while i <= value:
            i <<= 1
        i >>= 1
        while True:
            i >>= 1
            if not i:
                break
            self.bit(0)
            bit = 1 if value & i else 0
            self.bit(bit ^ 1 if invert else bit)
        self.bit(1)


def compress(data: bytes, offset_limit: int = MAX_OFFSET) -> bytes:
    if not data:
        raise ValueError("ZX0 cannot compress empty input")
    chain = _optimize(bytes(data), offset_limit)
    blocks = []
    b: Optional[_Block] = chain
    while b is not None and b.index >= 0:
        blocks.append(b)
        b = b.chain
    blocks.reverse()

    w = _BitWriter()
    last_offset = INITIAL_OFFSET
    first = True
    pos = 0
    prev_index = -1
    prev_was_literal = False
    for blk in blocks:
        length = blk.index - prev_index
        if blk.offset == 0:
            if first:
                first = False
            else:
                w.bit(0)
            w.gamma(length)
            for k in range(length):
                w.byte(data[pos + k])
        elif blk.offset == last_offset and prev_was_literal:
            w.bit(0)
            w.gamma(length)
        else:
            w.bit(1)
            w.gamma((blk.offset - 1) // 128 + 1, invert=True)
            w.byte((127 - (blk.offset - 1) % 128) << 1)
            w.backtrack = True
            w.gamma(length - 1)
            last_offset = blk.offset
        first = False
        prev_was_literal = blk.offset == 0
        pos += length
        prev_index = blk.index
    w.bit(1)
    w.gamma(256, invert=True)
    return bytes(w.out)


def decompress(src: bytes) -> bytes:
    out = bytearray()
    pos = 0
    bits = 0
    mask = 0

    def getbyte() -> int:
        nonlocal pos
        v = src[pos]
        pos += 1
        return v

    def getbit() -> int:
        nonlocal bits, mask
        if not mask:
            bits = getbyte()
            mask = 128
        b = 1 if bits & mask else 0
        mask >>= 1
        return b

    def gamma(invert: bool = False, first_flag: Optional[int] = None) -> int:
        value = 1
        flag = getbit() if first_flag is None else first_flag
        while not flag:
            bit = getbit()
            value = (value << 1) | (bit ^ 1 if invert else bit)
            flag = getbit()
        return value

    last_offset = INITIAL_OFFSET
    state = "literals"
    while True:
        if state == "literals":
            n = gamma()
            out += src[pos:pos + n]
            pos += n
            state = "new" if getbit() else "rep"
        elif state == "rep":
            n = gamma()
            for _ in range(n):
                out.append(out[-last_offset])
            state = "new" if getbit() else "literals"
        else:
            msb = gamma(invert=True)
            if msb == 256:
                return bytes(out)
            lsb = getbyte()
            last_offset = msb * 128 - (lsb >> 1)
            n = gamma(first_flag=lsb & 1) + 1
            for _ in range(n):
                out.append(out[-last_offset])
            state = "new" if getbit() else "literals"


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="ZX0 v2 forward compressor (pure Python)")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("-d", "--decompress", action="store_true")
    ap.add_argument("--asm", metavar="LABEL", help="write MADS 'dta' source with this label instead of binary")
    args = ap.parse_args(argv)
    data = args.input.read_bytes()
    if args.decompress:
        args.output.write_bytes(decompress(data))
        return 0
    packed = compress(data)
    if decompress(packed) != data:
        print("ZX0 self-check failed", file=sys.stderr)
        return 1
    if args.asm:
        lines = [f"; ZX0 packed from {args.input.as_posix()} ({len(data)} B -> {len(packed)} B)", args.asm]
        for k in range(0, len(packed), 16):
            lines.append("    dta " + ", ".join(f"${b:02X}" for b in packed[k:k + 16]))
        args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        args.output.write_bytes(packed)
    print(f"ZX0: {args.input} {len(data)} B -> {len(packed)} B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
