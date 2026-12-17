#!/usr/bin/env python3
"""Render entry.png locally (Pillow, build-time only).

The shipped entry is main.py + the pre-rendered entry.png; main.py is
stdlib-only and never imports Pillow (the grading sandbox has none).
This script is kept in the repo so the artwork's source is visible.

Scene, one frame: an orange tabby sits squarely ON a keyboard, caught
mid-crime. One paw is still planted on glowing, depressed keys (a keycap
has popped off), the other paw is raised palm-out in a "wasn't me" wave,
a tilted halo floats over its wide-eyed innocent face, and the monitor
behind glows with the gibberish it just typed -- already SENT.
"""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                      # supersample factor; design space is 1024x1024
W = H = 1024 * S
OUT = "entry.png"

INK = (64, 35, 18)         # warm dark-brown outline
ORANGE = (245, 155, 60)
ORANGE_D = (214, 110, 32)
ORANGE_L = (255, 190, 110)
CREAM = (255, 240, 214)
PINK = (244, 130, 150)
PINK_D = (222, 92, 118)


def X(v):
    return v * S


def box(x0, y0, x1, y1):
    return [X(x0), X(y0), X(x1), X(y1)]


def pts(seq):
    return [(X(x), X(y)) for x, y in seq]


def font(name, size):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", int(size * S))


