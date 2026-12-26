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

# 0: MCP is a universal plug
def hero0(c, u, t):
    q = clamp(u / .5)
    if q > 0: plug(c, 540, 790, 300 * back(q), NAVY, ORANGE, clamp(q * 2), "MCP")
    for i, (x, y, k) in enumerate([(200, 700, "cal"), (880, 700, "doc"), (200, 1020, "lens"), (880, 1020, "bolt")]):
        q = clamp((u - .3 - i * .1) / .35)
        if q > 0: tinychip(c, x, y + 20 * (1 - eo(q)), 140, k, clamp(q * 2))

# 1: on its own, AI can only talk
def hero1(c, u, t):
    q = clamp(u / .4)
    if q > 0: aichip(c, 300, 880, 250 * back(q), "AI", NAVY)
    q = clamp((u - .3) / .4)
    if q > 0:
        x, y = 740, 800
        shadow(c, x, y + 120, 200, 14, .25 * clamp(q * 2))
        c.set_source_rgba(*col(ORANGE, clamp(q * 2))); rr(c, x - 200 * back(q), y - 90, 400 * back(q), 180, 60); c.fill()
        c.new_path(); c.move_to(x - 150, y + 80); c.line_to(x - 200, y + 150); c.line_to(x - 90, y + 85); c.close_path(); c.fill()
        for k in range(3):
            circle(c, x - 80 + k * 80, y + 8 - 12 * max(0, math.sin(t * 6 - k * .8)), 20, WHITE, clamp(q * 2))
    q = clamp((u - .7) / .3)
    if q > 0:
        pline(c, [(430, 1010), (610, 1010)], ORANGE, 12, clamp(q * 2) * .0)

# 2: it needs tools like calendar or files
def hero2(c, u, t):
    for i, (x, kind) in enumerate([(320, "cal"), (760, "doc")]):
        q = clamp((u - .25 - i * .2) / .4)
        if q > 0:
            if kind == "cal": popgroup(c, x, 920, u - .25 - i * .2, 0, lambda x=x: cal(c, x, 920, 260))
            else: popgroup(c, x, 920, u - .25 - i * .2, 0, lambda x=x: (card(c, x, 920, 260, 290, WHITE, 36), doc(c, x, 920, 170, 210, WHITE, LAV)))
    q = clamp((u - .6) / .3)
    if q > 0:
        pline(c, [(480, 760), (360, 790)], NAVY, 8, clamp(q * 2) * .0)

# 3: before MCP every tool needed its own custom connection
def hero3(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 180, 860, 210 * back(q), "AI", NAVY)
    specs = [((860, 680), "cal", ORANGE, [(280, 860), (430, 700), (560, 800), (700, 680), (790, 680)]),
             ((860, 860), "doc", NAVY, [(280, 860), (440, 920), (560, 810), (700, 880), (790, 860)]),
             ((860, 1040), "lens", BLUE, [(280, 860), (420, 1020), (600, 920), (700, 1050), (790, 1040)])]
    for i, (pos, kind, colr, pts) in enumerate(specs):
        q = clamp((u - .15 - i * .2) / .5)
        wire(c, pts, colr, 12, q, 1.0)
        q2 = clamp((u - .05 - i * .12) / .3)
        if q2 > 0: tinychip(c, pos[0], pos[1], 130 * back(q2), kind, clamp(q2 * 2), (214, 226, 252))

# 4: MCP is one shared standard instead
def hero4(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 150, 860, 190 * back(q), "AI", NAVY)
    q = clamp((u - .15) / .35)
    if q > 0: chip(c, 500, 860, 250 * back(q), 120, "MCP", ORANGE, WHITE, 56, clamp(q * 2))
    wire(c, [(250, 860), (370, 860)], NAVY, 12, clamp((u - .3) / .2))
    for i, (y, kind) in enumerate([(680, "cal"), (860, "doc"), (1040, "lens")]):
        wire(c, [(625, 860), (700, 860), (700, y), (780, y)], NAVY, 12, clamp((u - .45 - i * .12) / .3))
        q = clamp((u - .6 - i * .12) / .3)
        if q > 0: tinychip(c, 880, y, 130 * back(q), kind, clamp(q * 2))

