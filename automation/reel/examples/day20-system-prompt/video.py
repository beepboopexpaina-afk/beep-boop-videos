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


# 0: a rulebook
def hero0(c, u, t):
    def f():
        shadow(c, 540, 1010, 300, 14, .3)
        c.set_source_rgba(*col(NAVY)); rr(c, 330, 600, 420, 400, 36); c.fill()
        c.set_source_rgba(*col(ORANGE)); rr(c, 330, 600, 50, 400, 24); c.fill()
        chip(c, 575, 760, 300, 100, "RULES", WHITE, NAVY, 50)
        for i in range(3):
            c.set_source_rgba(*col(LAV)); rr(c, 440, 850 + i * 40, 250 - i * 40, 16, 8); c.fill()
    popgroup(c, 540, 800, u, -.08, f)

# 1: hidden instructions arrive before you type
def hero1(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 760, 760, 250 * back(q), "AI", NAVY)
    q = clamp((u - .15) / .5)
    if q > 0:
        x = 150 + (1 - eo(q)) * -200 + 200
        doc(c, 330 + (1 - eo(q)) * -250, 760, 150, 190, WHITE, ORANGE, clamp(q * 2))
        c.set_source_rgba(*col(NAVY, clamp(q * 2))); rr(c, 330 + (1 - eo(q)) * -250 - 28, 800, 56, 44, 8); c.fill()
        c.set_source_rgba(*col(NAVY, clamp(q * 2))); c.set_line_width(9); c.new_path(); c.arc(330 + (1 - eo(q)) * -250, 800, 20, math.pi, 2 * math.pi); c.stroke()
    q = clamp((u - .6) / .35)
    if q > 0:
        chip(c, 540, 1000, 700, 100, "then you type...", WHITE, NAVY, 44, clamp(q * 2))

# 2: who it is, how to talk, what to avoid
def hero2(c, u, t):
    rows = [("who it is", 690, ORANGE), ("how to talk", 840, NAVY), ("what to avoid", 990, BLUE)]
    for i, (lab, y, colr) in enumerate(rows):
        q = clamp((u - i * .25) / .4)
        if q > 0:
            x = 540 + (1 - eo(q)) * 120
            chip(c, x + 40, y, 700, 112, lab, WHITE, NAVY, 44, clamp(q * 2))
            circle(c, x - 255, y, 38 * back(q), colr, clamp(q * 2))
            if i == 2:
                pline(c, [(x - 270, y - 15), (x - 240, y + 15)], WHITE, 8, clamp(q * 2)); pline(c, [(x - 240, y - 15), (x - 270, y + 15)], WHITE, 8, clamp(q * 2))
            else:
                check(c, x - 255, y, 36, WHITE, clamp(q * 2))

# 3: a shop's rules
def hero3(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        popgroup(c, 540, 700, u, 0, lambda: bubble(c, 500, 700, 700, 130, "Be friendly", NAVY, WHITE, 48, 1.0, -1))
    q = clamp((u - .4) / .4)
    if q > 0:
        popgroup(c, 580, 940, u - .4, 0, lambda: bubble(c, 580, 940, 800, 130, "Our products only", ORANGE, WHITE, 48, 1.0, 1))

# 4: rulebook first, then your message
def hero4(c, u, t):
    q = clamp(u / .4)
    if q > 0: popgroup(c, 540, 690, u, 0, lambda: chip(c, 540, 690, 700, 120, "1  rulebook", NAVY, WHITE, 50))
    q = clamp((u - .3) / .3)
    if q > 0:
        arrow(c, 540, 770, 540, 770 + 90 * eo(q), NAVY, 12, clamp(q * 2))
    q = clamp((u - .55) / .4)
    if q > 0: popgroup(c, 540, 960, u - .55, 0, lambda: chip(c, 540, 960, 700, 120, "2  your message", WHITE, NAVY, 50))

# 5: one AI, many jobs
def hero5(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 540, 830, 230 * back(q), "AI", NAVY)
    items = [(240, 650, "Tutor", ORANGE), (840, 650, "Coach", WHITE), (540, 1040, "Support", BLUE)]
    for i, (x, y, lab, colr) in enumerate(items):
        q = clamp((u - .2 - i * .16) / .35)
        wire(c, [(540, 830), (x, y)], WHITE, 8, clamp(q * 1.5), .0)
        if q > 0:
            tc = NAVY if colr == WHITE else WHITE
            chip(c, x, y, 320 * back(q), 96, lab, colr, tc, 42, clamp(q * 2))

# 6: your message is the question
def hero6(c, u, t):
    q = clamp(u / .45)
    if q > 0:
        def f():
            bubble(c, 540, 800, 520, 300, "", ORANGE, WHITE, 40, 1.0, -1)
            ctext(c, "?", 540, 800, 220, WHITE, True)
        popgroup(c, 540, 800, u, 0, f)
    q = clamp((u - .5) / .4)
    if q > 0: chip(c, 540, 1040, 560 * back(q), 96, "your message", WHITE, NAVY, 44, clamp(q * 2))

# 7: system prompt is the job description
def hero7(c, u, t):
    def f():
        card(c, 540, 830, 760, 500, WHITE)
        c.set_source_rgba(*col(NAVY)); rr(c, 160, 580, 760, 110, 40); c.fill()
        c.set_source_rgba(*col(NAVY)); c.rectangle(160, 650, 760, 40); c.fill()
        ctext(c, "JOB DESCRIPTION", 540, 635, 44, WHITE, True)
        for i, w in enumerate([560, 480, 520]):
            circle(c, 230, 760 + i * 80, 18, ORANGE)
            c.set_source_rgba(*col(LAV)); rr(c, 270, 750 + i * 80, w, 20, 10); c.fill()
    popgroup(c, 540, 830, u, 0, f)

sent = [
    (0.24, 3.28, "A system prompt is a secret rulebook for an AI.", ["system", "prompt", "secret", "rulebook"]),
    (3.76, 8.84, "Before you type a single word, the AI has already been given hidden instructions.", ["Before", "type", "hidden", "instructions."]),
    (9.04, 12.64, "They say who it is, how to talk, and what to avoid.", ["who", "talk,", "avoid."]),
    (12.88, 17.04, "A shop can tell it: be friendly, and only talk about our products.", ["shop", "friendly,", "products."]),
    (17.2, 21.44, "Every chat starts with that rulebook, and then your message comes after.", ["rulebook,", "message", "after."]),
    (21.52, 26.0, "That's why one AI can act like a tutor, a coach, or a support agent.", ["one", "tutor,", "coach,", "support", "agent."]),
    (26.12, 27.84, "Your message is the question.", ["message", "question."]),
    (27.92, 30.24, "The system prompt is the job description.", ["system", "prompt", "job", "description."]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=33.81, dur=34.6, sentences=sent,
    starts=[0.0, 3.73, 9.01, 12.85, 17.17, 21.49, 26.09, 27.89, 30.35],
    scenes=[
        dict(bg="orange", small="A system prompt", big="is a rulebook", hero=hero0),
        dict(bg="white", small="Hidden rules", big="come first", hero=hero1),
        dict(bg="blue", small="Its role, tone,", big="and limits", hero=hero2),
        dict(bg="white", small="A shop's rule:", big="be friendly", hero=hero3),
        dict(bg="orange", small="Rules first,", big="then your message", hero=hero4),
        dict(bg="blue", small="One AI,", big="many jobs", hero=hero5),
        dict(bg="white", small="Your message", big="is the question", hero=hero6),
        dict(bg="orange", small="System prompt", big="job description", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
