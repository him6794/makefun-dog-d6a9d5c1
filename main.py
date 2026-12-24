"""Dog Pretending It Never Touched the Sofa Cushion (pure stdlib).

Flat editorial-cartoon illustration drawn with a tiny raster engine
(ellipses, polygons, rounded rectangles, lines, a 5x7 bitmap font) and a
stdlib-only PNG encoder, so it runs in the pinned python:3.13 image with
no third-party packages. Writes /output/entry.png (1024x1024, <= 1 MiB).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024

# Palette
WALL = (243, 233, 213)
FLOOR = (168, 117, 72)
FLOOR_DK = (140, 95, 58)
SOFA = (58, 96, 110)
SOFA_DK = (38, 66, 78)
SOFA_LT = (86, 128, 142)
CUSHION = (198, 72, 64)
CUSHION_DK = (158, 52, 46)
FLUFF = (250, 250, 248)
FLUFF_SH = (226, 226, 222)
GOLD = (214, 160, 84)
GOLD_DK = (176, 122, 58)
GOLD_LT = (232, 192, 120)
MUZZLE = (240, 218, 178)
NOSE = (52, 40, 36)
INK = (43, 35, 30)
TONGUE = (226, 110, 120)
BUBBLE = (255, 255, 255)

# ---------------------------------------------------------------- raster --
buf = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
            px(x, y, color)


def ring(cx, cy, rx, ry, color, thick):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, max(0, rx - thick), max(0, ry - thick), WALL)  # placeholder, overwritten by caller


def polygon(pts, color):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(math.ceil(xs[k]))), min(W, int(math.floor(xs[k + 1])) + 1)):
                px(x, y, color)


def line(x0, y0, x1, y1, color, thick=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = thick // 2
    for s in range(steps + 1):
        x = int(round(x0 + (x1 - x0) * s / steps))
        y = int(round(y0 + (y1 - y0) * s / steps))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                px(x + dx, y + dy, color)


def outline_ellipse(cx, cy, rx, ry, color, thick=3):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, max(0, rx - thick), max(0, ry - thick), None) if False else None


def rounded_rect(x0, y0, x1, y1, radius, color):
    radius = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            cx = min(max(x, x0 + radius), x1 - radius)
            cy = min(max(y, y0 + radius), y1 - radius)
            if (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius:
                px(x, y, color)


def rounded_outline(x0, y0, x1, y1, radius, color, thick=3):
    rounded_rect(x0, y0, x1, y1, radius, color)
    inner = rounded_rect(x0 + thick, y0 + thick, x1 - thick, y1 - thick,
                         max(0, radius - thick), None) if False else None
    # erase interior by repainting with a marker handled by caller: simpler to
    # draw border as four rounded edges via second pass below
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            if x < x0 + thick or x > x1 - thick or y < y0 + thick or y > y1 - thick:
                # only keep pixels on the rounded boundary band
                cx = min(max(x, x0 + radius), x1 - radius)
                cy = min(max(y, y0 + radius), y1 - radius)
                if (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius:
                    px(x, y, color)


def arc(cx, cy, rx, ry, a0_deg, a1_deg, color, thick=3):
    for deg in range(a0_deg, a1_deg + 1):
        a = math.radians(deg)
        x = int(round(cx + rx * math.cos(a)))
        y = int(round(cy + ry * math.sin(a)))
        for dy in range(-thick // 2, thick // 2 + 1):
            for dx in range(-thick // 2, thick // 2 + 1):
                px(x + dx, y + dy, color)


def fluff_puff(cx, cy, r, rng):
    for _ in range(24):
        rr = r * rng.uniform(0.35, 0.9)
        a = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0, r * 0.55)
        x = cx + dist * math.cos(a)
        y = cy + dist * math.sin(a) * 0.8
        ellipse(int(x), int(y), int(rr), int(rr * 0.8),
                FLUFF if rng.random() < 0.7 else FLUFF_SH)


def paw_print(cx, cy, s, color):
    ellipse(cx, cy, int(s * 0.42), int(s * 0.42 * 0.75), color)
    for dx, dy in ((-0.55, -0.55), (-0.18, -0.72), (0.18, -0.72), (0.55, -0.55)):
        tr = int(s * 0.17)
        ellipse(int(cx + dx * s), int(cy + dy * s), tr, tr, color)


# ------------------------------------------------------------------ font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits.
FONT = {
    'A': [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'B': [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    'E': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    'H': [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'I': [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'X': [0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11],
    'a': [0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F],
    'b': [0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E],
    'c': [0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E],
    'd': [0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F],
    'e': [0x00, 0x00, 0x0E, 0x1F, 0x10, 0x10, 0x0E],
    'f': [0x00, 0x1E, 0x10, 0x1E, 0x10, 0x10, 0x10],
    'g': [0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01],
    'h': [0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11],
    'i': [0x04, 0x00, 0x0E, 0x04, 0x04, 0x04, 0x0E],
    'k': [0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12],
    'l': [0x08, 0x08, 0x08, 0x08, 0x08, 0x08, 0x1C],
    'n': [0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11],
    'o': [0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E],
    'p': [0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10],
    'r': [0x00, 0x00, 0x1E, 0x11, 0x10, 0x10, 0x10],
    's': [0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E],
    't': [0x08, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x06],
    'u': [0x00, 0x00, 0x11, 0x11, 0x11, 0x1F, 0x01],
    'y': [0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x01],
    '.': [0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C],
    "'": [0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00],
    ':': [0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00],
    ' ': [0, 0, 0, 0, 0, 0, 0],
}


def text_width(s, scale):
    return sum(6 * scale for _ in s) - scale if s else 0


def draw_text(x, y, s, color, scale=1):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * scale, y + row * scale,
                         cx + col * scale + scale - 1, y + row * scale + scale - 1, color)
        cx += 6 * scale
    return cx


# ----------------------------------------------------------------- scene --
def draw_scene():
    rng = random.Random(20261224)
    # background
    rect(0, 0, W - 1, int(H * 0.72) - 1, WALL)
    rect(0, int(H * 0.72), W - 1, H - 1, FLOOR)
    for x in range(0, W, 130):
        line(x, int(H * 0.72), x - 60, H, FLOOR_DK, 3)
    line(0, int(H * 0.72), W, int(H * 0.72), (120, 88, 52), 4)
    rounded_rect(60, 70, 300, 300, 8, (255, 255, 255))
    rect(80, 90, 280, 280, (150, 190, 200))
    ellipse(200, 210, 20, 20, (255, 255, 255))
    rect(60, 70, 300, 300, INK)  # frame border re-drawn thin via lines
    rect(80, 90, 280, 280, (150, 190, 200))
    ellipse(200, 210, 20, 20, (255, 255, 255))
    line(60, 70, 300, 70, INK, 5)
    line(60, 300, 300, 300, INK, 5)
    line(60, 70, 60, 300, INK, 5)
    line(300, 70, 300, 300, INK, 5)

    # sofa
    rounded_rect(90, 340, 934, 700, 26, SOFA)
    for x0 in (130, 430, 730):
        rounded_rect(x0, 380, x0 + 250, 600, 18, SOFA_LT)
    rounded_rect(90, 430, 220, 740, 24, SOFA)
    rounded_rect(804, 430, 934, 740, 24, SOFA)
    rounded_rect(220, 600, 804, 760, 16, SOFA)
    for x0 in (170, 820):
        polygon([(x0, 740), (x0 + 34, 740), (x0 + 22, 800), (x0 + 8, 800)], (60, 42, 30))
    # sofa outline accents
    line(90, 360, 934, 360, SOFA_DK, 4)
    line(90, 700, 934, 700, SOFA_DK, 4)

    # exploded red cushion
    rounded_rect(240, 560, 470, 680, 20, CUSHION)
    polygon([(300, 600), (430, 585), (455, 640), (320, 660)], (120, 40, 36))
    for cx, cy, r in ((330, 640, 70), (400, 655, 80), (455, 640, 60),
                      (380, 690, 65), (300, 690, 50)):
        fluff_puff(cx, cy, r, rng)
    for cx, cy, r in ((330, 830, 55), (430, 860, 70), (520, 840, 45),
                      (620, 875, 55), (730, 850, 45)):
        fluff_puff(cx, cy, r, rng)
    for cx, cy, r in ((350, 330, 26), (700, 300, 30), (780, 420, 22),
                      (280, 480, 24)):
        fluff_puff(cx, cy, r, rng)

    # dog: tail, body, legs, haunches
    arc(660, 640, 100, 80, -70, 70, GOLD_DK, 26)
    ellipse(605, 615, 135, 145, GOLD)
    ellipse(610, 640, 90, 120, GOLD_LT)
    for x0 in (540, 630):
        rounded_rect(x0, 560, x0 + 44, 745, 18, GOLD)
        ellipse(x0 + 25, 742, 31, 16, MUZZLE)
        paw_print(x0 + 22, 738, 16, GOLD_DK)
    for x0 in (455, 715):
        ellipse(x0 + 25, 719, 35, 29, MUZZLE)

    # head
    hx, hy = 605, 330
    for side in (-1, 1):
        ex = hx + side * 92
        polygon([(ex - 42, hy - 60), (ex + 42, hy - 60),
                 (ex + 52, hy + 130), (ex - 52, hy + 130)], GOLD_DK)
        ellipse(ex, hy + 70, 30, 50, (150, 102, 48))
    ellipse(hx, hy, 95, 95, GOLD)
    ellipse(hx + 37, hy + 42, 68, 43, MUZZLE)  # muzzle, pushed viewer-right
    ellipse(hx + 74, hy + 40, 22, 18, NOSE)
    arc(hx + 57, hy + 70, 38, 25, 20, 150, INK, 4)
    rounded_rect(hx + 62, hy + 62, hx + 92, hy + 108, 14, TONGUE)
    for ex in (hx - 48, hx + 38):
        ellipse(ex, hy - 32, 20, 20, (255, 255, 255))
        ellipse(ex + 8, hy - 33, 9, 11, INK)
        ellipse(ex + 12, hy - 37, 3, 3, (255, 255, 255))
    line(hx - 72, hy - 66, hx - 26, hy - 74, INK, 6)
    line(hx + 16, hy - 74, hx + 60, hy - 66, INK, 6)
    polygon([(hx - 78, hy + 80), (hx + 78, hy + 80),
             (hx + 64, hy + 108), (hx - 64, hy + 108)], (180, 40, 44))
    ellipse(hx, hy + 118, 14, 14, (230, 190, 60))
    fluff_puff(hx - 40, hy - 88, 30, rng)
    paw_print(380, 612, 20, (120, 40, 36))

    # speech bubble
    bx0, by0, bx1, by1 = 660, 60, 1000, 230
    rounded_rect(bx0, by0, bx1, by1, 26, BUBBLE)
    polygon([(720, by1 - 4), (700, by1 + 44), (780, by1 - 4)], BUBBLE)
    rect(706, by1 - 6, 792, by1 + 6, BUBBLE)
    for (x0, y0, x1, y1) in ((bx0, by0, bx1, by1),):
        line(x0, y0 + 3, x1, y0 + 3, INK, 4)
        line(x0, y1 - 3, x1, y1 - 3, INK, 4)
        line(x0 + 3, y0, x0 + 3, y1, INK, 4)
        line(x1 - 3, y0, x1 - 3, y1, INK, 4)
    lines = ["I have no idea", "what you're talking", "about. I was asleep!"]
    ty = by0 + 26
    for ln in lines:
        tw = text_width(ln, 2)
        draw_text(bx0 + (bx1 - bx0 - tw) // 2, ty, ln, INK, 2)
        ty += 28

    # caption strip
    caption = "EXHIBIT A: the cushion.  EXHIBIT B: the dog."
    tw = text_width(caption, 3)
    rect((W - tw) // 2 - 16, H - 78, (W + tw) // 2 + 16, H - 24, (40, 32, 28))
    draw_text((W - tw) // 2, H - 66, caption, (255, 240, 200), 3)


def png_bytes():
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def main():
    draw_scene()
    data = png_bytes()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    assert os.path.getsize(path) <= 1_048_576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
