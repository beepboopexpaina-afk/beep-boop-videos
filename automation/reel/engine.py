#!/usr/bin/env python3
"""Reel-motion renderer for the Beep Boop series (see automation/PLAYBOOK.md). Use via run.py."""
import sys, math, subprocess
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
import os
_REPO_FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "carousel-tool", "fonts")
def _pick(name):
    p = "/usr/share/fonts/truetype/google-fonts/" + name
    return p if os.path.exists(p) else os.path.join(_REPO_FONTS, name)
FB = _pick("Poppins-Bold.ttf")
FM = _pick("Poppins-Medium.ttf")

ORANGE = (242, 100, 36); ORANGE_L = (255, 176, 108)
BLUE = (16, 76, 170); NAVY = (16, 30, 86); DEEP = (22, 30, 80)
LAV = (205, 214, 245); WHITE = (255, 255, 255); OFF = (249, 250, 253)
CREAM = (240, 232, 216); CREAM_D = (221, 210, 190); CREAM_L = (251, 247, 238)

# ---------------- timeline (filled by configure()) ----------------
SENT = []; S = [0.0]; DUR = 10.0; VOICE_END = 0.0; WAV = None; ENV = None
TW0, TW1 = 0.30, 0.22
SCN = []; TRANS = ["zoom", "ring", "pushx", "wipe", "zoom", "ring", "pushy"]
OUTRO = dict(l1="Simple AI", l2="Explainers", sub1="Follow for more AI,", sub2="explained simply.")

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def col(c, a=1.0): return (c[0] / 255, c[1] / 255, c[2] / 255, a)

# ---------------- audio envelope ----------------
def load_env():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", WAV, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = 16000 // FPS; cnt = len(a) // n
    r = np.sqrt((a[:cnt * n].reshape(cnt, n) ** 2).mean(1))
    e = np.clip(r / (np.percentile(r, 92) + 1e-6), 0, 1)
    return np.convolve(e, [.25, .5, .25], "same")
def amp(t):
    i = int(t * FPS)
    return float(ENV[i]) if ENV is not None and 0 <= i < len(ENV) and t < VOICE_END else 0.0

# ---------------- text sprites ----------------
_f = {}
def font(sz, bold=True):
    k = (sz, bold)
    if k not in _f: _f[k] = ImageFont.truetype(FB if bold else FM, sz)
    return _f[k]
_sp = {}
PAD = 36
def sprite(txt, sz, bold=True):
    k = (txt, sz, bold)
    if k in _sp: return _sp[k]
    f = font(sz, bold); asc, desc = f.getmetrics(); w = int(math.ceil(f.getlength(txt)))
    m = Image.new("L", (w + 2 * PAD, asc + desc + 2 * PAD), 0)
    ImageDraw.Draw(m).text((PAD, PAD), txt, font=f, fill=255, anchor="la")
    _sp[k] = (np.array(m), w, asc + desc)
    return _sp[k]
def twidth(txt, sz, bold=True): return font(sz, bold).getlength(txt)

def blit(dst, spr, x, y, color, alpha=1.0, blur=0.0):
    """spr=(mask,w,h); x,y = top-left of the text box (not the padded sprite). color RGB."""
    m = spr[0]
    if blur > 0.6: m = cv2.GaussianBlur(m, (0, 0), blur)
    x0 = int(round(x)) - PAD; y0 = int(round(y)) - PAD
    h, w = m.shape
    sx0 = max(0, -x0); sy0 = max(0, -y0); ex = min(w, W - x0); ey = min(h, H - y0)
    if ex <= sx0 or ey <= sy0: return
    a = (m[sy0:ey, sx0:ex].astype(np.float32) / 255.0 * alpha)[:, :, None]
    reg = dst[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex]
    c = np.array(col_bgr(color), np.float32)
    reg[:] = (reg * (1 - a) + c * a).astype(np.uint8)
def col_bgr(c): return (c[2], c[1], c[0])

