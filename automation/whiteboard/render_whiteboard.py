#!/usr/bin/env python3
"""Hand-drawn whiteboard explainer renderer (Ram's reference style).

usage: render_whiteboard.py spec.json out.mp4 [--stills t1,t2,...] [--fps 30]

Spec (JSON):
{
 "audio": "final_vo.mp3",            # muxed as AAC; omit for silent test
 "duration": 38.0,                    # seconds (use ffprobe of the audio + 0.6)
 "canvas_h": 3000,                    # virtual page height, width is always 1080
 "elements": [ {"t":"banner","at":0.3,"dur":0.9,"text":"HOW AI LEARNS?","x":540,"y":260}, ... ],
 "camera":   [ {"t":0,"y":960,"zoom":1.0}, {"t":9,"y":1500,"zoom":1.0}, ... ],  # y = canvas y at screen centre
 "captions": [ {"t0":0.0,"t1":2.6,"text":"Line one.\\nLine two."}, ... ]
}
Element types (all coordinates are canvas px, x is the CENTRE for text/banner/bubble/card):
 banner  text, x, y, w=820, h=130, size=78
 text    text, x, y, size=54, font="hand"|"bold", color="#222", align="center"; *word* = bold + yellow marker underline
 bubble  x, y, w, h, tail="left"|"right", lines=[0.8,0.6,0.4], avatar=false
 card    x, y, w, h, header, bullets=[..], icon="doc"|"image"|None
 icon    x, y, s=170, kind="pencil"|"code"|"lines"|"image"|"doc"|"bulb"|"gear"|"star", label
 arrow   x1,y1,x2,y2
 check   x, y, s=60
 circle  x, y, w, h        (scribbled ring to highlight)
Every element: "at" (start s), "dur" (draw time s, default 0.7), "reveal": "wipe" (default) | "pop".
"""
import json, math, os, random, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
W, H, SS = 1080, 1920, 2           # output size, sprite supersampling
BG = (251, 250, 246)
INK = (34, 34, 36)
YEL = (242, 176, 28)
YEL_L = (250, 205, 76)
GREY = (190, 190, 192)
GREY_D = (150, 150, 153)
ORANGE = (245, 158, 11)


def font(kind, size):
    f = {"hand": "PatrickHand-Regular.ttf", "bold": "Kalam-Bold.ttf", "reg": "Kalam-Regular.ttf"}[kind]
    return ImageFont.truetype(os.path.join(FONTS, f), int(size * SS))


def hexc(c):
    if isinstance(c, str) and c.startswith("#"):
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(c)


