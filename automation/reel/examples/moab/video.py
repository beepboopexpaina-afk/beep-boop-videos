import sys, math, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import engine as E
from engine import *
import cairocffi as cairo
_s = importlib.util.spec_from_file_location("h", os.path.join(HERE, "..", "day20-system-prompt", "video.py"))
h = importlib.util.module_from_spec(_s); _s.loader.exec_module(h)
ctext, chip, card, arrow = h.ctext, h.chip, h.card, h.arrow

def hero0(c, u, t):  # USA -> Iran
    q = clamp(u / .4)
    if q > 0: chip(c, 260, 820, 300 * back(q), 120, "USA", NAVY, WHITE, 54, clamp(q * 2))
    q = clamp((u - .35) / .4)
    if q > 0: arrow(c, 430, 820, 430 + 220 * eo(q), 820, WHITE, 14, clamp(q * 2))
    q = clamp((u - .7) / .4)
    if q > 0: chip(c, 820, 820, 300 * back(q), 120, "IRAN", WHITE, NAVY, 54, clamp(q * 2))

def hero1(c, u, t):  # names
    def f():
        card(c, 540, 830, 820, 470, WHITE)
        ctext(c, "GBU-43", 540, 690, 110, NAVY)
        ctext(c, "MOAB", 540, 810, 110, ORANGE)
        ctext(c, "Massive Ordnance", 540, 920, 46, NAVY, False)
        ctext(c, "Air Blast", 540, 980, 46, NAVY, False)
    popgroup(c, 540, 830, u, -.06, f)

def hero2(c, u, t):  # weight bar
    q = clamp(u / .35)
    if q > 0: ctext(c, "about 9.8 tonnes", 540, 690, 76, WHITE, True, clamp(q * 2))
    q = clamp((u - .25) / .6)
    x0, w, y = 150, 780, 850
    c.set_source_rgba(*col(WHITE, .95)); rr(c, x0, y, w, 130, 30); c.fill()
    if q > 0:
        c.set_source_rgba(*col(ORANGE)); rr(c, x0, y, w * .87 * eo(q), 130, 30); c.fill()
    q = clamp((u - .8) / .3)
    if q > 0: ctext(c, "mostly explosive", 540, 1035, 54, WHITE, True, clamp(q * 2))

def hero3(c, u, t):  # burst above ground
    c.set_source_rgba(*col(NAVY)); c.rectangle(0, 950, 1080, 50); c.fill()
    q = clamp(u / .45)
    by = 620 + 290 * eo(q)
    circle(c, 540, by, 46, NAVY)
    q2 = clamp((u - .45) / .55)
    if q2 > 0:
        for i, (r, a) in enumerate([(120, .9), (230, .6), (340, .35)]):
            rr_ = r * eo(clamp(q2 * 1.2 - i * .15))
            if rr_ > 0:
                c.set_source_rgba(*col(ORANGE, a * (1 - .4 * q2))); c.new_path(); c.arc(540, 950, rr_, math.pi, 2 * math.pi); c.fill()
        pline(c, [(200, 950), (880, 950)], WHITE, 8, clamp(q2 * 2))
    q3 = clamp((u - .8) / .3)
    if q3 > 0: chip(c, 540, 1040, 640, 84, "wide, not deep", WHITE, NAVY, 42, clamp(q3 * 2))

def hero4(c, u, t):  # 2017 Afghanistan
    q = clamp(u / .4)
    if q > 0: popgroup(c, 540, 720, u, 0, lambda: chip(c, 540, 720, 420, 150, "2017", NAVY, WHITE, 90))
    q = clamp((u - .4) / .4)
    if q > 0: chip(c, 540, 930, 620 * back(q), 110, "Afghanistan", WHITE, NAVY, 54, clamp(q * 2))
    q = clamp((u - .8) / .3)
    if q > 0: ctext(c, "only earlier combat use", 540, 1040, 44, WHITE, True, clamp(q * 2))

