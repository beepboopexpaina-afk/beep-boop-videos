import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS = 1080, 1920, 2, 30
DUR = 37.95
AUDIO = "/home/claude/day3/audio/final_vo.mp3"

BGTOP = (26, 32, 72); BGBOT = (35, 44, 98)
CARD = (33, 44, 102); CARDB = (52, 68, 150); LABEL = (138, 152, 214)
ORANGE = (240, 128, 42); ORANGE2 = (255, 178, 110); WHITE = (250, 251, 255); NAVYT = (17, 22, 60)
PILL = (10, 14, 43)
MINT = (203, 238, 201); LAV = (201, 205, 247); PINK = (247, 200, 226); YEL = (251, 236, 160); PEACH = (252, 214, 184); SKY = (170, 205, 255)
GREEN = (84, 205, 130)

FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc = {}
def F(size, bold=True):
    k = (size, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FM, int(size * S))
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def pop(x):
    x = clamp(x)
    if x <= 0: return 0.0
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def mix(a, b, t):
    t = clamp(t); return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def P(v): return v * S

# ---------- audio envelope ----------
def load_env():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", AUDIO, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n = int(16000 / FPS); cnt = len(a) // n
    rms = np.sqrt((a[:cnt * n].reshape(cnt, n) ** 2).mean(axis=1))
    hi = np.percentile(rms, 92) + 1e-6
    e = np.clip(rms / hi, 0, 1)
    return np.convolve(e, [0.25, 0.5, 0.25], mode="same")
ENV = load_env()
def amp(t):
    i = int(t * FPS)
    return float(ENV[i]) if 0 <= i < len(ENV) else 0.0

# ---------- background ----------
def make_bg():
    ys = np.linspace(0, 1, H * S, dtype=np.float32)[:, None, None]
    top = np.array(BGTOP, dtype=np.float32); bot = np.array(BGBOT, dtype=np.float32)
    arr = (top * (1 - ys) + bot * ys) * np.ones((1, W * S, 1), dtype=np.float32)
    yy, xx = np.mgrid[0:H * S:4, 0:W * S:4]
    dist = np.sqrt((xx / S - 540) ** 2 + (yy / S - 1100) ** 2)
    glow = np.clip(1 - dist / 760, 0, 1) ** 2 * 0.55
    glow = np.kron(glow, np.ones((4, 4), dtype=np.float32))[:H * S, :W * S]
    arr = arr + glow[:, :, None] * (np.array((58, 70, 150), dtype=np.float32) - arr) * 0.35
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    for r in (150, 270, 390, 510, 630, 750):
        d.ellipse([P(540 - r), P(1100 - r), P(540 + r), P(1100 + r)], outline=(44, 56, 124), width=int(P(2)))
    return img
BG = make_bg()

# ---------- primitives ----------
def circ(d, cx, cy, r, fill=None, outline=None, w=0):
    d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=fill, outline=outline, width=int(P(w)) if w else 0)
def ell(d, cx, cy, rx, ry, fill=None, outline=None, w=0):
    d.ellipse([P(cx - rx), P(cy - ry), P(cx + rx), P(cy + ry)], fill=fill, outline=outline, width=int(P(w)) if w else 0)
def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, w=0):
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(r), fill=fill, outline=outline, width=int(P(w)) if w else 0)
def tline(d, x0, y0, x1, y1, w, fill):
    d.line([P(x0), P(y0), P(x1), P(y1)], fill=fill, width=max(1, int(P(w))))
    circ(d, x0, y0, w / 2, fill=fill); circ(d, x1, y1, w / 2, fill=fill)
def text(d, x, y, s, size, fill=WHITE, bold=True, anchor="mm"):
    d.text((P(x), P(y)), s, font=F(size, bold), fill=fill, anchor=anchor)
def spaced(d, x, y, s, size, fill, gap=3):
    f = F(size)
    for ch in s:
        d.text((P(x), P(y)), ch, font=f, fill=fill, anchor="lm")
        x += f.getlength(ch) / S + gap
