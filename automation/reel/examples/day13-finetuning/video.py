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

# 0: What is fine-tuning?
def hero0(c, u, t):
    def f(): card(c, 540, 850, 780, 440)
    popgroup(c, 540, 850, u, -.1, f, rot=-.03)
    aichip(c, 300, 850, 170, "AI", NAVY)
    for i, (y, base, tgt) in enumerate([(740, .3, .75), (850, .7, .35), (960, .4, .85)]):
        q = clamp((u - .2 - i * .1) / .5)
        v = base + (tgt - base) * eo(q)
        x0, x1 = 460, 800
        c.set_source_rgba(*col(LAV)); rr(c, x0, y - 8, x1 - x0, 16, 8); c.fill()
        c.set_source_rgba(*col(ORANGE)); rr(c, x0, y - 8, (x1 - x0) * v, 16, 8); c.fill()
        circle(c, x0 + (x1 - x0) * v, y, 28, WHITE); circle(c, x0 + (x1 - x0) * v, y, 20, NAVY)

# 1: learns from huge amounts of general text
def hero1(c, u, t):
    for i, (x, y, tl) in enumerate([(300, 690, -.12), (540, 660, .05), (780, 700, .12)]):
        q = clamp((u - i * .12) / .5)
        if q > 0: doc(c, x, y + 40 * (1 - eo(q)), 220, 270, tilt=tl, a=clamp(q * 2))
    q = clamp((u - .4) / .5)
    if q > 0:
        for i in range(3):
            x0 = 300 + i * 240; pline(c, [(x0, 820), (540, 900)], ORANGE, 8, clamp(q * 2))
        aichip(c, 540, 960, 140 * back(q), "AI")

# 2: a small set of examples
def hero2(c, u, t):
    aichip(c, 540, 960, 150, "AI")
    for i, x in enumerate([400, 680]):
        q = clamp((u - .1 - i * .2) / .5)
        if q > 0:
            doc(c, x, 740 + 30 * (1 - eo(q)), 220, 270, tilt=(-.08, .08)[i], a=clamp(q * 2))
            check(c, x + 70, 650 + 30 * (1 - eo(q)), 44, ORANGE, clamp(q * 2))

# 3: medical notes, legal contracts, your writing style
def hero3(c, u, t):
    labels = [("medical notes", ORANGE), ("legal contracts", BLUE), ("your writing style", NAVY)]
    for i, (lb, fc) in enumerate(labels):
        q = clamp((u - i * .22) / .45)
        if q > 0:
            wchip(c, 540, 700 + i * 130 + 20 * (1 - eo(q)), 760, lb, fc, WHITE, 46, clamp(q * 2), 100)

# 4: keeps knowledge, gets better at one job
def hero4(c, u, t):
    def f(): card(c, 540, 850, 840, 460)
    popgroup(c, 540, 850, u, -.1, f)
    ctext(c, "what it knows", 330, 740, 36, NAVY, True)
    c.set_source_rgba(*col(LAV)); rr(c, 200, 780, 680, 34, 17); c.fill()
    c.set_source_rgba(*col(BLUE)); rr(c, 200, 780, 680 * .9, 34, 17); c.fill()
    ctext(c, "the one job", 310, 900, 36, NAVY, True)
    q = clamp((u - .25) / .6)
    c.set_source_rgba(*col(LAV)); rr(c, 200, 940, 680, 34, 17); c.fill()
    c.set_source_rgba(*col(ORANGE)); rr(c, 200, 940, 680 * (.3 + .65 * eo(q)), 34, 17); c.fill()

# 5: chef masters one cuisine
def hero5(c, u, t):
    q = clamp(u / .5)
    chefhat(c, 540, 800 - 10 * math.sin(t * 3), 150 * back(q) if q > 0 else 1, clamp(q * 2))
    q2 = clamp((u - .45) / .4)
    if q2 > 0:
        star(c, 790, 720, 70 * back(q2), ORANGE, 1.0, t * .8)

# 6: a general AI, made special
def hero6(c, u, t):
    aichip(c, 270, 850, 220, "AI", LAV)
    q = clamp((u - .25) / .4)
    if q > 0: pline(c, [(410, 850), (410 + 130 * eo(q), 850)], NAVY, 14)
    q2 = clamp((u - .45) / .45)
    if q2 > 0:
        aichip(c, 810, 850, 220 * back(q2), "AI", NAVY)
        star(c, 900, 740, 60 * back(q2), ORANGE, 1.0, t * 1.2)

sent = [
    (0.0, 6.32, "What is fine-tuning? It's extra training that turns a general AI into a specialist.", ["fine-tuning", "specialist"]),
    (6.52, 10.24, "First, a model learns from huge amounts of general text.", ["huge", "general", "text"]),
    (10.44, 14.0, "Then you train it a little more on a small set of examples.", ["little", "small", "examples"]),
    (14.16, 18.28, "Maybe medical notes, legal contracts, or your company's writing style.", ["medical", "legal", "style"]),
    (18.48, 22.76, "It keeps what it already knows, but gets much better at that one job.", ["keeps", "better", "one", "job"]),
    (22.96, 25.4, "Think of a chef who masters one cuisine.", ["chef", "cuisine"]),
    (25.6, 29.52, "That's fine-tuning: a general AI, made special.", ["fine-tuning", "special"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=32.89, dur=33.7, sentences=sent,
    starts=[0.0, 6.49, 10.41, 14.13, 18.45, 22.93, 25.57, 29.72],
    scenes=[
        dict(bg="orange", small="What is", big="fine-tuning?", hero=hero0),
        dict(bg="white", small="Learns from", big="lots of text", hero=hero1),
        dict(bg="blue", small="Then train on", big="few examples", hero=hero2),
        dict(bg="white", small="Medical, legal,", big="your style", hero=hero3),
        dict(bg="orange", small="Keeps its", big="knowledge", hero=hero4),
        dict(bg="blue", small="Master one", big="cuisine", hero=hero5),
        dict(bg="white", small="A general AI,", big="made special", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
