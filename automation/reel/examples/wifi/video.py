import sys, math
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import engine as E
from engine import *
HC = E.HC
def draw_hero(k, c, u, t):
    cx, cy = HC
    if k == 0:   # invisible radio
        d = 1 + 0.06 * clamp(u / 3)
        for i, r in enumerate((230, 330, 430)):    # faint dashed rings = invisible radio
            c.save(); c.set_source_rgba(1, 1, 1, .28 - i * .06); c.set_line_width(5); c.set_dash([14, 22], t * 40 * (1 + i * .3))
            c.new_sub_path(); c.arc(cx, cy + 10, r * clamp((u + .3) / .6) * d, 0, 2 * math.pi); c.stroke(); c.restore()
        popgroup(c, cx, cy + 10, u, -0.15, lambda: router(c, cx, cy + 10, 470, tip=NAVY, ant=(255, 255, 255), wig=0.04 * math.sin(t * 5)), drift=d - 1, rot=-.12)
    elif k == 1:  # data -> waves
        popgroup(c, 230, cy, u, -0.10, lambda: cloud(c, 230, cy, 300), rot=-.08)
        popgroup(c, 560, cy + 20, u, 0.02, lambda: router(c, 560, cy + 20, 330, tip=ORANGE, ant=(80, 92, 150), led=ORANGE), drift=.04 * clamp(u / 3))
        if u > 0.15:
            for i in range(4):
                f = ((t * 0.9 + i / 4) % 1.0)
                x = 330 + f * 140; packet(c, x, cy + 20, 22, ORANGE, clamp(1 - abs(f - .5) * 1.2))
            pline(c, [(335, cy + 20), (470, cy + 20)], (170, 182, 225), 4, .7)
            for j, a_ in enumerate((0.55, 0.4)):
                sinewave(c, 760, 1010, cy + 20 + (j - .5) * 70, 26, 90, t * 7 + j * 2, ORANGE, 8, clamp((u - .3 - j * .1) / .4) * (.95 - j * .3))
    elif k == 2:  # spread in every direction
        rp = (t * 0.55) % 1.0
        for i in range(4):
            f = (rp + i / 4) % 1.0
            circle_a = (1 - f) * .55
            c.set_source_rgba(1, 1, 1, circle_a); c.set_line_width(8)
            c.new_sub_path(); c.arc(cx, cy, 60 + f * 380, 0, 2 * math.pi); c.stroke()
        popgroup(c, cx, cy, u, -0.1, lambda: router(c, cx, cy, 250, tip=ORANGE, ant=(255, 255, 255), led=ORANGE), rot=.1)
        for i, (kind, x, y) in enumerate((("phone", 180, 730), ("laptop", 900, 745), ("tablet", 170, 1030), ("speaker", 905, 1010))):
            popgroup(c, x, y, u, 0.15 + i * 0.14, lambda kind=kind, x=x, y=y: (rr(c, x - 85, y - 85, 170, 170, 40), c.set_source_rgba(1, 1, 1, .95), c.fill(), glyph(c, kind, x, y, .85)))
    elif k == 3:  # tiny antenna
        popgroup(c, 230, cy + 120, u, -0.1, lambda: router(c, 230, cy + 120, 280, tip=ORANGE), rot=-.1)
        arcs(c, 300, cy + 90, 70, 330, 4, (t * .5) % 1, -0.6, 0.6, ORANGE, 8, clamp((u + .1) / .3))
        popgroup(c, 800, cy + 70, u, 0.05, lambda: phone(c, 800, cy + 70, 250, 470, bars=min(3, 1 + max(0, u - .6) * 2), mast=True, glow=.5 + .5 * math.sin(t * 6)), rot=.1)
        if u > 0.8:
            for i in range(5):
                f = (t * 1.1 + i / 5) % 1.0
                packet(c, 800 + 240 * (1 - f) * .0 + (1 - f) * 0, cy + 70 - 190 + f * 330, 20, ORANGE_L, clamp(min(f * 5, (1 - f) * 4)))
            sp = sprite("antenna", 38, True);
    elif k == 4:  # both ways
        popgroup(c, 230, cy, u, -0.1, lambda: router(c, 230, cy, 290, tip=NAVY, ant=(255, 255, 255)), rot=-.1)
        popgroup(c, 840, cy, u, 0.0, lambda: phone(c, 840, cy, 210, 400, bars=3), rot=.1)
        for lane, (y, a_, color_) in enumerate(((cy - 70, 1, WHITE), (cy + 70, -1, NAVY))):
            pline(c, [(370, y), (700, y)], WHITE if lane == 0 else NAVY, 4, .35)
            for i in range(4):
                f = (t * .8 * 1 + i / 4) % 1.0
                f = f if a_ > 0 else 1 - f
                packet(c, 370 + f * 330, y, 28, color_, clamp(min(f * 5, (1 - f) * 5)) * clamp((u - .1 - lane * .25) / .3))
    elif k == 5:  # walls weaken
        popgroup(c, 190, cy, u, -0.1, lambda: router(c, 190, cy, 250, tip=ORANGE, ant=(255, 255, 255)), rot=-.1)
        def wall():
            for r_ in range(5):
                for q in range(2):
                    x = 480 + q * 56 - (28 if r_ % 2 else 0); y = cy - 170 + r_ * 66
                    c.set_source_rgba(*col((196, 110, 72) if (r_ + q) % 2 else (176, 92, 58))); rr(c, x, y, 52, 60, 6); c.fill()
        popgroup(c, 530, cy, u, 0.05, wall)
        for i, (r0, al, wd) in enumerate(((60, 1.0, 9), (130, .85, 8), (200, .7, 6))):
            f = ((t * .6 + i * .27) % 1.0)
            rad = 60 + f * 330
            weak = 1.0 if rad < 290 else .3
            c.set_source_rgba(1, 1, 1, (1 - f) * .85 * weak * clamp((u + .1) / .3)); c.set_line_width(9 if rad < 290 else 4)
            c.new_sub_path(); c.arc(260, cy, rad, -0.55, 0.55); c.stroke()
        bars = 3 - 2 * eio((u - .8) / 1.8)
        popgroup(c, 870, cy + 20, u, 0.1, lambda: phone(c, 870, cy + 20, 200, 380, bars=bars))
        if u > 1.0:
            sp = sprite("far room", 34, True);
    elif k == 6:  # many devices
        kinds = ["phone", "laptop", "tablet", "watch", "bulb", "speaker", "tv", "cam"]
        for i, kind in enumerate(kinds):
            gx = 190 + (i % 4) * 233; gy = 740 + (i // 4) * 235
            popgroup(c, gx, gy, u, 0.12 + i * 0.27, lambda kind=kind, gx=gx, gy=gy: (c.set_source(vgrad(c, gy - 90, gy + 90, (255, 255, 255), (214, 223, 247))), rr(c, gx - 90, gy - 90, 180, 180, 44), c.fill(), glyph(c, kind, gx, gy, .9)), rot=.15)
    elif k == 7:  # outro
        pass


sent = [
    (0.00, 2.72, "Your Wi-Fi is just invisible radio.", ["wi-fi", "invisible", "radio"]),
    (3.03, 5.94, "Your router turns internet data into radio waves.", ["router", "data", "radio", "waves"]),
    (6.24, 9.15, "Those waves spread through the air in every direction.", ["spread", "every", "direction"]),
    (9.46, 13.69, "Your phone has a tiny antenna that catches them and turns them back into data.", ["antenna", "catches", "data"]),
    (13.94, 17.26, "And it works both ways, so your phone talks back the same.", ["both", "ways", "back"]),
    (17.60, 21.94, "Walls and distance make the signal weaker, which is why it drops in the far room.", ["walls", "distance", "weaker", "drops"]),
    (22.38, 24.97, "How many devices are on your Wi-Fi right now?", ["devices", "wi-fi"]),
]
def mk(k): return lambda c, u, t: draw_hero(k, c, u, t)
HEAD = [("Your Wi-Fi is just", "invisible radio"), ("Data becomes", "radio waves"), ("Waves spread", "every direction"),
        ("A tiny antenna", "catches them"), ("It works", "both ways"), ("Walls & distance", "weaken the signal"), ("How many devices", "are on your Wi-Fi?")]
BGS = ["orange", "white", "blue", "white", "orange", "blue", "white"]
LABELS = {1: [("internet", 230, HC[1] + 190, .3, True)], 3: [("antenna", 800, HC[1] - 295, .8, False)], 5: [("far room", 870, HC[1] + 254, 1.0, False)]}
CONFIG = dict(audio=os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice.wav")  # final voice-over incl. the voiced outro line, voice_end=28.45, dur=28.6, sentences=sent,
    starts=[0.0, 3.0, 6.22, 9.44, 13.92, 17.58, 22.36, 25.2],
    scenes=[dict(bg=BGS[k], small=HEAD[k][0], big=HEAD[k][1], hero=mk(k), labels=LABELS.get(k, [])) for k in range(7)],
    trans=["zoom", "ring", "pushx", "wipe", "zoom", "ring", "pushy"])
