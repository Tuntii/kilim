#!/usr/bin/env python3
"""Packs the fonts kilim puts in programs, for kilim/unpack.iyi.

Run it after scripts/build_font.py and build_mono.py. test/unpack_test.iyi fails if it was forgotten.
"""
import pathlib
import zlib

FONTS = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"

for file in sorted(FONTS.glob("*.ttf")):
    font = file.read_bytes()
    packer = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
    packed = packer.compress(font) + packer.flush()
    file.with_suffix(".deflate").write_bytes(packed)
    print(file.name, len(font), "->", len(packed))