def vgrad(size, top, bottom):
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        d.line([(0, y), (size[0], y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def glow(base, cx, cy, r, color, alpha):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(X(r * 0.55)))
    base.alpha_composite(layer)


def thick_line(d, seq, fill, width, joint="curve"):
    d.line(pts(seq), fill=fill, width=int(X(width)), joint=joint)
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def arc_pts(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


img = vgrad((W, H), (26, 32, 54), (58, 36, 24)).convert("RGBA")
d = ImageDraw.Draw(img)

# ---- warm room glow + screen glow -------------------------------------
glow(img, 512, 320, 520, (120, 230, 200), 90)
glow(img, 90, 120, 260, (255, 180, 90), 70)
d = ImageDraw.Draw(img)

# ---- monitor -----------------------------------------------------------
d.rounded_rectangle(box(52, 42, 972, 622), radius=X(30), fill=(24, 27, 38),
                    outline=(10, 12, 20), width=int(X(6)))
screen = vgrad((int(X(884)), int(X(492))), (226, 250, 232), (158, 224, 196)).convert("RGBA")
mask = Image.new("L", screen.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, screen.size[0], screen.size[1]],
                                       radius=int(X(18)), fill=255)
img.paste(screen, (int(X(70)), int(X(60))), mask)
d = ImageDraw.Draw(img)
# window bar + dots
d.rounded_rectangle(box(70, 60, 954, 112), radius=X(18), fill=(196, 236, 214))
d.rectangle(box(70, 92, 954, 112), fill=(196, 236, 214))
for i, c in enumerate([(240, 100, 90), (250, 190, 80), (90, 200, 130)]):
    cx = 104 + i * 40
    d.ellipse(box(cx - 11, 75, cx + 11, 97), fill=c)
d.text((X(512), X(86)), "mail", font=font("DejaVuSans-Bold.ttf", 25),
       fill=(40, 90, 80), anchor="mm")

# gibberish the cat typed (long lines peek out both sides of its head)
mono = font("DejaVuSansMono-Bold.ttf", 46)
d.text((X(104), X(150)), "To: BOSS", font=font("DejaVuSansMono-Bold.ttf", 42),
       fill=(30, 80, 78), anchor="lm")
lines = [
    ("asdfghjkl;;;;;;lkjhgfdsasdfghj", 216),
    ("qwertyuiop[]\\poiuytrewqqwertyu", 280),
    ("zxcvbnm,,,,,,mnbvcxzzxcvbnm,,", 344),
    ("1234567890-==09876543211234567", 408),
    (";lkjasdf;lkjasdf;lkj;lkjasdf;l", 472),
]
for text, y in lines:
    d.text((X(100), X(y)), text, font=mono, fill=(24, 96, 88), anchor="lm")

# red SENT stamp, top-right, slightly rotated
stamp = Image.new("RGBA", (int(X(230)), int(X(96))), (0, 0, 0, 0))
sd = ImageDraw.Draw(stamp)
sd.rounded_rectangle([X(6), X(6), X(224), X(90)], radius=X(14),
                     outline=(216, 48, 48, 255), width=int(X(7)))
sd.text((X(115), X(50)), "SENT!", font=font("DejaVuSans-Bold.ttf", 52),
        fill=(216, 48, 48, 255), anchor="mm")
stamp = stamp.rotate(10, resample=Image.BICUBIC, expand=True)
img.alpha_composite(stamp, (int(X(712)), int(X(96))))
d = ImageDraw.Draw(img)

# monitor stand
d.polygon(pts([(462, 622), (562, 622), (592, 676), (432, 676)]), fill=(24, 27, 38))
d.rounded_rectangle(box(392, 668, 632, 692), radius=X(10), fill=(24, 27, 38))

# ---- desk --------------------------------------------------------------
desk = vgrad((W, int(X(424))), (122, 78, 48), (84, 50, 30)).convert("RGBA")
img.paste(desk, (0, int(X(600))))
d = ImageDraw.Draw(img)
d.line(pts([(0, 600), (1024, 600)]), fill=(150, 102, 62), width=int(X(5)))

# ---- keyboard (perspective trapezoid) ----------------------------------
# corners: top-left, top-right, bottom-right, bottom-left
KB = [(104, 690), (920, 690), (1006, 1008), (18, 1008)]


def kb_point(u, v):
    """u,v in 0..1 across/down the keyboard face."""
    top = (KB[0][0] + (KB[1][0] - KB[0][0]) * u,
           KB[0][1] + (KB[1][1] - KB[0][1]) * u)
    bot = (KB[3][0] + (KB[2][0] - KB[3][0]) * u,
           KB[3][1] + (KB[2][1] - KB[3][1]) * u)
    return (top[0] + (bot[0] - top[0]) * v, top[1] + (bot[1] - top[1]) * v)


# body with a front lip
d.polygon(pts([(18, 1008), (1006, 1008), (1006, 1024), (18, 1024)]), fill=(30, 32, 44))
d.polygon(pts(KB), fill=(44, 48, 64), outline=INK, width=int(X(6)))

rows = [
    "1234567890",
    "QWERTYUIOP",
    "ASDFGHJKL;",
    "ZXCVBNM,./",
]
key_font = font("DejaVuSans-Bold.ttf", 30)
for r, row in enumerate(rows):
    v0 = 0.045 + r * 0.205
    v1 = v0 + 0.175
    n = len(row)
    for c, ch in enumerate(row):
        u0 = 0.025 + c * (0.95 / n)
        u1 = u0 + (0.95 / n) - 0.012
        corners = [kb_point(u0, v0), kb_point(u1, v0),
                   kb_point(u1, v1), kb_point(u0, v1)]
        # keys under the planted paw (left-centre, rows 2-3) glow + sink
        pressed = (r in (2, 3) and c in (1, 2, 3))
        fill = (255, 214, 92) if pressed else (238, 234, 222)
        if r == 0 and c == 0:
            fill = (240, 100, 90)
        sink = 7 if pressed else 0
        corners = [(x, y + sink) for x, y in corners]
        d.polygon(pts(corners), fill=fill, outline=(120, 116, 104), width=int(X(3)))
        cx = sum(p[0] for p in corners) / 4
        cy = sum(p[1] for p in corners) / 4
        d.text((X(cx), X(cy)), ch, font=key_font,
               fill=(150, 90, 10) if pressed else (70, 72, 84), anchor="mm")

# spacebar row
sb = [kb_point(0.30, 0.875), kb_point(0.72, 0.875),
      kb_point(0.72, 0.985), kb_point(0.30, 0.985)]
d.polygon(pts(sb), fill=(238, 234, 222), outline=(120, 116, 104), width=int(X(3)))
for u0, u1 in [(0.025, 0.13), (0.145, 0.285), (0.735, 0.86), (0.875, 0.975)]:
    corners = [kb_point(u0, 0.875), kb_point(u1, 0.875),
               kb_point(u1, 0.985), kb_point(u0, 0.985)]
    d.polygon(pts(corners), fill=(214, 210, 198), outline=(120, 116, 104), width=int(X(3)))

# soft shadow where the cat sits on the keys
glow(img, 512, 845, 300, (0, 0, 0), 110)
d = ImageDraw.Draw(img)

# ---- tail curling over the right side of the keyboard -------------------
tail = arc_pts(852, 884, 104, 66, -160, 140, 60)
thick_line(d, tail, INK, 56)
thick_line(d, tail, ORANGE, 40)
for a in (-110, -60, -5, 50, 100):
    x = 852 + 104 * math.cos(math.radians(a))
    y = 884 + 66 * math.sin(math.radians(a))
    d.ellipse(box(x - 11, y - 17, x + 11, y + 17), fill=ORANGE_D)
thick_line(d, arc_pts(852, 884, 104, 66, 126, 142, 8), CREAM, 34)

# ---- cat body (sitting squarely on the keys) ----------------------------
d.ellipse(box(292, 520, 732, 892), fill=ORANGE, outline=INK, width=int(X(9)))
# haunches
d.ellipse(box(262, 660, 452, 896), fill=ORANGE, outline=INK, width=int(X(8)))
d.ellipse(box(572, 660, 762, 896), fill=ORANGE, outline=INK, width=int(X(8)))
# cream chest / belly
d.ellipse(box(392, 560, 632, 880), fill=CREAM)
# hind paws planted on the keyboard, toes splayed (left one tucks behind
# the planted front paw, so only the right one is drawn in full)
for cx in (694,):
    d.ellipse(box(cx - 86, 838, cx + 86, 930), fill=ORANGE, outline=INK, width=int(X(8)))
    for dx in (-42, 0, 42):
        thick_line(d, [(cx + dx, 866), (cx + dx, 906)], INK, 6)

# ---- raised paw: palm-out "wasn't me" wave (viewer right) ---------------
thick_line(d, [(648, 640), (742, 548), (792, 452)], INK, 96)
thick_line(d, [(648, 640), (742, 548), (792, 452)], ORANGE, 76)
for t in (0.35, 0.62):
    x = 648 + (792 - 648) * t
    y = 640 + (452 - 640) * t
    thick_line(d, [(x - 24, y - 18), (x + 24, y + 18)], ORANGE_D, 14)
# waving motion arcs
for r in (104, 140):
    thick_line(d, arc_pts(812, 392, r, r, -52, 38, 30), (255, 214, 92), 11)
# the palm, facing the viewer, toe beans showing
d.ellipse(box(724, 300, 902, 486), fill=ORANGE, outline=INK, width=int(X(9)))
d.ellipse(box(770, 386, 856, 462), fill=PINK, outline=PINK_D, width=int(X(5)))
for tx, ty in [(756, 348), (798, 326), (842, 326), (876, 352)]:
    d.ellipse(box(tx - 21, ty - 27, tx + 21, ty + 27), fill=PINK,
              outline=PINK_D, width=int(X(5)))

# ---- head ---------------------------------------------------------------
# ears
for ear, inner in [([(322, 330), (306, 128), (478, 224)],
                    [(348, 300), (340, 182), (438, 240)]),
                   ([(702, 330), (718, 128), (546, 224)],
                    [(676, 300), (684, 182), (586, 240)])]:
    d.polygon(pts(ear), fill=ORANGE, outline=INK, width=int(X(9)))
    d.polygon(pts(inner), fill=PINK)

# tilted halo of innocence, floating between the ears
halo = Image.new("RGBA", (int(X(360)), int(X(130))), (0, 0, 0, 0))
hd = ImageDraw.Draw(halo)
hd.ellipse([X(18), X(28), X(342), X(102)], outline=(255, 216, 84, 255), width=int(X(17)))
hd.ellipse([X(18), X(28), X(342), X(102)], outline=(255, 240, 170, 255), width=int(X(6)))
halo = halo.rotate(9, resample=Image.BICUBIC, expand=True)
glow(img, 512, 128, 190, (255, 216, 84), 80)
img.alpha_composite(halo, (int(X(332)), int(X(58))))
d = ImageDraw.Draw(img)

# face
d.ellipse(box(268, 196, 756, 648), fill=ORANGE, outline=INK, width=int(X(10)))
# forehead stripes
for sx in (438, 512, 586):
    thick_line(d, [(sx, 222), (sx + (10 if sx < 512 else -10 if sx > 512 else 0), 292)],
               ORANGE_D, 17)
# cheek stripes
for sx, sy, ex in [(300, 470, 366), (724, 470, 658), (308, 530, 368), (716, 530, 656)]:
    thick_line(d, [(sx, sy), (ex, sy + 16)], ORANGE_D, 14)
# cream muzzle
d.ellipse(box(382, 478, 642, 648), fill=CREAM)

# huge innocent eyes, looking straight at the viewer
for cx in (414, 610):
    d.ellipse(box(cx - 72, 338, cx + 72, 512), fill=(255, 255, 255),
              outline=INK, width=int(X(8)))
    d.ellipse(box(cx - 46, 368, cx + 46, 500), fill=(58, 168, 110))
    d.ellipse(box(cx - 24, 388, cx + 24, 486), fill=(18, 20, 24))
    d.ellipse(box(cx - 34, 372, cx - 4, 402), fill=(255, 255, 255))
    d.ellipse(box(cx + 12, 452, cx + 32, 472), fill=(255, 255, 255))
# raised, pleading-innocent brows: inner ends lifted high
thick_line(d, [(344, 342), (412, 318), (482, 304)], INK, 13)
thick_line(d, [(680, 342), (612, 318), (542, 304)], INK, 13)

# soft blush: butter-wouldn't-melt innocence
glow(img, 332, 542, 44, (244, 130, 150), 90)
glow(img, 692, 542, 44, (244, 130, 150), 90)
d = ImageDraw.Draw(img)

# nose + tiny flat "who, me?" mouth
d.polygon(pts([(486, 528), (538, 528), (512, 556)]), fill=PINK_D, outline=INK, width=int(X(5)))
thick_line(d, [(512, 556), (512, 574)], INK, 7)
thick_line(d, arc_pts(484, 566, 28, 20, 15, 165, 24), INK, 8)
thick_line(d, arc_pts(540, 566, 28, 20, 15, 165, 24), INK, 8)

# whiskers
for sx, sy, ex, ey in [(386, 540, 238, 516), (386, 572, 246, 584),
                       (638, 540, 786, 516), (638, 572, 778, 584)]:
    thick_line(d, [(sx, sy), (ex, ey)], (255, 248, 232), 7)

# ---- planted paw: still on the keys, caught in the act ------------------
# foreleg as a tapered shape merging into the chest (no capsule cap),
# then a big round paw flat on the glowing keys
d.polygon(pts([(348, 606), (458, 628), (458, 838), (310, 838)]), fill=ORANGE)
thick_line(d, [(348, 606), (322, 720), (310, 838)], INK, 9)
thick_line(d, [(458, 628), (458, 838)], INK, 9)
thick_line(d, [(352, 716), (420, 728)], ORANGE_D, 14)
d.ellipse(box(268, 788, 500, 928), fill=ORANGE, outline=INK, width=int(X(9)))
for dx in (-62, 0, 62):
    thick_line(d, [(384 + dx, 836), (384 + dx, 892)], INK, 7)
# claws just peeking out, gripping the keys
for dx in (-62, 0, 62):
    d.polygon(pts([(384 + dx - 11, 914), (384 + dx + 11, 914), (384 + dx, 942)]),
              fill=CREAM, outline=INK, width=int(X(4)))

# popped-off keycap flying from under the paw
for r, a0, a1 in [(86, 200, 290)]:
    thick_line(d, arc_pts(238, 806, r, r, a0, a1, 24), (255, 214, 92), 9)
cap = Image.new("RGBA", (int(X(120)), int(X(120))), (0, 0, 0, 0))
cd = ImageDraw.Draw(cap)
cd.rounded_rectangle([X(12), X(12), X(108), X(108)], radius=X(16),
                     fill=(255, 214, 92, 255), outline=INK + (255,), width=int(X(7)))
cd.text((X(60), X(62)), "A", font=font("DejaVuSans-Bold.ttf", 56),
        fill=(120, 70, 10, 255), anchor="mm")
cap = cap.rotate(24, resample=Image.BICUBIC, expand=True)
img.alpha_composite(cap, (int(X(96)), int(X(688))))
d = ImageDraw.Draw(img)

# ---- finish: downscale, gentle vignette ---------------------------------
img = img.resize((1024, 1024), Image.LANCZOS).convert("RGB")
vig = Image.new("L", (1024, 1024), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-260, -260, 1284, 1284], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(180))
dark = Image.new("RGB", (1024, 1024), (16, 12, 20))
img = Image.composite(img, dark, vig.point(lambda v: int(90 + v * 0.65)))
img.save(OUT, optimize=True)
print(f"wrote {OUT}: {img.size}")
