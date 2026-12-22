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

# 0: Does AI really think?
def hero0(c, u, t):
    def f(): card(c, 540, 850, 700, 400)
    popgroup(c, 540, 850, u, -.1, f, rot=-.03)
    aichip(c, 400, 880, 190, "AI", NAVY)
    q = clamp((u - .3) / .5)
    if q > 0:
        circle(c, 700, 790 - 8 * math.sin(t * 3), 100 * back(q), ORANGE)
        ctext(c, "?", 700, 790 - 8 * math.sin(t * 3), 120 * back(q), WHITE, True)
        circle(c, 610, 880, 14 * q, ORANGE); circle(c, 570, 905, 9 * q, ORANGE)

# 1: learns patterns from huge amounts of text
def hero1(c, u, t):
    for i, (x, y, tl) in enumerate([(300, 690, -.12), (540, 660, .05), (780, 700, .12)]):
        q = clamp((u - i * .12) / .5)
        if q > 0: doc(c, x, y + 40 * (1 - eo(q)), 220, 270, tilt=tl, a=clamp(q * 2))
    q = clamp((u - .4) / .5)
    if q > 0:
        for i in range(3):
            x0 = 300 + i * 240; pline(c, [(x0, 820), (540, 900)], ORANGE, 8, clamp(q * 2))
        aichip(c, 540, 960, 140 * back(q), "AI")

# 2: predicts the most likely next word
def hero2(c, u, t):
    def f():
        card(c, 540, 850, 860, 360)
        ctext(c, "I like ice ...", 540, 770, 56, NAVY, True)
    popgroup(c, 540, 850, u, -.1, f)
    q = clamp((u - .35) / .5)
    if q > 0:
        wchip(c, 540, 905 + 14 * (1 - eo(q)), 380, "cream", ORANGE, WHITE, 50, clamp(q * 2), 96)
        ctext(c, "most likely", 540, 1010, 34, BLUE, True, clamp((q - .4) * 2))

# 3: repeats again and again
def hero3(c, u, t):
    def f(): card(c, 540, 850, 800, 400)
    popgroup(c, 540, 850, u, -.1, f)
    words = ["the", "cat", "sat", "on"]
    n = int(clamp((u - .15) / .75) * 4.99)
    for i in range(min(n, 4)):
        wchip(c, 250 + i * 193, 780, 175, words[i], [ORANGE, BLUE, ORANGE, BLUE][i], WHITE, 36, 1.0, 76)
    ang = t * 2.2
    c.set_source_rgba(*col(NAVY, clamp(u * 2))); c.set_line_width(14)
    c.new_path(); c.arc(540, 930, 70, ang, ang + 4.6); c.stroke()
    ex, ey = 540 + 70 * math.cos(ang + 4.6), 930 + 70 * math.sin(ang + 4.6)
    circle(c, ex, ey, 14, NAVY, clamp(u * 2))

# 4: no feelings, no life experience
def hero4(c, u, t):
    popgroup(c, 300, 850, u, -.1, lambda: card(c, 300, 850, 420, 400))
    heart(c, 300, 850, 120)
    q = clamp((u - .4) / .4)
    if q > 0: pline(c, [(190, 760), (190 + 220 * eo(q), 760 + 190 * eo(q))], NAVY, 18)
    ctext(c, "feelings", 300, 1010, 42, NAVY, True, clamp((u - .3) / .4))
    popgroup(c, 780, 850, u, .1, lambda: card(c, 780, 850, 420, 400))
    person(c, 780, 850, 110, ORANGE)
    q2 = clamp((u - .6) / .4)
    if q2 > 0: pline(c, [(670, 760), (670 + 220 * eo(q2), 760 + 190 * eo(q2))], NAVY, 18)
    ctext(c, "life story", 780, 1010, 42, NAVY, True, clamp((u - .5) / .4))

# 5: not thinking like a person
def hero5(c, u, t):
    popgroup(c, 280, 850, u, -.1, lambda: card(c, 280, 850, 380, 400))
    person(c, 280, 850, 110, NAVY)
    popgroup(c, 800, 850, u, .1, lambda: card(c, 800, 850, 380, 400))
    aichip(c, 800, 850, 190, "AI")
    q = clamp((u - .4) / .4)
    if q > 0:
        circle(c, 540, 850, 62 * back(q), ORANGE)
        ctext(c, "\u2260", 540, 850, 84 * back(q), WHITE, True)

# 6: very fast pattern finder
def hero6(c, u, t):
    def f(): card(c, 540, 850, 800, 420)
    popgroup(c, 540, 850, u, -.1, f)
    hit = {(1, 1), (2, 2), (3, 1), (4, 2), (5, 1)}
    sweep = clamp((u - .2) / .7)
    for r in range(4):
        for k in range(7):
            x = 280 + k * 87; y = 740 + r * 80
            on = (k, r) in {(1, 1), (2, 2), (3, 1), (4, 2), (5, 1)} and (k + 1) / 7 <= sweep + .01
            circle(c, x, y, 24 if on else 16, ORANGE if on else LAV)
    bolt(c, 540, 960 - 6 * math.sin(t * 6), 48, ORANGE, clamp(u * 2))

sent = [
    (0.0, 3.44, "Does AI really think? Not the way you do.", ["think", "Not"]),
    (3.92, 6.56, "It learns patterns from huge amounts of text.", ["patterns", "text"]),
    (6.96, 9.36, "Then it predicts the most likely next word.", ["predicts", "likely", "next", "word"]),
    (9.76, 13.76, "It repeats that again and again, so the answer sounds like thinking.", ["again", "thinking"]),
    (14.24, 17.76, "But it has no feelings, and no life experience of its own.", ["feelings", "experience"]),
    (18.16, 20.56, "So AI doesn't think like a person.", ["person"]),
    (20.72, 23.12, "It's a very fast pattern finder.", ["fast", "pattern"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=26.49, dur=27.3, sentences=sent,
    starts=[0.0, 3.89, 6.93, 9.73, 14.21, 18.13, 20.69, 23.2],
    scenes=[
        dict(bg="orange", small="Does AI", big="really think?", hero=hero0),
        dict(bg="white", small="It learns", big="patterns", hero=hero1),
        dict(bg="blue", small="It predicts the", big="next word", hero=hero2),
        dict(bg="white", small="Again and", big="again", hero=hero3),
        dict(bg="orange", small="No feelings,", big="no life story", hero=hero4),
        dict(bg="blue", small="Not like a", big="person", hero=hero5),
        dict(bg="white", small="A fast", big="pattern finder", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