def kinetic(img, cy, words, u, u0, size, bold, color, stagger=0.10, maxw=940, gap=0.27, dur=0.5):
    """words: list of (txt, color or None). Centered row with staggered blur-in."""
    sz = size
    while sz > 30:
        tot = sum(twidth(t, sz, bold) for t, _ in words) + gap * sz * (len(words) - 1)
        if tot <= maxw: break
        sz -= 2
    tot = sum(twidth(t, sz, bold) for t, _ in words) + gap * sz * (len(words) - 1)
    x = 540 - tot / 2
    f = font(sz, bold); asc, desc = f.getmetrics()
    for i, (t, c) in enumerate(words):
        sp = sprite(t, sz, bold)
        p = clamp((u - u0 - i * stagger) / dur)
        e = eo(p)
        if p > 0:
            blit(img, sp, x, cy - (asc + desc) / 2 + (1 - e) * 36, c or color, alpha=clamp(e * 1.4), blur=(1 - e) * 14)
        x += twidth(t, sz, bold) + gap * sz

# ---------------- cairo helpers ----------------
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def shadow(c, x, y, rx, ry, a=0.28):
    c.save(); c.translate(x, y); c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, .1, a); g.add_color_stop_rgba(1, 0, 0, .1, 0)
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
def vgrad(c, y0, y1, ca, cb):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *col(ca)); g.add_color_stop_rgba(1, *col(cb)); return g
def circle(c, x, y, r, color, a=1.0):
    c.set_source_rgba(*col(color, a)); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def pline(c, pts, color, w, a=1.0):
    c.set_source_rgba(*col(color, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
def popgroup(c, cx, cy, u, delay, fn, dur=0.55, drift=0.0, rot=0.0):
    p = clamp((u - delay) / dur)
    if p <= 0: return
    s = max(0.01, 0.55 + 0.45 * back(p)) * (1 + drift)
    c.push_group(); c.translate(cx, cy); c.rotate(rot * (1 - p)); c.scale(s, s); c.translate(-cx, -cy); fn(); c.pop_group_to_source(); c.paint_with_alpha(clamp(p * 2.2))

# ---------------- objects ----------------
def router(c, cx, cy, w, tip=ORANGE, ant=(70, 82, 140), led=ORANGE, wig=0.0, dark=False):
    h = w * 0.30
    shadow(c, cx, cy + h * 0.62, w * 0.56, h * 0.20)
    for sx in (-1, 1):
        bx = cx + sx * w * 0.30; by = cy - h * 0.35
        a = sx * 0.16 + wig * sx
        ex = bx + math.sin(a) * w * 0.44; ey = by - math.cos(a) * w * 0.44
        pline(c, [(bx, by), (ex, ey)], ant, w * 0.036)
        circle(c, ex, ey, w * 0.052, tip); circle(c, ex - w * .014, ey - w * .016, w * .016, WHITE, .7)
    c.set_source(vgrad(c, cy - h / 2, cy + h / 2, (250, 252, 255), (178, 190, 226) if not dark else (150, 162, 205)))
    rr(c, cx - w / 2, cy - h / 2, w, h, h * 0.36); c.fill()
    c.set_source_rgba(1, 1, 1, .55); rr(c, cx - w / 2 + w * .04, cy - h / 2 + h * .08, w * .92, h * .22, h * .12); c.fill()
    for i in range(3): circle(c, cx - w * .33 + i * w * .085, cy + h * .05, w * .021, led if i < 2 else BLUE)
    c.set_source_rgba(*col(BLUE, .85)); rr(c, cx + w * .10, cy - h * .06, w * .30, h * .16, h * .08); c.fill()
def cloud(c, cx, cy, w, fill=(255, 255, 255)):
    shadow(c, cx, cy + w * .20, w * .40, w * .06, .18)
    c.set_source(vgrad(c, cy - w * .38, cy + w * .2, (255, 255, 255), (196, 208, 242)) if fill == WHITE else col(fill))
    for dx, dy, r in ((-.22, .02, .21), (0, -.10, .29), (.25, .0, .20)):
        c.arc(cx + dx * w, cy + dy * w, r * w, 0, 2 * math.pi); c.fill()
    rr(c, cx - .42 * w, cy, .84 * w, .20 * w, .10 * w); c.fill()
def phone(c, cx, cy, w, h, bars=3.0, mast=False, glow=0.0):
    shadow(c, cx, cy + h * .52, w * .62, h * .05)
    if mast:
        pline(c, [(cx + w * .30, cy - h / 2 + 6), (cx + w * .30, cy - h / 2 - h * .30)], (90, 102, 160), w * .045)
        circle(c, cx + w * .30, cy - h / 2 - h * .30, w * .075, ORANGE)
    c.set_source(vgrad(c, cy - h / 2, cy + h / 2, (233, 238, 252), (160, 174, 218))); rr(c, cx - w / 2, cy - h / 2, w, h, w * .17); c.fill()
    c.set_source_rgba(*col((18, 26, 74))); rr(c, cx - w / 2 + w * .055, cy - h / 2 + w * .055, w * .89, h - w * .11, w * .13); c.fill()
    if glow > 0:
        c.set_source_rgba(*col(ORANGE, .25 * glow)); rr(c, cx - w / 2 + w * .055, cy - h / 2 + w * .055, w * .89, h - w * .11, w * .13); c.fill()
    bw = w * .13
    for i in range(3):
        fill = clamp(bars - i)
        bh = h * (.08 + .07 * i)
        x = cx - w * .22 + i * bw * 1.5; y = cy + h * .05
        c.set_source_rgba(*col((70, 82, 140), 1)); rr(c, x, y - bh, bw, bh, bw * .3); c.fill()
        if fill > 0: c.set_source_rgba(*col(ORANGE, clamp(fill))); rr(c, x, y - bh, bw, bh, bw * .3); c.fill()
def arcs(c, cx, cy, r0, span, n, ph, a0, a1, color, wd, alpha=1.0):
    for i in range(n):
        f = (ph + i / n) % 1.0
        r = r0 + span * f
        c.set_source_rgba(*col(color, alpha * (1 - f) ** 1.1 * clamp(f * 6)))
        c.set_line_width(wd); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.new_sub_path(); c.arc(cx, cy, r, a0, a1); c.stroke()
def sinewave(c, x0, x1, y, amp_, wl, ph, color, wd, alpha=1.0):
    pts = [(x, y + amp_ * math.sin((x - x0) / wl * 2 * math.pi - ph)) for x in np.arange(x0, x1 + 1, 6)]
    pline(c, pts, color, wd, alpha)
def packet(c, x, y, s, color, a=1.0):
    c.set_source_rgba(*col(color, a)); rr(c, x - s / 2, y - s / 2, s, s, s * .28); c.fill()

# device glyphs, drawn in a 170x170 tile centred at (cx,cy)
def glyph(c, kind, cx, cy, k=1.0):
    n = (24, 38, 104); o = ORANGE
    c.save(); c.translate(cx, cy); c.scale(k, k)
    if kind == "phone":
        c.set_source_rgba(*col(n)); rr(c, -26, -52, 52, 104, 12); c.fill(); circle(c, 0, 38, 4, WHITE); c.set_source_rgba(*col(o)); rr(c, -17, -38, 34, 6, 3); c.fill()
    elif kind == "laptop":
        c.set_source_rgba(*col(n)); rr(c, -52, -40, 104, 66, 8); c.fill(); c.set_source_rgba(*col(o, .9)); rr(c, -42, -31, 84, 48, 4); c.fill()
        c.set_source_rgba(*col(n)); rr(c, -66, 30, 132, 12, 6); c.fill()
    elif kind == "tablet":
        c.set_source_rgba(*col(n)); rr(c, -42, -54, 84, 108, 12); c.fill(); c.set_source_rgba(*col(o, .9)); rr(c, -34, -46, 68, 86, 5); c.fill()
    elif kind == "watch":
        c.set_source_rgba(*col(n)); rr(c, -16, -62, 32, 124, 8); c.fill(); c.set_source_rgba(*col(n)); rr(c, -34, -34, 68, 68, 18); c.fill()
        circle(c, 0, 0, 20, o); pline(c, [(0, 0), (0, -12)], WHITE, 4); pline(c, [(0, 0), (9, 4)], WHITE, 4)
    elif kind == "bulb":
        circle(c, 0, -12, 34, (255, 200, 70)); c.set_source_rgba(*col(n)); rr(c, -17, 18, 34, 26, 6); c.fill(); circle(c, -10, -22, 8, WHITE, .7)
    elif kind == "speaker":
        c.set_source_rgba(*col(n)); rr(c, -34, -54, 68, 108, 18); c.fill(); circle(c, 0, -22, 11, o); circle(c, 0, 16, 22, (70, 86, 160)); circle(c, 0, 16, 10, o)
    elif kind == "tv":
        c.set_source_rgba(*col(n)); rr(c, -62, -42, 124, 78, 8); c.fill(); c.set_source_rgba(*col(o, .9)); rr(c, -54, -34, 108, 62, 4); c.fill()
        c.set_source_rgba(*col(n)); rr(c, -22, 40, 44, 8, 4); c.fill()
    elif kind == "cam":
        c.set_source_rgba(*col(n)); rr(c, -50, -28, 100, 56, 14); c.fill(); circle(c, 8, 0, 20, (70, 86, 160)); circle(c, 8, 0, 9, o); circle(c, -34, -14, 5, o)
    c.restore()

# ---------------- backgrounds ----------------
_bg = {}
def bg(color, dotcol):
    k = (color, dotcol)
    if k in _bg: return _bg[k]
    a = np.zeros((H, W, 4), np.uint8); a[:, :, 0] = color[2]; a[:, :, 1] = color[1]; a[:, :, 2] = color[0]; a[:, :, 3] = 255
    yy, xx = np.mgrid[0:H, 0:W]
    g = np.clip(1 - np.sqrt((xx - 540) ** 2 + (yy - 760) ** 2) / 1100, 0, 1)[:, :, None] * 0.07
    a[:, :, :3] = np.clip(a[:, :, :3] * (1 + g) + g * 255 * 0.15, 0, 255).astype(np.uint8)
    m = np.zeros((H, W), np.float32)
    for y in range(24, H, 48):
        for x in range(24, W, 48): cv2.circle(m, (x, y), 2, 1.0, -1, cv2.LINE_AA)
    al = (m * 0.11)[:, :, None]
    for i, ch in enumerate((dotcol[2], dotcol[1], dotcol[0])):
        a[:, :, i] = (a[:, :, i] * (1 - al[:, :, 0]) + ch * al[:, :, 0]).astype(np.uint8)
    _bg[k] = a
    return a

# ---------------- scenes ----------------
HC = (540, 905)  # hero centre
BG_STYLES = {
    "orange": dict(bg=ORANGE, dot=WHITE, small=WHITE, big=NAVY),
    "white": dict(bg=OFF, dot=NAVY, small=(70, 82, 130), big=BLUE),
    "blue": dict(bg=BLUE, dot=WHITE, small=(205, 220, 250), big=ORANGE_L),
    "navy": dict(bg=DEEP, dot=WHITE, small=WHITE, big=ORANGE),
}
def new_surface(color, dot):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    arr[:] = bg(color, dot)
    surf.mark_dirty()
    return surf, arr, cairo.Context(surf)

def render_scene(k, t):
    n = len(S)
    sc = SCN[k] if k < n - 1 else dict(bg="navy")
    st = BG_STYLES[sc["bg"]]; u = t - S[k]
    surf, arr, c = new_surface(st["bg"], st["dot"])
    if k == n - 1:
        p = clamp((u - .1) / .6)
        c.push_group(); cx, cy = 540, 640; c.translate(cx, cy); s_ = .6 + .4 * back(p); c.scale(s_, s_); c.translate(-cx, -cy)
        c.set_source_rgba(*col(ORANGE)); rr(c, 90, 430, 900, 420, 64); c.fill()
        c.set_source_rgba(1, 1, 1, .14); rr(c, 90, 430, 900, 120, 60); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(clamp(p * 2))
    else:
        sc["hero"](c, u, t)
    surf.flush()
    img = arr[:, :, :3].copy()
    if k == n - 1:
        kinetic(img, 540, [(OUTRO["l1"], None)], u, .25, 128, True, WHITE)
        kinetic(img, 690, [(OUTRO["l2"], None)], u, .45, 128, True, NAVY)
        kinetic(img, 930, [(OUTRO["sub1"], None)], u, .9, 52, False, (205, 220, 250))
        kinetic(img, 1000, [(w, None) for w in OUTRO["sub2"].split()], u, 1.1, 52, False, ORANGE_L)
    else:
        a, b = sc["small"], sc["big"]
        kinetic(img, 330, [(w, None) for w in a.split()], u, .02, 66, False, st["small"], stagger=.08)
        kinetic(img, 450, [(w, None) for w in b.split()], u, .12, 118, True, st["big"], stagger=.11)
        for (txt, x, y, at, dark) in sc.get("labels", []):
            if u > at: label(img, txt, x, y, u - at, dark=dark)
    return img

def label(img, txt, cx, cy, u, dark=False):
    sp = sprite(txt, 36, True); w = sp[1] + 48; h = 64
    p = eo(clamp(u / .35)); s = .7 + .3 * back(clamp(u / .4))
    pill = np.zeros((h, w, 3), np.uint8); pill[:] = col_bgr((255, 240, 168) if not dark else (225, 232, 250))
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (h // 2, 0), (w - h // 2, h), 255, -1); cv2.circle(m, (h // 2, h // 2), h // 2, 255, -1); cv2.circle(m, (w - h // 2, h // 2), h // 2, 255, -1)
    ww, hh = int(w * s), int(h * s)
    if ww < 4 or hh < 4: return
    pill = cv2.resize(pill, (ww, hh)); mm = cv2.resize(m, (ww, hh)).astype(np.float32)[:, :, None] / 255 * p
    x0 = int(cx - ww / 2); y0 = int(cy - hh / 2)
    reg = img[y0:y0 + hh, x0:x0 + ww]
    if reg.shape[:2] != (hh, ww): return
    reg[:] = (reg * (1 - mm) + pill * mm).astype(np.uint8)
    blit(img, sp, cx - sp[1] / 2, cy - sp[2] / 2, NAVY, alpha=p)

# ---------------- transitions ----------------
def zoom_blur(img, cx, cy, s0, s1, n=8):
    acc = np.zeros(img.shape, np.float32)
    for i in range(n):
        s = s0 + (s1 - s0) * i / max(1, n - 1)
        M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy]], np.float32)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return (acc / n).astype(np.uint8)
