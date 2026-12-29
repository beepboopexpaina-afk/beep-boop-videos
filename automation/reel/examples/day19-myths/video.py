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


def lock(c, cx, cy, s, a=1.0):
    c.set_source_rgba(*col(NAVY, a)); c.set_line_width(s * .13); c.new_path()
    c.arc(cx, cy - s * .2, s * .28, math.pi, 2 * math.pi); c.stroke()
    c.set_source_rgba(*col(ORANGE, a)); rr(c, cx - s * .42, cy - s * .2, s * .84, s * .66, s * .12); c.fill()
    circle(c, cx, cy + s * .1, s * .08, NAVY, a)

def cross(c, cx, cy, s, color=ORANGE, a=1.0):
    pline(c, [(cx - s, cy - s), (cx + s, cy + s)], color, s * .35, a)
    pline(c, [(cx - s, cy + s), (cx + s, cy - s)], color, s * .35, a)

# 0: five myths, busted
def hero0(c, u, t):
    for i in range(5):
        q = clamp((u - i * .1) / .3)
        if q > 0:
            x = 140 + i * 200
            circle(c, x, 800, 78 * back(q), WHITE, clamp(q * 2))
            ctext(c, str(i + 1), x, 800, 64 * back(q), NAVY, True, clamp(q * 2))
    q = clamp((u - .6) / .35)
    if q > 0: chip(c, 540, 1000, 480 * back(q), 110, "BUSTED", NAVY, WHITE, 58, clamp(q * 2))

# 1: AI predicts likely words
def hero1(c, u, t):
    q = clamp(u / .3)
    if q > 0: chip(c, 540, 680, 700 * back(q), 110, "The sky is ...", NAVY, WHITE, 50, clamp(q * 2))
    opts = [("blue", 270, 850, ORANGE, WHITE, 250, 120, 54), ("grey", 560, 850, BLUE, WHITE, 210, 100, 44), ("pizza", 840, 850, BLUE, WHITE, 220, 100, 44)]
    for i, (lab, x, y, f, tc, w, h, sz) in enumerate(opts):
        q = clamp((u - .3 - i * .15) / .3)
        if q > 0: chip(c, x, y, w * back(q), h, lab, f, tc, sz, clamp(q * 2))
    q = clamp((u - .8) / .2)
    if q > 0: chip(c, 540, 1000, 560 * back(q), 90, "most likely wins", ORANGE, WHITE, 40, clamp(q * 2))

# 2: AI is not a person
def hero2(c, u, t):
    q = clamp(u / .35)
    if q > 0:
        person(c, 260, 820, 150 * back(q), NAVY, clamp(q * 2))
        heart(c, 260, 1010, 48 * back(q), ORANGE, clamp(q * 2))
    q = clamp((u - .3) / .3)
    if q > 0: ctext(c, "\u2260", 540, 840, 150 * back(q), WHITE, True, clamp(q * 2))
    q = clamp((u - .5) / .35)
    if q > 0:
        aichip(c, 820, 820, 230 * back(q), "AI", NAVY)
        for k in range(3):
            for j in range(3):
                circle(c, 760 + k * 60, 1010 + j * 0 , 0, ORANGE, 0)
        for k in range(4): circle(c, 735 + k * 50, 1010, 16 * back(q), ORANGE if k % 2 == 0 else WHITE, clamp(q * 2))

# 3: sounds sure, can be wrong
def hero3(c, u, t):
    q = clamp(u / .4)
    if q > 0: bubble(c, 540, 740, 760 * back(q), 140, "I'm totally sure!", ORANGE, WHITE, 52, clamp(q * 2), -1)
    q = clamp((u - .5) / .4)
    if q > 0:
        circle(c, 540, 930, 90 * back(q), NAVY, clamp(q * 2))
        cross(c, 540, 930, 34 * back(q), WHITE, clamp(q * 2))

# 4: AI does not retrain itself during a chat
def hero4(c, u, t):
    q = clamp(u / .35)
    if q > 0: bubble(c, 300, 720, 440 * back(q), 110, "my chat", ORANGE, WHITE, 46, clamp(q * 2), -1)
    arrow_f = clamp((u - .25) / .3)
    if arrow_f > 0: arrow(c, 440, 830, 600, 900, NAVY, 10, 1.0) if arrow_f > .6 else None
    q = clamp((u - .35) / .35)
    if q > 0: aichip(c, 760, 960, 250 * back(q), "AI", NAVY)
    q = clamp((u - .65) / .3)
    if q > 0: lock(c, 880, 840, 120 * back(q), clamp(q * 2))

# 5: bigger is not always smarter
def hero5(c, u, t):
    q = clamp(u / .45)
    if q > 0:
        h = 440 * eo(q)
        c.set_source_rgba(*col(WHITE)); rr(c, 250, 1060 - h, 220, h, 24); c.fill()
    q = clamp((u - .25) / .45)
    if q > 0:
        h = 300 * eo(q)
        c.set_source_rgba(*col(ORANGE)); rr(c, 610, 1060 - h, 220, h, 24); c.fill()
    q = clamp((u - .7) / .3)
    if q > 0: star(c, 720, 700, 60 * back(q), NAVY, clamp(q * 2))
    for x, lab in [(360, "big"), (720, "good data")]:
        pass

# 6: check the facts
def hero6(c, u, t):
    q = clamp(u / .35)
    if q > 0: doc(c, 440, 830, 330 * back(q), 400 * back(q), WHITE, LAV, clamp(q * 2), -.05)
    q = clamp((u - .3) / .35)
    if q > 0: lens(c, 600, 800, 110 * back(q), clamp(q * 2))
    q = clamp((u - .6) / .3)
    if q > 0:
        circle(c, 780, 1010, 70 * back(q), ORANGE, clamp(q * 2))
        check(c, 780, 1010, 70 * back(q), WHITE, clamp(q * 2))

sent = [
    (0.0, 2.96, "Five AI myths, busted fast.", ["Five", "myths", "busted"]),
    (3.04, 8.8, "Myth one: AI knows everything. It really predicts the most likely next word.", ["knows", "everything", "predicts", "likely"]),
    (9.28, 15.2, "Myth two: AI thinks like you. It finds patterns, and it has no feelings.", ["thinks", "patterns", "no", "feelings"]),
    (15.68, 21.48, "Myth three: AI is always right. It can sound sure and still be wrong.", ["always", "right", "sure", "wrong"]),
    (21.76, 26.64, "Myth four: AI learns during your chat. It does not retrain itself.", ["learns", "chat", "not", "retrain"]),
    (27.12, 31.92, "Myth five: bigger always means smarter. Good data matters too.", ["bigger", "smarter", "data"]),
    (32.32, 36.4, "So question big claims, check the facts, and stay curious.", ["question", "check", "facts", "curious"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=39.8, dur=40.6, sentences=sent,
    starts=[0.0, 3.01, 9.25, 15.65, 21.73, 27.09, 32.29, 36.55],
    scenes=[
        dict(bg="orange", small="Five AI myths,", big="busted fast", hero=hero0),
        dict(bg="white", small="Myth one:", big="knows it all", hero=hero1),
        dict(bg="blue", small="Myth two:", big="thinks like you", hero=hero2),
        dict(bg="orange", small="Myth three:", big="always right", hero=hero3),
        dict(bg="white", small="Myth four:", big="learns in chat", hero=hero4),
        dict(bg="blue", small="Myth five:", big="bigger wins", hero=hero5),
        dict(bg="orange", small="So check facts,", big="stay curious", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
