import sys, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import engine as E
from engine import *
import cairocffi as cairo

def ctext(c, s, x, y, size, color, bold=True, a=1.0):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xb, yb, w, h, _, _ = c.text_extents(s)
    c.set_source_rgba(*col(color, a)); c.move_to(x - w / 2 - xb, y - yb - h / 2); c.show_text(s)

def chip(c, x, y, w, h, label, fill=WHITE, tc=NAVY, size=44, a=1.0):
    shadow(c, x, y + h / 2 + 8, w * .45, 12, .25 * a)
    c.set_source_rgba(*col(fill, a)); rr(c, x - w / 2, y - h / 2, w, h, h / 2.6); c.fill()
    ctext(c, label, x, y, size, tc, True, a)

def card(c, cx, cy, w, h, fill=WHITE, r=40):
    shadow(c, cx, cy + h / 2 + 10, w * .45, 16, .28)
    c.set_source_rgba(*col(fill)); rr(c, cx - w / 2, cy - h / 2, w, h, r); c.fill()

def bolt(c, cx, cy, s, fill=ORANGE, a=1.0):
    pts = [(0, -1), (-.55, .12), (-.06, .12), (-.28, 1), (.55, -.2), (.06, -.2)]
    c.set_source_rgba(*col(fill, a)); c.move_to(cx + pts[0][0] * s, cy + pts[0][1] * s)
    for x, y in pts[1:]: c.line_to(cx + x * s, cy + y * s)
    c.close_path(); c.fill()

def heat(c, cx, y0, t, u, color=ORANGE_L, n=3, spread=70, h=150, a=1.0):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * spread
        pts = []
        for k in range(14):
            f = k / 13
            pts.append((x + 16 * math.sin(f * 6 + t * 5 + i * 1.3), y0 - h * f))
        pline(c, pts, color, 10, a * clamp(u * 2))

def thermo(c, cx, cy, level, h=330, a=1.0):
    shadow(c, cx, cy + h / 2 + 40, 60, 10, .25 * a)
    c.set_source_rgba(*col(WHITE, a)); rr(c, cx - 28, cy - h / 2, 56, h, 28); c.fill()
    circle(c, cx, cy + h / 2 + 6, 52, WHITE, a)
    circle(c, cx, cy + h / 2 + 6, 36, ORANGE, a)
    fh = (h - 30) * clamp(level)
    c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - 14, cy + h / 2 - fh, 28, fh + 10, 14); c.fill()

def chipdraw(c, cx, cy, s, body=NAVY, glow=0.0, label="AI"):
    for i in range(5):
        for sx in (-1, 1):
            pass
    for i in range(5):
        o = -s * .36 + i * s * .18
        pline(c, [(cx + o, cy - s / 2 - 22), (cx + o, cy - s / 2 + 6)], LAV, 9)
        pline(c, [(cx + o, cy + s / 2 - 6), (cx + o, cy + s / 2 + 22)], LAV, 9)
        pline(c, [(cx - s / 2 - 22, cy + o), (cx - s / 2 + 6, cy + o)], LAV, 9)
        pline(c, [(cx + s / 2 - 6, cy + o), (cx + s / 2 + 22, cy + o)], LAV, 9)
    c.set_source_rgba(*col(body)); rr(c, cx - s / 2, cy - s / 2, s, s, s * .14); c.fill()
    if glow > 0:
        c.set_source_rgba(*col(ORANGE, .85 * glow)); rr(c, cx - s / 2, cy - s / 2, s, s, s * .14); c.fill()
    ctext(c, label, cx, cy, s * .38, WHITE, True)

def server(c, cx, cy, w, h, t=0, lit=1.0):
    shadow(c, cx, cy + h / 2 + 10, w * .5, 14, .28)
    for i in range(3):
        y = cy - h / 2 + i * (h / 3)
        c.set_source_rgba(*col(NAVY)); rr(c, cx - w / 2, y + 4, w, h / 3 - 10, 18); c.fill()
        for k in range(3):
            on = (int(t * 4) + i + k) % 3 != 0
            circle(c, cx - w / 2 + 34 + k * 30, y + h / 6 - 1, 8, ORANGE if on else (70, 82, 140), lit)
        pline(c, [(cx + w * .1, y + h / 6 - 1), (cx + w / 2 - 28, y + h / 6 - 1)], (70, 82, 140), 8)

# 0: every AI answer costs electricity
def hero0(c, u, t):
    def f():
        card(c, 540, 840, 640, 380)
        chip(c, 540, 740, 420, 90, "AI answer", LAV, NAVY, 44)
    popgroup(c, 540, 840, u, -.1, f, rot=-.04)
    q = clamp((u - .6) / .5)
    if q > 0:
        circle(c, 540, 930, 100 * back(q), ORANGE)
        bolt(c, 540, 930, 72 * back(q), WHITE)
    ctext(c, "real electricity", 540, 1030, 44, WHITE, True, clamp((u - 1.3) / .4))

# 1: your phone sends it to a giant data center
def hero1(c, u, t):
    popgroup(c, 250, 850, u, -.1, lambda: phone(c, 250, 850, 210, 390, bars=3))
    popgroup(c, 810, 850, u, .15, lambda: server(c, 810, 850, 300, 380, t))
    ctext(c, "data center", 810, 1060, 40, WHITE, True, clamp((u - .8) / .4))
    for k in range(4):
        f = ((u * .9 - .5) + k * .25) % 1.0 if u > .5 else -1
        if f >= 0:
            packet(c, 400 + 260 * f, 830, 34, ORANGE_L if k % 2 else WHITE, clamp(1 - abs(f - .5) * 1.4 + .3))