def star4(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.25
        pts.append((P(cx + rr * math.cos(ang)), P(cy + rr * math.sin(ang))))
    d.polygon(pts, fill=fill)

rnd = random.Random(11)
SPK = []
for i in range(26):
    kind = rnd.choice(["star", "star", "dot", "dot", "lav"])
    SPK.append((rnd.uniform(20, 1060), rnd.uniform(20, 1900), kind, rnd.uniform(8, 26), rnd.uniform(0, 6.28), rnd.uniform(0.3, 1.0)))
def sparkles(d, t):
    for x, y, kind, r, ph, sp in SPK:
        yy = y + 14 * math.sin(t * 0.6 * sp + ph)
        k = 0.7 + 0.3 * math.sin(t * 2.0 * sp + ph)
        if kind == "star": star4(d, x, yy, r * k, (214, 112, 48))
        elif kind == "lav": star4(d, x, yy, r * 0.8 * k, (80, 92, 160))
        else: circ(d, x, yy, r * 0.32, fill=(150, 88, 70))

# ---------- robot ----------
GR = (206, 213, 234); BAND = (112, 126, 176); EYE_R = (78, 108, 192); IRIS = (20, 26, 78)
def arm(d, s, h, w):
    tline(d, s[0] + 3, s[1] + 4, h[0] + 3, h[1] + 4, w, GR)
    tline(d, s[0], s[1], h[0], h[1], w, WHITE)
    bx = s[0] + (h[0] - s[0]) * 0.68; by = s[1] + (h[1] - s[1]) * 0.68
    ang = math.atan2(h[1] - s[1], h[0] - s[0]) + math.pi / 2
    tline(d, bx - math.cos(ang) * (w / 2 - 2), by - math.sin(ang) * (w / 2 - 2), bx + math.cos(ang) * (w / 2 - 2), by + math.sin(ang) * (w / 2 - 2), 6, BAND)
    circ(d, h[0] + 3, h[1] + 4, w * 0.64, fill=GR)
    circ(d, h[0], h[1], w * 0.64, fill=WHITE)

def robot(d, t, pose):
    bob = 6 * math.sin(t * 2.2); sway = 3 * math.sin(t * 1.7)
    oy = bob
    # shadow
    ell(d, 535, 1594, 165 - 6 * math.sin(t * 2.2), 16, fill=(19, 24, 62))
    # feet
    for fx in (474, 594):
        ell(d, fx + 3, 1548 + 4 + oy * 0.3, 44, 36, fill=GR)
        ell(d, fx, 1548 + oy * 0.3, 44, 36, fill=WHITE)
    # left arm (viewer left)
    arm(d, (426, 1310 + oy), (390 + 4 * math.sin(t * 2.2), 1452 + oy), 54)
    # body
    rrect(d, 418, 1280 + oy, 666, 1530 + oy, 104, fill=GR)
    rrect(d, 412, 1272 + oy, 660, 1522 + oy, 104, fill=WHITE)
    circ(d, 466, 1323 + oy, 10, fill=ORANGE)
    circ(d, 588, 1328 + oy, 24, fill=ORANGE)
    tline(d, 579, 1339 + oy, 598, 1318 + oy, 4, ORANGE2)
    circ(d, 588, 1368 + oy, 7, fill=ORANGE)
    hx = 535 + sway; hy = 1105 + oy * 1.2
    # right arm
    if pose == "wave":
        wv = math.sin(t * 9)
        arm(d, (642, 1312 + oy), (790 + 22 * wv, 1095 + oy - 8 * abs(wv)), 54)
    else:
        arm(d, (642, 1312 + oy), (708 + 2 * math.sin(t * 2.2), 1182 + oy), 54)
    # antenna
    wig = 4 * math.sin(t * 3.0)
    d.polygon([(P(hx - 19), P(hy - 150)), (P(hx + 19), P(hy - 150)), (P(hx + 8 + wig), P(hy - 205)), (P(hx - 8 + wig), P(hy - 205))], fill=ORANGE)
    circ(d, hx + wig, hy - 235, 29, fill=ORANGE)
    circ(d, hx + wig - 9, hy - 246, 9, fill=ORANGE2)
    # head
    ell(d, hx + 8, hy + 12, 194, 167, fill=GR)
    ell(d, hx, hy, 194, 167, fill=WHITE)
    # eyes
    blink = (t % 3.6) < 0.12
    b = 0.12 if blink else 1.0
    for ex, ey in ((hx - 92, hy + 12), (hx + 88, hy + 7)):
        ell(d, ex, ey, 48, 48 * b, fill=EYE_R, outline=(30, 40, 110), w=3)
        ell(d, ex, ey, 37, 37 * b, fill=IRIS)
        if not blink:
            circ(d, ex + 16, ey - 20, 11, fill=WHITE)
            circ(d, ex - 13, ey + 15, 6, fill=WHITE)
    # mouth
    a = amp(t)
    mx, my = hx - 4, hy + 62
    if a < 0.1 and pose != "wave":
        d.arc([P(mx - 30), P(my - 22), P(mx + 30), P(my + 14)], 25, 155, fill=IRIS, width=int(P(7)))
    else:
        ell(d, mx, my + 4, 16 + 9 * a, 4 + 15 * a, fill=IRIS)

# ---------- cards & chips ----------
def card(d, x0, y0, x1, y1, label, s=1.0):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * s, (y1 - y0) / 2 * s
    rrect(d, cx - hw, cy - hh + 12, cx + hw, cy + hh + 12, 50, fill=(20, 26, 66))
    rrect(d, cx - hw, cy - hh, cx + hw, cy + hh, 50, fill=CARD, outline=CARDB, w=3)
    if s > 0.97 and label:
        spaced(d, x0 + 52, y0 + 62, label, 26, LABEL)

def chip(d, cx, cy, s, color, size=50, sc=1.0, tcol=NAVYT):
    if sc <= 0.03: return 0
    tw = F(size).getlength(s) / S
    w = tw + 56; h = size * 1.95
    rrect(d, cx - w / 2 * sc, cy - h / 2 * sc, cx + w / 2 * sc, cy + h / 2 * sc, 22 * sc, fill=color)
    if sc > 0.8: text(d, cx, cy + 2, s, size, fill=tcol)
    return w

def pill(d, cx, cy, s, size=40, sc=1.0):
    if sc <= 0.03: return
    tw = F(size).getlength(s) / S
    w = tw + 80; h = size * 2.2
    rrect(d, cx - w / 2 * sc, cy - h / 2 * sc, cx + w / 2 * sc, cy + h / 2 * sc, 28 * sc, fill=ORANGE)
    if sc > 0.8: text(d, cx, cy + 1, s, size, fill=NAVYT)

def dial(d, cx, cy, r, ang, glow=0.0, scale=1.0, col=ORANGE):
    r = r * scale
    if r <= 2: return
    circ(d, cx, cy, r + 8, fill=mix(CARDB, col, glow))
    circ(d, cx, cy, r, fill=(44, 58, 130), outline=(120, 135, 200), w=5)
    for k in range(9):
        a = math.radians(-225 + k * 33.75)
        tline(d, cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a), cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a), 4, (120, 135, 200))
    a = math.radians(ang - 90)
    tline(d, cx, cy, cx + (r - 20) * math.cos(a), cy + (r - 20) * math.sin(a), 11, col)
    circ(d, cx, cy, 12, fill=WHITE)

