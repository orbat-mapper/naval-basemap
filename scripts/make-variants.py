#!/usr/bin/env python3
"""Generate colour variants of the Naval style from style/naval.json.

The green style is the source. Each variant gets a style file whose two phosphor colours,
name, description and sprite URL are swapped, plus a recoloured copy of the sprite sheet.
Run after any change to style/naval.json or the naval sprite:

    python3 scripts/make-variants.py

Uses only the Python standard library.
"""

import json
import shutil
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = ROOT / "style"
SPRITE = STYLE / "sprite"

SOURCE = {"bright": "#3dff5a", "dim": "#22b83c", "word": "green"}

VARIANTS = {
    "amber": {"title": "Naval Amber", "bright": "#ffb000", "dim": "#b87e00", "word": "amber"},
}


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return bytes(int(h[i : i + 2], 16) for i in (0, 2, 4))


# --- PNG (8-bit RGBA, non-interlaced) ----------------------------------------------------


def read_png(path):
    data = path.read_bytes()
    pos, idat = 8, b""
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind, chunk = data[pos + 4 : pos + 8], data[pos + 8 : pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour_type, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            if (depth, colour_type, interlace) != (8, 6, 0):
                raise ValueError(f"{path}: expected 8-bit RGBA, non-interlaced")
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + length

    raw, stride = zlib.decompress(idat), width * 4
    rows, prev, p = [], bytearray(stride), 0
    for _ in range(height):
        filter_type, line = raw[p], bytearray(raw[p + 1 : p + 1 + stride])
        p += 1 + stride
        for x in range(stride):
            a = line[x - 4] if x >= 4 else 0
            b = prev[x]
            c = prev[x - 4] if x >= 4 else 0
            if filter_type == 1:
                line[x] = (line[x] + a) & 255
            elif filter_type == 2:
                line[x] = (line[x] + b) & 255
            elif filter_type == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif filter_type == 4:
                guess = a + b - c
                pa, pb, pc = abs(guess - a), abs(guess - b), abs(guess - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line)
        prev = line
    return width, height, rows


def write_png(path, width, height, rows):
    def chunk(kind, body):
        crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    raw = b"".join(b"\0" + bytes(row) for row in rows)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


# --- Variants ----------------------------------------------------------------------------


def recolour_sprite(slug, variant):
    swap = {rgb(SOURCE["bright"]): rgb(variant["bright"]), rgb(SOURCE["dim"]): rgb(variant["dim"])}
    for suffix in ("", "@2x"):
        width, height, rows = read_png(SPRITE / f"naval{suffix}.png")
        for row in rows:
            for i in range(0, len(row), 4):
                new = swap.get(bytes(row[i : i + 3]))
                if new:
                    row[i : i + 3] = new
        write_png(SPRITE / f"naval-{slug}{suffix}.png", width, height, rows)
        shutil.copyfile(SPRITE / f"naval{suffix}.json", SPRITE / f"naval-{slug}{suffix}.json")


def make_style(slug, variant):
    text = (STYLE / "naval.json").read_text()
    colours = {SOURCE["bright"]: variant["bright"], SOURCE["dim"]: variant["dim"]}
    for old, new in colours.items():
        text = text.replace(f'"{old}"', f'"{new}"').replace(f'"{old.upper()}"', f'"{new}"')

    style = json.loads(text)
    style["name"] = variant["title"]
    description = style["metadata"]["description"]
    for old, new in ((SOURCE["word"].capitalize(), variant["word"].capitalize()), (SOURCE["word"], variant["word"])):
        description = description.replace(old, new)
    style["metadata"]["description"] = description
    if not style["sprite"].endswith("/naval"):
        raise ValueError(f"unexpected sprite URL: {style['sprite']}")
    style["sprite"] += f"-{slug}"

    leftover = [c for c in colours if c in json.dumps(style).lower()]
    if leftover:
        raise ValueError(f"source colours left in {slug}: {leftover}")
    (STYLE / f"naval-{slug}.json").write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")


def main():
    for slug, variant in VARIANTS.items():
        make_style(slug, variant)
        recolour_sprite(slug, variant)
        print(f"wrote style/naval-{slug}.json and style/sprite/naval-{slug}*")


if __name__ == "__main__":
    main()
