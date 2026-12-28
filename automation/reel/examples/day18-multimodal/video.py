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

def plug(c, cx, cy, s, fill=NAVY, prong=ORANGE, a=1.0, label=None):
    # upright plug: body centred at (cx, cy), width s; prongs on top, cable below
    shadow(c, cx, cy + s * .42, s * .5, 12, .25 * a)
    pline(c, [(cx, cy + s * .3), (cx, cy + s * .62), (cx + s * .25, cy + s * .8)], fill, s * .1, a)
    for dx in (-.2, .2):
        c.set_source_rgba(*col(prong, a)); rr(c, cx + dx * s - s * .07, cy - s * .62, s * .14, s * .38, s * .04); c.fill()
    c.set_source_rgba(*col(fill, a)); rr(c, cx - s / 2, cy - s * .35, s, s * .7, s * .18); c.fill()
    if label: ctext(c, label, cx, cy, s * .28, WHITE, True, a)

def cal(c, cx, cy, s, a=1.0):
    shadow(c, cx, cy + s * .62, s * .5, 12, .25 * a)
    c.set_source_rgba(*col(WHITE, a)); rr(c, cx - s / 2, cy - s * .55, s, s * 1.1, s * .12); c.fill()
    c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - s / 2, cy - s * .55, s, s * .3, s * .12); c.fill()
    c.rectangle(cx - s / 2, cy - s * .38, s, s * .13); c.fill()
    for r in range(3):
        for k in range(3):
            circle(c, cx - s * .27 + k * s * .27, cy - s * .08 + r * s * .27, s * .07, LAV if (r, k) != (1, 1) else ORANGE, a)

def tinychip(c, cx, cy, s, kind, a=1.0, tile=WHITE):
    # small square tool tile
    shadow(c, cx, cy + s * .56, s * .5, 10, .22 * a)
    c.set_source_rgba(*col(tile, a)); rr(c, cx - s / 2, cy - s / 2, s, s, s * .2); c.fill()
    if kind == "cal":
        c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - s * .3, cy - s * .3, s * .6, s * .16, 8); c.fill()
        for k in range(3): circle(c, cx - s * .18 + k * s * .18, cy + s * .1, s * .045, LAV, a)
    elif kind == "doc":
        doc(c, cx, cy, s * .5, s * .62, WHITE, LAV, a)
    elif kind == "lens":
        lens(c, cx - s * .08, cy - s * .08, s * .17, a)
    elif kind == "bolt":
        bolt(c, cx, cy, s * .3, ORANGE, a)

def wire(c, pts, color, w, u, a=1.0):
    # polyline drawn progressively along its length
    tot = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    goal = tot * clamp(u); out = [pts[0]]; run = 0
    for i in range(len(pts) - 1):
        d = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        if run + d <= goal: out.append(pts[i + 1]); run += d
        else:
            f = (goal - run) / d if d else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
    if len(out) > 1: pline(c, out, color, w, a)


def bubble(c, x, y, w, h, label, fill=WHITE, tc=NAVY, size=40, a=1.0, tail=-1):
    shadow(c, x, y + h / 2 + 8, w * .45, 12, .25 * a)
    c.set_source_rgba(*col(fill, a)); rr(c, x - w / 2, y - h / 2, w, h, h * .38); c.fill()
    tx = x + tail * (w / 2 - 60)
    c.set_source_rgba(*col(fill, a)); c.new_path(); c.move_to(tx - 24, y + h / 2 - 4); c.line_to(tx + tail * 10, y + h / 2 + 36); c.line_to(tx + 24, y + h / 2 - 4); c.close_path(); c.fill()
    ctext(c, label, x, y, size, tc, True, a)

def lines(c, x, y, w, n, a=1.0, ink=LAV, first=None):
    for i in range(n):
        wd = w * (1 if i < n - 1 else .55)
        c.set_source_rgba(*col(first if (i == 0 and first) else ink, a)); rr(c, x, y + i * 46, wd, 22, 11); c.fill()

