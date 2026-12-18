import sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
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

def mic(c, cx, cy, s=1.0, body=NAVY, grill=ORANGE):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    shadow(c, 0, 150, 80, 12, .28)
    c.set_source_rgba(*col(body)); rr(c, -55, -120, 110, 170, 55); c.fill()
    for i in range(4):
        pline(c, [(-34, -85 + i * 28), (34, -85 + i * 28)], grill, 7)
    c.set_source_rgba(*col(body)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(0, 10, 82, 0.1 * math.pi, 0.9 * math.pi); c.stroke()
    pline(c, [(0, 92), (0, 140)], body, 14); pline(c, [(-50, 142), (50, 142)], body, 14)
    c.restore()

# 0: AI doesn't hear words, it sees sound shapes
def hero0(c, u, t):
    p = clamp(u / .5)
    def f():
        card(c, 540, 850, 760, 340)
        for i in range(21):
            hh = 40 + 110 * abs(math.sin(i * .7 + 1.3)) * (0.35 + 0.65 * abs(math.sin(i * .31 + 2)))
            hh *= 1 + .12 * math.sin(t * 6 + i)
            pline(c, [(540 - 300 + i * 30, 850 - hh / 2), (540 - 300 + i * 30, 850 + hh / 2)], ORANGE if i % 3 == 0 else BLUE, 14)
    popgroup(c, 540, 850, u, -.1, f, rot=-.04)
    q = clamp((u - .7) / .4)
    if q > 0:
        chip(c, 540, 630 - 20 * (1 - eo(q)), 280, 90, "words", LAV, NAVY, 46, clamp(q * 2))
        k = clamp((u - 1.2) / .3)
        if k > 0: pline(c, [(400, 665), (680, 595)], ORANGE, 12, 1) if False else pline(c, [(420 + 0, 600 + 0), (420 + 240 * k, 600 + 0)] , ORANGE, 12, 1) if False else None
        if k > 0: pline(c, [(405, 630), (405 + 270 * k, 630)], ORANGE, 12, 1)

# 1: voice makes waves in the air
def hero1(c, u, t):
    mo = clamp(u / .4)
    circle(c, 190, 840, 110 * back(mo), WHITE)
    ctext(c, "voice", 190, 840, 40, NAVY, True, clamp(mo * 2))
    for k in range(3):
        sw = clamp((u - .2 - k * .12) / .5)
        if sw > 0:
            sinewave(c, 330, 330 + 600 * sw, 840 + (k - 1) * 120, 48 - 8 * abs(k - 1), 130, t * 7 + k, WHITE if k != 1 else ORANGE_L, 10)

# 1b: microphone turns waves into numbers
def hero1b(c, u, t):
    sw = clamp(u / .4)
    if sw > 0: sinewave(c, 70, 70 + 170 * sw, 840, 40, 90, t * 7, BLUE, 10)
    popgroup(c, 400, 840, u, .1, lambda: mic(c, 400, 830, 1.0), rot=.05)
    for k, v in enumerate(("0.3", "-0.6", "0.9")):
        q = clamp((u - .9 - k * .25) / .35)
        if q > 0:
            chip(c, 810, 700 + k * 130 + 20 * (1 - eo(q)), 240, 96, v, ORANGE, WHITE, 46, clamp(q * 2))

# 2: slice into tiny pieces
def hero2(c, u, t):
    x0, x1, y = 90, 990, 830
    def f():
        card(c, 540, y, 900, 330)
    popgroup(c, 540, y, u, -.1, f)
    sw = clamp(u / .6)
    if sw > 0:
        sinewave(c, x0 + 30, x0 + 30 + 840 * sw, y, 80, 150, 0, BLUE, 10)
    n = 12
    for i in range(n + 1):
        q = clamp((u - .5 - i * .06) / .25)
        if q > 0:
            x = x0 + 30 + 840 * i / n
            pline(c, [(x, y - 130 * q), (x, y + 130 * q)], ORANGE, 6)
    hi = int(clamp((u - 1.4) / .9) * (n - 1))
    if u > 1.3:
        c.set_source_rgba(*col(ORANGE, .35)); rr(c, x0 + 30 + 840 * hi / n, y - 130, 840 / n, 260, 8); c.fill()
    ctext(c, "a fraction of a second each", 540, 1045, 42, WHITE, True, clamp((u - 1.0) / .4))

# 3: each piece becomes a picture of pitches (spectrogram)
def hero3(c, u, t):
    cols, rows = 11, 6
    w, h = 78, 44
    def f():
        card(c, 540, 775, 900, 380)
    popgroup(c, 540, 840, u, -.1, f, rot=.04)
    for i in range(cols):
        q = clamp((u - .3 - i * .07) / .3)
        if q <= 0: continue
        for j in range(rows):
            v = abs(math.sin(i * .9 + j * 1.7)) * abs(math.cos(j * .5 + i * .3))
            v = clamp(v * 1.4 - .1 * j * .3 + .1)
            cc = (int(LAV[0] + (ORANGE[0] - LAV[0]) * v), int(LAV[1] + (ORANGE[1] - LAV[1]) * v), int(LAV[2] + (ORANGE[2] - LAV[2]) * v))
            x = 540 - cols * (w + 6) / 2 + i * (w + 6)
            y = 775 - rows * (h + 6) / 2 + (rows - 1 - j) * (h + 6)
            c.set_source_rgba(*col(cc, clamp(q * 2))); rr(c, x, y, w, h, 12); c.fill()
    chip(c, 540, 1040, 420, 90, "a sound shape", ORANGE, WHITE, 44, clamp((u - 1.3) / .4))

# 4: match shapes to learned sounds
def hero4(c, u, t):
    def f():
        card(c, 270, 830, 340, 340, WHITE, 36)
        for i in range(4):
            for j in range(4):
                v = abs(math.sin(i * 1.3 + j * .8))
                c.set_source_rgba(*col(ORANGE if v > .55 else LAV)); rr(c, 140 + i * 66, 700 + j * 66, 56, 56, 10); c.fill()
    popgroup(c, 270, 830, u, -.1, f, rot=-.05)
    for k, lab in enumerate(("sh", "ee", "p")):
        q = clamp((u - .5 - k * .25) / .35)
        if q <= 0: continue
        y = 660 + k * 115
        chip(c, 800 + 30 * (1 - eo(q)), y, 250, 96, lab, WHITE, NAVY, 52, clamp(q * 2))
        if k == 1 and u > 1.5:
            pl = clamp((u - 1.5) / .4)
            pline(c, [(450, 830), (450 + 100 * pl, 830 + (y - 830) * pl)], ORANGE_L, 8)
            chip(c, 800, y, 250, 96, lab, ORANGE, WHITE, 52)
    ctext(c, "learned from recorded speech", 540, 1045, 40, WHITE, False, clamp((u - 1.2) / .4))

# 5: likeliest sentence wins
def hero5(c, u, t):
    a = clamp((u - .1) / .4); b = clamp((u - .5) / .4); win = clamp((u - 1.6) / .4)
    if b > 0:
        chip(c, 540, 700 + 20 * (1 - eo(b)), 740, 96, "wreck a nice beach", LAV, NAVY, 38, clamp(b * 2) * (1 - .5 * win))
    if a > 0:
        chip(c, 540, 860 + 20 * (1 - eo(a)), 740, 96, "recognize speech", ORANGE if win > .5 else WHITE, WHITE if win > .5 else NAVY, 40, clamp(a * 2))
    if win > 0:
        circle(c, 880, 1010, 54 * back(win), (60, 180, 110))
        pline(c, [(858, 1010), (874, 1032), (906, 990)], WHITE, 10, win)
    ctext(c, "which one makes sense?", 540, 1010, 40, NAVY, False, clamp((u - .9) / .4) * (1 - win))

# 6: voice typing is matching patterns
def hero6(c, u, t):
    def f():
        card(c, 540, 770, 820, 300, WHITE, 44)
    popgroup(c, 540, 830, u, -.1, f)
    words = ["Hello,", "how", "are", "you?"]
    pos = [(250, 790), (470, 790), (610, 790), (270, 890)]
    for k, wd in enumerate(words):
        q = clamp((u - .4 - k * .3) / .3)
        if q > 0:
            ctext(c, wd, [250, 470, 600, 790][k] if k < 3 else 270, 790 if k < 3 else 890, 70, NAVY, True, q) if False else None
    line1 = "Hello, how are you?"
    n = int(len(line1) * clamp((u - .3) / 1.1))
    ctext(c, line1[:n] if n else " ", 540 - (len(line1) - n) * 0, 830, 66, NAVY, True, 1) if False else None
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(66)
    xb, yb, tw, th, _, _ = c.text_extents(line1)
    c.set_source_rgba(*col(NAVY)); c.move_to(540 - tw / 2 - xb, 770 - yb - th / 2)
    c.show_text(line1[:n])
    if int(t * 2) % 2 == 0 and n < len(line1):
        c.set_source_rgba(*col(ORANGE)); rr(c, 540 - tw / 2 + c.text_extents(line1[:n])[4] + 6, 735, 8, 76, 4); c.fill()
    q = clamp((u - .1) / .5)
    circle(c, 540, 1000, 60 * back(q), ORANGE)
    if q > .5:
        mic(c, 540, 1010, .36, WHITE, ORANGE)
    for k in range(3):
        arcs(c, 540, 1040, 80 + 24 * k, 1.2, 1, 0, .6, .6, WHITE, 6) if False else None

sent = [
    (0.0, 3.76, "AI doesn't hear words. It sees sound shapes.", ["hear", "words", "sound", "shapes"]),
    (4.00, 7.12, "When you speak, your voice makes waves in the air.", ["voice", "waves", "air"]),
    (7.20, 10.16, "A microphone turns those waves into numbers.", ["microphone", "waves", "numbers"]),
    (10.24, 15.28, "The AI slices them into tiny pieces, each a fraction of a second.", ["slices", "tiny", "pieces"]),
    (15.36, 19.2, "Each piece becomes a picture of its pitches, a sound shape.", ["picture", "pitches", "shape"]),
    (19.28, 24.4, "Then it matches those shapes to sounds it learned from huge amounts of recorded speech.", ["matches", "learned", "huge", "speech"]),
    (24.48, 28.24, "Sounds become words, and the likeliest sentence wins.", ["words", "likeliest", "wins"]),
    (28.36, 32.32, "So voice typing isn't hearing you. It's matching patterns.", ["voice", "typing", "matching", "patterns"]),
]
CONFIG = dict(
    audio=os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice.wav"), voice_end=35.61, dur=36.4, sentences=sent,
    starts=[0.0, 3.97, 7.17, 10.21, 15.33, 19.25, 24.45, 28.33, 32.46],
    scenes=[
        dict(bg="orange", small="AI doesn't hear", big="sound shapes", hero=hero0),
        dict(bg="blue", small="Your voice makes", big="waves in air", hero=hero1),
        dict(bg="white", small="A microphone makes", big="numbers", hero=hero1b),
        dict(bg="blue", small="Sliced into", big="tiny pieces", hero=hero2),
        dict(bg="white", small="Each piece is", big="a picture", hero=hero3),
        dict(bg="blue", small="Shapes matched to", big="learned sounds", hero=hero4),
        dict(bg="white", small="The likeliest", big="sentence wins", hero=hero5),
        dict(bg="orange", small="Voice typing is", big="pattern matching", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
)
