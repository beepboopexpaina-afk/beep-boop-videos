import sys, math
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import engine as E
from engine import *
import cairocffi as cairo

def ctext(c, s, x, y, size, color, bold=True, a=1.0):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xb, yb, w, h, _, _ = c.text_extents(s)
    c.set_source_rgba(*col(color, a)); c.move_to(x - w / 2 - xb, y - yb - h / 2); c.show_text(s)

CX, CY = 540, 905

def target(c, cx, cy, r, ring_cols):
    shadow(c, cx, cy + r * .95, r * .9, r * .12, .25)
    for i, (rad, colr) in enumerate(zip((1.0, .76, .52, .30, .12), ring_cols)):
        circle(c, cx, cy, r * rad, colr)

def arrow(c, tip, u, u_hit, ang=-0.55, dist=1100, length=210, col_s=NAVY):
    """arrow flying in from direction ang to land with its tip at `tip` at time u_hit"""
    p = clamp((u - (u_hit - .30)) / .30)
    if p <= 0: return
    e = p * p
    dx, dy = math.cos(ang), math.sin(ang)
    off = (1 - e) * dist
    wob = 6 * math.exp(-max(0, u - u_hit) * 7) * math.sin((u - u_hit) * 40) if u > u_hit else 0
    tx = tip[0] + dx * off; ty = tip[1] + dy * off + wob
    pline(c, [(tx, ty), (tx + dx * length, ty + dy * length)], col_s, 11)
    circle(c, tx, ty, 8, col_s)
    for k_, cc in ((0, ORANGE), (1, WHITE)):
        bx, by = tx + dx * (length - 14 - k_ * 22), ty + dy * (length - 14 - k_ * 22)
        nx, ny = -dy, dx
        c.set_source_rgba(*col(cc)); c.move_to(bx, by); c.line_to(bx + dx * 34 + nx * 22, by + dy * 34 + ny * 22); c.line_to(bx + dx * 34 - nx * 22, by + dy * 34 - ny * 22); c.close_path(); c.fill()

def star(c, x, y, r, color, a=1.0):
    c.set_source_rgba(*col(color, a)); c.new_sub_path()
    for i in range(8):
        rr_ = r if i % 2 == 0 else r * .38; ang = i * math.pi / 4 - math.pi / 2
        (c.move_to if i == 0 else c.line_to)(x + rr_ * math.cos(ang), y + rr_ * math.sin(ang))
    c.close_path(); c.fill()

RINGS_O = (WHITE, (255, 214, 184), WHITE, (255, 214, 184), NAVY)

def hero0(c, u, t):
    popgroup(c, CX, CY, u, -0.1, lambda: target(c, CX, CY, 250, RINGS_O), rot=.1)
    for k_, (tip, uh) in enumerate((((CX + 120, CY - 110), .9), ((CX - 90, CY + 70), 1.9), ((CX + 8, CY - 6), 2.9))):
        arrow(c, tip, u, uh)

def tile_shape(c, kind, x, y, s, color):
    if kind == 0: circle(c, x, y, s * .30, color)
    elif kind == 1:
        c.set_source_rgba(*col(color)); c.move_to(x, y - s * .33); c.line_to(x + s * .33, y + s * .27); c.line_to(x - s * .33, y + s * .27); c.close_path(); c.fill()
    elif kind == 2: c.set_source_rgba(*col(color)); rr(c, x - s * .27, y - s * .27, s * .54, s * .54, s * .08); c.fill()
    else: star(c, x, y, s * .36, color)