def toggle(d, cx, cy, on):
    rrect(d, cx - 70, cy - 36, cx + 70, cy + 36, 36, fill=ORANGE if on else (92, 106, 168))
    circ(d, cx + (36 if on else -36), cy, 28, fill=WHITE)

# ---------- scenes ----------
CX0, CX1 = 115, 965
def sc_title(d, t):
    for i, (s, col, y) in enumerate((("What is a", WHITE, 330), ("Neural Network?", ORANGE, 450))):
        k = pop((t - 0.1 - i * 0.18) / 0.5)
        if k > 0.02:
            yy = y + (1 - ease((t - 0.1 - i * 0.18) / 0.5)) * 40
            text(d, 540, yy, s, int(100 * min(1, 0.6 + 0.4 * k)), fill=col)

def sc_net(d, t):
    lt = t - 4.25
    k = pop(lt / 0.5)
    cx, cy, hs = 540, 455, 210
    for g in (30, 20, 10):
        rrect(d, cx - hs * k - g, cy - hs * k - g, cx + hs * k + g, cy + hs * k + g, 70, outline=mix(BGBOT, (110, 140, 255), 0.12 + 0.05 * (30 - g) / 10), w=4)
    rrect(d, cx - hs * k, cy - hs * k, cx + hs * k, cy + hs * k, 64, fill=CARD, outline=(122, 150, 255), w=8)
    if k < 0.9: return
    layers = [3, 4, 3]; xs = [cx - 120, cx, cx + 120]
    cols = [MINT, LAV, YEL]
    pos = [[(xs[l], cy + (i - (n - 1) / 2) * 90) for i in range(n)] for l, n in enumerate(layers)]
    for l in range(2):
        for a in pos[l]:
            for b in pos[l + 1]:
                tline(d, a[0], a[1], b[0], b[1], 3, mix(CARD, (130, 150, 235), ease((lt - 0.4 - l * 0.3) / 0.5) * 0.75))
    rr = random.Random(5)
    for kk in range(8):
        l = rr.randrange(2); a = rr.choice(pos[l]); b = rr.choice(pos[l + 1])
        ph = (t * 0.8 + kk * 0.21) % 1.0
        if lt > 1.0: circ(d, a[0] + (b[0] - a[0]) * ph, a[1] + (b[1] - a[1]) * ph, 8, fill=ORANGE)
    for l, ps in enumerate(pos):
        for i, (x, y) in enumerate(ps):
            s = pop((lt - 0.3 - l * 0.3 - i * 0.05) / 0.35)
            circ(d, x, y, 26 * s, fill=cols[l])
    pill(d, 540, 762, "The Engine of AI", 40, pop((lt - 1.0) / 0.4))

