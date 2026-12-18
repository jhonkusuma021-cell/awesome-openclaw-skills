"""Render 'Petualangan Bimo: Payung Kuning' as a vertical Shorts video (1080x1920)."""
import math, random, subprocess, sys, textwrap, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 2
GROUND = 1400
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SUB = ImageFont.truetype(FONT_B, 56)
F_T1 = ImageFont.truetype(FONT_B, 70)
F_T2 = ImageFont.truetype(FONT_B, 44)
F_BIG = ImageFont.truetype(FONT_B, 96)
F_NOTE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 90)

LINES = [l.strip() for l in open("lines.txt", encoding="utf-8") if l.strip()]
DUR_AUDIO = [float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"audio/s{i+1}.mp3"]))
    for i in range(len(LINES))]
PRE, POST = 0.4, 0.35
SCENE_DUR = [PRE + d + POST for d in DUR_AUDIO]
STARTS = np.cumsum([0] + SCENE_DUR[:-1]).tolist()
TOTAL = sum(SCENE_DUR)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


# ---------- static backgrounds ----------
def make_bg(top, bottom, hill, grass, path):
    img = Image.new("RGB", (W, H))
    arr = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        arr[y, :] = mix(top, bottom, y / H)
    img = Image.fromarray(arr)
    big = img.resize((W * SS, H * SS))
    d = ImageDraw.Draw(big)
    s = SS
    d.ellipse([-300 * s, 1050 * s, 700 * s, 1700 * s], fill=hill)
    d.ellipse([400 * s, 1100 * s, 1500 * s, 1750 * s], fill=hill)
    d.rectangle([0, 1330 * s, W * s, H * s], fill=grass)
    d.polygon([(0, 1430 * s), (W * s, 1380 * s), (W * s, 1470 * s), (0, 1540 * s)], fill=path)
    return big.resize((W, H), Image.LANCZOS)


BG_SUN = make_bg((95, 185, 250), (200, 235, 255), (140, 210, 110), (115, 195, 85), (235, 205, 150))
BG_RAIN = make_bg((80, 92, 118), (150, 160, 180), (95, 150, 95), (85, 145, 75), (175, 155, 125))


def sprite(w, h, fn):
    """Draw with supersampling into an RGBA sprite."""
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), SS)
    return im.resize((w, h), Image.LANCZOS)


def cloud_fn(color):
    def f(d, s):
        for (x, y, r) in [(90, 110, 70), (170, 80, 90), (260, 105, 75), (330, 125, 55), (200, 135, 70)]:
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=color)
    return f


CLOUD_W = sprite(400, 220, cloud_fn((255, 255, 255, 235)))
CLOUD_G = sprite(400, 220, cloud_fn((120, 128, 145, 245)))


def sun_fn(d, s):
    c = 150
    for k in range(12):
        a = k * math.pi / 6
        d.line([(c + math.cos(a) * 95) * s, (c + math.sin(a) * 95) * s,
                (c + math.cos(a) * 140) * s, (c + math.sin(a) * 140) * s], fill=(255, 210, 60, 255), width=14 * s)
    d.ellipse([(c - 80) * s, (c - 80) * s, (c + 80) * s, (c + 80) * s], fill=(255, 220, 70, 255))
    d.ellipse([(c - 30) * s, (c - 15) * s, (c - 15) * s, c * s], fill=(90, 60, 30, 255))
    d.ellipse([(c + 15) * s, (c - 15) * s, (c + 30) * s, c * s], fill=(90, 60, 30, 255))
    d.arc([(c - 35) * s, (c - 20) * s, (c + 35) * s, (c + 40) * s], 20, 160, fill=(90, 60, 30, 255), width=7 * s)


SUN = sprite(300, 300, sun_fn)


def rainbow_fn(d, s):
    cols = [(240, 70, 70), (250, 150, 50), (250, 225, 60), (90, 200, 90), (70, 150, 240), (140, 90, 220)]
    for i, c in enumerate(cols):
        r = 520 - i * 34
        d.arc([(560 - r) * s, (620 - r) * s, (560 + r) * s, (620 + r) * s], 180, 360, fill=c + (200,), width=36 * s)


RAINBOW = sprite(1120, 700, rainbow_fn)


