#!/usr/bin/env python3
"""make.fun entry: Sum up 3 December's world news in one image.

Draws a 1024x1024 news poster as a PNG using only the Python standard
library (zlib / struct / binascii / os). No network, no randomness, no
wall clock: every run produces byte-identical output.

The poster is drawn with code: a hand-defined 5x7 bitmap font, scaled
up for large readable lettering, on a warm off-white paper background
with a dark navy header and one distinct accent colour per story.

Usage:
    MAKEFUN_OUTPUT_DIR=/output python3 main.py
    MAKEFUN_OUTPUT_DIR=./output python3 main.py

MAKEFUN_OUTPUT_DIR may be a directory (entry.png is written inside it)
or a full .png file path. Default: /output/entry.png
"""

import binascii
import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------------------
# Colours (R, G, B)
# ---------------------------------------------------------------------------
PAPER = (247, 241, 227)      # warm off-white paper
INK = (26, 26, 26)           # near-black text
SUMMARY_INK = (61, 61, 61)   # dark grey summaries
NAVY = (19, 35, 63)          # dark navy header band
NAVY_TEXT = (247, 241, 227)  # paper-white text on navy
GOLD = (212, 160, 23)        # gold kicker / header rule
RULE = (203, 193, 172)       # light rule between story blocks
FOOTER_INK = (90, 84, 70)    # muted footer text

ACCENTS = [
    (185, 28, 28),   # 1 Asia / China    -- crimson red
    (29, 78, 216),   # 2 Space / Security -- blue
    (180, 83, 9),    # 3 India / Parliament -- amber
    (124, 58, 237),  # 4 Culture / Design -- purple
]

# ---------------------------------------------------------------------------
# 5x7 bitmap font, defined by hand. '#' = ink, '.' = blank.
# Covers every character used on the poster: A-Z, 0-9, space and ' : , - / .
# ---------------------------------------------------------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "'": ("01100", "01100", "00100", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
}

# ---------------------------------------------------------------------------
# Poster copy -- exact wording, four stories only.
# ---------------------------------------------------------------------------
HEADER_KICKER = "THE WORLD IN ONE IMAGE"
DATE_LINE = "THURSDAY 3 DECEMBER 2026"
FOOTER = "FOUR STORIES FROM THE DAY'S REPORTING - 3 DEC 2026"

STORIES = [
    {
        "kicker": "ASIA / CHINA",
        "headline": "KIM'S CHINA VISIT ENTERS FINAL DAY",
        "summary": [
            "FIRST STATE VISIT IN 15 YEARS ENDS",
            "THURSDAY AFTER SUMMIT AND BANQUET WITH XI",
        ],
    },
    {
        "kicker": "SPACE / SECURITY",
        "headline": "PENTAGON: CHINA TESTED A SPACE WEAPON",
        "summary": [
            "OCTOBER TEST OF ORBITAL WEAPON",
            "CONFIRMED THIS WEEK, SAYS WASHINGTON",
        ],
    },
    {
        "kicker": "INDIA / PARLIAMENT",
        "headline": "UPPER HOUSE VOTES TODAY ON 850 SEATS",
        "summary": [
            "RAJYA SABHA DECIDES DELIMITATION PLAN",
            "AFTER LOK SABHA PASSED IT 363-166",
        ],
    },
    {
        "kicker": "CULTURE / DESIGN",
        "headline": "PANTONE'S AQUA SPLASH GOES ON SHOW",
        "summary": [
            "2027 COLOUR OF THE YEAR OPENS",
            "AT ART BASEL MIAMI TODAY",
        ],
    },
]


def text_width(text, scale):
    """Pixel width of text at the given scale (5 cols + 1 gap per char)."""
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


