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

# 0: What are embeddings?  words -> numbers
def hero0(c, u, t):
    q = clamp(u / .4)
    if q > 0: chip(c, 270, 850, 260, 110, "cat", WHITE, NAVY, 52, clamp(q * 2))
    q = clamp((u - .3) / .3)
    if q > 0: arrow(c, 430, 850, 430 + 100 * eo(q), 850, NAVY, 12)
    q = clamp((u - .5) / .4)
    if q > 0: chip(c, 800, 850, 360, 110, "0.8  0.1  0.5", NAVY, WHITE, 40, clamp(q * 2))

# 1: AI can't read words the way you do
def hero1(c, u, t):
    aichip(c, 540, 840, 230, "AI", NAVY)
    for i, (x, y, w) in enumerate([(250, 700, 220), (830, 720, 220), (830, 990, 220)]):
        q = clamp((u - i * .15) / .4)
        if q > 0: chip(c, x, y + 20 * (1 - eo(q)), w, 90, ["hello", "dog", "cat"][i], (221, 232, 255), NAVY, 44, clamp(q * 2))
    q = clamp((u - .5) / .4)
    if q > 0: ctext(c, "?", 540, 640, 150 * back(q), ORANGE, True, clamp(q * 2))

# 2: each word becomes numbers: a point on a map
def hero2(c, u, t):
    mapcard(c, u)
    q = clamp((u - .3) / .5)
    if q > 0:
        chip(c, 330, 660, 300, 90, "0.8  0.1  0.5", NAVY, WHITE, 34, clamp(q * 2))
        arrow(c, 480, 700, 500 + 150 * eo(q), 700 + 90 * eo(q), ORANGE, 10, clamp(q * 2))
    q = clamp((u - .55) / .35)
    if q > 0:
        dotl(c, 740, 880, "cat", ORANGE, q, 44, 34, -66)

# 3: similar meanings land close together
def hero3(c, u, t):
    mapcard(c, u, fill=(221, 232, 255), grid=(170, 190, 240))
    for i, (x, y) in enumerate([(380, 740), (450, 810), (360, 860)]):
        q = clamp((u - .15 - i * .12) / .35)
        if q > 0: circle(c, x, y, 28 * back(q), ORANGE, clamp(q * 2))
    for i, (x, y) in enumerate([(700, 720), (780, 790), (710, 870)]):
        q = clamp((u - .5 - i * .12) / .35)
        if q > 0: circle(c, x, y, 28 * back(q), BLUE, clamp(q * 2))

# 4: cat near kitten, far from car
def hero4(c, u, t):
    mapcard(c, u)
    dotl(c, 360, 800, "cat", ORANGE, clamp((u - .15) / .35), 40, 30, 68)
    dotl(c, 480, 760, "kitten", ORANGE, clamp((u - .35) / .35), 40, 30, -62)
    dotl(c, 790, 890, "car", BLUE, clamp((u - .6) / .35), 40, 30, -62)

# 5: finds what you meant
def hero5(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        chip(c, 540, 720, 640, 100, "what you meant", WHITE, NAVY, 46, clamp(q * 2))
    q = clamp((u - .3) / .5)
    if q > 0:
        lens(c, 440 + 100 * eo(q), 930, 90 * back(q), clamp(q * 2))
    q = clamp((u - .6) / .35)
    if q > 0:
        circle(c, 760, 930, 70 * back(q), ORANGE, clamp(q * 2)); check(c, 760, 930, 64 * back(q), WHITE, clamp(q * 2))

# 6: search, recommendations, chatbots
def hero6(c, u, t):
    for i, (lb, fc) in enumerate([("search", ORANGE), ("recommendations", BLUE), ("chatbots", NAVY)]):
        q = clamp((u - i * .22) / .45)
        if q > 0:
            wchip(c, 540, 700 + i * 130 + 20 * (1 - eo(q)), 800, lb, fc, WHITE, 46, clamp(q * 2), 100)

# 7: meaning, turned into a map
def hero7(c, u, t):
    mapcard(c, u)
    q = clamp((u - .3) / .5)
    if q > 0:
        py = 800 - 14 * math.sin(t * 3)
        circle(c, 540, py - 40, 56 * back(q), ORANGE, clamp(q * 2))
        c.set_source_rgba(*col(ORANGE, clamp(q * 2))); c.new_path()
        c.move_to(540 - 40, py - 20); c.line_to(540, py + 62); c.line_to(540 + 40, py - 20); c.close_path(); c.fill()
        circle(c, 540, py - 40, 20, WHITE, clamp(q * 2))

sent = [
    (0.0, 4.48, "What are embeddings? They turn words into numbers that capture meaning.", ["embeddings", "numbers", "meaning"]),
    (4.96, 7.04, "AI can't read words the way you do.", ["can't", "read", "words"]),
    (7.44, 11.76, "So each word becomes a list of numbers, like a point on a giant map.", ["list", "numbers", "point", "map"]),
    (12.16, 14.64, "Words with similar meanings land close together.", ["similar", "close"]),
    (15.04, 17.84, "Cat sits near kitten, but far from car.", ["Cat", "kitten", "far", "car"]),
    (18.32, 21.56, "That's how AI finds what you meant, not just what you typed.", ["meant", "typed"]),
    (21.84, 25.28, "Search, recommendations, and chatbots all use this trick.", ["Search", "recommendations", "chatbots"]),
    (25.76, 28.96, "That's embeddings: meaning, turned into a map.", ["embeddings", "meaning", "map"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=32.25, dur=33.05, sentences=sent,
    starts=[0.0, 4.93, 7.41, 12.13, 15.01, 18.29, 21.81, 25.73, 29.15],
    scenes=[
        dict(bg="orange", small="What are", big="embeddings?", hero=hero0),
        dict(bg="white", small="AI can't read", big="words", hero=hero1),
        dict(bg="blue", small="Words become", big="a map point", hero=hero2),
        dict(bg="white", small="Similar meanings", big="sit close", hero=hero3),
        dict(bg="orange", small="Cat is near", big="kitten", hero=hero4),
        dict(bg="blue", small="Finds what", big="you meant", hero=hero5),
        dict(bg="white", small="Used in", big="search and chat", hero=hero6),
        dict(bg="orange", small="Meaning becomes", big="a map", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