# 5: any app that speaks MCP plugs into any AI
def hero5(c, u, t):
    q = clamp(u / .4)
    if q > 0: aichip(c, 810, 860, 260 * back(q), "AI", NAVY)
    slide = eo(clamp((u - .3) / .5))
    x = 120 + 190 * slide
    c.save(); c.translate(x + 140, 860); c.rotate(math.pi / 2)
    plug(c, 0, 0, 200, ORANGE, WHITE, 1.0)
    c.restore()
    q = clamp(u / .35)
    if q > 0: popgroup(c, 150, 860, u, 0, lambda: tinychip(c, 130, 860, 150, "cal"))
    q = clamp((u - .75) / .25)
    if q > 0:
        circle(c, 540, 660, 70 * back(q), ORANGE, clamp(q * 2)); check(c, 540, 660, 70 * back(q), WHITE, clamp(q * 2))

# 6: fetch information and take actions
def hero6(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        popgroup(c, 540, 740, u, 0, lambda: (chip(c, 540, 740, 640, 130, "fetch info", BLUE, WHITE, 56), lens(c, 305, 735, 30)))
    q = clamp((u - .35) / .4)
    if q > 0:
        popgroup(c, 540, 960, u - .35, 0, lambda: (chip(c, 540, 960, 640, 130, "take action", ORANGE, WHITE, 56), bolt(c, 315, 960, 36, WHITE)))

# 7: one plug, many tools
def hero7(c, u, t):
    q = clamp(u / .4)
    if q > 0: plug(c, 540, 745, 250 * back(q), NAVY, ORANGE, clamp(q * 2), "MCP")
    for i, (x, kind) in enumerate([(170, "cal"), (390, "doc"), (690, "lens"), (910, "bolt")]):
        wire(c, [(540, 905), (540, 930), (x, 930), (x, 960)], ORANGE, 10, clamp((u - .3 - i * .1) / .35))
        q = clamp((u - .5 - i * .1) / .3)
        if q > 0: tinychip(c, x, 1020, 150 * back(q), kind, clamp(q * 2))

sent = [
    (0.0, 3.24, "MCP is a universal plug for AI apps.", ["MCP", "universal", "plug"]),
    (3.44, 5.96, "On its own, AI can only talk.", ["AI", "only", "talk"]),
    (6.16, 10.52, "To do real things, it needs tools, like your calendar or your files.", ["tools", "calendar", "files"]),
    (10.72, 14.88, "Before MCP, every tool needed its own custom connection.", ["every", "custom", "connection"]),
    (14.96, 17.92, "MCP is one shared standard instead.", ["one", "shared", "standard"]),
    (18.04, 22.0, "Any app that speaks MCP can plug into any AI that does.", ["Any", "app", "plug", "any", "AI"]),
    (22.12, 25.76, "So your AI can fetch information and take actions for you.", ["fetch", "information", "actions"]),
    (25.84, 29.28, "That's MCP: one plug, many tools.", ["MCP", "one", "plug", "many", "tools"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=32.68, dur=33.5, sentences=sent,
    starts=[0.0, 3.41, 6.13, 10.69, 14.93, 18.01, 22.09, 25.81, 29.45],
    scenes=[
        dict(bg="orange", small="MCP is a", big="universal plug", hero=hero0),
        dict(bg="white", small="On its own", big="AI only talks", hero=hero1),
        dict(bg="blue", small="To act, AI needs", big="tools", hero=hero2),
        dict(bg="white", small="Before MCP:", big="custom wiring", hero=hero3),
        dict(bg="orange", small="One shared", big="standard", hero=hero4),
        dict(bg="blue", small="Any app,", big="any AI", hero=hero5),
        dict(bg="white", small="Fetch info,", big="take actions", hero=hero6),
        dict(bg="orange", small="One plug,", big="many tools", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