# 2: thousands of chips, billions of tiny calculations
def hero2(c, u, t):
    labs = ["2+3", "7×4", "9−1", "6×6", "8+5", "3×9", "4+4", "5×7", "1+9", "2×8", "6+7", "9×3"]
    k = 0
    for j in range(4):
        for i in range(3):
            q = clamp((u - .1 - k * .07) / .35)
            k += 1
            if q <= 0: continue
            x = 540 + (i - 1) * 300; y = 700 + j * 120
            chip(c, x, y + 14 * (1 - eo(q)), 260, 96, labs[k - 1], ORANGE if (i + j) % 2 else BLUE, WHITE, 44, clamp(q * 2))

# 3: math turns electricity into heat
def hero3(c, u, t):
    g = clamp((u - .3) / 1.0)
    popgroup(c, 540, 880, u, -.1, lambda: chipdraw(c, 540, 880, 250, NAVY, g, "AI"))
    heat(c, 540, 700, t, clamp((u - .5) / .4), WHITE, 4, 70, 190)
    bolt(c, 250, 880, 70, WHITE, clamp(u * 2) * (1 - g))

# 4: AI on your phone, chip heats up too
def hero4(c, u, t):
    g = clamp((u - .4) / 1.4)
    popgroup(c, 420, 860, u, -.1, lambda: phone(c, 420, 850, 280, 450, bars=3, glow=g * 3))
    c.save(); 
    c.restore()
    heat(c, 420, 600, t, g, ORANGE, 3, 80, 70, 1)
    q = clamp((u - .3) / .4)
    if q > 0: thermo(c, 800, 820, .15 + .8 * g, 330, clamp(q * 2))

# 5: a hot phone slows itself down
def hero5(c, u, t):
    cx, cy, R = 540, 900, 270
    def f():
        card(c, 540, 860, 760, 470)
    popgroup(c, 540, 860, u, -.1, f)
    if u > .2:
        for i in range(3):
            col_ = [(60, 180, 110), ORANGE_L, ORANGE][i]
            c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_source_rgba(*col(col_))
            c.new_sub_path(); c.arc(cx, cy, R - 40, math.pi + i * math.pi / 3, math.pi + (i + 1) * math.pi / 3); c.stroke()
        # needle goes from fast (right) to slow (left)
        p = eo(clamp((u - .6) / 1.0))
        ang = -.1 * math.pi - p * .75 * math.pi
        ang = -.12 * math.pi - p * .76 * math.pi
        pline(c, [(cx, cy), (cx + (R - 70) * math.cos(ang), cy + (R - 70) * math.sin(ang))], NAVY, 14)
        circle(c, cx, cy, 26, NAVY)
        ctext(c, "slower", cx, cy + 110, 52, ORANGE, True, clamp((u - 1.4) / .4))

# 6: AI feels like magic but runs on real power
def hero6(c, u, t):
    def f():
        shadow(c, 540, 950, 280, 20, .25)
        c.set_source_rgba(*col(NAVY)); rr(c, 250, 640, 540, 300, 50); c.fill()
        rr(c, 790, 730, 50, 120, 20); c.fill()
        c.set_source_rgba(*col(WHITE)); rr(c, 274, 664, 492, 252, 34); c.fill()
    popgroup(c, 540, 790, u, -.1, f)
    fl = clamp((u - .4) / .8)
    c.set_source_rgba(*col(ORANGE)); rr(c, 290, 680, 460 * fl + 1, 220, 24); c.fill()
    q = clamp((u - .9) / .4)
    if q > 0: bolt(c, 520, 790, 90 * back(q), WHITE)
    ctext(c, "real power", 540, 1010, 46, NAVY, True, clamp((u - 1.3) / .4))

sent = [
    (0.0, 3.28, "Every AI answer costs real electricity.", ["answer", "real", "electricity"]),
    (3.32, 7.28, "When you ask a question, your phone sends it to a giant data center.", ["phone", "giant", "data", "center"]),
    (7.36, 11.68, "Inside, thousands of chips do billions of tiny calculations.", ["thousands", "chips", "billions", "calculations"]),
    (11.76, 14.64, "All that math turns electricity into heat.", ["math", "electricity", "heat"]),
    (14.76, 19.28, "Some AI also runs right on your phone, so your phone's chip heats up too.", ["AI", "phone", "heats", "up"]),
    (19.36, 22.32, "A hot phone slows itself down to cool off.", ["hot", "slows", "cool"]),
    (22.44, 26.8, "So AI feels like magic, but it runs on real power.", ["magic", "real", "power"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=30.42, dur=31.2, sentences=sent,
    starts=[0.0, 3.29, 7.33, 11.73, 14.73, 19.33, 22.41, 27.2],
    scenes=[
        dict(bg="orange", small="Every AI answer", big="costs electricity", hero=hero0),
        dict(bg="blue", small="Your phone calls", big="a data center", hero=hero1),
        dict(bg="white", small="Thousands of chips", big="billions of sums", hero=hero2),
        dict(bg="blue", small="All that math", big="makes heat", hero=hero3),
        dict(bg="white", small="Your phone's chip", big="heats up too", hero=hero4),
        dict(bg="orange", small="Too hot? It", big="slows down", hero=hero5),
        dict(bg="white", small="AI feels like magic", big="but runs on power", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