class Sprite:
    """RGBA drawing surface at SSx scale placed at canvas (ox, oy)."""

    def __init__(self, ox, oy, w, h):
        self.ox, self.oy, self.w, self.h = int(ox), int(oy), int(w), int(h)
        self.im = Image.new("RGBA", (self.w * SS, self.h * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(self.ox * 7 + self.oy * 13 + self.w)

    def P(self, x, y):  # local px -> supersampled
        return (x * SS, y * SS)

    def wob(self, pts, amp=1.6, step=24):
        out = []
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
            for i in range(n):
                t = i / n
                out.append((x0 + (x1 - x0) * t + self.rng.uniform(-amp, amp),
                            y0 + (y1 - y0) * t + self.rng.uniform(-amp, amp)))
        out.append(pts[-1])
        return out

    def line(self, pts, w=4, col=INK, amp=1.6, passes=2):
        for _ in range(passes):
            p = [self.P(*q) for q in self.wob(pts, amp)]
            self.d.line(p, fill=col + (255,), width=int(w * SS), joint="curve")
            r = w * SS / 2
            for q in (p[0], p[-1]):
                self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col + (255,))

    def rrect_pts(self, x, y, w, h, r=22):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(7):
                a = math.radians(a0 + k * 15)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        pts.append(pts[0])
        return pts

    def hatch_poly(self, poly, base, stripe, gap=9, ang=-35, width=3):
        """Fill polygon with flat base colour + diagonal marker stripes."""
        mask = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(mask).polygon([self.P(*p) for p in poly], fill=255)
        lay = Image.new("RGBA", self.im.size, base + (255,))
        ld = ImageDraw.Draw(lay)
        t = math.tan(math.radians(ang))
        for k in range(-int(self.h * 2), int(self.w * 2), gap):
            x0, y0 = k, 0
            ld.line([(x0 * SS, y0), ((x0 + self.h / -t) * SS if t else x0 * SS, self.h * SS)],
                    fill=stripe + (255,), width=int(width * SS))
        self.im.paste(lay, (0, 0), mask)

    def text(self, s, x, y, size, kind="hand", col=INK, anchor="mm"):
        self.d.text((x * SS, y * SS), s, font=font(kind, size), fill=col + (255,), anchor=anchor)

    def finish(self):
        a = np.array(self.im)
        a = cv2.resize(a, (self.w, self.h), interpolation=cv2.INTER_AREA)
        return a  # RGBA, non-premultiplied


def text_w(s, size, kind):
    return font(kind, size).getlength(s) / SS


# ------------------------------------------------------------ element builders
def b_banner(e):
    w, h, size = e.get("w", 820), e.get("h", 130), e.get("size", 78)
    pad = 120
    s = Sprite(e["x"] - w / 2 - pad, e["y"] - h / 2 - 30, w + 2 * pad, h + 120)
    x0, y0 = pad, 30
    for side in (0, 1):  # tails
        if side == 0:
            poly = [(x0 + 30, y0 + 40), (x0 - 95, y0 + 40), (x0 - 55, y0 + 88), (x0 - 95, y0 + 136), (x0 + 30, y0 + 136)]
            fold = [(x0 + 30, y0 + h - 4), (x0 + 30, y0 + 136), (x0 + 95, y0 + h - 4)]
        else:
            poly = [(x0 + w - 30, y0 + 40), (x0 + w + 95, y0 + 40), (x0 + w + 55, y0 + 88), (x0 + w + 95, y0 + 136), (x0 + w - 30, y0 + 136)]
            fold = [(x0 + w - 30, y0 + h - 4), (x0 + w - 30, y0 + 136), (x0 + w - 95, y0 + h - 4)]
        s.hatch_poly(poly, GREY, GREY_D, gap=8, ang=-35, width=2)
        s.d.polygon([s.P(*p) for p in fold], fill=(70, 70, 72, 255))
        s.line(poly + [poly[0]], 3, INK, 1.2, 1)
    body = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    s.hatch_poly(body, YEL, YEL_L, gap=11, ang=-35, width=4)
    s.line(body + [body[0]], 4, INK, 1.6, 2)
    s.text(e["text"], x0 + w / 2, y0 + h / 2 + 4, size, "bold")
    return s


def b_text(e):
    size, kind = e.get("size", 54), e.get("font", "hand")
    col = hexc(e.get("color", "#2a2a2c"))
    parts = e["text"].split("*")
    runs = [(p, i % 2 == 1) for i, p in enumerate(parts) if p]
    lines = []  # support \n
    cur = []
    for p, hi in runs:
        segs = p.split("\n")
        for j, sg in enumerate(segs):
            if j > 0:
                lines.append(cur); cur = []
            if sg:
                cur.append((sg, hi))
    lines.append(cur)
    lh = size * 1.3
    widths = [sum(text_w(t, size * (1.12 if hi else 1), "bold" if hi else kind) for t, hi in ln) for ln in lines]
    bw = max(widths) + 60
    bh = lh * len(lines) + 40
    s = Sprite(e["x"] - bw / 2, e["y"] - bh / 2, bw, bh)
    for i, ln in enumerate(lines):
        total = widths[i]
        x = bw / 2 - total / 2
        y = 20 + lh * i + lh / 2
        for t, hi in ln:
            sz = size * (1.12 if hi else 1)
            k = "bold" if hi else kind
            tw = text_w(t, sz, k)
            if hi:
                yy = y + size * 0.52
                s.line([(x - 4, yy), (x + tw * 0.5, yy + 4), (x + tw + 6, yy - 2)], 9, YEL, 1.5, 1)
            s.text(t, x, y, sz, k, INK if hi else col, anchor="lm")
            x += tw
    return s


def b_bubble(e):
    w, h = e["w"], e["h"]
    pad = 30
    s = Sprite(e["x"] - w / 2 - pad, e["y"] - h / 2 - pad, w + 2 * pad, h + 2 * pad + 90)
    x0, y0 = pad, pad
    body = s.rrect_pts(x0, y0, w, h, 26)
    s.hatch_poly(body, (214, 214, 216), (192, 192, 195), gap=9, ang=-35, width=3)
    # soft offset shadow
    s.line([(x0 + 6, y0 + h + 6), (x0 + w + 6, y0 + h + 6), (x0 + w + 6, y0 + 20)], 7, (205, 205, 207), 1, 1)
    s.line(body, 5, INK, 1.6, 2)
    tx = x0 + (90 if e.get("tail", "left") == "left" else w - 90)
    tail = [(tx - 40, y0 + h), (tx - 55, y0 + h + 85), (tx + 55, y0 + h)]
    s.d.polygon([s.P(*p) for p in tail], fill=(250, 249, 245, 255))
    s.line([tail[0], tail[1], tail[2]], 5, INK, 1.2, 2)
    ly = y0 + 52
    lx = x0 + 52
    if e.get("avatar"):
        r = 24
        s.line([(lx + r * math.cos(a / 10 * math.pi), ly + r * math.sin(a / 10 * math.pi)) for a in range(21)], 4, INK, 0.8, 1)
        lx += 70
    for k, fr in enumerate(e.get("lines", [0.85, 0.65, 0.4])):
        full = w - 104 - (70 if e.get("avatar") and k == 0 else 0)
        xs = lx if k == 0 else x0 + 52
        full = full if k == 0 else w - 104
        s.line([(xs, ly + k * 56), (xs + full * fr, ly + k * 56)], 6 if k % 2 == 0 else 5, INK, 1.2, 1)
    return s


def b_icon_glyph(s, kind, cx, cy, r):
    if kind == "pencil":
        s.line([(cx - r * .55, cy + r * .55), (cx + r * .45, cy - r * .45)], 20, GREY, 1, 1)
        s.line([(cx - r * .55, cy + r * .55), (cx + r * .45, cy - r * .45)], 5, INK, 1, 1)
        s.line([(cx - r * .7, cy + r * .7), (cx - r * .55, cy + r * .4), (cx - r * .25, cy + r * .55), (cx - r * .7, cy + r * .7)], 4, INK, .6, 1)
        s.line([(cx + r * .45, cy - r * .45), (cx + r * .6, cy - r * .6)], 14, YEL, .5, 1)
    elif kind == "code":
        s.line([(cx - r * .25, cy - r * .5), (cx - r * .65, cy), (cx - r * .25, cy + r * .5)], 9, INK, 1, 1)
        s.line([(cx + r * .25, cy - r * .5), (cx + r * .65, cy), (cx + r * .25, cy + r * .5)], 9, INK, 1, 1)
        s.line([(cx + r * .08, cy - r * .6), (cx - r * .08, cy + r * .6)], 9, INK, 1, 1)
    elif kind == "lines":
        for k, fr in enumerate((0.8, 0.8, 0.5)):
            yy = cy - r * .4 + k * r * .4
            s.line([(cx - r * .55, yy), (cx - r * .55 + r * 1.1 * fr, yy)], 8, INK, 1, 1)
    elif kind in ("doc", "image"):
        bx = [(cx - r * .45, cy - r * .6), (cx + r * .45, cy - r * .6), (cx + r * .45, cy + r * .6), (cx - r * .45, cy + r * .6), (cx - r * .45, cy - r * .6)]
        s.hatch_poly(bx[:-1], (214, 214, 216), (192, 192, 195), 8, -35, 2)
        s.line(bx, 4, INK, 1, 1)
        if kind == "doc":
            for k in range(3):
                s.line([(cx - r * .28, cy - r * .3 + k * r * .3), (cx + r * .28, cy - r * .3 + k * r * .3)], 4, INK, .6, 1)
        else:
            s.line([(cx - r * .38, cy + r * .45), (cx - r * .1, cy + r * .05), (cx + r * .1, cy + r * .28), (cx + r * .2, cy + r * .12), (cx + r * .38, cy + r * .45)], 4, INK, .8, 1)
            s.line([(cx + r * .22 + r * .1 * math.cos(a / 8 * math.pi), cy - r * .28 + r * .1 * math.sin(a / 8 * math.pi)) for a in range(17)], 3, INK, .4, 1)
    elif kind == "bulb":
        s.line([(cx + r * .45 * math.cos(a / 16 * 2 * math.pi), cy - r * .15 + r * .45 * math.sin(a / 16 * 2 * math.pi)) for a in range(17)], 6, INK, 1, 1)
        s.line([(cx - r * .2, cy + r * .45), (cx + r * .2, cy + r * .45)], 6, INK, .5, 1)
        s.line([(cx - r * .15, cy + r * .62), (cx + r * .15, cy + r * .62)], 6, INK, .5, 1)
        for a in (-60, 0, 60, 120, 180, 240):
            ar = math.radians(a - 90)
            s.line([(cx + r * .62 * math.cos(ar), cy - r * .15 + r * .62 * math.sin(ar)), (cx + r * .8 * math.cos(ar), cy - r * .15 + r * .8 * math.sin(ar))], 5, YEL, .4, 1)
    elif kind == "gear":
        pts = []
        for k in range(48):
            a = k / 48 * 2 * math.pi
            rr = r * (.62 if (k // 3) % 2 == 0 else .46)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        pts.append(pts[0])
        s.hatch_poly(pts[:-1], (214, 214, 216), (192, 192, 195), 8, -35, 2)
        s.line(pts, 4, INK, .5, 1)
        s.line([(cx + r * .16 * math.cos(a / 10 * math.pi), cy + r * .16 * math.sin(a / 10 * math.pi)) for a in range(21)], 4, INK, .3, 1)
    elif kind == "star":
        pts = []
        for k in range(11):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r * (.6 if k % 2 == 0 else .26)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        s.hatch_poly(pts[:-1], YEL, YEL_L, 9, -35, 3)
        s.line(pts, 4, INK, .6, 1)


def b_icon(e):
    sz = e.get("s", 170)
    lab = e.get("label")
    s = Sprite(e["x"] - sz / 2 - 20, e["y"] - sz / 2 - 20, sz + 40, sz + 100)
    box = s.rrect_pts(20, 20, sz, sz, 22)
    s.line(box, 5, INK, 1.4, 2)
    b_icon_glyph(s, e.get("kind", "star"), 20 + sz / 2, 20 + sz / 2, sz * .5)
    if lab:
        s.text(lab, 20 + sz / 2, 20 + sz + 38, e.get("size", 40), "hand")
    return s


def b_card(e):
    w, h = e["w"], e["h"]
    pad = 40
    s = Sprite(e["x"] - w / 2 - pad, e["y"] - h / 2 - pad, w + 2 * pad, h + 2 * pad)
    x0, y0 = pad, pad + 10
    body = s.rrect_pts(x0, y0, w, h - 10, 24)
    s.d.polygon([s.P(*p) for p in body], fill=(253, 253, 250, 255))
    s.line(body, 5, INK, 1.6, 2)
    # header ribbon
    hw, hh = w * 0.62, 78
    hx = x0 + w / 2 - hw / 2
    hy = y0 - 40
    for sx in (hx - 48, hx + hw - 10):
        tail = [(sx, hy + 18), (sx + 58, hy + 18), (sx + 58, hy + hh + 8), (sx, hy + hh + 8)]
        s.hatch_poly(tail, GREY, GREY_D, 8, -35, 2)
        s.line(tail + [tail[0]], 3, INK, 1, 1)
    hb = [(hx, hy), (hx + hw, hy), (hx + hw, hy + hh), (hx, hy + hh)]
    s.hatch_poly(hb, YEL, YEL_L, 10, -35, 3)
    s.line(hb + [hb[0]], 4, INK, 1.4, 2)
    s.text(e["header"], hx + hw / 2, hy + hh / 2 + 3, 50, "bold")
    iconw = 150 if e.get("icon") else 0
    by = y0 + 70
    for b in e.get("bullets", []):
        lines = wrap(b, w - 90 - iconw, 44)
        s.d.ellipse([s.P(x0 + 34, by + 14)[0], s.P(x0 + 34, by + 14)[1], s.P(x0 + 50, by + 30)[0], s.P(x0 + 50, by + 30)[1]], fill=ORANGE + (255,), outline=INK + (255,), width=3)
        for ln in lines:
            s.text(ln, x0 + 70, by + 22, 44, "hand", anchor="lm")
            by += 52
        by += 40
    if e.get("icon"):
        b_icon_glyph(s, e["icon"], x0 + w - 95, y0 + h * 0.5, 120)
    return s


def wrap(t, maxw, size):
    out, cur = [], ""
    for wd in t.split():
        trial = (cur + " " + wd).strip()
        if text_w(trial, size, "hand") <= maxw:
            cur = trial
        else:
            out.append(cur); cur = wd
    out.append(cur)
    return out


def b_arrow(e):
    x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
    pad = 40
    ox, oy = min(x1, x2) - pad, min(y1, y2) - pad
    s = Sprite(ox, oy, abs(x2 - x1) + 2 * pad, abs(y2 - y1) + 2 * pad)
    a, b = (x1 - ox, y1 - oy), (x2 - ox, y2 - oy)
    s.line([a, ((a[0] + b[0]) / 2 + 8, (a[1] + b[1]) / 2 - 6), b], 6, INK, 1.4, 2)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for da in (2.6, -2.6):
        s.line([b, (b[0] + 36 * math.cos(ang + da), b[1] + 36 * math.sin(ang + da))], 6, INK, .8, 1)
    return s


def b_check(e):
    z = e.get("s", 60)
    s = Sprite(e["x"] - z, e["y"] - z, 2 * z, 2 * z)
    s.line([(z - z * .5, z), (z - z * .1, z + z * .4), (z + z * .6, z - z * .5)], 8, INK, .8, 1)
    return s


def b_circle(e):
    w, h = e["w"], e["h"]
    s = Sprite(e["x"] - w / 2 - 30, e["y"] - h / 2 - 30, w + 60, h + 60)
    cx, cy = w / 2 + 30, h / 2 + 30
    pts = [(cx + (w / 2 + 6 + k * .5) * math.cos(a), cy + (h / 2 + 4 + k * .5) * math.sin(a)) for k, a in enumerate(np.linspace(-.3, 2 * math.pi + .35, 40))]
    s.line(pts, 6, YEL, 1.5, 1)
    return s


BUILD = {"banner": b_banner, "text": b_text, "bubble": b_bubble, "card": b_card, "icon": b_icon,
         "arrow": b_arrow, "check": b_check, "circle": b_circle}



# ------------------------------------------------------------------ the robot host
EYE_R = (78, 108, 192); IRIS = (20, 26, 78)
RB_W, RB_H = 300, 440          # robot sprite size (local px); drawn at screen bottom-left


def ell_pts(cx, cy, rx, ry, n=36, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def fill_ell(s, cx, cy, rx, ry, fill):
    s.d.polygon([s.P(*p) for p in ell_pts(cx, cy, rx, ry)], fill=fill + (255,))


def robot_sprite(t, amp, wave):
    """Sketchy version of Ram's chibi robot: white head, blue-ringed eyes, orange antenna + chest dots."""
    s = Sprite(0, 0, RB_W, RB_H)
    bob = 4 * math.sin(t * 2.2)
    cx = 150
    hy = 170 + bob          # head centre
    by = 300 + bob          # body centre
    # feet
    for fx in (cx - 38, cx + 38):
        fill_ell(s, fx, 418, 34, 20, (250, 251, 255)); s.line(ell_pts(fx, 418, 34, 20, 20), 4, INK, .8, 1)
    # arms
    s.line([(cx - 62, by - 30), (cx - 98, by + 40 + 3 * math.sin(t * 2.2))], 16, (250, 251, 255), .4, 1)
    s.line([(cx - 62, by - 30), (cx - 98, by + 40 + 3 * math.sin(t * 2.2))], 4, INK, .8, 1)
    if wave:
        wv = math.sin(t * 9)
        end = (cx + 108 + 14 * wv, by - 100 - 8 * abs(wv))
    else:
        end = (cx + 98, by + 40)
    s.line([(cx + 62, by - 30), end], 16, (250, 251, 255), .4, 1)
    s.line([(cx + 62, by - 30), end], 4, INK, .8, 1)
    # body
    body = s.rrect_pts(cx - 68, by - 62, 136, 150, 46)
    s.d.polygon([s.P(*p) for p in body], fill=(250, 251, 255, 255))
    s.line(body, 5, INK, 1.4, 2)
    fill_ell(s, cx - 34, by - 30, 6, 6, ORANGE)
    fill_ell(s, cx + 24, by - 24, 15, 15, ORANGE); s.line(ell_pts(cx + 24, by - 24, 15, 15, 16), 3, INK, .5, 1)
    fill_ell(s, cx + 24, by + 8, 5, 5, ORANGE)
    # antenna
    wig = 3 * math.sin(t * 3.0)
    s.line([(cx, hy - 88), (cx + wig, hy - 125)], 9, INK, .4, 1)
    s.line([(cx, hy - 88), (cx + wig, hy - 125)], 5, ORANGE, .4, 1)
    fill_ell(s, cx + wig, hy - 138, 17, 17, ORANGE); s.line(ell_pts(cx + wig, hy - 138, 17, 17, 18), 4, INK, .6, 1)
    # head
    fill_ell(s, cx, hy, 108, 92, (250, 251, 255))
    s.hatch_poly(ell_pts(cx + 60, hy + 20, 52, 66, 24), (250, 251, 255), (226, 229, 240), 9, -35, 2)
    s.line(ell_pts(cx, hy, 108, 92, 40), 5, INK, 1.6, 2)
    # eyes (blink every ~3.6 s)
    b = 0.12 if (t % 3.6) < 0.12 else 1.0
    for ex, ey in ((cx - 50, hy + 6), (cx + 46, hy + 3)):
        fill_ell(s, ex, ey, 27, 27 * b, EYE_R); s.line(ell_pts(ex, ey, 27, 27 * b, 20), 3, (30, 40, 110), .5, 1)
        fill_ell(s, ex, ey, 20, 20 * b, IRIS)
        if b > .5:
            fill_ell(s, ex + 9, ey - 11, 6, 6, (255, 255, 255)); fill_ell(s, ex - 7, ey + 8, 3, 3, (255, 255, 255))
    mx, my = cx - 2, hy + 44
    if amp < 0.1 and not wave:
        s.line(ell_pts(mx, my - 8, 17, 12, 12, 0.45, 2.7), 4, IRIS, .3, 1)
    else:
        a = max(amp, 0.35 if wave else 0)
        fill_ell(s, mx, my + 2, 9 + 5 * a, 3 + 9 * a, IRIS)
    return s


def load_envelope(audio, fps, n):
    """Speech loudness per video frame, 0..1 (drives the robot's mouth)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    m = len(x) // hop
    rms = np.sqrt((x[:m * hop].reshape(m, hop) ** 2).mean(1)) if m else np.zeros(1)
    env = np.clip(rms / (np.percentile(rms, 95) + 1e-6), 0, 1)
    env = np.convolve(env, [.25, .5, .25], mode="same")
    return np.pad(env, (0, max(0, n - len(env))))


# ------------------------------------------------------------------- page / frames
PADX, PADY = 700, 1100   # extra dotted paper around the page so zoom-out never shows an edge


def make_page(ch, w=W):
    page = np.zeros((ch, w, 3), np.uint8)
    page[:] = BG[::-1]  # BGR
    for y in range(20, ch, 40):
        for x in range(20, w, 40):
            cv2.circle(page, (x, y), 2, (212, 211, 207), -1, cv2.LINE_AA)
    return page


def blend(dst, spr, alpha_scale=1.0, mask=None):
    """dst BGR canvas, spr (RGBA array, ox, oy). mask: optional float (h,w) extra alpha."""
    arr, ox, oy = spr
    h, w = arr.shape[:2]
    x0, y0 = max(ox, 0), max(oy, 0)
    x1, y1 = min(ox + w, dst.shape[1]), min(oy + h, dst.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    sub = arr[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    a = sub[..., 3:4].astype(np.float32) / 255 * alpha_scale
    if mask is not None:
        a = a * mask[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None]
    rgb = sub[..., 2::-1].astype(np.float32)
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (roi * (1 - a) + rgb * a).astype(np.uint8)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def wipe_mask(h, w, p):
    """left->right wipe with a soft diagonal edge (feels like drawing)."""
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    front = p * 1.25 - 0.25 * ys
    return np.clip((front - xs) * 18, 0, 1)


def caption_note(frame, text, t_in, robot=True):
    size = 42
    maxw = 640 if robot else 900
    lines = []
    for para in text.split("\n"):
        lines += wrap(para, maxw, size)
    wmax = max(text_w(l, size, "hand") for l in lines)
    bw, bh = int(wmax + 80), int(len(lines) * 52 + 36)
    s = Sprite(0, 0, bw + 60, bh + 80)
    x0, y0 = 30, 40
    s.d.rectangle([(x0 + 6) * SS, (y0 + 8) * SS, (x0 + bw + 6) * SS, (y0 + bh + 8) * SS], fill=(225, 224, 221, 255))
    s.d.rectangle([x0 * SS, y0 * SS, (x0 + bw) * SS, (y0 + bh) * SS], fill=(252, 252, 249, 255))
    s.d.polygon([s.P(x0 + 6, y0 - 12), s.P(x0 + 86, y0 - 22), s.P(x0 + 90, y0 + 6), s.P(x0 + 10, y0 + 14)], fill=(214, 213, 211, 255))
    for i, l in enumerate(lines):
        s.text(l, x0 + bw / 2, y0 + 18 + 26 + i * 52, size, "hand")
    arr = s.finish()
    if robot:   # sits to the right of the robot, vertically centred on its head
        ox = int(330 + (720 - arr.shape[1]) / 2)
        oy = int(H - 150 - arr.shape[0] / 2 - 60)
    else:
        ox = int((W - arr.shape[1]) / 2)
        oy = int(H - 60 - arr.shape[0] + 10)
    blend(frame, (arr, ox, oy), alpha_scale=ease(t_in / 0.18))


def render(spec, out, fps=30, stills=None):
    ch = spec.get("canvas_h", 3000)
    dur = spec["duration"]
    page = make_page(ch + 2 * PADY, W + 2 * PADX)
    els = []
    for e in spec["elements"]:
        spr = BUILD[e["t"]](e)
        els.append((e, (spr.finish(), spr.ox + PADX, spr.oy + PADY)))
    els.sort(key=lambda z: z[0]["at"])
    cam = spec["camera"]

    def cam_at(t):
        if t <= cam[0]["t"]:
            return cam[0]["y"], cam[0].get("zoom", 1.0)
        for a, b in zip(cam[:-1], cam[1:]):
            if a["t"] <= t <= b["t"]:
                k = ease((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
                return a["y"] + (b["y"] - a["y"]) * k, a.get("zoom", 1) + (b.get("zoom", 1) - a.get("zoom", 1)) * k
        return cam[-1]["y"], cam[-1].get("zoom", 1.0)

    static = page.copy()
    done = 0
    caps = spec.get("captions", [])
    use_robot = spec.get("robot", True)
    nfr = int(dur * 30) + 2
    env = load_envelope(spec["audio"], 30, nfr) if (use_robot and spec.get("audio")) else None

    def frame_at(t):
        nonlocal static, done
        # bake finished elements into the static page (monotonic in t)
        while done < len(els) and els[done][0]["at"] + els[done][0].get("dur", 0.7) <= t:
            blend(static, els[done][1])
            done += 1
        canvas = static.copy()
        for e, spr in els[done:]:
            if e["at"] > t:
                continue
            p = ease((t - e["at"]) / e.get("dur", 0.7))
            if e.get("reveal", "wipe") == "pop":
                blend(canvas, spr, alpha_scale=p)
            else:
                arr = spr[0]
                blend(canvas, spr, mask=wipe_mask(arr.shape[0], arr.shape[1], p))
        cy, z = cam_at(t)
        cy += PADY
        M = np.float32([[z, 0, W / 2 - (W / 2 + PADX) * z], [0, z, H / 2 - cy * z]])
        fr = cv2.warpAffine(canvas, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_REPLICATE)
        if use_robot:
            a = float(env[min(int(t * 30), len(env) - 1)]) if env is not None else 0.5 * (math.sin(t * 11) > 0)
            wave = t < 1.8 or t > dur - 2.2
            rs = robot_sprite(t, a, wave)
            blend(fr, (rs.finish(), 20, H - RB_H - 10))
        for c in caps:
            if c["t0"] <= t < c["t1"]:
                caption_note(fr, c["text"], t - c["t0"], use_robot)
                break
        return fr

    if stills:
        for t in stills:
            # rebuild state deterministically for arbitrary t
            static, done = page.copy(), 0
            cv2.imwrite(f"{os.path.splitext(out)[0]}_t{t:05.1f}.png", frame_at(t))
        return
    n = int(dur * fps)
    silent = out + ".silent.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(frame_at(i / fps).tobytes())
    pr.stdin.close(); pr.wait()
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent]
    if spec.get("audio"):
        cmd += ["-i", spec["audio"], "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        cmd += ["-c:v", "copy"]
    subprocess.run(cmd + [out], check=True)
    os.remove(silent)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    stills = None
    if "--stills" in sys.argv:
        stills = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
    render(spec, out, stills=stills)