def sc_dials(d, t):
    lt = t - 8.55
    card(d, CX0, 228, CX1, 740, "TINY MATH DIALS", pop(lt / 0.4))
    if lt < 0.3: return
    vals = ["0.8", "-0.3", "1.2"]; cols = [ORANGE, GREEN, SKY]
    for i, x in enumerate((290, 540, 790)):
        s = pop((lt - 0.25 - i * 0.15) / 0.4)
        ang = -70 + 140 * (0.5 + 0.5 * math.sin(t * 1.7 + i * 1.4))
        dial(d, x, 460, 86, ang, glow=0.4 + 0.4 * math.sin(t * 3 + i), scale=s, col=cols[i])
        if s > 0.8: text(d, x, 610, vals[i], 46, fill=cols[i])
    if lt > 1.2: text(d, 540, 690, "each dial is just a number", 30, fill=LABEL, bold=False)

def sc_switch(d, t):
    lt = t - 11.6
    card(d, CX0, 228, CX1, 795, "THE INPUT", pop(lt / 0.4))
    if lt < 0.3: return
    words = [("The", MINT, 260), ("cat", LAV, 540), ("sat", PINK, 820)]
    for i, (w, c, x) in enumerate(words):
        hl = 13.4 < t < 16.0 and i == 1
        chip(d, x, 410, w, ORANGE if hl else c, 50, pop((lt - 0.2 - i * 0.12) / 0.35))
    tline(d, 165, 520, 915, 520, 3, CARDB)
    if lt > 0.7:
        spaced(d, 167, 575, "SWITCHES", 26, LABEL)
    for i in range(4):
        x = 245 + 190 * i
        on = ((i == 1 and t > 13.9) or (i == 2 and t > 15.0) or (i == 3 and t > 16.3) or (i == 0 and t > 13.0))
        s = pop((lt - 0.8 - i * 0.12) / 0.35)
        if s > 0.1: toggle(d, x, 680, on)

def sc_signal(d, t):
    lt = t - 17.15
    card(d, CX0, 228, CX1, 740, "SIGNAL", pop(lt / 0.4))
    if lt < 0.3: return
    xs = [200 + 170 * i for i in range(5)]; y = 520
    widths = [18, 5, 16, 4]
    for i in range(4):
        prog = ease((lt - 0.2 - i * 0.15) / 0.4)
        if prog > 0:
            tline(d, xs[i], y, xs[i] + (xs[i + 1] - xs[i]) * prog, y, widths[i], ORANGE if widths[i] > 10 else (112, 126, 190))
    p = clamp((lt - 0.7) / 3.8) * 4.0
    cols = [MINT, LAV, PINK, YEL, PEACH]
    for i in range(5):
        s = pop((lt - 0.1 - i * 0.1) / 0.35)
        g = clamp(1 - abs(p - i) / 0.7)
        circ(d, xs[i], y, 40 * s + 6 * g, fill=mix(cols[i], ORANGE2, g * 0.6))
    if lt > 0.7 and p < 4.0:
        seg = int(min(p, 3.999)); fr = p - seg
        circ(d, xs[seg] + (xs[seg + 1] - xs[seg]) * fr, y, 15, fill=WHITE)
        circ(d, xs[seg] + (xs[seg + 1] - xs[seg]) * fr, y, 9, fill=ORANGE)
    if t > 17.9:
        for i, (lab, c) in enumerate((("strong", ORANGE2), ("weak", LABEL), ("strong", ORANGE2), ("weak", LABEL))):
            text(d, (xs[i] + xs[i + 1]) / 2, 410, lab, 32, fill=c)
    if lt > 1.2: text(d, 540, 660, "a signal passes forward", 34, fill=LABEL, bold=False)