def tree_fn(d, s):
    d.rectangle([170 * s, 330 * s, 230 * s, 640 * s], fill=(120, 80, 45, 255))
    for (x, y, r) in [(200, 200, 150), (100, 280, 110), (300, 280, 110), (200, 330, 120)]:
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(60, 150, 70, 255))
    for (x, y) in [(150, 180), (250, 260), (120, 320), (290, 200)]:
        d.ellipse([(x - 14) * s, (y - 14) * s, (x + 14) * s, (y + 14) * s], fill=(230, 70, 70, 255))


TREE = sprite(400, 640, tree_fn)  # base center at (200, 640)


def house_fn(d, s):
    d.rectangle([40 * s, 200 * s, 360 * s, 440 * s], fill=(250, 225, 180, 255))
    d.polygon([(10 * s, 210 * s), (200 * s, 40 * s), (390 * s, 210 * s)], fill=(210, 80, 70, 255))
    d.rectangle([160 * s, 300 * s, 240 * s, 440 * s], fill=(140, 90, 50, 255))
    d.rectangle([70 * s, 260 * s, 140 * s, 330 * s], fill=(150, 210, 250, 255))
    d.rectangle([260 * s, 260 * s, 330 * s, 330 * s], fill=(150, 210, 250, 255))


HOUSE = sprite(400, 440, house_fn)


# ---------- characters ----------
SKIN = (205, 150, 105, 255)
DARK = (50, 35, 30, 255)


def kid(kind, face="happy", phase=0.0, walking=False, arm_up=False, wave=0.0):
    """Sprite 400x640, feet centre at (200, 620)."""
    swing = math.sin(phase) * 0.45 if walking else 0.0

    def f(d, s):
        def P(x, y):
            return (x * s, y * s)
        shirt = (230, 60, 60, 255) if kind == "bimo" else (245, 120, 180, 255)
        # legs
        for side, sgn in ((170, 1), (230, -1)):
            a = swing * sgn
            hx, hy = side, 460
            fx, fy = hx + math.sin(a) * 130, hy + math.cos(a) * 130
            leg = (60, 90, 170, 255) if kind == "bimo" else SKIN
            d.line([P(hx, hy), P(fx, fy)], fill=leg, width=36 * s)
            d.ellipse([P(fx - 30, fy - 16), P(fx + 34, fy + 18)], fill=(250, 250, 250, 255) if kind == "bimo" else (230, 60, 110, 255))
        # body
        if kind == "bimo":
            d.rounded_rectangle([P(110, 290), P(290, 470)], radius=40 * s, fill=shirt)
            d.rounded_rectangle([P(115, 420), P(285, 490)], radius=20 * s, fill=(60, 90, 170, 255))
            d.rounded_rectangle([P(70, 300), P(125, 440)], radius=20 * s, fill=(60, 140, 200, 255))  # backpack
        else:
            d.polygon([P(140, 290), P(260, 290), P(310, 480), P(90, 480)], fill=shirt)
            d.ellipse([P(185, 340), P(215, 370)], fill=(255, 255, 255, 255))
        # arms
        d.line([P(125, 320), P(90 - swing * 60, 440)], fill=SKIN, width=30 * s)
        if arm_up:
            d.line([P(275, 320), P(310, 250)], fill=SKIN, width=30 * s)
            d.ellipse([P(292, 232), P(328, 268)], fill=SKIN)
        elif wave > 0:
            ang = math.sin(wave) * 0.5
            hx, hy = 300 + math.sin(ang) * 90, 210 + math.cos(ang) * 10
            d.line([P(275, 320), P(hx, hy)], fill=SKIN, width=30 * s)
            d.ellipse([P(hx - 20, hy - 20), P(hx + 20, hy + 20)], fill=SKIN)
        else:
            d.line([P(275, 320), P(310 + swing * 60, 440)], fill=SKIN, width=30 * s)
        # head
        d.ellipse([P(90, 80), P(310, 300)], fill=SKIN)
        if kind == "bimo":
            d.chord([P(85, 70), P(315, 250)], 180, 360, fill=DARK)
            d.ellipse([P(150, 60), P(230, 120)], fill=DARK)
        else:
            d.chord([P(85, 70), P(315, 260)], 180, 360, fill=DARK)
            d.ellipse([P(40, 140), P(110, 230)], fill=DARK)
            d.ellipse([P(290, 140), P(360, 230)], fill=DARK)
            d.polygon([P(250, 90), P(300, 60), P(300, 120)], fill=(240, 80, 140, 255))
            d.polygon([P(250, 90), P(200, 60), P(200, 120)], fill=(240, 80, 140, 255))
        # face
        for ex in (160, 240):
            d.ellipse([P(ex - 16, 175), P(ex + 16, 211)], fill=DARK)
            d.ellipse([P(ex - 7, 180), P(ex + 3, 192)], fill=(255, 255, 255, 255))
        d.ellipse([P(115, 215), P(150, 240)], fill=(240, 120, 120, 170))
        d.ellipse([P(250, 215), P(285, 240)], fill=(240, 120, 120, 170))
        if face == "happy":
            d.arc([P(160, 200), P(240, 260)], 20, 160, fill=DARK, width=8 * s)
        elif face == "sad":
            d.arc([P(170, 240), P(230, 280)], 200, 340, fill=DARK, width=8 * s)
            d.ellipse([P(250, 205), P(266, 230)], fill=(110, 180, 250, 255))  # tear
        else:  # surprised
            d.ellipse([P(185, 235), P(215, 270)], fill=DARK)
    return sprite(400, 640, f)


