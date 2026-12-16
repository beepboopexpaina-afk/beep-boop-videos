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

KEYS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
def keyboard(c, cx, cy, u, hl=None, kw=84):
    gap = 10
    pw = 10 * kw + 9 * gap + 40; ph = 3 * (kw + gap) + 30
    shadow(c, cx, cy + ph / 2 + 12, pw * .45, 18, .3)
    c.set_source_rgba(*col((24, 34, 96))); rr(c, cx - pw / 2, cy - ph / 2, pw, ph, 36); c.fill()
    for r, row in enumerate(KEYS):
        n = len(row); rw = n * kw + (n - 1) * gap
        for i, ch in enumerate(row):
            x = cx - rw / 2 + i * (kw + gap); y = cy - ph / 2 + 20 + r * (kw + gap)
            on = hl is not None and ch in hl
            c.set_source_rgba(*col(ORANGE if on else (226, 232, 250))); rr(c, x, y, kw, kw, 16); c.fill()
            ctext(c, ch, x + kw / 2, y + kw / 2, 40, WHITE if on else NAVY)

def hero0(c, u, t):
    def f():
        keyboard(c, 540, 930, u)
    popgroup(c, 540, 930, u, -.1, f, rot=-.05)
    for k, (w_, lab) in enumerate(((220, "the"), (250, "next"), (220, "word"))):
        x = 540 + (k - 1) * 290
        p = clamp((u - .5 - k * .22) / .4)
        if p <= 0: continue
        fl = ORANGE if k == 1 else WHITE
        chip(c, x, 690 - 30 * (1 - eo(p)), w_, 90, lab, fl, WHITE if k == 1 else NAVY, 44, clamp(p * 2))

def page(c, cx, cy, w, h, u, lines=5, rot=0.0, hi=()):
    c.save(); c.translate(cx, cy); c.rotate(rot)
    shadow(c, 0, h / 2 + 10, w * .5, 14, .28)
    c.set_source_rgba(*col(WHITE)); rr(c, -w / 2, -h / 2, w, h, 22); c.fill()
    for i in range(lines):
        lw = w - 70 - (i % 3) * 36
        p = clamp((u - i * .08) / .3)
        c.set_source_rgba(*col(ORANGE if i in hi else (200, 208, 236), p)); rr(c, -w / 2 + 35, -h / 2 + 40 + i * 44, lw * p, 16, 8); c.fill()
    c.restore()

def hero1(c, u, t):
    popgroup(c, 330, 820, u, 0, lambda: page(c, 330, 840, 300, 420, u, 7, -.1, (2, 4)), rot=-.15)
    popgroup(c, 540, 810, u, .15, lambda: page(c, 540, 820, 320, 440, u - .15, 7, .02, (1, 5)), rot=.1)
    popgroup(c, 750, 830, u, .3, lambda: page(c, 750, 840, 300, 420, u - .3, 7, .1, (3,)), rot=-.1)
    for k, (w_, lab, x, y) in enumerate(((190, "the", 250, 640), (230, "word", 830, 680), (200, "next", 880, 1060))):
        p = clamp((u - .9 - k * .25) / .4)
        if p > 0: chip(c, x, y + 14 * math.sin(t * 3 + k), w_, 80, lab, ORANGE, WHITE, 40, clamp(p * 2))

def hero2(c, u, t):
    # typed word on the left, dictionary on the right, scan highlight
    def box():
        shadow(c, 300, 1010, 150, 16, .28)
        c.set_source_rgba(*col(WHITE)); rr(c, 100, 780, 400, 230, 36); c.fill()
        ctext(c, "you type", 300, 825, 30, (120, 130, 175), False)
        ctext(c, "helo", 300, 920, 96, NAVY)
    popgroup(c, 300, 890, u, -.1, box, rot=-.08)
    words = ["hole", "help", "hello", "held"]
    for k, wd in enumerate(words):
        p = clamp((u - .3 - k * .18) / .35)
        if p <= 0: continue
        y = 700 + k * 110
        sel = (wd == "hello")
        act = u > 1.4 and sel
        chip(c, 790 + 40 * (1 - eo(p)), y, 330, 88, wd, ORANGE if act else WHITE, WHITE if act else NAVY, 46, clamp(p * 2))
    if u > .9 and u < 1.4:
        p = (u - .9) / .5; yy = 700 + 330 * p
        c.set_source_rgba(*col(ORANGE, .85)); c.set_line_width(6); c.move_to(600, yy); c.line_to(980, yy); c.stroke()
    if u > 1.4:
        pl = clamp((u - 1.4) / .4)
        pline(c, [(520, 900), (600, 810)], ORANGE_L, 8, pl)

def hero3(c, u, t):
    p = clamp(u / .5)
    sw = clamp((u - .9) / .7)
    def f():
        shadow(c, 540, 1010, 340, 22, .3)
        c.set_source_rgba(*col(LAV)); rr(c, 150, 700, 780, 290, 44); c.fill()
    popgroup(c, 540, 850, u, -.1, f, rot=.05)
    # "teh" -> "the": letters swap
    base = 540 - 150
    xs = {"t": base, "e": base + 150, "h": base + 300}
    xe = {"t": base, "h": base + 150, "e": base + 300}
    s = eio(sw)
    for ch in "teh":
        x = xs[ch] + (xe[ch] - xs[ch]) * s
        y = 850 - (60 * math.sin(math.pi * s) if ch in "eh" else 0)
        ctext(c, ch, x, y, 150, ORANGE if s > .99 else NAVY)
    if u > 0.3:
        pl = clamp((u - .3) / .4)
        ctext(c, "closest match: one swap away", 540, 1065, 38, NAVY, True, pl)
    if sw > .99:
        pc = clamp((u - 1.7) / .35)
        circle(c, 880, 735, 46 * back(pc), (60, 180, 110)) if pc > 0 else None
        if pc > 0: pline(c, [(860, 735), (876, 756), (904, 716)], WHITE, 10, pc)