def sc_layers(d, t):
    lt = t - 22.25
    card(d, CX0, 228, CX1, 795, "LAYERS", pop(lt / 0.4))
    if lt < 0.3: return
    rows = [("MEANING", 400, 24.6, 27.7), ("WORDS", 540, 23.7, 27.1), ("LETTERS", 680, 22.8, 26.5)]
    content = {"LETTERS": [("a", MINT), ("b", LAV), ("c", PINK), ("d", YEL)],
               "WORDS": [("the", MINT), ("cat", LAV), ("sat", PINK)],
               "MEANING": [("cat = animal", PEACH)]}
    for name, y, ta, tb in rows:
        s = pop((t - ta) / 0.45)
        if s < 0.05: continue
        hw = 375 * s
        rrect(d, 540 - hw, y - 55, 540 + hw, y + 55, 30, fill=(45, 59, 132))
        if s < 0.9: continue
        if t < tb:
            for k in range(7): circ(d, 380 + 70 * k, y, 11, fill=(80, 94, 160))
        spaced(d, 200, y, name, 20, LABEL, gap=2)
        if t >= tb:
            items = content[name]
            x = 520 if name != "MEANING" else 640
            gap = 24; xx = []
            widths = [F(44).getlength(s_) / S + 56 for s_, _ in items]
            tot = sum(widths) + gap * (len(items) - 1); cur = 640 - tot / 2 + 40
            for (s_, c), w in zip(items, widths):
                chip(d, cur + w / 2, y, s_, c, 44, pop((t - tb - 0.1 * len(xx)) / 0.3)); xx.append(1); cur += w + gap

def sc_train(d, t):
    lt = t - 28.4
    card(d, CX0, 228, CX1, 795, "TRAINING", pop(lt / 0.4))
    if lt < 0.3: return
    err = 1 - ease(lt / 4.6)
    for i, x in enumerate((290, 540, 790)):
        s = pop((lt - 0.2 - i * 0.12) / 0.4)
        wob = 40 * err * math.sin(t * 5 + i * 2)
        ang = -45 + 90 * (0.2 + 0.6 * (i / 2.0)) + wob
        dial(d, x, 420, 70, ang, glow=0.5 + 0.4 * math.sin(t * 6 + i), scale=s)
    spaced(d, 167, 560, "ANSWER", 26, LABEL)
    bx0, bx1, by = 165, 915, 650
    rrect(d, bx0, by - 26, bx1, by + 26, 26, fill=(45, 59, 132))
    target = 0.82
    v = clamp(target - 0.6 * err + 0.05 * err * math.sin(t * 7), 0.03, 1)
    done = t > 33.0
    rrect(d, bx0 + 4, by - 22, bx0 + 4 + (bx1 - bx0 - 8) * v, by + 22, 22, fill=GREEN if done else ORANGE)
    tx = bx0 + (bx1 - bx0) * target
    tline(d, tx, by - 44, tx, by + 44, 6, WHITE)
    if done:
        chip(d, 800, 560, "Right!", GREEN, 32, pop((t - 33.0) / 0.35), tcol=NAVYT)

def sc_outro(d, t):
    lt = t - 34.35
    for i, (s, col, y) in enumerate((("Simple AI", WHITE, 330), ("Explainers", ORANGE, 450))):
        k = pop((lt - i * 0.18) / 0.5)
        if k > 0.02:
            yy = y + (1 - ease((lt - i * 0.18) / 0.5)) * 40
            text(d, 540, yy, s, int(100 * min(1, 0.6 + 0.4 * k)), fill=col)

