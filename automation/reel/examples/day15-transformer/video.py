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


def doc(c, cx, cy, w, h, fill=WHITE, ink=LAV, a=1.0, tilt=0.0):
    c.save(); c.translate(cx, cy); c.rotate(tilt)
    shadow(c, 0, h / 2 + 8, w * .45, 10, .25 * a)
    c.set_source_rgba(*col(fill, a)); rr(c, -w / 2, -h / 2, w, h, 14); c.fill()
    for i in range(4):
        wd = w * (.62 if i < 3 else .38)
        c.set_source_rgba(*col(ink, a)); rr(c, -w / 2 + w * .16, -h / 2 + h * .18 + i * h * .17, wd, h * .07, 6); c.fill()
    c.restore()

def lens(c, cx, cy, r, a=1.0):
    pline(c, [(cx + r * .72, cy + r * .72), (cx + r * 1.7, cy + r * 1.7)], NAVY, r * .3, a)
    circle(c, cx, cy, r, NAVY, a); circle(c, cx, cy, r * .78, (225, 236, 255), a)

def check(c, cx, cy, s, color=WHITE, a=1.0):
    pline(c, [(cx - s * .5, cy), (cx - s * .1, cy + s * .4), (cx + s * .55, cy - s * .4)], color, s * .22, a)

def aichip(c, cx, cy, s, label="AI", fill=NAVY):
    shadow(c, cx, cy + s / 2 + 8, s * .5, 12, .28)
    c.set_source_rgba(*col(fill)); rr(c, cx - s / 2, cy - s / 2, s, s, s * .16); c.fill()
    ctext(c, label, cx, cy, s * .4, WHITE, True)


def dial(c, cx, cy, r, v, a=1.0):
    # half-circle gauge, blue (cool) to orange (hot), needle at v in 0..1
    import cairocffi as cairo
    steps = 24
    for i in range(steps):
        a0 = math.pi + math.pi * i / steps; a1 = math.pi + math.pi * (i + 1) / steps + .01
        f = i / (steps - 1)
        cc = (int(BLUE[0] + (ORANGE[0] - BLUE[0]) * f), int(BLUE[1] + (ORANGE[1] - BLUE[1]) * f), int(BLUE[2] + (ORANGE[2] - BLUE[2]) * f))
        c.set_source_rgba(*col(cc, a)); c.set_line_width(r * .22)
        c.new_path(); c.arc(cx, cy, r, a0, a1); c.stroke()
    ang = math.pi + math.pi * v
    pline(c, [(cx, cy), (cx + math.cos(ang) * r * .82, cy + math.sin(ang) * r * .82)], NAVY, r * .09, a)
    circle(c, cx, cy, r * .13, NAVY, a)

def wchip(c, x, y, w, label, fill=WHITE, tc=NAVY, size=42, a=1.0, h=88):
    chip(c, x, y, w, h, label, fill, tc, size, a)


def person(c, cx, cy, s, fill=NAVY, a=1.0):
    circle(c, cx, cy - s * .55, s * .38, fill, a)
    c.set_source_rgba(*col(fill, a)); c.new_path(); c.arc(cx, cy + s * .85, s * .75, math.pi, 2 * math.pi); c.close_path(); c.fill()

def heart(c, cx, cy, s, fill=ORANGE, a=1.0):
    c.set_source_rgba(*col(fill, a)); c.new_path()
    c.move_to(cx, cy + s * .9)
    c.curve_to(cx - s * 1.5, cy - s * .1, cx - s * .6, cy - s * 1.1, cx, cy - s * .35)
    c.curve_to(cx + s * .6, cy - s * 1.1, cx + s * 1.5, cy - s * .1, cx, cy + s * .9)
    c.close_path(); c.fill()


def star(c, cx, cy, s, fill=ORANGE, a=1.0, rot=0.0):
    c.set_source_rgba(*col(fill, a)); c.new_path()
    for i in range(10):
        r = s if i % 2 == 0 else s * .45
        ang = -math.pi / 2 + rot + i * math.pi / 5
        (c.move_to if i == 0 else c.line_to)(cx + r * math.cos(ang), cy + r * math.sin(ang))
    c.close_path(); c.fill()

def chefhat(c, cx, cy, s, a=1.0):
    shadow(c, cx, cy + s * 1.0, s * .8, 12, .25 * a)
    for dx, dy, r in [(-.55, -.2, .55), (.55, -.2, .55), (0, -.6, .65)]:
        circle(c, cx + dx * s, cy + dy * s, r * s, WHITE, a)
    c.set_source_rgba(*col(WHITE, a)); rr(c, cx - .85 * s, cy - .2 * s, 1.7 * s, .95 * s, 16); c.fill()
    c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - .85 * s, cy + .55 * s, 1.7 * s, .3 * s, 12); c.fill()

