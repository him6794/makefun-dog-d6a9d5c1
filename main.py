"""Dog Pretending It Never Touched the Sofa Cushion.

Flat editorial-cartoon illustration, drawn procedurally with PIL:
a proud golden retriever sitting on a sofa amid exploded cushion fluff,
looking sideways with an innocent expression and a speech bubble.

Writes /output/entry.png (<= 1024x1024, <= 1 MiB).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * SS

# Palette
WALL = (243, 233, 213)
FLOOR = (168, 117, 72)
FLOOR_DK = (140, 95, 58)
SOFA = (58, 96, 110)          # dark teal sofa
SOFA_DK = (38, 66, 78)
SOFA_LT = (86, 128, 142)
CUSHION = (198, 72, 64)       # torn red cushion
CUSHION_DK = (158, 52, 46)
FLUFF = (250, 250, 248)
FLUFF_SH = (226, 226, 222)
GOLD = (214, 160, 84)         # golden retriever coat
GOLD_DK = (176, 122, 58)
GOLD_LT = (232, 192, 120)
MUZZLE = (240, 218, 178)
NOSE = (52, 40, 36)
INK = (43, 35, 30)
TONGUE = (226, 110, 120)
BUBBLE = (255, 255, 255)


def font(size, bold=False):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def ellipse(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def poly(d, pts, fill, outline=None, width=1):
    d.polygon(pts, fill=fill, outline=outline, width=width)


def rounded(d, box, radius, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def fluff_puff(d, cx, cy, r, rng):
    """One cloud of white stuffing: many overlapping off-white circles."""
    for _ in range(26):
        rr = r * rng.uniform(0.35, 0.9)
        a = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0, r * 0.55)
        x = cx + dist * math.cos(a)
        y = cy + dist * math.sin(a) * 0.8
        fill = FLUFF if rng.random() < 0.7 else FLUFF_SH
        ellipse(d, (x - rr, y - rr * 0.8, x + rr, y + rr * 0.8), fill=fill)


def paw_print(d, cx, cy, s, fill, angle=0.0):
    """A small paw print: main pad + four toes, rotated by angle."""
    pad_r = s * 0.42
    ellipse(d, (cx - pad_r, cy - pad_r * 0.75, cx + pad_r, cy + pad_r * 0.75), fill=fill)
    for dx, dy in ((-0.55, -0.55), (-0.18, -0.72), (0.18, -0.72), (0.55, -0.55)):
        tx, ty = cx + dx * s, cy + dy * s
        tr = s * 0.17
        ellipse(d, (tx - tr, ty - tr, tx + tr, ty + tr), fill=fill)


def draw_scene(img):
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(20261224)

    # --- background: living-room wall and wooden floor ---
    d.rectangle((0, 0, W, int(H * 0.72)), fill=WALL)
    d.rectangle((0, int(H * 0.72), W, H), fill=FLOOR)
    for x in range(0, W, 130 * SS):
        d.line((x, int(H * 0.72), x - 60 * SS, H), fill=FLOOR_DK, width=3 * SS)
    d.line((0, int(H * 0.72), W, int(H * 0.72)), fill=(120, 88, 52), width=4 * SS)
    # framed picture on the wall
    rounded(d, (60 * SS, 70 * SS, 300 * SS, 300 * SS), 8 * SS,
             fill=(255, 255, 255), outline=INK, width=6 * SS)
    d.rectangle((80 * SS, 90 * SS, 280 * SS, 280 * SS), fill=(150, 190, 200))
    ellipse(d, (180 * SS, 190 * SS, 220 * SS, 230 * SS), fill=(255, 255, 255))

    # --- sofa: backrest, arms, seat ---
    rounded(d, (90 * SS, 340 * SS, 934 * SS, 700 * SS), 26 * SS, fill=SOFA,
             outline=SOFA_DK, width=5 * SS)
    # back cushions
    for x0 in (130 * SS, 430 * SS, 730 * SS):
        rounded(d, (x0, 380 * SS, x0 + 250 * SS, 600 * SS), 18 * SS,
                 fill=SOFA_LT, outline=SOFA_DK, width=4 * SS)
    # armrests
    rounded(d, (90 * SS, 430 * SS, 220 * SS, 740 * SS), 24 * SS, fill=SOFA,
             outline=SOFA_DK, width=5 * SS)
    rounded(d, (804 * SS, 430 * SS, 934 * SS, 740 * SS), 24 * SS, fill=SOFA,
             outline=SOFA_DK, width=5 * SS)
    # seat base
    rounded(d, (220 * SS, 600 * SS, 804 * SS, 760 * SS), 16 * SS, fill=SOFA,
             outline=SOFA_DK, width=5 * SS)
    # sofa legs
    for x0 in (170 * SS, 820 * SS):
        poly(d, [(x0, 740 * SS), (x0 + 34 * SS, 740 * SS),
                 (x0 + 22 * SS, 800 * SS), (x0 + 8 * SS, 800 * SS)],
             fill=(60, 42, 30))

    # --- exploded red cushion on the seat, left of the dog ---
    rounded(d, (240 * SS, 560 * SS, 470 * SS, 680 * SS), 20 * SS, fill=CUSHION,
             outline=CUSHION_DK, width=5 * SS)
    # rip opening
    poly(d, [(300 * SS, 600 * SS), (430 * SS, 585 * SS), (455 * SS, 640 * SS),
             (320 * SS, 660 * SS)], fill=(120, 40, 36))
    # stuffing pouring out of the rip
    for cx, cy, r in ((330, 640, 70), (400, 655, 80), (455, 640, 60),
                      (380, 690, 65), (300, 690, 50)):
        fluff_puff(d, cx * SS, cy * SS, r * SS, rng)
    # fluff scattered on the floor in front of the sofa
    for cx, cy, r in ((330, 830, 55), (430, 860, 70), (520, 840, 45),
                      (620, 875, 55), (730, 850, 45)):
        fluff_puff(d, cx * SS, cy * SS, r * SS, rng)
    # a few loose fluff puffs floating around the dog
    for cx, cy, r in ((350, 330, 26), (700, 300, 30), (780, 420, 22),
                      (280, 480, 24)):
        fluff_puff(d, cx * SS, cy * SS, r * SS, rng)

    # --- golden retriever sitting proudly on the seat ---
    # tail curling around the right side of the body
    d.arc((560 * SS, 560 * SS, 760 * SS, 720 * SS), start=250, end=70, fill=GOLD_DK, width=26 * SS)
    # seated body: haunches and chest
    ellipse(d, (470 * SS, 470 * SS, 740 * SS, 760 * SS), fill=GOLD, outline=GOLD_DK, width=5 * SS)
    ellipse(d, (520 * SS, 520 * SS, 700 * SS, 760 * SS), fill=GOLD_LT)
    # front legs: straight down, paws planted proudly on the seat
    for x0 in (540, 630):
        rounded(d, (x0 * SS, 560 * SS, (x0 + 44) * SS, 745 * SS), 18 * SS,
                 fill=GOLD, outline=GOLD_DK, width=4 * SS)
        ellipse(d, ((x0 - 6) * SS, 725 * SS, (x0 + 56) * SS, 758 * SS),
                 fill=MUZZLE, outline=GOLD_DK, width=4 * SS)
        paw_print(d, (x0 + 22) * SS, 738 * SS, 16 * SS, GOLD_DK)
    # haunch paws folded to the sides
    for x0 in (455, 715):
        ellipse(d, ((x0 - 10) * SS, 690 * SS, (x0 + 60) * SS, 748 * SS),
                 fill=MUZZLE, outline=GOLD_DK, width=4 * SS)

    # --- head: guilty-innocent face, ears down, looking sideways ---
    hx, hy = 605 * SS, 330 * SS  # head centre (in final 1024 coords x SS)
    # floppy ears, drawn behind the skull
    for side in (-1, 1):
        ex = hx + side * 92 * SS
        poly(d, [(ex - 42 * SS, hy - 60 * SS), (ex + 42 * SS, hy - 60 * SS),
                 (ex + 52 * SS, hy + 130 * SS), (ex - 52 * SS, hy + 130 * SS)],
             fill=GOLD_DK, outline=GOLD_DK, width=4 * SS)
        ellipse(d, (ex - 30 * SS, hy + 20 * SS, ex + 30 * SS, hy + 120 * SS),
                 fill=(150, 102, 48))
    # skull
    ellipse(d, (hx - 95 * SS, hy - 95 * SS, hx + 95 * SS, hy + 95 * SS),
             fill=GOLD, outline=GOLD_DK, width=5 * SS)
    # muzzle: light, pushed slightly to the dog's left (viewer right = looking away)
    ellipse(d, (hx - 30 * SS, hy + 10 * SS, hx + 105 * SS, hy + 95 * SS),
             fill=MUZZLE, outline=GOLD_DK, width=4 * SS)
    # nose and mouth
    ellipse(d, (hx + 52 * SS, hy + 22 * SS, hx + 96 * SS, hy + 58 * SS),
             fill=NOSE, outline=INK, width=3 * SS)
    d.arc((hx + 20 * SS, hy + 45 * SS, hx + 95 * SS, hy + 95 * SS), start=20, end=150,
          fill=INK, width=4 * SS)
    # tongue, peeking out one side (charming, not guilty)
    rounded(d, (hx + 62 * SS, hy + 62 * SS, hx + 92 * SS, hy + 108 * SS), 14 * SS,
             fill=TONGUE, outline=(190, 84, 96), width=3 * SS)
    # eyes: looking sideways (pupils shifted to viewer's right), raised inner brows
    for ex in (hx - 48 * SS, hx + 38 * SS):
        ellipse(d, (ex - 20 * SS, hy - 52 * SS, ex + 20 * SS, hy - 12 * SS),
                 fill=(255, 255, 255), outline=INK, width=3 * SS)
        ellipse(d, (ex - 2 * SS, hy - 44 * SS, ex + 16 * SS, hy - 22 * SS),
                 fill=INK)
        ellipse(d, (ex + 2 * SS, hy - 40 * SS, ex + 8 * SS, hy - 34 * SS),
                 fill=(255, 255, 255))
    # raised, worried brows (the "who, me?" look)
    d.line((hx - 72 * SS, hy - 66 * SS, hx - 26 * SS, hy - 74 * SS),
           fill=INK, width=6 * SS)
    d.line((hx + 16 * SS, hy - 74 * SS, hx + 60 * SS, hy - 66 * SS),
           fill=INK, width=6 * SS)
    # collar with a tag
    poly(d, [(hx - 78 * SS, hy + 80 * SS), (hx + 78 * SS, hy + 80 * SS),
             (hx + 64 * SS, hy + 108 * SS), (hx - 64 * SS, hy + 108 * SS)],
         fill=(180, 40, 44), outline=(120, 24, 28), width=3 * SS)
    ellipse(d, (hx - 14 * SS, hy + 104 * SS, hx + 14 * SS, hy + 132 * SS),
             fill=(230, 190, 60), outline=(150, 110, 30), width=3 * SS)

    # a clump of cushion fluff stuck on the dog's forehead — the tell
    fluff_puff(d, (hx - 40) * SS, (hy - 88) * SS, 30 * SS, rng)
    paw_print(d, 380 * SS, 612 * SS, 20 * SS, (120, 40, 36))

    # --- speech bubble: proud denial ---
    bx0, by0, bx1, by1 = 660 * SS, 60 * SS, 1000 * SS, 230 * SS
    rounded(d, (bx0, by0, bx1, by1), 26 * SS, fill=BUBBLE, outline=INK, width=5 * SS)
    poly(d, [(720 * SS, by1 - 4 * SS), (700 * SS, by1 + 44 * SS), (780 * SS, by1 - 4 * SS)],
         fill=BUBBLE, outline=INK, width=4 * SS)
    d.rectangle((706 * SS, by1 - 6 * SS, 792 * SS, by1 + 6 * SS), fill=BUBBLE)
    lines = ["I have no idea", "what you're talking", "about. I was asleep!"]
    fnt = font(28 * SS, bold=True)
    ty = by0 + 26 * SS
    for line in lines:
        tw = d.textlength(line, font=fnt)
        d.text((bx0 + (bx1 - bx0 - tw) / 2, ty), line, font=fnt, fill=INK)
        ty += 48 * SS

    # --- caption strip: the cushion's own testimony ---
    caption = "EXHIBIT A: the cushion.  EXHIBIT B: the dog."
    fnt2 = font(30 * SS, bold=True)
    tw = d.textlength(caption, font=fnt2)
    d.rectangle(((W - tw) / 2 - 16 * SS, H - 78 * SS,
                  (W + tw) / 2 + 16 * SS, H - 24 * SS), fill=(40, 32, 28))
    d.text(((W - tw) / 2, H - 66 * SS), caption, font=fnt2, fill=(255, 240, 200))

    return img


def main():
    img = Image.new("RGB", (W, H), WALL)
    img = draw_scene(img)
    img = img.resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    if os.path.getsize(path) > 1_048_576:
        img.save(path, "PNG", optimize=True, compress_level=9)
    assert os.path.getsize(path) <= 1_048_576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
