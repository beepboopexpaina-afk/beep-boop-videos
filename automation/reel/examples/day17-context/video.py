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

# 0: prompt is only part of what AI reads
def hero0(c, u, t):
    q = clamp(u / .45)
    if q > 0:
        def f():
            card(c, 540, 830, 820, 470, WHITE)
            lines(c, 150, 700, 780, 5, 1.0, LAV)
        popgroup(c, 540, 830, u, 0, f)
    q2 = clamp((u - .25) / .35)
    if q2 > 0:
        chip(c, 400, 700 - 6, 460, 100, "your prompt", ORANGE, WHITE, 46, clamp(q2 * 2))
    q3 = clamp((u - .6) / .3)
    if q3 > 0:
        pline(c, [(150, 790), (930, 790)], LAV, 22, 0)
        c.set_source_rgba(*col(LAV, 1)); 

# 1: a prompt is what you type
def hero1(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        popgroup(c, 540, 830, u, 0, lambda: (card(c, 540, 830, 860, 190, WHITE, 60)))
    txt = "Explain black holes"
    n = int(len(txt) * clamp((u - .2) / .55))
    ctext(c, txt[:n], 130 + 0, 830, 46, NAVY, True) if False else None
    if n > 0:
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(46)
        c.set_source_rgba(*col(NAVY)); c.move_to(150, 845); c.show_text(txt[:n])
        xb, yb, w, h, _, _ = c.text_extents(txt[:n])
    else:
        w = 0; xb = 0
    if int(t * 3) % 2 == 0 and q > .5:
        c.set_source_rgba(*col(ORANGE)); rr(c, 150 + w + xb + 8, 800, 8, 64, 3); c.fill()
    q2 = clamp((u - .6) / .3)
    if q2 > 0:
        circle(c, 835, 830, 62 * back(q2), ORANGE, clamp(q2 * 2))
        arrow(c, 805, 830, 868, 830, WHITE, 10, clamp(q2 * 2))

# 2: context is everything else AI can see
def hero2(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 540, 830, 230 * back(q), "AI", NAVY)
    items = [(190, 660, "doc"), (890, 660, "cal"), (190, 1010, "lens"), (890, 1010, "bolt")]
    for i, (x, y, k) in enumerate(items):
        q = clamp((u - .2 - i * .14) / .35)
        wire(c, [(x, y), (540, 830)], WHITE, 8, clamp(q * 1.5), .0)
        if q > 0: tinychip(c, x, y, 150 * back(q), k, clamp(q * 2))

# 3: earlier messages, shared files, hidden instructions
def hero3(c, u, t):
    rows = [("Earlier messages", 680, ORANGE, "msg"), ("Shared files", 830, NAVY, "doc"), ("Hidden rules", 980, BLUE, "lock")]
    for i, (lab, y, colr, k) in enumerate(rows):
        q = clamp((u - i * .25) / .4)
        if q > 0:
            x = 540 + (1 - eo(q)) * 120
            chip(c, x + 40, y, 700, 112, lab, WHITE, NAVY, 44, clamp(q * 2))
            circle(c, x - 255, y, 38 * back(q), colr, clamp(q * 2))
            if k == "doc": doc(c, x - 255, y, 36, 46, WHITE, colr, clamp(q * 2))
            elif k == "msg": circle(c, x - 255, y, 14, WHITE, clamp(q * 2))
            else:
                c.set_source_rgba(*col(WHITE, clamp(q * 2))); rr(c, x - 272, y - 6, 34, 26, 5); c.fill()
                c.set_source_rgba(*col(WHITE, clamp(q * 2))); c.set_line_width(6); c.new_path(); c.arc(x - 255, y - 8, 12, math.pi, 2 * math.pi); c.stroke()

# 4: reads all of it together
def hero4(c, u, t):
    q = clamp(u / .3)
    if q > 0: aichip(c, 800, 830, 240 * back(q), "AI", NAVY)
    for i, (y, k) in enumerate([(670, "doc"), (830, "cal"), (990, "lens")]):
        q = clamp((u - .1 - i * .12) / .3)
        if q > 0: tinychip(c, 190, y, 130 * back(q), k, clamp(q * 2))
        wire(c, [(270, y), (400, y), (480, 830), (660, 830)], NAVY, 10, clamp((u - .3 - i * .1) / .35))
    q = clamp((u - .75) / .25)
    if q > 0:
        circle(c, 800, 640, 58 * back(q), ORANGE, clamp(q * 2)); check(c, 800, 640, 50 * back(q), WHITE, clamp(q * 2))

# 5: same prompt, different context, different answer
def hero5(c, u, t):
    q = clamp(u / .3)
    if q > 0: chip(c, 540, 650, 520, 100, "same prompt", WHITE, NAVY, 46, clamp(q * 2))
    for i, (x, lab, colr) in enumerate([(300, "context A", ORANGE), (780, "context B", NAVY)]):
        wire(c, [(540, 705), (540, 770), (x, 770), (x, 830)], WHITE, 9, clamp((u - .25 - i * .1) / .3))
        q = clamp((u - .45 - i * .1) / .35)
        if q > 0: chip(c, x, 880, 380, 90, lab, colr, WHITE, 38, clamp(q * 2))
        q = clamp((u - .65 - i * .12) / .3)
        if q > 0:
            card(c, x, 1030, 360 * back(q), 150, WHITE, 28) if False else None
            c.set_source_rgba(*col(WHITE, clamp(q * 2))); rr(c, x - 180, 960, 360, 140, 28); c.fill()
            lines(c, x - 140, 995, 280, 3, clamp(q * 2), colr)

# 6: a clear prompt can still miss
def hero6(c, u, t):
    cx, cy = 460, 840
    q = clamp(u / .35)
    if q > 0:
        for r, colr in [(250, WHITE), (190, ORANGE), (130, WHITE), (70, ORANGE)]:
            circle(c, cx, cy, r * back(q), colr, clamp(q * 2))
    f = eo(clamp((u - .35) / .35))
    if f > 0:
        ex, ey = 800, 660
        sx, sy = 1080 + 150, 470
        x = sx + (ex - sx) * f; y = sy + (ey - sy) * f
        ang = math.atan2(ey - sy, ex - sx)
        pline(c, [(x, y), (x + 150 * math.cos(ang + math.pi), y + 150 * math.sin(ang + math.pi))], NAVY, 12)
        circle(c, x, y, 14, NAVY)
    q = clamp((u - .75) / .25)
    if q > 0: chip(c, 800, 1000, 300 * back(q), 100, "miss", NAVY, WHITE, 50, clamp(q * 2))

# 7: prompt is the ask, context is the background
def hero7(c, u, t):
    q = clamp(u / .4)
    if q > 0:
        popgroup(c, 540, 720, u, 0, lambda: (chip(c, 540, 720, 760, 130, "prompt = the ask", NAVY, WHITE, 52)))
    q = clamp((u - .35) / .4)
    if q > 0:
        popgroup(c, 540, 930, u - .35, 0, lambda: (chip(c, 540, 930, 760, 130, "context = background", BLUE, WHITE, 48)))

sent = [
    (0.0, 3.04, "Your prompt is only part of what AI reads.", ["prompt", "only", "part", "AI"]),
    (3.12, 6.08, "A prompt is the question or instruction you type.", ["prompt", "question", "instruction", "type"]),
    (6.44, 9.2, "Context is everything else the AI can see.", ["Context", "everything", "else", "see"]),
    (9.36, 13.44, "Like earlier messages, shared files, and hidden instructions.", ["earlier", "messages", "shared", "files", "hidden", "instructions"]),
    (13.52, 16.48, "It reads all of it together before it answers.", ["reads", "all", "together", "answers"]),
    (16.64, 20.48, "Same prompt, different context, very different answer.", ["Same", "prompt", "different", "context", "answer"]),
    (20.56, 24.16, "A clear prompt can still miss if the context is missing.", ["clear", "prompt", "miss", "context", "missing"]),
    (24.24, 27.68, "Prompt is the ask. Context is the background.", ["Prompt", "ask", "Context", "background"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=31.0, dur=31.8, sentences=sent,
    starts=[0.0, 3.09, 6.41, 9.33, 13.49, 16.61, 20.53, 24.21, 27.8],
    scenes=[
        dict(bg="orange", small="Your prompt is", big="only part", hero=hero0),
        dict(bg="white", small="A prompt is", big="what you type", hero=hero1),
        dict(bg="blue", small="Context is", big="everything else", hero=hero2),
        dict(bg="white", small="Messages, files,", big="hidden rules", hero=hero3),
        dict(bg="orange", small="AI reads", big="it all together", hero=hero4),
        dict(bg="blue", small="Same prompt,", big="new context", hero=hero5),
        dict(bg="white", small="No context,", big="a miss", hero=hero6),
        dict(bg="orange", small="The ask and", big="the background", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
