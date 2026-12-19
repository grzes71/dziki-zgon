"""Tests for build-time message encoding (world_builder/text_encoding.py)."""

import pytest

from world_builder.text_encoding import encode_message


def test_ascii_passthrough():
    assert encode_message("abc XYZ 10!") == b"abc XYZ 10!"


def test_polish_letters_are_one_byte_with_bit7():
    enc = encode_message("ąćęłńóśźż")
    assert len(enc) == 9
    assert all(b & 0x80 for b in enc)
    assert [b & 0x7F for b in enc] == [0x7B, 0x7C, 0x7D, 0x7E, 0x7F, 0x5F, 0x5E, 0x5D, 0x5C]


def test_upper_and_lower_case_share_glyph():
    assert encode_message("Ł") == encode_message("ł")


def test_terminator_and_separator_never_produced_by_letters():
    enc = encode_message("zażółć gęślą jaźń&dalej")
    assert 0 not in enc
    assert enc.count(ord("&")) == 1


def test_unsupported_character_rejected():
    with pytest.raises(ValueError):
        encode_message("ü")