_dist = {}
def transition(kind, A, B, p):
    e = eio(p)
    if kind == "zoom":
        cx, cy = HC
        a = zoom_blur(A, cx, cy, 1 + 0.2 * e, 1 + 3.2 * e ** 1.6 + 0.001, 8)
        b = zoom_blur(B, cx, cy, 1.0 + 0.30 * (1 - e), 1.0 + 0.0 * e + 0.05 * (1 - e) + .001, 5)
        m = clamp((e - .30) / .35); m = m * m * (3 - 2 * m)
        return (a * (1 - m) + b * m).astype(np.uint8)
    if kind == "ring":
        cx, cy = HC
        if (cx, cy) not in _dist:
            yy, xx = np.mgrid[0:H, 0:W]; _dist[(cx, cy)] = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2).astype(np.float32)
        d = _dist[(cx, cy)]; R = e * 2250 + 1; f = 70
        m = np.clip((R - d) / f, 0, 1)[:, :, None]
        a = zoom_blur(A, cx, cy, 1.0, 1.0 + .10 * e, 4)
        out = a * (1 - m) + B * m
        ring = np.clip(1 - np.abs(d - R) / 14, 0, 1)[:, :, None] * (1 - e) * .5
        return np.clip(out + ring * 255, 0, 255).astype(np.uint8)
    if kind == "pushx":
        off = int(e * W); both = np.hstack([A, B])[:, off:off + W]
        k = int(1 + 140 * math.sin(math.pi * p)) | 1
        return cv2.blur(both, (k, 1))
    if kind == "pushy":
        off = int(e * H); both = np.vstack([A, B])[off:off + H]
        k = int(1 + 140 * math.sin(math.pi * p)) | 1
        return cv2.blur(both, (1, k))
    if kind == "wipe":
        edge = int(H * (1 - e)); out = A.copy()
        sh = int(e * 160); a = np.roll(A, -sh, axis=0)
        out = (a * (1 - .25 * e)).astype(np.uint8)
        f = 90
        yy = np.arange(H, dtype=np.float32)[:, None, None]
        m = np.clip((yy - edge) / f + .0, 0, 1)
        out = out * (1 - m) + B * m
        band = np.clip(1 - np.abs(yy - edge) / 12, 0, 1) * (1 - abs(2 * p - 1) * .2)
        out = out + band * np.array(col_bgr(ORANGE_L), np.float32) * .0
        return np.clip(out, 0, 255).astype(np.uint8)
