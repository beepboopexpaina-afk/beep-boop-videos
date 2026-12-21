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

# 0: What is temperature in AI?
def hero0(c, u, t):
    def f():
        card(c, 540, 850, 700, 380)
    popgroup(c, 540, 850, u, -.1, f, rot=-.03)
    dial(c, 540, 975, 230, .5 + .3 * math.sin(t * 2.2), clamp(u * 2))

# 1: picks each next word from likely choices
def hero1(c, u, t):
    def f():
        card(c, 540, 850, 860, 420)
        ctext(c, "The sky is ...", 540, 710, 48, NAVY, True)
    popgroup(c, 540, 850, u, -.1, f)
    for i, (w, fill, tc) in enumerate([("blue", ORANGE, WHITE), ("clear", (225, 236, 255), NAVY), ("falling", (225, 236, 255), NAVY)]):
        q = clamp((u - .3 - i * .15) / .4)
        if q > 0: wchip(c, 540, 810 + i * 100 + 14 * (1 - eo(q)), 420, w, fill, tc, 44, clamp(q * 2))

# 2: low temperature -> safest word
def hero2(c, u, t):
    popgroup(c, 300, 850, u, -.1, lambda: card(c, 300, 850, 420, 380))
    dial(c, 300, 940, 150, .1 + .02 * math.sin(t * 2), clamp(u * 2))
    ctext(c, "low", 300, 730, 46, NAVY, True, clamp((u - .3) / .4))
    popgroup(c, 780, 850, u, .1, lambda: card(c, 780, 850, 420, 380))
    q = clamp((u - .3) / .5)
    ctext(c, "most likely", 780, 730, 38, NAVY, True, clamp((u - .3) / .4))
    for i, (wd, fill) in enumerate([(360, ORANGE), (140, LAV), (70, LAV)]):
        y = 810 + i * 90
        if q > 0:
            c.set_source_rgba(*col(fill, clamp(q * 2))); rr(c, 600, y - 28, wd * eo(q), 56, 14); c.fill()
    ctext(c, "blue", 700, 810, 34, WHITE, True, clamp((q - .5) * 3))

# 3: steady and predictable
def hero3(c, u, t):
    def f(): card(c, 540, 850, 800, 400)
    popgroup(c, 540, 850, u, -.1, f)
    p = clamp((u - .2) / .8)
    for k in range(3):
        y = 780 + k * 90
        n = int(60 * p)
        pts = [(180 + i * 12, y + 4 * math.sin(i * .4 + k)) for i in range(n)]
        if len(pts) > 1: pline(c, pts, [ORANGE, BLUE, NAVY][k], 10)
    q = clamp((u - .8) / .5)
    if q > 0: circle(c, 850, 960, 52 * back(q), ORANGE); check(c, 850, 960, 52 * back(q))

# 4: high temperature -> riskier words
def hero4(c, u, t):
    popgroup(c, 300, 850, u, -.1, lambda: card(c, 300, 850, 420, 380))
    dial(c, 300, 940, 150, .9 + .02 * math.sin(t * 3), clamp(u * 2))
    ctext(c, "high", 300, 730, 46, NAVY, True, clamp((u - .3) / .4))
    popgroup(c, 780, 850, u, .1, lambda: card(c, 780, 850, 420, 380))
    ctext(c, "risky picks", 780, 730, 38, NAVY, True, clamp((u - .3) / .4))
    for i, (w, fill, tc) in enumerate([("purple", ORANGE, WHITE), ("glass", (225, 236, 255), NAVY), ("loud", (225, 236, 255), NAVY)]):
        q = clamp((u - .3 - i * .15) / .4)
        if q > 0: wchip(c, 780 + 10 * math.sin(t * 3 + i), 810 + i * 90 + 14 * (1 - eo(q)), 330, w, fill, tc, 38, clamp(q * 2), 70)

# 5: creative, or sometimes strange
def hero5(c, u, t):
    def f(): card(c, 540, 850, 800, 420)
    popgroup(c, 540, 850, u, -.1, f)
    p = clamp((u - .2) / .8)
    n = int(70 * p)
    pts = [(190 + i * 11.5, 860 + 100 * math.sin(i * .35 + t * 2) * math.sin(i * .09)) for i in range(n)]
    if len(pts) > 1: pline(c, pts, ORANGE, 12)
    q = clamp((u - .7) / .5)
    ctext(c, "creative!", 540, 715, 46, BLUE, True, clamp(q * 2))
    ctext(c, "or strange?", 540, 1005, 46, ORANGE, True, clamp(q * 2))

# 6: facts low, stories high
def hero6(c, u, t):
    popgroup(c, 300, 850, u, -.1, lambda: card(c, 300, 850, 420, 400))
    dial(c, 300, 930, 130, .12)
    ctext(c, "Facts", 300, 740, 52, NAVY, True, clamp((u - .3) / .4))
    popgroup(c, 780, 850, u, .1, lambda: card(c, 780, 850, 420, 400))
    dial(c, 780, 930, 130, .9)
    ctext(c, "Stories", 780, 740, 52, NAVY, True, clamp((u - .3) / .4))

sent = [
    (0.0, 5.6, "What is temperature in AI? It's a dial that sets how bold an answer is.", ["temperature", "dial", "bold"]),
    (6.08, 10.96, "Before it replies, AI picks each next word from a list of likely choices.", ["picks", "next", "word", "likely"]),
    (11.44, 16.08, "At low temperature, it nearly always picks the safest, most likely word.", ["low", "safest", "likely"]),
    (16.52, 19.12, "So the answers stay steady and predictable.", ["steady", "predictable"]),
    (19.6, 22.96, "At high temperature, it will also try riskier words.", ["high", "riskier"]),
    (23.4, 27.6, "So the answers get more creative, or sometimes just strange.", ["creative", "strange"]),
    (28.08, 31.52, "Facts like a low setting. Stories like a high one.", ["Facts", "low", "Stories", "high"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=35.06, dur=35.9, sentences=sent,
    starts=[0.0, 6.05, 11.41, 16.49, 19.57, 23.37, 28.05, 32.07],
    scenes=[
        dict(bg="orange", small="What is", big="AI temperature?", hero=hero0),
        dict(bg="white", small="AI picks the", big="next word", hero=hero1),
        dict(bg="blue", small="Low temperature", big="safest word", hero=hero2),
        dict(bg="white", small="Steady and", big="predictable", hero=hero3),
        dict(bg="orange", small="High temperature", big="riskier words", hero=hero4),
        dict(bg="white", small="More creative", big="or strange", hero=hero5),
        dict(bg="blue", small="Facts: low", big="Stories: high", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
