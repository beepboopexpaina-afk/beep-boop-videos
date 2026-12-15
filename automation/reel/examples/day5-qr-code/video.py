import sys, math
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import engine as E
from engine import *
import cairocffi as cairo
import qrcode

def ctext(c, s, x, y, size, color, bold=True, a=1.0):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xb, yb, w, h, _, _ = c.text_extents(s)
    c.set_source_rgba(*col(color, a)); c.move_to(x - w / 2 - xb, y - yb - h / 2); c.show_text(s)

q = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_H, border=0, box_size=1)
q.add_data("beep boop"); q.make(fit=False)
M = q.get_matrix(); N = len(M)
CX, CY = 540, 815
SZ = 425.0; MS = SZ / N

def finder(i, j): return (i < 7 and j < 7) or (i < 7 and j >= N - 7) or (i >= N - 7 and j < 7)

def card(c, cx, cy, pad=34, bg=WHITE):
    shadow(c, cx, cy + SZ / 2 + pad + 10, SZ * .55, 22, .28)
    c.set_source_rgba(*col(bg)); rr(c, cx - SZ / 2 - pad, cy - SZ / 2 - pad, SZ + 2 * pad, SZ + 2 * pad, 36); c.fill()

def modules(c, cx, cy, u, delay=0.0, stagger=0.0025, dark=NAVY, per=None):
    x0 = cx - SZ / 2; y0 = cy - SZ / 2
    for i in range(N):
        for j in range(N):
            if not M[i][j]: continue
            p = clamp((u - delay - (i + j) * stagger) / .25)
            if p <= 0: continue
            colr = dark if per is None else per(i, j, dark)
            s = MS * (.3 + .7 * back(p)) if p < 1 else MS
            c.set_source_rgba(*col(colr, clamp(p * 2))); c.rectangle(x0 + j * MS + (MS - s) / 2, y0 + i * MS + (MS - s) / 2, s + .5, s + .5); c.fill()

def hero0(c, u, t):
    def f():
        card(c, CX, CY); 
    popgroup(c, CX, CY, u, -.1, f, rot=-.1)
    modules(c, CX, CY, u, delay=.15)

def hero1(c, u, t):
    popgroup(c, CX, CY, u, -.1, lambda: card(c, CX, CY, bg=(255, 255, 255)), rot=.08)
    def per(i, j, d):
        h = ((i * 7 + j * 13) % 17 == 0) and math.sin(t * 3 + i + j) > .6
        return ORANGE if h else d
    modules(c, CX, CY, u, delay=.05, stagger=.001, per=per)

def hero2(c, u, t):
    popgroup(c, CX, CY, u, -.1, lambda: card(c, CX, CY), rot=-.08)
    modules(c, CX, CY, u, delay=0, stagger=.0005)
    x0 = CX - SZ / 2; y0 = CY - SZ / 2
    pul = .5 + .5 * math.sin(t * 6)
    for k_, (i0, j0) in enumerate(((0, 0), (0, N - 7), (N - 7, 0))):
        p = clamp((u - .5 - k_ * .25) / .3)
        if p <= 0: continue
        c.set_source_rgba(*col(ORANGE, .35 + .45 * pul)); rr(c, x0 + j0 * MS - 6, y0 + i0 * MS - 6, 7 * MS + 12, 7 * MS + 12, 14); c.fill()
        c.set_source_rgba(*col(ORANGE, p)); c.set_line_width(8); rr(c, x0 + j0 * MS - 8, y0 + i0 * MS - 8, 7 * MS + 16, 7 * MS + 16, 16); c.stroke()
    # up arrow
    p = clamp((u - 1.6) / .4)
    if p > 0:
        ax = 940; ya = 1010 - 260 * eo(p)
        c.set_source_rgba(1, 1, 1, p); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(ax, 1020); c.line_to(ax, 760); c.stroke()
        c.move_to(ax - 44, 810); c.line_to(ax, 756); c.line_to(ax + 44, 810); c.stroke()

def hero3(c, u, t):
    popgroup(c, CX, CY, u, -.1, lambda: card(c, CX, CY), rot=.08)
    row = clamp((u - .4) / 2.6) * N
    x0 = CX - SZ / 2; y0 = CY - SZ / 2
    def per(i, j, d): return ORANGE if i < int(row) else d
    modules(c, CX, CY, u, delay=0, stagger=0, per=per)
    for i in range(int(row)):
        for j in range(N):
            if i > row - 6 or True:
                c.set_source_rgba(*col(WHITE if M[i][j] else BLUE, .0))
    # scan band
    if u > .4:
        yb = y0 + min(row, N) * MS
        g = cairo.LinearGradient(0, yb - 50, 0, yb + 6); g.add_color_stop_rgba(0, 1, .4, .1, 0); g.add_color_stop_rgba(1, 1, .4, .1, .5)
        c.set_source(g); c.rectangle(x0 - 20, yb - 50, SZ + 40, 56); c.fill()
        c.set_source_rgba(*col(ORANGE)); c.set_line_width(5); c.move_to(x0 - 30, yb); c.line_to(x0 + SZ + 30, yb); c.stroke()
    # digits strip below

