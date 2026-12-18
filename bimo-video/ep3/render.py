"""Render 'Petualangan Bimo: Keliling Peta' (Episode 3) as a vertical Shorts video (1080x1920).

Reuses the drawing kit from render_ep1.py (Bimo sprite, backgrounds, subtitles) so the
series keeps the same look. Run from this folder: python3 render.py [stills]
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.abspath(".."))
from render_ep1 import (W, H, FPS, SS, GROUND, FONT_B, F_SUB, F_T1, F_T2, F_BIG, F_NOTE, LINES,
                        SCENE_DUR, STARTS, TOTAL, PRE, lerp, clamp, ease, mix, make_bg, sprite,
                        CLOUD_W, SUN, TREE, HOUSE, SKIN, DARK, kid, paste, put_kid, rounded_box,
                        subtitle)

OUT = "bimo_keliling_peta.mp4"
SCRATCH = os.environ.get("SCRATCH", "/tmp")
F_SMALL = ImageFont.truetype(FONT_B, 40)
F_MID = ImageFont.truetype(FONT_B, 60)
rng = random.Random(11)


def fade_spr(spr, a):
    if a >= 1:
        return spr
    s = spr.copy()
    s.putalpha(s.getchannel("A").point(lambda v: int(v * clamp(a))))
    return s


# ---------- backgrounds ----------
def attic_bg():
    big = Image.new("RGB", (W * SS, H * SS))
    arr = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        arr[y, :] = mix((120, 80, 50), (165, 115, 70), y / H)
    big = Image.fromarray(arr).resize((W * SS, H * SS))
    d = ImageDraw.Draw(big)
    s = SS
    for x in range(0, W, 120):  # wall planks
        d.line([(x * s, 0), (x * s, 1330 * s)], fill=(105, 70, 42), width=5 * s)
    d.polygon([(0, 0), (W * s, 0), (W * s, 260 * s), (W / 2 * s, 40 * s), (0, 260 * s)], fill=(85, 55, 35))
    d.line([(0, 300 * s), (W / 2 * s, 80 * s), (W * s, 300 * s)], fill=(95, 62, 38), width=40 * s)
    # round window
    d.ellipse([360 * s, 340 * s, 720 * s, 700 * s], fill=(95, 62, 38))
    d.ellipse([385 * s, 365 * s, 695 * s, 675 * s], fill=(255, 238, 190))
    d.line([(540 * s, 365 * s), (540 * s, 675 * s)], fill=(95, 62, 38), width=14 * s)
    d.line([(385 * s, 520 * s), (695 * s, 520 * s)], fill=(95, 62, 38), width=14 * s)
    # floor
    d.rectangle([0, 1330 * s, W * s, H * s], fill=(140, 95, 58))
    for y in range(1360, H, 70):
        d.line([(0, y * s), (W * s, y * s)], fill=(120, 80, 48), width=4 * s)
    # boxes
    d.rectangle([780 * s, 1100 * s, 1040 * s, 1340 * s], fill=(200, 150, 90))
    d.rectangle([780 * s, 1100 * s, 1040 * s, 1140 * s], fill=(180, 130, 75))
    d.rectangle([840 * s, 940 * s, 1010 * s, 1100 * s], fill=(215, 170, 110))
    d.rectangle([40 * s, 1150 * s, 230 * s, 1340 * s], fill=(160, 110, 70))
    d.rounded_rectangle([60 * s, 1170 * s, 210 * s, 1230 * s], radius=10 * s, fill=(110, 75, 45))
    return big.resize((W, H), Image.LANCZOS)


BG_ATTIC = attic_bg()
BG_SUN = make_bg((95, 185, 250), (200, 235, 255), (140, 210, 110), (115, 195, 85), (235, 205, 150))
BG_DAWN = make_bg((255, 190, 140), (255, 235, 200), (120, 190, 100), (100, 175, 80), (225, 195, 140))
BG_SUNSET = make_bg((250, 140, 90), (255, 210, 150), (150, 170, 100), (125, 160, 80), (220, 180, 130))


def forest_bg():
    img = BG_DAWN.copy().convert("RGBA")
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    s = SS
    # two paths forking from the bottom centre
    d.rectangle([0, 1330 * s, W * s, H * s], fill=(100, 175, 80, 255))
    d.polygon([(420 * s, H * s), (660 * s, H * s), (600 * s, 1500 * s), (480 * s, 1500 * s)], fill=(225, 195, 140, 255))
    d.polygon([(480 * s, 1500 * s), (560 * s, 1500 * s), (90 * s, 1340 * s), (20 * s, 1350 * s)], fill=(225, 195, 140, 255))
    d.polygon([(520 * s, 1500 * s), (600 * s, 1500 * s), (1060 * s, 1350 * s), (990 * s, 1340 * s)], fill=(225, 195, 140, 255))
    img.alpha_composite(big.resize((W, H), Image.LANCZOS))
    for (x, y, sc) in [(-40, 1330, 0.9), (180, 1300, 0.7), (850, 1300, 0.7), (1000, 1340, 0.95)]:
        t = TREE.resize((int(400 * sc), int(640 * sc)))
        img.alpha_composite(t, (int(x - 200 * sc), int(y - 640 * sc)))
    return img.convert("RGB")


BG_FOREST = forest_bg()


def river_bg():
    img = BG_SUN.copy()
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    s = SS
    d.rectangle([0, 1330 * s, W * s, H * s], fill=(115, 195, 85, 255))
    d.rectangle([0, 1420 * s, W * s, 1720 * s], fill=(80, 160, 230, 255))
    for k in range(9):
        d.arc([(k * 130) * s, 1500 * s, (k * 130 + 100) * s, 1540 * s], 200, 340, fill=(200, 230, 255, 255), width=5 * s)
        d.arc([(k * 130 + 60) * s, 1620 * s, (k * 130 + 160) * s, 1660 * s], 200, 340, fill=(200, 230, 255, 255), width=5 * s)
    img = img.convert("RGBA")
    img.alpha_composite(big.resize((W, H), Image.LANCZOS))
    return img.convert("RGB")


BG_RIVER = river_bg()


def bridge_fn(d, s):
    # wooden bridge spanning the river, deck at y=120 in a 1080x360 sprite
    d.arc([-100 * s, 60 * s, 1180 * s, 420 * s], 180, 360, fill=(120, 75, 40, 255), width=22 * s)
    for x in range(30, 1080, 60):
        d.rectangle([x * s, 150 * s, (x + 48) * s, 200 * s], fill=(165, 110, 60, 255))
    d.line([(0, 140 * s), (1080 * s, 140 * s)], fill=(120, 75, 40, 255), width=10 * s)
    for x in range(30, 1080, 150):
        d.line([(x * s, 60 * s), (x * s, 200 * s)], fill=(120, 75, 40, 255), width=12 * s)
    d.line([(0, 70 * s), (1080 * s, 70 * s)], fill=(120, 75, 40, 255), width=8 * s)


BRIDGE = sprite(1080, 360, bridge_fn)
BRIDGE_Y = GROUND + 60 - 200  # deck under the characters' feet


def hill_bg():
    img = BG_SUN.copy()
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    s = SS
    d.ellipse([-500 * s, 1150 * s, 1600 * s, 2400 * s], fill=(110, 190, 90, 255))
    for (x, y) in [(150, 1400), (300, 1500), (820, 1420), (930, 1560), (600, 1600), (80, 1640)]:
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse([(x + math.cos(a) * 14 - 11) * s, (y + math.sin(a) * 14 - 11) * s,
                       (x + math.cos(a) * 14 + 11) * s, (y + math.sin(a) * 14 + 11) * s], fill=(255, 240, 120, 255))
        d.ellipse([(x - 8) * s, (y - 8) * s, (x + 8) * s, (y + 8) * s], fill=(240, 150, 60, 255))
    img = img.convert("RGBA")
    img.alpha_composite(big.resize((W, H), Image.LANCZOS))
    return img.convert("RGB")


BG_HILL = hill_bg()


# ---------- props ----------
def star_pts(cx, cy, r1, r2, s, n=5, rot=-math.pi / 2):
    pts = []
    for k in range(n * 2):
        r = r1 if k % 2 == 0 else r2
        a = rot + k * math.pi / n
        pts.append(((cx + math.cos(a) * r) * s, (cy + math.sin(a) * r) * s))
    return pts


def mini_tree(d, s, x, y, r=34):
    d.rectangle([(x - 7) * s, y * s, (x + 7) * s, (y + 40) * s], fill=(120, 80, 45, 255))
    d.ellipse([(x - r) * s, (y - r * 1.4) * s, (x + r) * s, (y + r * 0.4) * s], fill=(60, 150, 70, 255))


def mini_bridge(d, s, x, y):
    d.arc([(x - 60) * s, (y - 30) * s, (x + 60) * s, (y + 50) * s], 180, 360, fill=(140, 90, 50, 255), width=10 * s)
    for k in range(-50, 60, 20):
        d.line([(x + k) * s, (y - 20 + abs(k) * 0.25) * s, (x + k) * s, (y + 10) * s], fill=(140, 90, 50, 255), width=5 * s)
    d.rectangle([(x - 75) * s, (y + 12) * s, (x + 75) * s, (y + 22) * s], fill=(90, 160, 230, 255))


def map_sprite(w, h, progress=1.0, show_x=True):
    """Parchment treasure map: tree -> bridge -> star hill, dashed trail drawn up to `progress`."""
    def f(d, s):
        d.rounded_rectangle([10 * s, 10 * s, (w - 10) * s, (h - 10) * s], radius=24 * s, fill=(245, 225, 175, 255),
                            outline=(170, 120, 70, 255), width=6 * s)
        d.rounded_rectangle([0, 0, 40 * s, h * s], radius=20 * s, fill=(225, 195, 140, 255))
        d.rounded_rectangle([(w - 40) * s, 0, w * s, h * s], radius=20 * s, fill=(225, 195, 140, 255))
        sx, sy = w / 860, h / 620
        P = lambda x, y: (x * sx, y * sy)
        pts = [P(140, 500), P(260, 380), P(430, 420), P(560, 300), P(700, 160)]
        # dashed trail
        segs = []
        for a, b in zip(pts, pts[1:]):
            for k in range(10):
                segs.append((lerp(a[0], b[0], k / 10), lerp(a[1], b[1], k / 10),
                             lerp(a[0], b[0], (k + 0.55) / 10), lerp(a[1], b[1], (k + 0.55) / 10)))
        for j, (x0, y0, x1, y1) in enumerate(segs):
            if j / len(segs) <= progress:
                d.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], fill=(210, 60, 50, 255), width=int(9 * min(sx, 1.2)) * s)
        tx, ty = P(260, 380)
        for dx in (-40, 0, 40):
            mini_tree(d, s, tx + dx * sx, ty - 20 * sy, 34 * sx)
        bx, by = P(430, 420)
        mini_bridge(d, s, bx, by)
        hx, hy = P(700, 160)
        d.pieslice([(hx - 110 * sx) * s, (hy - 20 * sy) * s, (hx + 110 * sx) * s, (hy + 140 * sy) * s], 180, 360,
                   fill=(120, 190, 100, 255))
        d.polygon(star_pts(hx, hy - 15 * sy, 46 * sx, 20 * sx, s), fill=(255, 205, 40, 255), outline=(200, 140, 20, 255))
        # compass rose
        cx, cy = P(120, 130)
        r = 60 * sx
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], outline=(170, 120, 70, 255), width=4 * s)
        d.polygon(star_pts(cx, cy, r * 0.9, r * 0.25, s, n=4), fill=(170, 120, 70, 255))
        if show_x:
            d.text((cx * s, (cy - r - 22 * sy) * s), "U", font=ImageFont.truetype(FONT_B, int(34 * sx * s)),
                   fill=(120, 70, 40, 255), anchor="mm")
    return sprite(w, h, f)


MAP_SMALL = map_sprite(300, 220)
MAP_BIG_CACHE = {}


def map_big(progress):
    k = round(progress, 2)
    if k not in MAP_BIG_CACHE:
        MAP_BIG_CACHE[k] = map_sprite(860, 620, k)
    return MAP_BIG_CACHE[k]


def scroll(openness):
    """Map being unrolled from the centre; sprite 300x220."""
    w = max(40, int(300 * openness))
    m = MAP_SMALL.crop((150 - w // 2, 0, 150 + w // 2, 220))
    out = Image.new("RGBA", (300, 220), (0, 0, 0, 0))
    out.alpha_composite(m, (150 - w // 2, 0))
    d = ImageDraw.Draw(out)
    for x in (150 - w // 2, 150 + w // 2 - 30):
        d.rounded_rectangle([x, -4, x + 30, 224], radius=14, fill=(215, 180, 120, 255), outline=(160, 115, 65, 255), width=3)
    return out


def compass_fn(d, s):
    d.ellipse([10 * s, 10 * s, 290 * s, 290 * s], fill=(200, 150, 60, 255))
    d.ellipse([28 * s, 28 * s, 272 * s, 272 * s], fill=(250, 245, 230, 255))
    f = ImageFont.truetype(FONT_B, 42 * s)
    for txt, (x, y) in [("U", (150, 62)), ("S", (150, 240)), ("T", (240, 150)), ("B", (60, 150))]:
        d.text((x * s, y * s), txt, font=f, fill=(90, 60, 30, 255), anchor="mm")
    d.polygon([(150 * s, 80 * s), (170 * s, 150 * s), (130 * s, 150 * s)], fill=(220, 60, 50, 255))
    d.polygon([(150 * s, 220 * s), (170 * s, 150 * s), (130 * s, 150 * s)], fill=(80, 90, 110, 255))
    d.ellipse([140 * s, 140 * s, 160 * s, 160 * s], fill=(90, 60, 30, 255))


COMPASS = sprite(300, 300, compass_fn)


def arrow_fn(d, s):
    d.rounded_rectangle([0, 50 * s, 220 * s, 130 * s], radius=20 * s, fill=(255, 120, 40, 255))
    d.polygon([(200 * s, 0), (320 * s, 90 * s), (200 * s, 180 * s)], fill=(255, 120, 40, 255))


ARROW = sprite(320, 180, arrow_fn)


def box_sprite(lid):
    """Treasure box 300x300, base at (150, 290). lid 0 closed .. 1 open."""
    def f(d, s):
        d.rounded_rectangle([30 * s, 160 * s, 270 * s, 290 * s], radius=16 * s, fill=(160, 100, 50, 255))
        d.rectangle([30 * s, 200 * s, 270 * s, 220 * s], fill=(120, 70, 35, 255))
        d.polygon(star_pts(150, 245, 28, 12, s), fill=(255, 205, 40, 255))
        top = lerp(115, 40, lid)
        d.polygon([(25 * s, 165 * s), (275 * s, 165 * s), ((275 + 10 * lid) * s, top * s), ((25 - 10 * lid) * s, top * s)],
                  fill=(185, 120, 60, 255) if lid < 0.5 else (140, 85, 40, 255))
    return sprite(300, 300, f)


def photo_fn(d, s):
    d.rectangle([0, 0, 260 * s, 300 * s], fill=(255, 255, 250, 255))
    d.rectangle([20 * s, 20 * s, 240 * s, 230 * s], fill=(230, 205, 160, 255))
    # sepia little boy under the tree
    d.rectangle([150 * s, 90 * s, 170 * s, 220 * s], fill=(130, 95, 60, 255))
    d.ellipse([100 * s, 30 * s, 220 * s, 130 * s], fill=(150, 125, 80, 255))
    d.ellipse([55 * s, 120 * s, 105 * s, 170 * s], fill=(180, 140, 100, 255))
    d.rounded_rectangle([60 * s, 165 * s, 100 * s, 225 * s], radius=10 * s, fill=(140, 105, 75, 255))
    d.text((130 * s, 265 * s), "Kakek kecil", font=ImageFont.truetype(FONT_B, 28 * s), fill=(110, 80, 50, 255), anchor="mm")


PHOTO = sprite(260, 300, photo_fn)


def sparkle(d, x, y, r, a):
    col = (255, 245, 170, int(255 * clamp(a)))
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25),
               (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=col)


# ---------- characters ----------
def grandpa(face="happy", wave=0.0):
    """Sprite 460x900, feet centre at (230, 880)."""
    def f(d, s):
        P = lambda x, y: (x * s, y * s)
        d.line([P(190, 600), P(185, 860)], fill=(150, 130, 100, 255), width=44 * s)
        d.line([P(270, 600), P(275, 860)], fill=(150, 130, 100, 255), width=44 * s)
        for fx in (185, 275):
            d.ellipse([P(fx - 40, 845), P(fx + 40, 885)], fill=(90, 60, 40, 255))
        d.rounded_rectangle([P(130, 340), P(330, 640)], radius=50 * s, fill=(140, 90, 55, 255))  # cardigan
        d.polygon([P(200, 345), P(260, 345), P(230, 470)], fill=(245, 240, 225, 255))
        for y in (490, 540, 590):
            d.ellipse([P(222, y), P(238, y + 16)], fill=(230, 200, 120, 255))
        d.line([P(145, 370), P(110, 560)], fill=(140, 90, 55, 255), width=40 * s)
        d.ellipse([P(88, 545), P(132, 589)], fill=SKIN)
        if wave > 0:
            ang = math.sin(wave) * 0.5
            hx, hy = 370 + math.sin(ang) * 60, 250
            d.line([P(315, 370), P(hx, hy)], fill=(140, 90, 55, 255), width=40 * s)
            d.ellipse([P(hx - 24, hy - 24), P(hx + 24, hy + 24)], fill=SKIN)
        else:
            d.line([P(315, 370), P(350, 560)], fill=(140, 90, 55, 255), width=40 * s)
            d.ellipse([P(328, 545), P(372, 589)], fill=SKIN)
        d.ellipse([P(115, 90), P(345, 340)], fill=SKIN)  # head
        d.ellipse([P(95, 150), P(150, 250)], fill=(235, 235, 235, 255))  # side hair
        d.ellipse([P(310, 150), P(365, 250)], fill=(235, 235, 235, 255))
        d.ellipse([P(180, 80), P(280, 120)], fill=(235, 235, 235, 255))
        for ex in (190, 270):  # glasses + eyes
            d.ellipse([P(ex - 32, 180), P(ex + 32, 240)], outline=(70, 50, 40, 255), width=6 * s)
            if face == "happy":
                d.arc([P(ex - 14, 200), P(ex + 14, 225)], 200, 340, fill=DARK, width=6 * s)
            else:
                d.ellipse([P(ex - 10, 200), P(ex + 10, 222)], fill=DARK)
        d.line([P(222, 210), P(238, 210)], fill=(70, 50, 40, 255), width=6 * s)
        d.ellipse([P(185, 250), P(275, 290)], fill=(245, 245, 245, 255))  # moustache
        d.arc([P(205, 268), P(255, 308)], 20, 160, fill=DARK, width=6 * s)
        d.ellipse([P(140, 245), P(175, 270)], fill=(240, 120, 120, 150))
        d.ellipse([P(285, 245), P(320, 270)], fill=(240, 120, 120, 150))
    return sprite(460, 900, f)


def put_grandpa(frame, spr, fx, fy=GROUND):
    paste(frame, spr, fx - 230, fy - 880)


def bunny(face="happy", scale=1.0, fur=(250, 250, 250, 255), hop=0.0):
    """Sprite 300x420 (times scale), feet centre at (150, 410)."""
    inner = (250, 180, 200, 255)
    def f(d, s):
        P = lambda x, y: (x * s, y * s)
        d.ellipse([P(70, 230), P(230, 410)], fill=fur)  # body
        d.ellipse([P(115, 300), P(185, 390)], fill=(255, 255, 255, 255))
        d.ellipse([P(55, 385), P(125, 418)], fill=fur)
        d.ellipse([P(175, 385), P(245, 418)], fill=fur)
        d.ellipse([P(220, 330), P(265, 375)], fill=(255, 255, 255, 255))  # tail
        tilt = math.sin(hop) * 6
        for ex, rot in ((115, -8 + tilt), (185, 8 - tilt)):  # ears
            d.ellipse([P(ex - 28 + rot, 10), P(ex + 28 + rot, 170)], fill=fur)
            d.ellipse([P(ex - 14 + rot, 35), P(ex + 14 + rot, 150)], fill=inner)
        d.ellipse([P(70, 110), P(230, 260)], fill=fur)  # head
        for ex in (120, 180):
            d.ellipse([P(ex - 12, 160), P(ex + 12, 190)], fill=DARK)
            d.ellipse([P(ex - 5, 164), P(ex + 2, 173)], fill=(255, 255, 255, 255))
        d.polygon([P(142, 200), P(158, 200), P(150, 210)], fill=(240, 120, 150, 255))
        d.ellipse([P(88, 195), P(115, 215)], fill=(250, 150, 170, 160))
        d.ellipse([P(185, 195), P(212, 215)], fill=(250, 150, 170, 160))
        if face == "happy":
            d.arc([P(130, 200), P(170, 232)], 20, 160, fill=DARK, width=5 * s)
        else:
            d.arc([P(135, 215), P(165, 240)], 200, 340, fill=DARK, width=5 * s)
            d.ellipse([P(185, 185), P(197, 205)], fill=(110, 180, 250, 255))
    spr = sprite(300, 420, f)
    if scale != 1.0:
        spr = spr.resize((int(300 * scale), int(420 * scale)), Image.LANCZOS)
    return spr


def put_bunny(frame, spr, fx, fy=GROUND):
    w, h = spr.size
    paste(frame, spr, fx - w / 2, fy - h * 410 / 420)


CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def bimo(face="happy", phase=0.0, walking=False, arm_up=False, wave=0.0):
    if walking:
        return kid("bimo", face, phase, True, arm_up, wave)
    return cached(("bimo", face, arm_up, round(wave, 1)), lambda: kid("bimo", face, 0, False, arm_up, wave))


# ---------- overlays ----------
def header(frame):
    ov = cached("header", lambda: _header())
    frame.alpha_composite(ov)


def _header():
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rounded_box(d, [140, 90, 940, 290], (255, 214, 60, 235), 60)
    d.text((W / 2, 160), "Petualangan Bimo", font=F_T1, fill=(120, 50, 20), anchor="mm")
    d.text((W / 2, 238), "Keliling Peta", font=F_T2, fill=(200, 60, 40), anchor="mm")
    return ov


def banner(frame, text, a, y=460, col=(230, 60, 100), size=74, pulse=0.0):
    if a <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    f = F_BIG.font_variant(size=int(size * (1 + pulse)))
    tw = f.getlength(text)
    rounded_box(od, [W / 2 - tw / 2 - 50, y - 85, W / 2 + tw / 2 + 50, y + 85], (255, 255, 255, int(230 * a)), 50)
    od.text((W / 2, y), text, font=f, fill=col + (int(255 * a),), anchor="mm")
    frame.alpha_composite(ov)


DUST = [(rng.uniform(380, 900), rng.uniform(400, 1300), rng.uniform(3, 7), rng.uniform(0, 6.28)) for _ in range(45)]


# ---------- scenes ----------
def render(i, t, T):
    p = t / SCENE_DUR[i]
    bob = lambda ph: -abs(math.sin(ph)) * 10
    ph = T * 9

    if i == 0:  # attic: Bimo finds and unrolls the map
        frame = BG_ATTIC.copy().convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.polygon([(400, 600), (680, 600), (900, 1400), (200, 1400)], fill=(255, 240, 180, 55))  # light beam
        for (x, y, r, o) in DUST:
            yy = y + math.sin(T * 0.8 + o) * 30
            od.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 250, 210, int(120 + 100 * math.sin(T * 2 + o))))
        frame.alpha_composite(ov)
        bx = lerp(-200, 420, ease(p / 0.3))
        walking = p < 0.3
        face = "happy" if p < 0.45 else "surprised" if p < 0.7 else "happy"
        put_kid(frame, bimo(face, ph, walking, arm_up=p > 0.35), bx, GROUND + (bob(ph) if walking else 0))
        if p > 0.35:
            o = ease((p - 0.4) / 0.25)
            sc = scroll(max(0.12, o))
            paste(frame, sc, bx + 40, GROUND - 600 - 110 * o)
            if o > 0.9:
                d = ImageDraw.Draw(frame)
                for k in range(6):
                    a = (T * 1.5 + k / 6) % 1
                    ang = k * math.pi / 3
                    sparkle(d, bx + 190 + math.cos(ang) * 200 * a, GROUND - 600 + math.sin(ang) * 160 * a, 26, 1 - a)
        banner(frame, "Peta harta karun?!", ease((p - 0.7) / 0.1), y=480, col=(200, 90, 20))

    elif i == 1:  # Kakek explains; big map shows the route
        frame = BG_ATTIC.copy().convert("RGBA")
        put_grandpa(frame, cached(("gp", "happy"), lambda: grandpa("happy")), 760, GROUND + 20)
        put_kid(frame, bimo("happy", arm_up=False, wave=T * 6 if p > 0.75 else 0), 300)
        a = ease((p - 0.12) / 0.12)
        if a > 0:
            prog = ease((p - 0.25) / 0.5)
            m = map_big(prog)
            if a < 1:
                m = fade_spr(m.resize((int(860 * (0.8 + 0.2 * a)), int(620 * (0.8 + 0.2 * a)))), a)
            mw, mh = m.size
            paste(frame, m, W / 2 - mw / 2, 760 - mh / 2)
            if a >= 1:  # labels pop in as the trail reaches them
                d = ImageDraw.Draw(frame)
                for lab, (x, y), at in [("Hutan", (330, 650), 0.2), ("Jembatan", (540, 960), 0.5), ("Bukit Bintang", (680, 530), 0.9)]:
                    la = clamp((prog - at) / 0.1)
                    if la > 0:
                        tw = F_SMALL.getlength(lab)
                        d.rounded_rectangle([x - tw / 2 - 18, y - 32, x + tw / 2 + 18, y + 32], radius=20,
                                            fill=(255, 255, 255, int(235 * la)))
                        d.text((x, y), lab, font=F_SMALL, fill=(120, 60, 30, int(255 * la)), anchor="mm")
        banner(frame, "Ayo berpetualang!", ease((p - 0.82) / 0.08), y=1200, col=(40, 140, 60), size=70)

    elif i == 2:  # forest fork: east = sunrise
        frame = BG_FOREST.copy().convert("RGBA")
        sun_y = lerp(1250, 520, ease((p - 0.35) / 0.3))
        paste(frame, SUN, 790, sun_y)
        # foreground re-cover of the sun's lower part by the hills is skipped: sun rises above the trees
        walk = p > 0.78
        bx = 540 if not walk else lerp(540, 1250, ease((p - 0.78) / 0.22))
        face = "surprised" if p < 0.5 else "happy"
        put_kid(frame, bimo(face, ph, walk, arm_up=False), bx, GROUND + 40 + (bob(ph) if walk else 0))
        if p < 0.4:  # question marks
            d = ImageDraw.Draw(frame)
            for k, x in enumerate((420, 660)):
                d.text((x, 940 + math.sin(T * 4 + k) * 15), "?", font=F_BIG.font_variant(size=110),
                       fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(90, 60, 40))
        ca = ease((p - 0.2) / 0.12) * (1 - ease((p - 0.8) / 0.1))
        if ca > 0:
            c = COMPASS.rotate(math.sin(T * 3) * 8 * (1 - ease((p - 0.45) / 0.1)), resample=Image.BICUBIC)
            paste(frame, fade_spr(c, ca), 60, 340)
        aa = ease((p - 0.5) / 0.1)
        if aa > 0:
            paste(frame, fade_spr(ARROW, aa), 640 + math.sin(T * 6) * 18, 760)
            banner(frame, "Matahari terbit = TIMUR", aa, y=440, col=(220, 100, 20), size=64)

    elif i == 3:  # bridge: meet Cici
        frame = BG_RIVER.copy().convert("RGBA")
        paste(frame, BRIDGE, 0, BRIDGE_Y)
        cici_face = "sad" if p < 0.5 else "happy"
        if p < 0.6:
            bx = lerp(-200, 380, ease(p / 0.3))
            walking = p < 0.3
            put_kid(frame, bimo("happy" if p < 0.25 or p > 0.4 else "surprised", ph, walking), bx,
                    GROUND + (bob(ph) if walking else 0))
            hop = -abs(math.sin(T * 7)) * 45 if p > 0.5 else 0
            put_bunny(frame, cached(("cici", cici_face), lambda: bunny(cici_face)), 720, GROUND + hop)
            if p < 0.48:
                d = ImageDraw.Draw(frame)
                d.text((800, 930 + math.sin(T * 3) * 8), "hiks...", font=F_MID, fill=(70, 110, 170, 255), anchor="mm")
        else:  # walk across together
            q = ease((p - 0.6) / 0.4)
            bx = lerp(380, 1350, q)
            put_kid(frame, bimo("happy", ph, True), bx, GROUND + bob(ph))
            put_bunny(frame, cached(("cici", "happy"), lambda: bunny("happy")), bx + 300,
                      GROUND - abs(math.sin(T * 7)) * 45)
        ha = ease((p - 0.5) / 0.08) * (1 - ease((p - 0.95) / 0.05))
        if ha > 0:
            d = ImageDraw.Draw(frame)
            for k in range(3):
                q = (T * 0.6 + k / 3) % 1
                d.text((560 + k * 90, 1000 - q * 300), "♥", font=F_NOTE, fill=(240, 80, 120, int(255 * (1 - q) * ha)),
                       anchor="mm")

    elif i == 4:  # Bukit Bintang: treasure + Cici's family
        frame = BG_HILL.copy().convert("RGBA")
        big_tree = cached("bigtree", lambda: TREE.resize((600, 960), Image.LANCZOS))
        paste(frame, big_tree, 540 - 300, GROUND - 80 - 960)
        put_kid(frame, bimo("surprised" if 0.3 < p < 0.5 else "happy", wave=T * 6 if p > 0.8 else 0), 250)
        put_bunny(frame, cached(("cici", "happy"), lambda: bunny("happy")), 420)
        lid = ease((p - 0.3) / 0.12)
        box = cached(("box", round(lid, 2)), lambda: box_sprite(lid))
        paste(frame, box, 640 - 150, GROUND - 290)
        if lid > 0.5:
            r = ease((p - 0.38) / 0.12)
            paste(frame, fade_spr(PHOTO.rotate(-8, expand=True, resample=Image.BICUBIC), r), 500, GROUND - 330 - 420 * r)
            small_c = cached("cmini", lambda: COMPASS.resize((170, 170), Image.LANCZOS))
            paste(frame, fade_spr(small_c, r), 770, GROUND - 230 - 330 * r)
            d = ImageDraw.Draw(frame)
            for k in range(8):
                a = (T * 1.2 + k / 8) % 1
                ang = k * math.pi / 4
                sparkle(d, 760 + math.cos(ang) * 260 * a, 900 + math.sin(ang) * 220 * a, 28, (1 - a) * r)
        fa = ease((p - 0.65) / 0.15)
        if fa > 0:  # family hops in from the right
            fx = lerp(1300, 850, fa)
            hop = -abs(math.sin(T * 6)) * 35
            put_bunny(frame, cached("mom", lambda: bunny("happy", 1.2, (235, 215, 200, 255))), fx, GROUND + 40 + hop)
            put_bunny(frame, cached("dad", lambda: bunny("happy", 1.3, (200, 175, 155, 255))), fx + 125, GROUND + 40 + hop)
        banner(frame, "Terima kasih, Bimo!", ease((p - 0.82) / 0.08), y=470, col=(200, 70, 130), size=68)

    else:  # i == 5: sunset home, moral
        frame = BG_SUNSET.copy().convert("RGBA")
        paste(frame, fade_spr(SUN, 0.9), 760, 760)
        paste(frame, HOUSE, 620, GROUND - 60 - 440)
        put_grandpa(frame, cached(("gp", "happy", "w"), lambda: grandpa("happy")), 640, GROUND + 20)
        jump = -abs(math.sin(T * 5)) * 40 * ease((p - 0.15) / 0.2)
        put_kid(frame, bimo("happy", arm_up=True), 330, GROUND + jump)
        small_c = cached("cmini2", lambda: COMPASS.resize((130, 130), Image.LANCZOS))
        paste(frame, small_c, 330 + 110 - 65, GROUND + jump - 360 - 100)
        a = ease((p - 0.1) / 0.12) * (1 - ease((p - 0.55) / 0.08))
        banner(frame, "Berani mencoba ♥", a, y=400, col=(230, 60, 100), size=64, pulse=0.03 * math.sin(T * 4))
        banner(frame, "& suka menolong!", a, y=560, col=(40, 140, 60), size=64, pulse=0.03 * math.sin(T * 4 + 1))
        ca = ease((p - 0.6) / 0.08)
        if ca > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            rounded_box(od, [80, 340, 1000, 600], (40, 40, 70, int(215 * ca)), 44)
            od.text((W / 2, 420), "Kalau punya peta,", font=F_MID, fill=(255, 255, 255, int(255 * ca)), anchor="mm")
            od.text((W / 2, 520), "mau ke mana? Komentar ↓", font=F_MID, fill=(255, 220, 90, int(255 * ca)), anchor="mm")
            frame.alpha_composite(ov)

    header(frame)
    subtitle(frame, i, clamp(t / 0.25) * clamp((SCENE_DUR[i] - t) / 0.25))
    fade = clamp(T / 0.4) * clamp((TOTAL - T) / 0.5)
    out = frame.convert("RGB")
    if fade < 1:
        out = Image.blend(Image.new("RGB", (W, H)), out, fade)
    return out


def music(path):
    """Light adventure tune (triangle-wave melody + bass), a bit livelier than earlier episodes."""
    sr = 44100
    n = int(TOTAL * sr) + sr
    out = np.zeros(n)
    beat = 60 / 120
    nt = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0, "A": 440.0, "B": 493.88, "C5": 523.25,
          "D5": 587.33, "C3": 130.81, "F3": 174.61, "G3": 196.0, "A3": 220.0, "-": 0}
    melody = ["C", "E", "G", "C5", "B", "G", "A", "-", "F", "A", "C5", "D5", "C5", "A", "G", "-",
              "E", "G", "A", "G", "F", "E", "D", "-", "C", "D", "E", "G", "E", "D", "C", "-"]
    bass = ["C3", "C3", "F3", "F3", "A3", "A3", "G3", "G3"]

    def tone(f, dur, vol):
        tt = np.arange(int(dur * sr)) / sr
        wv = 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
        env = np.minimum(1, tt / 0.02) * np.exp(-tt * 3.0)
        return wv * env * vol
    k, t = 0, 0.0
    while t < TOTAL + 1:
        i0 = int(t * sr)
        m = melody[k % len(melody)]
        if nt[m]:
            tn = tone(nt[m], beat * 0.9, 0.5)
            out[i0:i0 + len(tn)] += tn[:max(0, n - i0)]
        if k % 2 == 0:
            bn = tone(nt[bass[(k // 2) % len(bass)]], beat * 1.9, 0.35)
            out[i0:i0 + len(bn)] += bn[:max(0, n - i0)]
        k += 1
        t += beat
    out = out / np.max(np.abs(out)) * 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for i in range(len(LINES)):
            for frac in (0.15, 0.5, 0.9):
                t = SCENE_DUR[i] * frac
                render(i, t, STARTS[i] + t).save(f"{SCRATCH}/still_{i+1}_{int(frac*100)}.png")
        sys.exit()
    print(f"total {TOTAL:.2f}s", flush=True)
    music("audio/music.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "video_only.mp4"], stdin=subprocess.PIPE)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        T = f / FPS
        i = max(k for k in range(len(STARTS)) if STARTS[k] <= T)
        ff.stdin.write(render(i, T - STARTS[i], T).tobytes())
        if f % 300 == 0:
            print(f"frame {f}/{nf}", flush=True)
    ff.stdin.close(); ff.wait()
    inputs, filters = [], []
    for k in range(len(LINES)):
        inputs += ["-i", f"audio/s{k+1}.mp3"]
        ms = int((STARTS[k] + PRE) * 1000)
        filters.append(f"[{k+1}:a]adelay={ms}|{ms},volume=1.6[n{k}]")
    inputs += ["-i", "audio/music.wav"]
    m = len(LINES) + 1
    filters.append(f"[{m}:a]volume=0.13,afade=t=out:st={TOTAL-1.5:.2f}:d=1.5[mu]")
    filters.append("".join(f"[n{k}]" for k in range(len(LINES))) + f"[mu]amix=inputs={len(LINES)+1}:normalize=0,"
                   f"atrim=0:{TOTAL:.2f}[a]")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", "video_only.mp4", *inputs,
                           "-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[a]",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT])
    print("done")
