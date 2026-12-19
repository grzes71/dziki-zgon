"""Build-time encoding of in-game message strings (message line, item names).

The message line (engine/msg_line.asm) converts plain ASCII to ANTIC screen
codes at runtime (32..95 -> -32, 96..127 unchanged). Polish letters are
encoded here as ``screencode | $80`` so they take one byte instead of two
UTF-8 bytes and need no runtime decoder; the engine strips bit 7.

Byte $00 terminates a string and '&' ($26) separates sentences, so neither
may appear as an encoded Polish letter (they cannot: all have bit 7 set).
"""

from __future__ import annotations

# Polish letters -> font screen codes (lower and upper case share a glyph).
POLISH_SCREENCODES = {
    "ą": 0x7B, "Ą": 0x7B,
    "ć": 0x7C, "Ć": 0x7C,
    "ę": 0x7D, "Ę": 0x7D,
    "ł": 0x7E, "Ł": 0x7E,
    "ń": 0x7F, "Ń": 0x7F,
    "ó": 0x5F, "Ó": 0x5F,
    "ś": 0x5E, "Ś": 0x5E,
    "ź": 0x5D, "Ź": 0x5D,
    "ż": 0x5C, "Ż": 0x5C,
}
POLISH_FLAG = 0x80


def encode_message(text: str) -> bytes:
    """Encode a message for engine/msg_line.asm (without the $00 terminator)."""
    out = bytearray()
    for ch in text:
        if ch in POLISH_SCREENCODES:
            out.append(POLISH_SCREENCODES[ch] | POLISH_FLAG)
            continue
        code = ord(ch)
        if code == 0 or code >= 0x80:
            raise ValueError(f"Unsupported character {ch!r} in message {text!r}")
        out.append(code)
    return bytes(out)