# ---------------- robot ----------------
def draw_robot(c, t, a, wave):
    bob = 5 * math.sin(t * 2.2); tilt = 0.015 * math.sin(t * 1.3)
    c.save(); c.translate(0, bob); c.rotate(tilt)
    # shadow
    shadow(c, 0, 410 - bob, 150, 22, .35)
    # feet
    for fx in (-48, 48):
        c.set_source_rgba(*col(CREAM_D)); rr(c, fx - 30, 385, 60, 36, 16); c.fill()
    # arms
    def arm(s, e, h, wd=34):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgba(*col(CREAM_D)); c.set_line_width(wd); c.move_to(s[0] + 3, s[1] + 4); c.line_to(e[0] + 3, e[1] + 4); c.line_to(h[0] + 3, h[1] + 4); c.stroke()
        c.set_source_rgba(*col(CREAM)); c.set_line_width(wd); c.move_to(*s); c.line_to(*e); c.line_to(*h); c.stroke()
        circle(c, e[0], e[1], 19, (196, 208, 240)); circle(c, h[0], h[1], 29, CREAM); circle(c, h[0] + 6, h[1] - 6, 7, (200, 208, 232))
    arm((-92, 245), (-118, 320), (-132, 395 + 3 * math.sin(t * 2.2)))
    # body
    c.save(); c.translate(0, 285); c.scale(108, 112)
    g = cairo.RadialGradient(-.3, -.4, .05, 0, 0, 1.1); g.add_color_stop_rgba(0, *col(CREAM_L)); g.add_color_stop_rgba(1, *col(CREAM_D))
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    for i, y in enumerate((223, 271, 317)): circle(c, 0, y, 18, ORANGE if i != 0 or True else ORANGE)
    # right arm
    if wave:
        w = math.sin(t * 9)
        arm((92, 240), (200, 170), (250 + 22 * w, 70 - 6 * abs(w)))
    else:
        arm((92, 240), (184, 258 + 3 * math.sin(t * 2)), (283, 222 + 4 * math.sin(t * 2.2)))
    # neck
    c.save(); c.translate(0, 168); c.scale(64, 15); c.set_source_rgba(*col((200, 212, 242))); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    # antenna
    wig = 5 * math.sin(t * 3)
    pline(c, [(2, -150), (10 + wig, -205)], (150, 160, 190), 5)
    circle(c, 10 + wig, -228, 56, (24, 26, 72), .55); circle(c, 10 + wig, -228, 28, ORANGE); circle(c, 2 + wig, -238, 8, ORANGE_L)
    # ear cups
    for sx in (-1, 1):
        c.save(); c.translate(sx * 212, 30); c.scale(20, 64); c.set_source_rgba(*col((244, 140, 40))); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        c.save(); c.translate(sx * 212 - sx * 2, 24); c.scale(9, 40); c.set_source_rgba(*col((255, 190, 100), .9)); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    # head
    c.save(); c.scale(182, 162)
    g = cairo.RadialGradient(-.35, -.45, .05, 0, 0, 1.15); g.add_color_stop_rgba(0, *col(CREAM_L)); g.add_color_stop_rgba(1, *col(CREAM_D))
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    c.save(); c.translate(-45, -62); c.scale(110, 56); c.set_source_rgba(1, 1, 1, .35); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    # brows
    for sx in (-1, 1):
        c.set_source_rgba(*col((120, 100, 90), .8)); c.set_line_width(3); c.new_sub_path(); c.arc(sx * 78, -48, 34, math.pi * 1.2, math.pi * 1.8); c.stroke()
    # blush
    for sx in (-1, 1):
        c.save(); c.translate(sx * 84, 68); c.scale(36, 19); c.set_source_rgba(*col((236, 170, 160), .55)); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
    # eyes
    blink = (t % 3.6) < 0.12
    for ex, ey in ((-80, 14), (78, 12)):
        ry = 52 * (0.1 if blink else 1.0)
        c.save(); c.translate(ex, ey); c.scale(40, max(ry, 3)); c.set_source_rgba(*col((52, 72, 196))); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        if not blink:
            c.save(); c.translate(ex, ey + 6); c.scale(26, 36); c.set_source_rgba(*col((16, 20, 70))); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
            circle(c, ex + 12, ey - 20, 9, WHITE); circle(c, ex - 12, ey + 22, 5, WHITE, .85)
    # mouth
    mx, my = 0, 88
    if a < .12 and not wave:
        c.set_source_rgba(*col((120, 70, 80))); c.set_line_width(5); c.new_sub_path(); c.arc(mx, my - 10, 20, .3, math.pi - .3); c.stroke()
    else:
        o = .25 + .75 * max(a, .5 if wave else 0)
        c.save(); c.translate(mx, my + 2); c.scale(15 + 9 * o, 4 + 14 * o); c.set_source_rgba(*col((190, 62, 96))); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        c.set_source_rgba(1, 1, 1, .95); rr(c, mx - 12, my - 8, 24, 5, 2); c.fill()
    c.restore()