def hero4(c, u, t):
    words = ["See", "you", "at", "the"]
    for k, wd in enumerate(words):
        p = clamp((u - .1 - k * .2) / .35)
        if p <= 0: continue
        x = 215 + k * 200
        chip(c, x, 720 - 24 * (1 - eo(p)), 180, 90, wd, WHITE, NAVY, 40, clamp(p * 2))
    # arrow curve from words to the guess
    pc = clamp((u - .9) / .4)
    if pc > 0:
        pline(c, [(215, 790), (215, 840), (540, 880)], ORANGE_L, 8, pc)
        pline(c, [(615, 790), (615, 840), (540, 880)], ORANGE_L, 8, pc)
    opts = [("park", 300, .4), ("gym", 780, .25), ("mall", 540, 1.0)]
    for k, (lab, x, win) in enumerate(opts):
        p = clamp((u - 1.1 - k * .15) / .35)
        if p <= 0: continue
        y = 960 if k == 2 else 1030
        big = k == 2
        sel = big and u > 1.9
        chip(c, x if k < 2 else 540, 880 if big else 1020, 300 if big else 200, 100 if big else 80, lab, ORANGE if sel else WHITE, WHITE if sel else NAVY, 52 if big else 38, clamp(p * 2))

def hero5(c, u, t):
    items = [("ok", 200, 80, 40, LAV, NAVY), ("thanks", 330, 100, 50, LAV, NAVY), ("Your name", 560, 150, 74, ORANGE, WHITE)]
    pos = [(250, 700), (830, 740), (540, 880)]
    for k, (lab, w_, h_, sz, fl, tc) in enumerate(items):
        p = clamp((u - .1 - k * .35) / .5)
        if p <= 0: continue
        x, y = pos[k]
        s = .6 + .4 * back(p)
        c.save(); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
        chip(c, x, y + 10 * math.sin(t * 3 + k), w_, h_, lab, fl, tc, sz, clamp(p * 2)); c.restore()
    # frequency ticks under: more taps = bigger
    for k in range(3):
        p = clamp((u - 1.3 - k * .2) / .3)
        if p > 0:
            pline(c, [(430 + k * 110, 1040), (430 + k * 110, 1040 - 70 * eo(p))], ORANGE_L, 24, 1)
    ctext(c, "typed a lot = remembered", 540, 1085, 36, WHITE, False, clamp((u - 1.7) / .4))

def hero6(c, u, t):
    p = clamp(u / .5)
    r = 190 * back(p)
    pul = 1 + .04 * math.sin(t * 5)
    shadow(c, 540, 1060, 220, 20, .3)
    if r > 1:
        circle(c, 540, 840, r * pul + 26, WHITE, .18)
        circle(c, 540, 840, r * pul, WHITE)
    ck = clamp((u - 1.6) / .35)
    if ck < 1:
        ctext(c, "?", 540, 845, 260, ORANGE, True, clamp(p * 2) * (1 - ck))
    if ck > 0:
        circle(c, 540, 840, 190 * back(ck), (60, 180, 110))
        pline(c, [(450, 840), (518, 910), (640, 770)], WHITE, 26, ck)
    for k in range(5):
        a = k * 1.26 + t * .6; q = clamp((u - .5 - k * .12) / .3)
        if q > 0 and ck < 1:
            circle(c, 540 + 280 * math.cos(a), 840 + 280 * math.sin(a), 11, ORANGE_L, q * (1 - ck))

sent = [
    (0.0, 3.19, "Your keyboard is a tiny AI guessing your next word.", ["keyboard", "tiny", "ai", "guessing"]),
    (3.96, 7.82, "It learned from huge piles of text which words usually come together.", ["learned", "huge", "text", "together"]),
    (8.61, 11.49, "As you type, it compares your letters with real words.", ["compares", "letters", "real"]),
    (12.29, 16.22, "Not a real word? It picks the closest match, just a letter or two away.", ["closest", "match", "away"]),
    (17.04, 20.13, "Then it reads the words before it, to choose the likeliest fit.", ["reads", "before", "likeliest"]),
    (20.95, 23.87, "It also remembers the words you type most, like your name.", ["remembers", "most", "name"]),
    (24.70, 28.74, "So autocorrect isn't reading your mind. It's making a smart guess.", ["mind", "smart", "guess"]),
]
CONFIG = dict(
    audio=os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice.wav"), voice_end=32.33, dur=33.2, sentences=sent,
    starts=[0.0, 3.93, 8.58, 12.26, 17.01, 20.92, 24.67, 29.19],
    scenes=[
        dict(bg="orange", small="Your keyboard is", big="a tiny AI", hero=hero0),
        dict(bg="white", small="It learned from", big="piles of text", hero=hero1),
        dict(bg="blue", small="It compares your", big="letters to words", hero=hero2),
        dict(bg="white", small="Not a real word?", big="closest match", hero=hero3),
        dict(bg="blue", small="It reads the words", big="before it", hero=hero4),
        dict(bg="white", small="It remembers", big="your favourites", hero=hero5),
        dict(bg="orange", small="Not mind reading", big="a smart guess", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "zoom", "ring", "pushy"],
)