def hero4(c, u, t):
    for r_ in range(3):
        s = "".join(("1" if ((i * 5 + r_ * 3 + int(t * 6 + r_ * 2)) % 7 < 3) else "0") for i in range(26))
        ctext(c, s, CX + ((t * 40 * (1 if r_ % 2 else -1)) % 60) - 30, 690 + r_ * 56, 36, WHITE, True, .55 - r_ * .08)
    def box(x, label, kind, delay):
        def d():
            shadow(c, x, 1020, 150, 20, .3)
            c.set_source_rgba(1, 1, 1, 1); rr(c, x - 215, 810, 430, 220, 40); c.fill()
            if kind == "link":
                c.set_source_rgba(*col(BLUE)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
                rr(c, x - 86, 862, 90, 50, 25); c.stroke(); rr(c, x - 4, 862, 90, 50, 25); c.stroke()
            else:
                for k_, r_ in enumerate((70, 48, 26)):
                    c.set_source_rgba(*col(BLUE)); c.set_line_width(13); c.new_sub_path(); c.arc(x, 922, r_, -2.35, -0.79); c.stroke()
                circle(c, x, 922, 9, ORANGE)
            ctext(c, label, x, 985, 36, NAVY)
        popgroup(c, x, 920, u, delay, d, rot=.1)
    box(300, "web address", "link", .1); box(780, "Wi-Fi password", "wifi", .3)

def hero5(c, u, t):
    popgroup(c, CX, CY, u, -.1, lambda: card(c, CX, CY), rot=-.08)
    x0 = CX - SZ / 2; y0 = CY - SZ / 2
    def dmg(i, j):
        cx_ = x0 + (j + .5) * MS; cy_ = y0 + (i + .5) * MS
        # scratch line from (x0+.1SZ, y0+.85SZ) to (x0+.8SZ, y0+.2SZ)
        ax, ay, bx, by = x0 + .12 * SZ, y0 + .88 * SZ, x0 + .85 * SZ, y0 + .22 * SZ
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)
        d = abs(dy * (cx_ - ax) - dx * (cy_ - ay)) / L
        return d < 24 and not finder(i, j)
    def per(i, j, d):
        if dmg(i, j):
            if u < 1.4: return (190, 196, 215)
            if u < 2.0: return ORANGE if int(t * 10) % 2 == 0 else d
        return d
    modules(c, CX, CY, u, delay=0, stagger=.0004, per=per)
    p = clamp((u - .7) / .4)
    if p > 0 and u < 1.5:
        ax, ay, bx, by = x0 + .12 * SZ, y0 + .88 * SZ, x0 + .85 * SZ, y0 + .22 * SZ
        c.set_source_rgba(*col((90, 96, 120), .9)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(ax, ay); c.line_to(ax + (bx - ax) * p, ay + (by - ay) * p); c.stroke()

def hero6(c, u, t):
    def f():
        card(c, 330, CY, 24, WHITE)
    # smaller QR
    global SZ, MS
    old = (SZ, MS)
    SZ = 300.0; MS = SZ / N
    popgroup(c, 330, CY, u, -.1, lambda: card(c, 330, CY, 24), rot=-.1)
    modules(c, 330, CY, u, delay=.05, stagger=.0005)
    SZ, MS = old
    def phone():
        shadow(c, 780, CY + 230, 130, 18, .3)
        c.set_source(vgrad(c, CY - 220, CY + 220, (255, 255, 255), (190, 202, 235))); rr(c, 680, CY - 230, 200, 440, 40); c.fill()
        c.set_source_rgba(*col((18, 26, 74))); rr(c, 692, CY - 218, 176, 416, 30); c.fill()
    popgroup(c, 780, CY, u, .15, phone, rot=.1)
    # scan beam
    if u > .8:
        p = (u - .8) % 1.4 / 1.4
        yb = CY - 150 + 300 * (1 - abs(2 * p - 1)); 
        c.set_source_rgba(*col(NAVY, .9)); c.set_line_width(6); c.move_to(180, yb); c.line_to(480, yb); c.stroke()
    pc = clamp((u - 2.0) / .35)
    if pc > 0:
        circle(c, 780, CY - 20, 62 * back(pc), (60, 180, 110)); pline(c, [(752, CY - 20), (772, CY + 4), (812, CY - 44)], WHITE, 12, pc)

sent = [
    (0.0, 2.37, "Those squares hold more than a web link.", ["squares", "link"]),
    (2.71, 7.43, "A QR code is a tiny picture of black and white squares.", ["tiny", "picture", "black", "white"]),
    (7.84, 12.16, "Three big corner squares tell the camera which way is up.", ["corner", "up"]),
    (12.51, 16.39, "It reads the grid square by square, as ones and zeros.", ["square", "ones", "zeros"]),
    (16.72, 21.43, "Ones and zeros spell out text: a web address, a Wi-Fi password.", ["text", "web", "wi-fi"]),
    (21.83, 26.01, "Part scratched? Extra backup data fills in the gaps.", ["scratched", "backup"]),
    (26.35, 30.86, "So a QR code isn't magic. It's a picture your phone knows how to read.", ["magic", "picture", "read"]),
]
CONFIG = dict(
    audio=os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice.wav")  # final voice-over incl. the voiced outro line, voice_end=34.35, dur=35.1, sentences=sent,
    starts=[0.0, 2.68, 7.81, 12.48, 16.69, 21.80, 26.32, 31.31],
    scenes=[
        dict(bg="orange", small="Those squares hold", big="more than a link", hero=hero0),
        dict(bg="white", small="A QR code is", big="a tiny picture", hero=hero1),
        dict(bg="blue", small="Three big squares", big="show the way up", hero=hero2),
        dict(bg="white", small="It reads the grid", big="square by square", hero=hero3),
        dict(bg="blue", small="Ones and zeros", big="spell out text", hero=hero4),
        dict(bg="white", small="Part scratched?", big="backup data fills in", hero=hero5),
        dict(bg="orange", small="A QR code isn't magic", big="just a picture", hero=hero6),
    ],
    trans=["zoom", "ring", "pushx", "wipe", "zoom", "ring", "pushy"],
)