def umbrella(openness):
    """Sprite 600x520; handle bottom at (300, 500)."""
    def f(d, s):
        def P(x, y):
            return (x * s, y * s)
        top = 260
        d.line([P(300, 80), P(300, 490)], fill=(90, 70, 50, 255), width=12 * s)
        d.arc([P(270, 460), P(310, 510)], 0, 180, fill=(90, 70, 50, 255), width=12 * s)
        if openness < 0.05:
            d.polygon([P(285, top + 120), P(315, top + 120), P(300, 90)], fill=(250, 205, 40, 255))
            return
        r = lerp(40, 280, openness)
        hgt = lerp(170, 190, openness)
        d.pieslice([P(300 - r, top - hgt), P(300 + r, top + hgt)], 180, 360, fill=(250, 205, 40, 255))
        n = 5
        for i in range(n):
            x0 = 300 - r + 2 * r * i / n
            x1 = 300 - r + 2 * r * (i + 1) / n
            d.chord([P(x0, top - 30), P(x1, top + 30)], 0, 180, fill=(250, 205, 40, 255))
        for i in range(1, n):
            x = 300 - r + 2 * r * i / n
            d.line([P(300, top - hgt), P(x, top)], fill=(225, 170, 30, 255), width=4 * s)
        d.ellipse([P(290, top - hgt - 18), P(310, top - hgt + 2)], fill=(90, 70, 50, 255))
    return sprite(600, 520, f)


def paste(frame, spr, x, y):
    frame.alpha_composite(spr, (int(x), int(y)))


def put_kid(frame, spr, fx, fy=GROUND):
    paste(frame, spr, fx - 200, fy - 620)


def put_umbrella(frame, spr, bimo_x, fy=GROUND):
    hx, hy = bimo_x + 110, fy - 360  # Bimo's raised hand
    paste(frame, spr, hx - 300, hy - 500)


# ---------- rain ----------
rng = random.Random(7)
DROPS = [(rng.uniform(-100, W + 100), rng.uniform(0, H), rng.uniform(1300, 1800)) for _ in range(260)]


def draw_rain(d, t, amount):
    n = int(len(DROPS) * amount)
    for (x0, y0, v) in DROPS[:n]:
        y = (y0 + v * t) % (H + 100) - 100
        x = x0 - (y - y0) * 0.12
        d.line([(x, y), (x - 6, y + 46)], fill=(215, 230, 255), width=4)


# ---------- text ----------
def rounded_box(d, box, fill, r=40):
    d.rounded_rectangle(box, radius=r, fill=fill)


def header(frame):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rounded_box(d, [140, 90, 940, 290], (255, 214, 60, 235), 60)
    d.text((W / 2, 160), "Petualangan Bimo", font=F_T1, fill=(120, 50, 20), anchor="mm")
    d.text((W / 2, 238), "Payung Kuning", font=F_T2, fill=(200, 60, 40), anchor="mm")
    frame.alpha_composite(ov)


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


SUB_CACHE = {}