class Canvas:
    """Simple RGB canvas backed by a bytearray."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        self.fill_rect(0, 0, width, height, background)

    def fill_rect(self, x, y, w, h, colour):
        r, g, b = colour
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = r
                self.pixels[i + 1] = g
                self.pixels[i + 2] = b

    def draw_text(self, text, x, y, scale, colour):
        """Draw text left-aligned at (x, y); raises on unknown characters."""
        cx = x
        for ch in text:
            glyph = FONT[ch]  # KeyError if a character has no glyph
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, colour,
                        )
            cx += 6 * scale
        return cx

    def draw_text_centred(self, text, y, scale, colour):
        x = (self.width - text_width(text, scale)) // 2
        self.draw_text(text, x, y, scale, colour)
        return x


def build_poster():
    """Draw the poster and return it as PNG bytes (deterministic)."""
    canvas = Canvas(WIDTH, HEIGHT, PAPER)

    # --- Header band -------------------------------------------------------
    canvas.fill_rect(0, 0, WIDTH, 200, NAVY)
    canvas.draw_text_centred(HEADER_KICKER, 58, 3, GOLD)
    canvas.draw_text_centred(DATE_LINE, 100, 6, NAVY_TEXT)
    canvas.fill_rect(0, 194, WIDTH, 6, GOLD)

    # --- Story blocks ------------------------------------------------------
    block_y = 216
    block_h = 162
    gap = 14
    text_x = 68
    for index, story in enumerate(STORIES):
        y = block_y + index * (block_h + gap)
        accent = ACCENTS[index]
        # Accent bar on the left of the block.
        canvas.fill_rect(40, y, 12, block_h, accent)
        # Kicker (smallest), headline (larger), summaries (in between).
        canvas.draw_text(story["kicker"], text_x, y + 10, 2, accent)
        canvas.draw_text(story["headline"], text_x, y + 36, 4, INK)
        canvas.draw_text(story["summary"][0], text_x, y + 78, 3, SUMMARY_INK)
        canvas.draw_text(story["summary"][1], text_x, y + 108, 3, SUMMARY_INK)
        # Light rule under each block except the last.
        if index < len(STORIES) - 1:
            canvas.fill_rect(text_x, y + 150, WIDTH - text_x - 40, 2, RULE)

    # --- Footer ------------------------------------------------------------
    canvas.fill_rect(40, 928, WIDTH - 80, 2, RULE)
    canvas.draw_text_centred(FOOTER, 952, 3, FOOTER_INK)

    return encode_png(canvas)


def _png_chunk(chunk_type, data):
    chunk = struct.pack(">I", len(data)) + chunk_type + data
    chunk += struct.pack(">I", binascii.crc32(chunk_type + data) & 0xFFFFFFFF)
    return chunk


def encode_png(canvas):
    """Encode the canvas as a deterministic RGB PNG (filter 0, zlib 9)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter type 0 (None) for every scanline
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _png_chunk(b"IEND", b"")
    return png


def resolve_output_path():
    """Return the output file path from MAKEFUN_OUTPUT_DIR.

    The variable may hold a directory (entry.png is written inside it)
    or a full .png/.jpg file path. Default: /output/entry.png
    """
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    if not target:
        target = "/output/entry.png"
    lower = target.lower()
    if lower.endswith(".png") or lower.endswith(".jpg") or lower.endswith(".jpeg"):
        return target
    return os.path.join(target, "entry.png")


def main():
    # Guard against any line overflowing the canvas before drawing.
    assert text_width(DATE_LINE, 6) <= WIDTH - 80, "date line too wide"
    assert text_width(HEADER_KICKER, 3) <= WIDTH - 80, "header kicker too wide"
    assert text_width(FOOTER, 3) <= WIDTH - 80, "footer too wide"
    for story in STORIES:
        assert text_width(story["headline"], 4) <= WIDTH - 68 - 48, "headline too wide"
        for line in story["summary"]:
            assert text_width(line, 3) <= WIDTH - 68 - 48, "summary too wide"

    png = build_poster()
    out_path = resolve_output_path()
    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, len(png), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