def hero5(c, u, t):  # island
    q = clamp(u / .4)
    c.set_source_rgba(*col(WHITE, .35)); rr(c, 90, 900, 900, 170, 60); c.fill()
    for i in range(4):
        pline(c, [(140 + i * 220, 1010), (190 + i * 220, 990), (240 + i * 220, 1010)], WHITE, 8, .8)
    def f():
        c.set_source_rgba(*col(ORANGE)); c.new_path(); c.save(); c.translate(540, 880); c.scale(1, .32); c.arc(0, 0, 300, 0, 2 * math.pi); c.restore(); c.fill()
    popgroup(c, 540, 880, u, 0, f)
    q = clamp((u - .4) / .4)
    if q > 0: chip(c, 540, 690, 640 * back(q), 110, "IRGC site", NAVY, WHITE, 52, clamp(q * 2))
    q = clamp((u - .7) / .3)
    if q > 0: arrow(c, 540, 760, 540, 800, NAVY, 12, clamp(q * 2))

def hero6(c, u, t):  # unconfirmed
    def f():
        h.bubble(c, 540, 780, 520, 300, "", WHITE, NAVY, 40, 1.0, -1)
        ctext(c, "?", 540, 780, 220, ORANGE, True)
    popgroup(c, 540, 780, u, 0, f)
    q = clamp((u - .45) / .4)
    if q > 0: chip(c, 540, 1020, 760 * back(q), 100, "not confirmed yet", NAVY, WHITE, 46, clamp(q * 2))

def hero7(c, u, t):  # GBU-43 wide vs GBU-57 deep
    q = clamp(u / .4)
    if q > 0: chip(c, 540, 650, 420 * back(q), 90, "GBU-43", ORANGE, WHITE, 46, clamp(q * 2))
    q = clamp((u - .2) / .4)
    if q > 0:
        arrow(c, 340, 780, 340 - 0, 780, NAVY, 12, 0)
        arrow(c, 540, 780, 540 - 200 * eo(q), 780, NAVY, 12, clamp(q * 2)); arrow(c, 540, 780, 540 + 200 * eo(q), 780, NAVY, 12, clamp(q * 2))
    q = clamp((u - .5) / .4)
    if q > 0: chip(c, 540, 890, 420 * back(q), 90, "GBU-57", NAVY, WHITE, 46, clamp(q * 2))
    q = clamp((u - .7) / .4)
    if q > 0: arrow(c, 540, 950, 540, 950 + 80 * eo(q), WHITE, 12, clamp(q * 2))

sent = [
    (0.24, 4.48, "The US says it just dropped its Mother of All Bombs on Iran.", ["US", "Mother", "Bombs", "Iran."]),
    (4.72, 10.84, "Its real name is the GBU-43, or MOAB: Massive Ordnance Air Blast.", ["GBU-43,", "MOAB:", "Massive", "Blast."]),
    (11.04, 15.28, "It weighs nearly ten tonnes, and most of that is explosive.", ["ten", "tonnes,", "explosive."]),
    (15.52, 20.44, "It bursts just above the ground, so the blast spreads wide instead of digging deep.", ["above", "wide", "deep."]),
    (20.64, 25.6, "It was used in combat only once before, in Afghanistan, in 2017.", ["once", "Afghanistan,", "2017."]),
    (25.68, 31.04, "This time, the US says the target was a Revolutionary Guard site on an Iranian island.", ["Revolutionary", "Guard", "island."]),
    (31.12, 34.16, "No damage or casualty figures are confirmed yet.", ["No", "casualty", "yet."]),
    (34.24, 39.68, "Not to be confused with the GBU-57, the bunker buster built to dig deep.", ["GBU-57,", "bunker", "buster", "deep."]),
]
CONFIG = dict(
    audio=os.path.join(HERE, "voice.wav"), voice_end=39.68, dur=42.2, sentences=sent,
    starts=[0.0, 4.69, 11.01, 15.49, 20.61, 25.65, 31.09, 34.21, 39.95],
    scenes=[
        dict(bg="orange", small="A US strike", big="on Iran", hero=hero0),
        dict(bg="white", small="Its real name", big="GBU-43 MOAB", hero=hero1),
        dict(bg="blue", small="Nearly ten", big="tonnes", hero=hero2),
        dict(bg="white", small="Blast above", big="the ground", hero=hero3),
        dict(bg="orange", small="Used once", big="before", hero=hero4),
        dict(bg="blue", small="The US says", big="an IRGC site", hero=hero5),
        dict(bg="white", small="Damage and", big="casualties", hero=hero6),
        dict(bg="orange", small="Not the same as", big="the GBU-57", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "pushy", "ring", "zoom", "pushx"],
    outro=dict(l1="Simple", l2="Explainers", sub1="Facts from reports,", sub2="check the sources."),
)