def tile(c, cx, cy, s, kind, a=1.0, fill=WHITE):
    shadow(c, cx, cy + s * .56, s * .5, 10, .22 * a)
    c.set_source_rgba(*col(fill, a)); rr(c, cx - s / 2, cy - s / 2, s, s, s * .2); c.fill()
    if kind == "eye":
        c.set_source_rgba(*col(NAVY, a)); c.new_path(); c.move_to(cx - s * .33, cy)
        c.curve_to(cx - s * .12, cy - s * .3, cx + s * .12, cy - s * .3, cx + s * .33, cy)
        c.curve_to(cx + s * .12, cy + s * .3, cx - s * .12, cy + s * .3, cx - s * .33, cy); c.fill()
        circle(c, cx, cy, s * .13, WHITE, a); circle(c, cx, cy, s * .07, ORANGE, a)
    elif kind == "sound":
        for i, h in enumerate([.2, .42, .6, .36, .22]):
            c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - s * .3 + i * s * .13, cy - s * h / 2, s * .08, s * h, s * .04); c.fill()
    elif kind == "image":
        c.set_source_rgba(*col(BLUE, a)); c.new_path()
        c.move_to(cx - s * .32, cy + s * .26); c.line_to(cx - s * .08, cy - s * .12); c.line_to(cx + s * .08, cy + s * .08)
        c.line_to(cx + s * .18, cy - s * .04); c.line_to(cx + s * .32, cy + s * .26); c.close_path(); c.fill()
        circle(c, cx + s * .15, cy - s * .2, s * .07, ORANGE, a)
    elif kind == "text":
        ctext(c, "Aa", cx, cy, s * .38, NAVY, True, a)
    elif kind == "doc":
        doc(c, cx, cy, s * .5, s * .62, WHITE, LAV, a)
        for i in range(3):
            c.set_source_rgba(*col(LAV, a)); rr(c, cx - s * .17, cy - s * .2 + i * s * .13, s * (.34 if i < 2 else .2), s * .06, 4); c.fill()

# 0: AI that can see, hear and read
def hero0(c, u, t):
    for i, (x, k) in enumerate([(220, "eye"), (540, "sound"), (860, "doc")]):
        q = clamp((u - i * .18) / .4)
        if q > 0: tile(c, x, 830, 230 * back(q), k, clamp(q * 2))
    for i, (x, lab) in enumerate([(220, "see"), (540, "hear"), (860, "read")]):
        q = clamp((u - .3 - i * .18) / .35)
        if q > 0: chip(c, x, 1010, 210 * back(q), 84, lab, NAVY, WHITE, 40, clamp(q * 2))

# 1: it is called multimodal AI
def hero1(c, u, t):
    q = clamp(u / .45)
    if q > 0: popgroup(c, 540, 800, u, 0, lambda: chip(c, 540, 800, 860, 150, "multimodal AI", NAVY, WHITE, 66))
    for i, colr in enumerate([ORANGE, BLUE, ORANGE]):
        q = clamp((u - .4 - i * .12) / .3)
        if q > 0: circle(c, 400 + i * 140, 990, 38 * back(q), colr, clamp(q * 2))

# 2: a mode is a type of information
def hero2(c, u, t):
    rows = [("Text", 680, "text"), ("Images", 830, "image"), ("Sound", 980, "sound")]
    for i, (lab, y, k) in enumerate(rows):
        q = clamp((u - i * .25) / .4)
        if q > 0:
            x = 540 + (1 - eo(q)) * 120
            chip(c, x + 40, y, 700, 112, lab, WHITE, NAVY, 46, clamp(q * 2))
            tile(c, x - 255, y, 90 * back(q), k, clamp(q * 2), LAV if False else (236, 242, 255))

# 3: older AI handled one type at a time
def hero3(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 780, 740, 240 * back(q), "AI", NAVY)
    q = clamp((u - .15) / .35)
    if q > 0: tile(c, 220, 740, 190 * back(q), "text", clamp(q * 2))
    wire(c, [(320, 740), (640, 740)], NAVY, 10, clamp((u - .4) / .35))
    q = clamp((u - .7) / .3)
    if q > 0: chip(c, 540, 980, 420 * back(q), 96, "one at a time", ORANGE, WHITE, 42, clamp(q * 2))