def mapcard(c, u, cy=800, w=860, h=460, fill=WHITE, grid=LAV):
    def f(): card(c, 540, cy, w, h, fill)
    popgroup(c, 540, cy, u, -.1, f)
    x0, y0 = 540 - w / 2 + 50, cy - h / 2 + 50
    for i in range(1, 6):
        pline(c, [(x0 + i * (w - 100) / 6, y0), (x0 + i * (w - 100) / 6, y0 + h - 100)], grid, 4, .8)
    for j in range(1, 4):
        pline(c, [(x0, y0 + j * (h - 100) / 4), (x0 + w - 100, y0 + j * (h - 100) / 4)], grid, 4, .8)

def dotl(c, x, y, label, fill, q=1.0, size=40, r=26, dy=-62):
    if q <= 0: return
    circle(c, x, y, r * back(q), fill, clamp(q * 2))
    ctext(c, label, x, y + dy, size, NAVY, True, clamp(q * 2))

def arrow(c, x0, y0, x1, y1, color=NAVY, w=12, a=1.0):
    pline(c, [(x0, y0), (x1, y1)], color, w, a)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        pline(c, [(x1, y1), (x1 - 36 * math.cos(ang + s * .5), y1 - 36 * math.sin(ang + s * .5))], color, w, a)

def grid_words(c, u, lit=0.0, dx=0):
    ws = ["the", "cat", "sat", "on", "the", "mat"]
    for i, w in enumerate(ws):
        r, k = divmod(i, 3)
        x = 240 + k * 300 + dx; y = 740 + r * 170
        q = clamp((u - i * .08) / .35)
        if q > 0:
            fill = ORANGE if lit > 0 and u > .35 else WHITE
            tc = WHITE if fill == ORANGE else NAVY
            chip(c, x, y + 18 * (1 - eo(q)), 250, 110, w, fill, tc, 50, clamp(q * 2))

# 0: A transformer is the AI design behind chatbots
def hero0(c, u, t):
    q = clamp(u / .45)
    if q > 0: aichip(c, 540, 840, 260 * back(q), "T", NAVY)
    for i, (x, y, w, lb) in enumerate([(230, 660, 300, "Hi!"), (850, 700, 330, "Hello!"), (830, 1000, 360, "Ask me")]):
        q = clamp((u - .3 - i * .15) / .35)
        if q > 0: chip(c, x, y + 20 * (1 - eo(q)), w, 96, lb, WHITE if i != 1 else ORANGE, NAVY if i != 1 else WHITE, 44, clamp(q * 2))

# 1: reads a whole sentence at once
def hero1(c, u, t):
    grid_words(c, u)
    q = clamp((u - .35) / .4)
    if q > 0:
        c.set_source_rgba(*col(NAVY, .16 * clamp(q * 2))); rr(c, 60, 930 - 270 * eo(q) + 135, 960, 12, 6); c.fill()

# 2: which words matter most to each other
def hero2(c, u, t):
    xs = [(220, 740), (540, 660), (860, 740), (220, 930), (540, 1000), (860, 930)]
    ws = ["the", "cat", "sat", "on", "the", "mat"]
    links = [(1, 2, 16), (0, 1, 8), (2, 5, 8), (4, 5, 8), (3, 4, 6)]
    for i, (a, b, wd) in enumerate(links):
        q = clamp((u - .25 - i * .1) / .35)
        if q > 0:
            pline(c, [xs[a], (xs[a][0] + (xs[b][0] - xs[a][0]) * eo(q), xs[a][1] + (xs[b][1] - xs[a][1]) * eo(q))], ORANGE if wd > 10 else NAVY, wd, clamp(q * 2) * (1 if wd > 10 else .6))
    for i, (x, y) in enumerate(xs):
        q = clamp((u - i * .06) / .3)
        if q > 0: chip(c, x, y, 230, 100, ws[i], WHITE, NAVY, 46, clamp(q * 2))