def hero1(c, u, t):
    cols = (ORANGE, BLUE, NAVY, (80, 170, 120))
    n = 0
    for j in range(3):
        for i in range(6):
            x = CX + (i - 2.5) * 140; y = 735 + j * 140
            idx = j * 6 + i; d = 0.05 + idx * 0.075
            def tile(x=x, y=y, idx=idx):
                c.set_source(vgrad(c, y - 60, y + 60, (255, 255, 255), (214, 223, 247))); rr(c, x - 60, y - 60, 120, 120, 28); c.fill()
                tile_shape(c, idx % 4 if (idx // 4) % 2 == 0 else (idx + 1) % 4, x, y, 120, cols[(idx * 3) % 4])
            popgroup(c, x, y, u, d, tile, dur=.35, rot=.2 * (1 if idx % 2 else -1))

def hero2(c, u, t):
    wob = .05 * math.sin(t * 4)
    def bubble():
        c.save(); c.translate(CX, CY - 10); c.rotate(wob)
        shadow(c, 0, 190, 200, 24, .3)
        c.set_source_rgba(1, 1, 1, 1); rr(c, -230, -170, 460, 320, 90); c.fill()
        c.move_to(-60, 140); c.line_to(-110, 230); c.line_to(20, 150); c.close_path(); c.fill()
        ctext(c, "?", 0, -10, 250, ORANGE); c.restore()
    popgroup(c, CX, CY, u, -.05, bubble, rot=-.2)
    for i in range(3):
        a = clamp((u - .8 - i * .25) / .25) * (.6 + .4 * math.sin(t * 6 + i))
        circle(c, 340 + i * 40, 1080, 12, WHITE, a)

def hero3(c, u, t):
    CY = 845
    def card(x, label, kind, colr, delay):
        def d():
            shadow(c, x, CY + 150, 150, 20, .25)
            c.set_source(vgrad(c, CY - 150, CY + 150, (255, 255, 255), (214, 223, 247))); rr(c, x - 150, CY - 170, 300, 300, 40); c.fill()
            tile_shape(c, kind, x, CY - 60, 220, colr)
            ctext(c, label, x, CY + 90, 40, NAVY)
        popgroup(c, x, CY, u, delay, d, rot=.12)
    card(280, "Guess", 1, ORANGE, -.05); card(800, "Answer", 0, BLUE, .15)
    popgroup(c, 540, CY - 40, u, .8, lambda: ctext(c, "≠", 540, CY - 40, 150, (220, 60, 60)), dur=.35)
    # error bar
    p = eo(clamp((u - 1.4) / 1.2))
    ctext(c, "how wrong", 540, 1030, 32, (70, 82, 130), False, clamp((u - 1.3) / .3))
    c.set_source_rgba(*col((222, 228, 245), clamp((u - 1.3) / .3))); rr(c, 240, 1058, 600, 30, 15); c.fill()
    if p > 0: c.set_source_rgba(*col((224, 70, 60))); rr(c, 240, 1058, max(30, 600 * .72 * p), 30, 15); c.fill()

def hero4(c, u, t):
    nudges = ((.7, .06), (1.5, -.04), (2.3, .05))
    base = (.42, .6, .35)
    for i, y in enumerate((775, 895, 1015)):
        v = base[i] + sum(d_ * eo((u - tt) / .25) for tt, d_ in nudges) * (1 if i != 1 else -1)
        x0, x1 = 210, 870; kx = x0 + (x1 - x0) * v
        def row(y=y, kx=kx):
            c.set_source_rgba(1, 1, 1, .35); rr(c, x0, y - 9, x1 - x0, 18, 9); c.fill()
            c.set_source_rgba(*col(NAVY)); rr(c, x0, y - 9, kx - x0, 18, 9); c.fill()
            shadow(c, kx, y + 34, 40, 8, .3); circle(c, kx, y, 36, WHITE); circle(c, kx, y, 36, ORANGE, 0.0)
            c.set_source_rgba(*col(NAVY)); c.set_line_width(6); c.new_sub_path(); c.arc(kx, y, 36, 0, 2 * math.pi); c.stroke()
        popgroup(c, 540, y, u, -.05 + i * .12, row, dur=.4)
    # "again" loop arrow
    p = clamp((u - 2.6) / .4)
    if p > 0:
        a0 = t * 4
        c.set_source_rgba(1, 1, 1, p); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.new_sub_path(); c.arc(900, 640, 52, a0, a0 + 4.2); c.stroke()
        ex, ey = 900 + 52 * math.cos(a0 + 4.2), 640 + 52 * math.sin(a0 + 4.2)
        c.set_source_rgba(1, 1, 1, p); c.arc(ex, ey, 11, 0, 2 * math.pi); c.fill()

def node_icon(c, kind, x, y):
    n = NAVY
    if kind == 0:
        c.save(); c.translate(x, y); c.scale(30, 18); c.set_source_rgba(*col(n)); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore(); circle(c, x, y, 10, WHITE); circle(c, x, y, 5, ORANGE)
    elif kind == 1: ctext(c, "?", x, y, 58, n)
    elif kind == 2: pline(c, [(x - 20, y), (x - 6, y + 16), (x + 22, y - 18)], (60, 170, 110), 11)
    else:
        pline(c, [(x - 22, y), (x + 22, y)], n, 7); circle(c, x + 6, y, 11, ORANGE); pline(c, [(x - 22, y + 20), (x + 22, y + 20)], n, 7); circle(c, x - 8, y + 20, 11, ORANGE)

def hero5(c, u, t):
    R = 160; cy = 885
    def ring():
        c.set_source_rgba(1, 1, 1, .4); c.set_line_width(10); c.new_sub_path(); c.arc(CX, cy, R, 0, 2 * math.pi); c.stroke()
        for k_ in range(4):
            a = -math.pi / 2 + k_ * math.pi / 2; x = CX + R * math.cos(a); y = cy + R * math.sin(a)
            circle(c, x, y, 62, WHITE); node_icon(c, k_, x, y)
    popgroup(c, CX, cy, u, -.05, ring, rot=.2)
    if u > .5:
        uu = u - .5; ang = -math.pi / 2 + (uu * 2.0 + .9 * uu * uu)
        for j in range(10):
            a = ang - j * .09; circle(c, CX + R * math.cos(a), cy + R * math.sin(a), 15 - j * 1.2, ORANGE, 1 - j / 10)

def hero6(c, u, t):
    def sheet():
        shadow(c, 260, CY + 170, 130, 18, .22)
        c.set_source_rgba(1, 1, 1, 1); rr(c, 150, CY - 170, 220, 300, 22); c.fill()
        for i in range(5): pline(c, [(180, CY - 110 + i * 48), (340 - (i % 2) * 40, CY - 110 + i * 48)], (170, 182, 225), 9)
    popgroup(c, 260, CY, u, -.05, sheet, rot=-.1)
    p = clamp((u - .6) / .3)
    if p > 0:
        pline(c, [(180, CY - 150), (200 + 150 * p, CY - 150 + 260 * p)], (224, 70, 60), 16)
        pline(c, [(340, CY - 150), (340 - 150 * p, CY - 150 + 260 * p)], (224, 70, 60), 16)
    for r_ in range(5):
        for q in range(5):
            x = 560 + q * 86; y = CY - 170 + r_ * 86
            on = ((q + r_) % 3 == 0)
            d = 1.2 + (q + r_) * .1
            def dot(x=x, y=y, on=on, d=d):
                lit = clamp((u - d) / .3) if on else 0
                circle(c, x, y, 26, (205, 214, 245)); 
                if lit > 0: circle(c, x, y, 26, ORANGE, lit)
            popgroup(c, x, y, u, .1 + (q + r_) * .04, dot, dur=.3)

def hero7(c, u, t):
    popgroup(c, CX, CY, u, -.1, lambda: target(c, CX, CY, 250, RINGS_O), rot=-.1)
    for tip in ((CX + 20, CY - 14), (CX - 16, CY + 8), (CX + 2, CY + 2)):
        pass
    arrow(c, (CX + 14, CY - 10), u, .5); arrow(c, (CX - 12, CY + 8), u, .9, ang=-.9); arrow(c, (CX + 2, CY + 2), u, 1.3, ang=-.3)
    for i in range(8):
        a = i * math.pi / 4 + .3; p = clamp((u - 1.6 - i * .05) / .5)
        if p > 0:
            r_ = 300 + 80 * p; star(c, CX + r_ * math.cos(a), CY + r_ * .85 * math.sin(a), 30 * (1 - p * .4), (255, 255, 255) if i % 2 else (255, 214, 120), 1 - p * .6)

sent = [
    (0.0, 1.50, "How does AI learn?", ["ai", "learn"]),
    (1.90, 3.91, "It practices, just like you do!", ["practices"]),
    (4.36, 6.82, "First, it sees millions of examples.", ["sees", "millions", "examples"]),
    (7.07, 8.43, "Then it makes a guess.", ["guess"]),
    (8.83, 12.05, "Next, it checks the answer and sees how wrong it was.", ["checks", "wrong"]),
    (12.41, 15.56, "Then it adjusts itself a tiny bit, and tries again.", ["adjusts", "tiny", "again"]),
    (15.99, 19.60, "Repeat that billions of times, and the guesses get really good.", ["billions", "good"]),
    (20.01, 23.23, "So AI doesn't memorize. It learns patterns.", ["memorize", "patterns"]),
    (23.66, 26.15, "Practice makes perfect, even for robots!", ["practice", "perfect", "robots"]),
]
CONFIG = dict(
    audio=os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice.wav")  # final voice-over incl. the voiced outro line, voice_end=29.62, dur=30.4,
    sentences=sent,
    starts=[0.0, 4.33, 7.04, 8.80, 12.38, 15.96, 19.98, 23.63, 26.50],
    scenes=[
        dict(bg="orange", small="How does AI learn?", big="It practices", hero=hero0),
        dict(bg="white", small="First, it sees", big="millions of examples", hero=hero1),
        dict(bg="blue", small="Then it makes", big="a guess", hero=hero2),
        dict(bg="white", small="Next, it checks", big="how wrong it was", hero=hero3),
        dict(bg="orange", small="Then it adjusts", big="a tiny bit", hero=hero4),
        dict(bg="blue", small="Repeat that", big="billions of times", hero=hero5),
        dict(bg="white", small="AI doesn't memorize", big="It learns patterns", hero=hero6),
        dict(bg="orange", small="Practice makes perfect", big="even for robots!", hero=hero7),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "zoom", "ring", "pushy", "pushx"],
)