# 4: every type becomes numbers
def hero4(c, u, t):
    nums = ["0.8  0.1  0.5", "0.2  0.9  0.4", "0.6  0.3  0.7"]
    for i, (y, k) in enumerate([(680, "text"), (830, "image"), (980, "sound")]):
        q = clamp((u - i * .12) / .3)
        if q > 0: tile(c, 170, y, 130 * back(q), k, clamp(q * 2))
        wire(c, [(250, y), (330, y)], NAVY, 8, clamp((u - .25 - i * .12) / .25))
        q = clamp((u - .4 - i * .14) / .3)
        if q > 0: chip(c, 660, y, 640 * back(q), 100, nums[i], NAVY, WHITE, 44, clamp(q * 2))

# 5: dog photo and word dog end up close together
def hero5(c, u, t):
    mapcard(c, clamp(u / .4))
    q = clamp((u - .25) / .3)
    dotl(c, 360, 830, "dog photo", ORANGE, q, 38)
    q2 = clamp((u - .4) / .3)
    dotl(c, 610, 880, "word dog", BLUE, q2, 38)
    q3 = clamp((u - .6) / .3)
    dotl(c, 790, 990, "car", NAVY, q3, 38)
    f = clamp((u - .65) / .3)
    if f > 0: wire(c, [(360, 830), (610, 880)], ORANGE, 8, f)

# 6: show it a picture and ask a question
def hero6(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        def f():
            card(c, 540, 940, 540, 290, WHITE, 36)
        popgroup(c, 540, 940, u, 0, f)
        circle(c, 640, 860, 36 * back(q), ORANGE, clamp(q * 2))
        c.set_source_rgba(*col(BLUE, clamp(q * 2))); c.new_path()
        c.move_to(330, 1040); c.line_to(470, 870); c.line_to(560, 980); c.line_to(630, 920); c.line_to(750, 1040); c.close_path(); c.fill()
    q2 = clamp((u - .45) / .4)
    if q2 > 0: bubble(c, 540, 660, 700 * back(q2), 118, "What is this?", ORANGE, WHITE, 48, clamp(q2 * 2), -1)

# 7: many senses, one AI
def hero7(c, u, t):
    for i, (x, k) in enumerate([(240, "eye"), (540, "sound"), (840, "doc")]):
        q = clamp((u - i * .15) / .35)
        wire(c, [(x, 700), (x, 800), (540, 860)], WHITE, 8, clamp((u - .3 - i * .1) / .35))
        if q > 0: tile(c, x, 660, 170 * back(q), k, clamp(q * 2))
    q = clamp((u - .5) / .35)
    if q > 0: aichip(c, 540, 990, 220 * back(q), "AI", NAVY)

sent = [
    (0.0, 4.24, "Some AI can see, hear, and read, all at once.", ["see", "hear", "read", "once"]),
    (4.48, 6.56, "That is called multimodal AI.", ["multimodal", "AI"]),
    (7.04, 11.76, "A mode is just a type of information, like text, images, or sound.", ["mode", "type", "information", "text", "images", "sound"]),
    (12.0, 14.76, "Older AI handled only one type at a time.", ["Older", "only", "one", "type"]),
    (14.96, 18.72, "Multimodal AI turns every type into numbers it can compare.", ["Multimodal", "every", "numbers", "compare"]),
    (19.12, 22.92, "So a photo of a dog and the word dog end up close together.", ["photo", "dog", "word", "close"]),
    (23.12, 26.0, "That lets you show it a picture and ask a question about it.", ["picture", "ask", "question"]),
    (26.32, 28.64, "Many senses, one AI.", ["Many", "senses", "one", "AI"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=31.93, dur=32.7, sentences=sent,
    starts=[0.0, 4.45, 7.01, 11.97, 14.93, 19.09, 23.09, 26.29, 28.82],
    scenes=[
        dict(bg="orange", small="AI that can", big="see and hear", hero=hero0),
        dict(bg="white", small="It's called", big="multimodal AI", hero=hero1),
        dict(bg="blue", small="A mode is", big="a type of info", hero=hero2),
        dict(bg="white", small="Older AI:", big="one at a time", hero=hero3),
        dict(bg="orange", small="Every type becomes", big="numbers", hero=hero4),
        dict(bg="blue", small="Photo and word", big="end up close", hero=hero5),
        dict(bg="white", small="Show a picture,", big="ask about it", hero=hero6),
        dict(bg="orange", small="Many senses,", big="one AI", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