def subtitle(frame, idx, alpha):
    if idx not in SUB_CACHE:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        lines = wrap(LINES[idx], F_SUB, 900)
        lh = 72
        h = lh * len(lines) + 60
        y0 = 1600 - h / 2
        rounded_box(d, [50, y0, W - 50, y0 + h], (255, 255, 255, 225), 36)
        for i, ln in enumerate(lines):
            d.text((W / 2, y0 + 30 + lh * i + lh / 2), ln, font=F_SUB, fill=(40, 40, 70), anchor="mm")
        SUB_CACHE[idx] = ov
    ov = SUB_CACHE[idx]
    if alpha < 1:
        ov = ov.copy()
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(ov)


# ---------- scenes ----------
UMB_CACHE = {}


def umb(o):
    k = round(o, 2)
    if k not in UMB_CACHE:
        UMB_CACHE[k] = umbrella(k)
    return UMB_CACHE[k]


def render(i, t, T):
    """i: scene index, t: seconds into scene, T: global time."""
    p = t / SCENE_DUR[i]
    dark = [0, ease(p / 0.4), 1, 1, 0.7, lerp(0.7, 0, ease(p / 0.35))][i]
    rain = [0, ease((p - 0.2) / 0.3), 1, 1, 0.5, lerp(0.5, 0, ease(p / 0.3))][i]
    frame = Image.blend(BG_SUN, BG_RAIN, dark).convert("RGBA")
    d = ImageDraw.Draw(frame)

    # sun & rainbow
    if dark < 0.95:
        s = SUN.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * (1 - dark))))
        paste(frame, s, 760, 330)
    if i == 5:
        rb = RAINBOW.copy()
        rb.putalpha(rb.getchannel("A").point(lambda v: int(v * ease((p - 0.25) / 0.3))))
        paste(frame, rb, -20, 640)
    # clouds
    cl = CLOUD_G if dark > 0.5 else CLOUD_W
    for k, (cx, cy, sp) in enumerate([(100, 380, 18), (620, 520, 12), (-250, 650, 22)]):
        x = (cx + sp * T) % (W + 500) - 400
        paste(frame, cl, x, cy)
    if dark > 0.3:
        for (cx, cy) in [(-60, 330), (350, 300), (720, 360)]:
            g = CLOUD_G.copy()
            g.putalpha(g.getchannel("A").point(lambda v: int(v * clamp((dark - 0.3) / 0.5))))
            paste(frame, g, cx + math.sin(T * 0.5) * 20, cy)

    bob = lambda ph: -abs(math.sin(ph)) * 10
    if i == 0:
        bx = lerp(-200, 430, ease(p / 0.7))
        walking = p < 0.7
        ph = T * 9
        put_umbrella(frame, umb(0), bx, GROUND + (bob(ph) if walking else 0))
        put_kid(frame, kid("bimo", "happy", ph, walking, arm_up=True), bx, GROUND + (bob(ph) if walking else 0))
    elif i == 1:
        o = ease((p - 0.45) / 0.15)
        face = "surprised" if 0.25 < p < 0.5 else "happy"
        put_umbrella(frame, umb(o), 430)
        put_kid(frame, kid("bimo", face, arm_up=True), 430)
    elif i == 2:
        paste(frame, TREE, 820 - 200, GROUND - 40 - 640)
        put_kid(frame, kid("sari", "sad"), 830, GROUND - 20)
        put_umbrella(frame, umb(1), 260)
        put_kid(frame, kid("bimo", "surprised" if p < 0.35 else "happy", arm_up=True), 260)
    elif i == 3:
        paste(frame, TREE, 820 - 200, GROUND - 40 - 640)
        bx = lerp(260, 580, ease(p / 0.55))
        walking = p < 0.55
        ph = T * 9
        sari_face = "happy" if p > 0.6 else "sad"
        put_kid(frame, kid("sari", sari_face, wave=T * 6 if p > 0.65 else 0), 830, GROUND - 20)
        put_umbrella(frame, umb(1), bx, GROUND + (bob(ph) if walking else 0))
        put_kid(frame, kid("bimo", "happy", ph, walking, arm_up=True), bx, GROUND + (bob(ph) if walking else 0))
    elif i == 4:
        tx = lerp(900, -500, p)
        paste(frame, TREE, tx - 200, GROUND - 40 - 640)
        ph = T * 9
        y = GROUND + bob(ph)
        put_kid(frame, kid("sari", "happy", ph + 1.5, True), 680, GROUND + bob(ph + 1.5))
        put_umbrella(frame, umb(1), 420, y)
        put_kid(frame, kid("bimo", "happy", ph, True, arm_up=True), 420, y)
        for k in range(4):
            q = (T * 0.5 + k * 0.25) % 1
            nd = ImageDraw.Draw(frame)
            nd.text((300 + k * 150 + math.sin(q * 6 + k) * 30, 1000 - q * 450), "♪", font=F_NOTE,
                    fill=(255, 255, 255, int(255 * (1 - q))))
    elif i == 5:
        paste(frame, HOUSE, 620, GROUND - 60 - 440)
        jump = -abs(math.sin(T * 5)) * 40 * ease((p - 0.3) / 0.2)
        o = 1 - ease(p / 0.3)
        if o > 0.05:
            put_umbrella(frame, umb(o), 300, GROUND + jump)
        put_kid(frame, kid("sari", "happy", wave=T * 6), 560, GROUND + jump)
        put_kid(frame, kid("bimo", "happy", arm_up=o > 0.05, wave=T * 6 if o <= 0.05 else 0), 300, GROUND + jump)
        a = ease((p - 0.4) / 0.2)
        if a > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            sc = 1 + 0.04 * math.sin(T * 4)
            rounded_box(od, [90, 380, 990, 560], (255, 255, 255, int(220 * a)), 50)
            od.text((W / 2, 470), "Berbagi itu indah! ♥", font=F_BIG.font_variant(size=int(80 * sc)),
                    fill=(230, 60, 100, int(255 * a)), anchor="mm")
            frame.alpha_composite(ov)

    if rain > 0:
        draw_rain(ImageDraw.Draw(frame), T, rain)
    header(frame)
    sub_a = clamp(t / 0.25) * clamp((SCENE_DUR[i] - t) / 0.25)
    subtitle(frame, i, sub_a)
    # fade in/out of the whole video
    fade = clamp(T / 0.4) * clamp((TOTAL - T) / 0.5)
    out = frame.convert("RGB")
    if fade < 1:
        out = Image.blend(Image.new("RGB", (W, H)), out, fade)
    return out


