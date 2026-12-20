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

# 0: What is RAG? It lets AI look things up
def hero0(c, u, t):
    def f():
        card(c, 540, 830, 700, 330)
        chip(c, 540, 770, 460, 110, "RAG", ORANGE, WHITE, 62)
        ctext(c, "look it up first", 540, 900, 40, NAVY, True)
    popgroup(c, 540, 830, u, -.1, f, rot=-.03)
    q = clamp((u - .5) / .6)
    if q > 0: lens(c, 800 + 30 * math.sin(t * 2), 990, 60 * back(q))

# 1: normal AI answers only from training
def hero1(c, u, t):
    popgroup(c, 270, 860, u, -.1, lambda: card(c, 270, 860, 300, 300))
    ctext(c, "training", 270, 840, 40, NAVY, True, clamp((u - .3) / .4))
    for i in range(3):
        c.set_source_rgba(*col([ORANGE, BLUE, LAV][i])); rr(c, 150 + i * 90, 880, 70, 44, 10); c.fill()
    popgroup(c, 800, 860, u, .1, lambda: aichip(c, 800, 860, 250))
    p = clamp((u - .6) / .5)
    for k in range(3):
        f = (p * 1.2 + k * .33) % 1.0
        if p > 0: packet(c, 430 + 230 * f, 860, 32, WHITE if k % 2 else ORANGE_L, clamp(1 - abs(f - .5) * 1.2))

# 2: knowledge can be old, can't see your files
def hero2(c, u, t):
    popgroup(c, 300, 850, u, -.1, lambda: card(c, 300, 850, 360, 330))
    ctext(c, "old news", 300, 780, 42, NAVY, True, clamp((u - .3) / .4))
    # clock
    circle(c, 300, 890, 74, LAV); circle(c, 300, 890, 62, WHITE)
    pline(c, [(300, 890), (300, 842)], NAVY, 8); pline(c, [(300, 890), (338, 902)], NAVY, 8)
    popgroup(c, 780, 850, u, .1, lambda: card(c, 780, 850, 360, 330))
    c.set_source_rgba(*col(ORANGE)); rr(c, 650, 800, 140, 100, 16); c.fill(); rr(c, 650, 785, 70, 30, 10); c.fill()
    ctext(c, "my files", 780, 950, 40, NAVY, True, clamp((u - .3) / .4))
    q = clamp((u - .8) / .4)
    if q > 0:
        circle(c, 860, 790, 50 * back(q), (225, 60, 60)); pline(c, [(840, 770), (880, 810)], WHITE, 10); pline(c, [(880, 770), (840, 810)], WHITE, 10)

# 3: searches a library of documents
def hero3(c, u, t):
    k = 0
    for j in range(2):
        for i in range(4):
            q = clamp((u - .05 - k * .07) / .35); k += 1
            if q <= 0: continue
            doc(c, 255 + i * 177, 770 + j * 230 + 16 * (1 - eo(q)), 140, 190, WHITE, LAV, clamp(q * 2), tilt=(i - 1.5) * .03)
    q = clamp((u - .7) / .5)
    if q > 0: lens(c, 330 + 330 * eio(clamp((u - .8) / 1.4)), 880, 78 * back(q))

# 4: pulls out the pages that match
def hero4(c, u, t):
    hit = {1, 3, 5}
    for i in range(6):
        q = clamp((u - i * .05) / .35)
        if q <= 0: continue
        x = 190 + (i % 3) * 320 + 70; y = 830 + (i // 3) * 60 - 60
        x = 230 + i * 125
        lift = eo(clamp((u - .7) / .6)) * 150 if i in hit else 0
        doc(c, x, 900 - lift, 130, 180, ORANGE_L if i in hit and u > .7 else WHITE, WHITE if i in hit and u > .7 else LAV, clamp(q * 2))
    ctext(c, "best matches", 540, 1060, 46, WHITE, True, clamp((u - 1.2) / .4))

# 5: reads them, writes an answer
def hero5(c, u, t):
    for i in range(3):
        q = clamp((u - i * .1) / .4)
        if q > 0: doc(c, 190, 700 + i * 140 + 12 * (1 - eo(q)), 150, 120, WHITE, LAV, clamp(q * 2))
    popgroup(c, 540, 850, u, .1, lambda: aichip(c, 540, 850, 220))
    for k in range(3):
        f = ((u * .9 - .4) + k * .3) % 1.0
        if u > .4: packet(c, 290 + 150 * f, 840, 28, ORANGE_L, clamp(1 - abs(f - .5) * 1.4 + .3))
    q = clamp((u - .9) / .5)
    if q > 0:
        s = back(q)
        card(c, 860, 850, 270 * s, 200 * s, WHITE, 36)
        ctext(c, "Answer", 860, 850, 40 * s, NAVY, True, clamp(q * 2))

# 6: fresher answers, easier to check
def hero6(c, u, t):
    def f():
        card(c, 540, 830, 740, 420)
    popgroup(c, 540, 830, u, -.1, f)
    q = clamp((u - .3) / .5)
    if q > 0:
        circle(c, 330, 780, 70 * back(q), ORANGE); check(c, 330, 780, 70 * back(q))
        ctext(c, "Fresh facts", 640, 780, 46, NAVY, True, clamp(q * 2))
    q2 = clamp((u - .8) / .5)
    if q2 > 0:
        circle(c, 330, 920, 70 * back(q2), BLUE); check(c, 330, 920, 70 * back(q2))
        ctext(c, "Easy to check", 640, 920, 46, NAVY, True, clamp(q2 * 2))

sent = [
    (0.0, 4.24, "What is RAG? It lets AI look things up before it answers.", ["RAG", "look", "things", "up"]),
    (4.64, 7.96, "A normal AI answers only from what it learned in training.", ["normal", "learned", "training"]),
    (8.16, 11.52, "That knowledge can be old, and it can't see your own files.", ["old", "own", "files"]),
    (11.92, 15.76, "With RAG, the AI first searches a library of documents.", ["RAG", "searches", "library", "documents"]),
    (15.92, 18.12, "It pulls out the pages that match your question.", ["pulls", "pages", "match"]),
    (18.32, 21.6, "Then it reads them and writes an answer from those facts.", ["reads", "answer", "facts"]),
    (21.76, 24.64, "So the answers are fresher, and easier to check.", ["fresher", "easier", "check"]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=28.0, dur=28.8, sentences=sent,
    starts=[0.0, 4.61, 8.13, 11.89, 15.89, 18.29, 21.73, 24.9],
    scenes=[
        dict(bg="orange", small="What is", big="RAG?", hero=hero0),
        dict(bg="white", small="Normal AI uses", big="old training", hero=hero1),
        dict(bg="blue", small="Old facts, no", big="your files", hero=hero2),
        dict(bg="white", small="RAG searches", big="a library", hero=hero3),
        dict(bg="orange", small="It pulls out", big="best matches", hero=hero4),
        dict(bg="white", small="Then it reads", big="and answers", hero=hero5),
        dict(bg="blue", small="Fresher answers", big="easy to check", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom"],
)
