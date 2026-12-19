#!/usr/bin/env python3
"""Konwertuje tekst do kodów ekranowych Atari i pakuje go ZX0 (domyślnie) lub RLE.

Nazwa pliku została historycznie; dane rozpakowuje lib/zx0.asm (ZX0_Depack).
"""
import argparse
import os
import sys

POLISH_CHARS = {
    'ą': 0x7B, 'Ą': 0x7B,
    'ć': 0x7C, 'Ć': 0x7C,
    'ę': 0x7D, 'Ę': 0x7D,
    'ł': 0x7E, 'Ł': 0x7E,
    'ń': 0x7F, 'Ń': 0x7F,
    'ó': 0x5F, 'Ó': 0x5F,
    'ś': 0x5E, 'Ś': 0x5E,
    'ź': 0x5D, 'Ź': 0x5D,
    'ż': 0x5C, 'Ż': 0x5C
}

def to_atari_screencode(c):
    if c in POLISH_CHARS:
        return POLISH_CHARS[c]
        
    val = ord(c)
    if 32 <= val <= 95:
        return val - 32
    elif 96 <= val <= 127:
        return val
    elif 0 <= val <= 31:
        return val + 64
    else:
        return val

def rle_compress(data):
    """Run-Length Encoding (RLE) with $80 EOF marker.
    Format:
      Bit 7 = 1 -> repeated run: bits 6..0 = count - 1 (1..128)
      Bit 7 = 0 -> literal run: bits 6..0 = count - 1 (1..128)
    """
    result = bytearray()
    i = 0
    n = len(data)

    while i < n:
        # Search for repeating bytes
        run_len = 1
        while i + run_len < n and run_len < 128 and data[i + run_len] == data[i]:
            run_len += 1

        if run_len >= 3:
            result.append(0x80 | (run_len - 1))
            result.append(data[i])
            i += run_len
        else:
            # Literal run
            lit_start = i
            i += 1
            while i < n and (i - lit_start) < 128:
                future_run = 1
                while i + future_run < n and future_run < 3 and data[i + future_run] == data[i]:
                    future_run += 1
                if future_run >= 3:
                    break
                i += 1
            lit_len = i - lit_start
            result.append(lit_len - 1)
            result.extend(data[lit_start:i])

    result.append(0x80)  # EOF marker
    return result

def main():
    parser = argparse.ArgumentParser(description="Kompresuje tekst do RLE dla Atari 8-bit")
    parser.add_argument("-i", "--input", required=True, help="Plik wejściowy .txt")
    parser.add_argument("-o", "--output", required=True, help="Plik wyjściowy .asm")
    parser.add_argument("--codec", choices=["zx0", "rle"], default="zx0",
                        help="Format kompresji (domyślnie zx0, zgodny z lib/zx0.asm)")
    args = parser.parse_args()

    input_file = args.input
    basename = os.path.splitext(os.path.basename(input_file))[0]

    if not os.path.exists(input_file):
        print(f"Error: Plik {input_file} nie istnieje.", file=sys.stderr)
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # Przygotuj dane wejściowe
    raw_bytes = bytearray()
    if basename == "story" or basename.startswith("contents-") or basename.startswith("header-travel-") or basename.startswith("travel-"):
        # Story oraz Teksty Podróży oczekują 8 linii po dokładnie 40 znaków (320 B)
        for line in lines[:8]:
            line = line.rstrip("\r\n")
            line = line.ljust(40)[:40]
            for c in line:
                raw_bytes.append(to_atari_screencode(c))
        # Upewnij się, że mamy dokładnie 320 bajtów
        while len(raw_bytes) < 320:
            raw_bytes.append(0) # spacja to 0 w screencodes
    elif basename == "title" or basename.startswith("gameover"):
        # Title oraz Game Over (ANTIC 2, 40 kolumn na linię, obsługa wielu linii)
        valid_lines = [l.rstrip("\r\n") for l in lines if l.rstrip("\r\n")]
        line_count = len(valid_lines)
        if line_count == 0:
            valid_lines = [" " * 40]
            line_count = 1
        for idx, line in enumerate(valid_lines):
            if len(line) != 40:
                print(f"Uwaga: Plik {input_file} linia {idx+1} ma dlugosc {len(line)} zamiast 40 znakow.", file=sys.stderr)
            line = line.ljust(40)[:40]
            for c in line:
                raw_bytes.append(to_atari_screencode(c))

    else:
        # Ogólne przetwarzanie plików tekstowych
        text = "".join(lines).replace("\r", "").replace("\n", "")
        for c in text:
            raw_bytes.append(to_atari_screencode(c))

    # Kompresuj
    if args.codec == "zx0":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import zx0
        compressed = zx0.compress(bytes(raw_bytes))
        if zx0.decompress(compressed) != bytes(raw_bytes):
            print(f"Error: ZX0 self-check failed for {input_file}", file=sys.stderr)
            sys.exit(1)
    else:
        compressed = rle_compress(raw_bytes)

    # Zapisz jako plik .asm
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    label_name = f"text_{basename.replace('-', '_')}"
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(f"; Plik wygenerowany automatycznie przez rle_compress_text.py ({args.codec.upper()})\n")
        f.write(f"; Oryginalny rozmiar: {len(raw_bytes)} B, Skompresowany: {len(compressed)} B\n\n")
        if basename == "title" or basename.startswith("gameover"):
            f.write(f"{label_name}_lines\n    .byte {line_count}\n")
        f.write(f"{label_name}\n")
        
        # Zapisz bajty w liniach po 8
        for idx in range(0, len(compressed), 8):
            chunk = compressed[idx:idx+8]
            bytes_str = ", ".join(f"${b:02x}" for b in chunk)
            f.write(f"    .byte {bytes_str}\n")

    print(f"Skompresowano {input_file} -> {args.output} ({len(compressed)} B, oszczednosc {len(raw_bytes) - len(compressed)} B)")

if __name__ == "__main__":
    main()
