#!/usr/bin/env python3
"""Generate launcher icons + splash screens for the Hisab Android app.

Pure stdlib (zlib/struct/math) — no PIL needed. This runs on the GitHub
Actions runner before the Gradle build, because the PNGs cannot be pushed
through the text-only GitHub snapshot API.

Icons: dark-green (#14532D) square with a white circle; round icon is a green
disc with a white circle; adaptive foreground is a white circle on
transparency. Splash: white background with a green circle in the middle.
"""
import math
import os
import struct
import zlib

ROOT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "android", "app", "src", "main", "res",
)

GREEN = (20, 83, 45)       # #14532D
WHITE = (255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)


def _px(rgb, alpha=255):
    return bytes((rgb[0], rgb[1], rgb[2], alpha))


def _circle_row(width, y, circles):
    """One RGBA row for a set of concentric circles.

    circles: list of (cx, cy, radius, pixel_bytes), drawn in order; later
    circles paint over earlier ones. Everything else is TRANSPARENT.
    """
    spans = []  # (x0, x1, pixel) covering the row
    for (cx, cy, r, px) in circles:
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        x0 = max(0, math.ceil(cx - dx))
        x1 = min(width, math.floor(cx + dx) + 1)
        if x1 > x0:
            spans.append((x0, x1, px))
    # Merge: later spans overwrite earlier ones; fill gaps with transparent.
    row = bytearray()
    covered = []
    for (x0, x1, px) in spans:
        covered.append((x0, x1, px))
    # Paint left to right, tracking the topmost span at each x.
    events = []
    for (x0, x1, px) in covered:
        events.append((x0, 1, px))
        events.append((x1, -1, px))
    events.sort(key=lambda e: (e[0], e[1]))
    cur = []
    pos = 0
    for (x, delta, px) in events:
        if x > pos:
            top = cur[-1] if cur else TRANSPARENT
            row.extend(_px(top) * (x - pos))
            pos = x
        if delta == 1:
            cur.append(px)
        else:
            cur.remove(px)
    if pos < width:
        top = cur[-1] if cur else TRANSPARENT
        row.extend(_px(top) * (width - pos))
    return bytes(row)


def _solid_row(width, px):
    return _px(px) * width


def write_png(path, width, height, row_fn):
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter: None
        raw.extend(row_fn(y))

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + chunk(b"IEND", b"")
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def launcher_icon(size):
    c = size / 2.0
    bg = _px(GREEN)
    fg = _px(WHITE)

    def row(y):
        dy = y - c
        if abs(dy) > size * 0.32:
            return _solid_row(size, GREEN)
        dx = math.sqrt((size * 0.32) ** 2 - dy * dy)
        x0 = max(0, math.ceil(c - dx))
        x1 = min(size, math.floor(c + dx) + 1)
        return bg * x0 + fg * (x1 - x0) + bg * (size - x1)

    return row


def launcher_round(size):
    c = size / 2.0
    r_out = size / 2.0
    r_in = size * 0.32

    def row(y):
        return _circle_row(
            size, y,
            [(c, c, r_out, GREEN), (c, c, r_in, WHITE)],
        )

    return row


def launcher_foreground(size):
    c = size / 2.0
    r = size * 0.33

    def row(y):
        return _circle_row(size, y, [(c, c, r, WHITE)])

    return row


def splash(w, h):
    cx, cy = w / 2.0, h / 2.0
    r = min(w, h) * 0.18

    def row(y):
        dy = y - cy
        if abs(dy) > r:
            return _solid_row(w, WHITE)
        dx = math.sqrt(r * r - dy * dy)
        x0 = max(0, math.ceil(cx - dx))
        x1 = min(w, math.floor(cx + dx) + 1)
        return (
            _px(WHITE) * x0
            + _px(GREEN) * (x1 - x0)
            + _px(WHITE) * (w - x1)
        )

    return row


def main():
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    fg_sizes = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
    count = 0
    for d, s in densities.items():
        write_png(f"{ROOT}/mipmap-{d}/ic_launcher.png", s, s, launcher_icon(s))
        write_png(f"{ROOT}/mipmap-{d}/ic_launcher_round.png", s, s, launcher_round(s))
        write_png(
            f"{ROOT}/mipmap-{d}/ic_launcher_foreground.png",
            fg_sizes[d], fg_sizes[d], launcher_foreground(fg_sizes[d]),
        )
        count += 3

    splash_sizes = {
        "drawable": (480, 320),
        "drawable-land-hdpi": (800, 480),
        "drawable-land-mdpi": (480, 320),
        "drawable-land-xhdpi": (1280, 720),
        "drawable-land-xxhdpi": (1600, 960),
        "drawable-land-xxxhdpi": (1920, 1280),
        "drawable-port-hdpi": (480, 800),
        "drawable-port-mdpi": (320, 480),
        "drawable-port-xhdpi": (720, 1280),
        "drawable-port-xxhdpi": (960, 1600),
        "drawable-port-xxxhdpi": (1280, 1920),
    }
    for folder, (w, h) in splash_sizes.items():
        write_png(f"{ROOT}/{folder}/splash.png", w, h, splash(w, h))
        count += 1

    print(f"generated {count} PNG assets")


if __name__ == "__main__":
    main()