def music(path):
    sr = 44100
    n = int(TOTAL * sr) + sr
    out = np.zeros(n)
    bpm = 112
    beat = 60 / bpm
    notes = {"C": 261.63, "D": 293.66, "E": 329.63, "G": 392.0, "A": 440.0, "C5": 523.25, "G3": 196.0, "C3": 130.81, "A3": 220.0, "F3": 174.61}
    melody = ["E", "G", "A", "G", "E", "D", "C", "D", "E", "G", "C5", "A", "G", "E", "D", "C"]
    bass = ["C3", "C3", "A3", "A3", "F3", "F3", "G3", "G3"]

    def tone(f, dur, vol):
        tt = np.arange(int(dur * sr)) / sr
        wv = 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1  # triangle
        env = np.minimum(1, tt / 0.02) * np.exp(-tt * 3.0)
        return wv * env * vol
    k = 0
    t = 0.0
    while t < TOTAL + 1:
        i0 = int(t * sr)
        tn = tone(notes[melody[k % len(melody)]], beat * 0.95, 0.5)
        out[i0:i0 + len(tn)] += tn[:max(0, n - i0)]
        if k % 2 == 0:
            bn = tone(notes[bass[(k // 2) % len(bass)]], beat * 1.9, 0.35)
            out[i0:i0 + len(bn)] += bn[:max(0, n - i0)]
        k += 1
        t += beat
    out = out / np.max(np.abs(out)) * 0.8
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    if only == "stills":
        for i in range(len(LINES)):
            for frac in (0.2, 0.8):
                t = SCENE_DUR[i] * frac
                render(i, t, STARTS[i] + t).save(f"/tmp/claude-0/s/161699999246/scratchpad/still_{i+1}_{int(frac*10)}.png")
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
        if f % 150 == 0:
            print(f"frame {f}/{nf}", flush=True)
    ff.stdin.close(); ff.wait()
    # audio: narration placed at each scene start + PRE, music underneath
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
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "bimo_payung_kuning.mp4"])
    print("done")