_rs = None
def robot_layer(t):
    a = amp(t)
    sc = .78
    w, h = 760, 820
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(surf)
    c.translate(w / 2 - 10, 300); c.scale(sc, sc)
    wave = (t < 1.3 and t > .05) or (t > S[-1] + .2 and t < DUR - .4)
    draw_robot(c, t, a, wave)
    surf.flush()
    return np.ndarray((h, w, 4), np.uint8, surf.get_data()).copy()
def paste_premul(dst, src, x0, y0, alpha=1.0):
    h, w = src.shape[:2]
    sx0 = max(0, -x0); sy0 = max(0, -y0); ex = min(w, W - x0); ey = min(h, H - y0)
    s = src[sy0:ey, sx0:ex].astype(np.float32) * alpha
    reg = dst[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex].astype(np.float32)
    a = s[:, :, 3:4] / 255.0
    reg = s[:, :, :3] + reg * (1 - a)
    dst[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex] = np.clip(reg, 0, 255).astype(np.uint8)

# ---------------- overlays ----------------
def logo(img, dark_bg):
    sp1 = sprite("Simple AI", 30, True); sp2 = sprite("Explainers", 30, True)
    w = int(sp1[1] + sp2[1] + 14 + 70); h = 70; x0 = 54; y0 = 70
    pill = np.zeros((h, w, 3), np.uint8); pill[:] = col_bgr((14, 22, 66))
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (h // 2, 0), (w - h // 2, h), 255, -1); cv2.circle(m, (h // 2, h // 2), h // 2, 255, -1); cv2.circle(m, (w - h // 2, h // 2), h // 2, 255, -1)
    mm = (m.astype(np.float32) / 255)[:, :, None]
    reg = img[y0:y0 + h, x0:x0 + w]; reg[:] = (reg * (1 - mm) + pill * mm).astype(np.uint8)
    cv2.circle(img, (x0 + 36, y0 + 35), 12, col_bgr(ORANGE), -1, cv2.LINE_AA)
    blit(img, sp1, x0 + 62, y0 + 35 - sp1[2] / 2, WHITE); blit(img, sp2, x0 + 62 + sp1[1] + 12, y0 + 35 - sp2[2] / 2, ORANGE_L)

def wordtimes(a, b, words):
    ch = [len(w) + 1 for w in words]; tot = sum(ch); out = []; c0 = 0
    for w, n in zip(words, ch):
        out.append(a + (b - a) * 0.97 * c0 / tot); c0 += n
    return out
def caption(img, t):
    if t >= S[-1]: return
    for (a, b, text, kw) in SENT:
        if a - .05 <= t <= b + .45:
            words = text.split(); st = wordtimes(a, b, words)
            sz = 42; f = font(sz, True); sp = twidth(" ", sz)
            lines = [[]]; wl = 0
            for i, w in enumerate(words):
                ww = twidth(w, sz)
                if wl + ww > 900 and lines[-1]: lines.append([]); wl = 0
                lines[-1].append(i); wl += ww + sp
            lw = [sum(twidth(words[i], sz) for i in ln) + sp * (len(ln) - 1) for ln in lines]
            bw = int(max(lw) + 90); lh = 58; bh = int(lh * len(lines) + 40)
            pa = clamp((t - (a - .05)) / .18) * clamp(((b + .45) - t) / .2)
            cx, cy = 540, 1792
            x0 = int(cx - bw / 2); y0 = int(cy - bh / 2)
            m = np.zeros((bh, bw), np.uint8); r = 34
            cv2.rectangle(m, (r, 0), (bw - r, bh), 255, -1); cv2.rectangle(m, (0, r), (bw, bh - r), 255, -1)
            for (px, py) in ((r, r), (bw - r, r), (r, bh - r), (bw - r, bh - r)): cv2.circle(m, (px, py), r, 255, -1, cv2.LINE_AA)
            mm = (m.astype(np.float32) / 255 * .93 * pa)[:, :, None]
            reg = img[y0:y0 + bh, x0:x0 + bw]; reg[:] = (reg * (1 - mm) + np.array(col_bgr((10, 14, 43)), np.float32) * mm).astype(np.uint8)
            for li, ln in enumerate(lines):
                x = cx - lw[li] / 2; y = y0 + 20 + li * lh
                for i in ln:
                    w = words[i]; al = clamp((t - st[i]) / .12) * pa
                    if al > 0:
                        iskw = w.strip(".,?!").lower() in kw
                        blit(img, sprite(w, sz, True), x, y + 2, ORANGE_L if iskw else WHITE, alpha=al)
                    x += twidth(w, sz) + sp
            return

# ---------------- frame ----------------
def frame(t):
    k = 0
    for i in range(len(S)):
        if t >= S[i]: k = i
    img = None
    for i in range(len(S) - 1):
        if S[i + 1] - TW0 <= t < S[i + 1] + TW1:
            p = (t - (S[i + 1] - TW0)) / (TW0 + TW1)
            A = render_scene(i, t); B = render_scene(i + 1, t)
            img = transition(TRANS[i % len(TRANS)], A, B, p); break
    if img is None: img = render_scene(k, t)
    logo(img, False)
    rl = robot_layer(t)
    paste_premul(img, rl, 540 - 390, 1020)
    caption(img, t)
    return img


def configure(cfg):
    global SENT, S, DUR, VOICE_END, WAV, ENV, SCN, TRANS, OUTRO
    SENT = [(a, b, text, set(kw)) for (a, b, text, kw) in cfg["sentences"]]
    S = list(cfg["starts"]); DUR = cfg["dur"]; VOICE_END = cfg["voice_end"]; WAV = cfg["audio"]
    SCN = cfg["scenes"]; TRANS = cfg.get("trans", TRANS); OUTRO.update(cfg.get("outro", {}))
    ENV = load_env()

def run_frames(out, f0, f1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

def stills(ts, outdir):
    ims = []
    for t in ts:
        im = frame(t); cv2.imwrite(f"{outdir}/still_{t:05.2f}.png", im); ims.append(cv2.resize(im, (270, 480)))
    while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(f"{outdir}/sheet.png", np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)]))