# 3: sat pays attention to cat
def hero3(c, u, t):
    for i, (x, w) in enumerate([(230, 270), (540, 270), (850, 270)]):
        q = clamp((u - i * .08) / .3)
        lb = ["cat", "sat", "mat"][i]
        hi = lb in ("cat", "sat")
        if q > 0: chip(c, x, 900, w, 120, lb, ORANGE if lb == "sat" else (WHITE if lb == "mat" else NAVY), WHITE if lb != "mat" else NAVY, 54, clamp(q * 2))
    q = clamp((u - .35) / .5)
    if q > 0:
        pts = []
        for k in range(21):
            f = k / 20 * eo(q)
            x = 540 + (230 - 540) * f; y = 840 - 230 * math.sin(math.pi * f)
            pts.append((x, y))
        pline(c, pts, ORANGE, 14, clamp(q * 2))
        if q > .9: star(c, 230, 840, 34, ORANGE, 1, t * 2)

# 4: this trick is called attention
def hero4(c, u, t):
    q = clamp(u / .4)
    if q > 0: chip(c, 540, 760, 700, 130, "attention", WHITE, NAVY, 72, clamp(q * 2))
    q = clamp((u - .3) / .5)
    if q > 0: lens(c, 400 + 140 * eo(q), 960, 100 * back(q), clamp(q * 2))
    q = clamp((u - .6) / .35)
    if q > 0: star(c, 760, 960, 70 * back(q), ORANGE, clamp(q * 2), t * 1.5)

# 5: many layers build up meaning
def hero5(c, u, t):
    for i in range(4):
        q = clamp((u - i * .15) / .4)
        if q > 0:
            y = 1020 - i * 120 + 30 * (1 - eo(q))
            card(c, 540, y, 600 - i * 20, 90, WHITE if i % 2 == 0 else (221, 232, 255), 24)
            ctext(c, "layer %d" % (i + 1), 540, y, 40, NAVY, True, clamp(q * 2))
    q = clamp((u - .7) / .3)
    if q > 0: star(c, 540, 560 + 0, 56 * back(q), ORANGE, clamp(q * 2), t * 1.5)

# 6: predicts the next word
def hero6(c, u, t):
    q = clamp(u / .4)
    if q > 0: chip(c, 540, 760, 900, 110, "the cat sat on the", WHITE, NAVY, 50, clamp(q * 2))
    q = clamp((u - .4) / .4)
    if q > 0: chip(c, 540, 930, 300 * back(q), 120, "mat", ORANGE, WHITE, 60, clamp(q * 2))
    q = clamp((u - .3) / .3)
    if q > 0: arrow(c, 540, 830, 540, 860 + 0 * q, NAVY, 10, clamp(q * 2))

# 7: AI that pays attention
def hero7(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        for k in range(3):
            circle(c, 540, 830, (190 + 60 * k + 10 * math.sin(t * 3 + k)) * back(q), WHITE, .22 / (k + 1))
        aichip(c, 540, 830, 240 * back(q), "T", NAVY)
    q = clamp((u - .4) / .4)
    if q > 0: lens(c, 760, 1010, 70 * back(q), clamp(q * 2))

sent = [
    (0.0, 3.39, "A transformer is the AI design behind chatbots.", ["transformer", "AI", "chatbots"]),
    (3.78, 5.70, "It reads a whole sentence at once.", ["reads", "whole", "sentence"]),
    (6.12, 9.10, "Then it works out which words matter most to each other.", ["words", "matter", "most"]),
    (9.65, 14.0, "In \"the cat sat on the mat\", \"sat\" pays attention to \"cat\".", ["cat", "sat", "attention"]),
    (14.46, 16.23, "This trick is called attention.", ["trick", "attention"]),
    (16.61, 18.57, "Many layers of it build up meaning.", ["layers", "meaning"]),
    (18.97, 21.08, "Then the model predicts the next word.", ["predicts", "next", "word"]),
    (21.54, 24.78, "That's a transformer: AI that pays attention.", ["transformer", "AI", "attention"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=28.54, dur=29.4, sentences=sent,
    starts=[0.0, 3.75, 6.09, 9.62, 14.43, 16.58, 18.94, 21.51, 25.2],
    scenes=[
        dict(bg="orange", small="What is a", big="transformer?", hero=hero0),
        dict(bg="white", small="Reads the whole", big="sentence", hero=hero1),
        dict(bg="blue", small="Which words", big="matter most", hero=hero2),
        dict(bg="white", small="Sat looks at", big="cat", hero=hero3),
        dict(bg="orange", small="This trick is", big="attention", hero=hero4),
        dict(bg="blue", small="Many", big="layers", hero=hero5),
        dict(bg="white", small="Predicts the", big="next word", hero=hero6),
        dict(bg="orange", small="AI that pays", big="attention", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