SCENES = [(0.0, 4.2, sc_title), (4.2, 8.5, sc_net), (8.5, 11.55, sc_dials), (11.55, 17.0, sc_switch),
          (17.0, 22.1, sc_signal), (22.1, 28.4, sc_layers), (28.4, 34.3, sc_train), (34.3, 99, sc_outro)]

# ---------- captions (word by word) ----------
CHUNKS = [
    [(0.00, 2.84, "AI is just *math* wired like a *brain.*")],
    [(3.20, 3.74, "*Here's* how.")],
    [(4.25, 8.19, "A *neural network* is the engine inside almost every AI you use.")],
    [(8.60, 11.21, "It's a huge web of *tiny math dials.*")],
    [(11.65, 13.03, "Picture a row of *switches.*")],
    [(13.37, 15.66, "Each one looks at a *tiny piece* of the input,"), (15.87, 16.72, "like one word.")],
    [(17.18, 19.24, "Each switch passes a *signal* forward,")],
    [(19.44, 21.84, "*stronger* or *weaker* depending on its dial.")],
    [(22.27, 24.15, "Stack millions of these in *layers,*"), (24.15, 25.81, "and patterns start to appear:")],
    [(26.28, 28.22, "first *letters,* then *words,* then *meaning.*")],
    [(28.43, 29.15, "*Training*"), (29.67, 31.70, "just means nudging every *dial*")],
    [(31.70, 33.83, "until the final *answer* comes out *right.*")],
    [(34.35, 35.326, "Follow for more"), (35.476, 36.03, "*AI,*"), (36.32, 37.44, "*explained simply.*")],
]
CAP = []
for ch in CHUNKS:
    words = []
    for t0, t1, txt in ch:
        toks = txt.split()
        lens = [len(w.replace("*", "")) + 1 for w in toks]
        tot = sum(lens); cur = t0
        # keep highlight state across tokens (e.g. "*neural network*")
        hl = False
        for w, ln in zip(toks, lens):
            dur = (t1 - t0) * ln / tot
            starts = w.startswith("*"); ends = w.endswith("*")
            hl_now = hl or starts
            if starts and not ends: hl = True
            elif ends and not starts: hl = False
            words.append((w.replace("*", ""), cur, hl_now))
            cur += dur
    CAP.append(words)
CAP_WIN = []
for i, words in enumerate(CAP):
    s = words[0][1] - 0.05
    e = (CAP[i + 1][0][1] - 0.04) if i + 1 < len(CAP) else DUR
    e = min(e, words[-1][1] + 1.2) if i + 1 < len(CAP) else DUR
    CAP_WIN.append((s, e))

def caption(d, t):
    for words, (s, e) in zip(CAP, CAP_WIN):
        if not (s <= t < e): continue
        f = F(60)
        sp = f.getlength(" ") / S
        lines = []; cur = []; cw = 0
        for w, ts, hl in words:
            ww = f.getlength(w) / S
            if cur and cw + sp + ww > 860:
                lines.append(cur); cur = []; cw = 0
            cur.append((w, ww, ts, hl)); cw += (sp if len(cur) > 1 else 0) + ww
        lines.append(cur)
        widths = [sum(x[1] for x in ln) + sp * (len(ln) - 1) for ln in lines]
        pw = max(widths) + 100
        lh = 78
        ph = lh * len(lines) + 46
        top = 1602
        k = ease((t - s) / 0.15)
        rrect(d, 540 - pw / 2, top, 540 + pw / 2, top + ph, 42, fill=PILL)
        for li, ln in enumerate(lines):
            x = 540 - widths[li] / 2
            y = top + 23 + lh * li + lh / 2
            for w, ww, ts, hl in ln:
                a = clamp((t - ts) / 0.14)
                if a > 0:
                    col = mix(PILL, ORANGE if hl else WHITE, a)
                    d.text((P(x), P(y)), w, font=f, fill=col, anchor="lm")
                x += ww + sp
        return

# ---------- frame ----------
def frame(i):
    t = i / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    sparkles(d, t)
    for s0, s1, fn in SCENES:
        if s0 <= t < s1:
            fn(d, t); break
    pose = "wave" if (t < 4.2 or t > 34.3) else "think"
    robot(d, t, pose)
    caption(d, t)
    return img.resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in [float(x) for x in sys.argv[2:]]:
            frame(int(tt * FPS)).save(f"/home/claude/day3/build/s2_{tt:05.2f}.png")
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
