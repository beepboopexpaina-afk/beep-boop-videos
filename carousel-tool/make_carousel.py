import numpy as np, cv2, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "..", "carousel-chips") + "/"
PB = os.path.join(HERE, "fonts", "Poppins-Bold.ttf")
PR = os.path.join(HERE, "fonts", "Poppins-Regular.ttf")
PM = os.path.join(HERE, "fonts", "Poppins-Medium.ttf")
def F(p, s): return ImageFont.truetype(p, s)
W, H = 1080, 1350
ORANGE = (255, 138, 31); WHITE = (255, 255, 255); GRAY = (176, 182, 212); DOT = (84, 90, 132)

# avatar crop from the previous carousel
c2 = Image.open(R + "chips_2.jpg").convert("RGB")
av = c2.crop((68, 1108, 236, 1276)); am = Image.new("L", av.size, 0)
ImageDraw.Draw(am).ellipse([0, 0, av.width - 1, av.height - 1], fill=255); av.putalpha(am)

def bg(seed):
    rnd = random.Random(seed)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    a = np.array((18, 22, 58), np.float32) * (1 - t) + np.array((12, 15, 40), np.float32) * t
    im = Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for _ in range(26):
        x, y = rnd.randint(0, W), rnd.randint(0, H); r = rnd.randint(6, 20)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 130, 30, rnd.randint(40, 100)))
    ov = ov.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(ov)
    return im

def dots(im, active):
    d = ImageDraw.Draw(im)
    for i in range(6):
        cx = 540 + (i - 2.5) * 34
        if i == active: d.rounded_rectangle([cx - 20, 1290, cx + 20, 1304], 7, fill=ORANGE)
        else: d.ellipse([cx - 6, 1291, cx + 6, 1303], fill=DOT)
def swipe(im):
    d = ImageDraw.Draw(im); d.text((848, 1200), "Swipe", font=F(PB, 30), fill=WHITE, anchor="lm")
    d.line([(964, 1200), (1014, 1200)], fill=ORANGE, width=5); d.line([(998, 1184), (1014, 1200), (998, 1216)], fill=ORANGE, width=5, joint="curve")
def wrap(d, txt, f, maxw):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def chip_icon(im, cx, cy, kind):
    d = ImageDraw.Draw(im); s = 150
    for i in range(5):
        o = -90 + i * 45
        d.rounded_rectangle([cx + o - 7, cy - s - 30, cx + o + 7, cy - s + 6], 5, fill=ORANGE)
        d.rounded_rectangle([cx + o - 7, cy + s - 6, cx + o + 7, cy + s + 30], 5, fill=ORANGE)
        d.rounded_rectangle([cx - s - 30, cy + o - 7, cx - s + 6, cy + o + 7], 5, fill=ORANGE)
        d.rounded_rectangle([cx + s - 6, cy + o - 7, cx + s + 30, cy + o + 7], 5, fill=ORANGE)
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], 40, fill=(30, 34, 90), outline=ORANGE, width=12)
    if kind in ("closed", "open"):
        col = WHITE if kind == "closed" else ORANGE
        d.rounded_rectangle([cx - 70, cy - 4, cx + 70, cy + 82], 16, fill=col)
        if kind == "closed":
            d.arc([cx - 46, cy - 92, cx + 46, cy + 4], 180, 360, fill=col, width=18); d.rectangle([cx - 46, cy - 46, cx - 28, cy - 2], fill=col); d.rectangle([cx + 28, cy - 46, cx + 46, cy - 2], fill=col)
        else:
            d.arc([cx - 46, cy - 92, cx + 46, cy + 4], 180, 360, fill=col, width=18); d.rectangle([cx - 46, cy - 46, cx - 28, cy - 2], fill=col)
        d.ellipse([cx - 11, cy + 22, cx + 11, cy + 44], fill=(30, 34, 90)); d.rectangle([cx - 5, cy + 36, cx + 5, cy + 64], fill=(30, 34, 90))
    elif kind.startswith("text:"):
        t = kind[5:]; fs = 84 if len(t) <= 2 else (60 if len(t) <= 4 else 46)
        d.text((cx, cy + 4), t, font=F(PB, fs), fill=WHITE, anchor="mm")
    elif kind == "cage":
        d.rounded_rectangle([cx - 86, cy - 86, cx + 86, cy + 86], 20, outline=(140, 226, 255), width=8, fill=(26, 52, 110))
        for ex, ey in [(-40, -40), (30, -52), (-10, -6), (52, 6), (-52, 30), (14, 48), (-6, 62)]:
            d.ellipse([cx + ex - 12, cy + ey - 12, cx + ex + 12, cy + ey + 12], fill=(226, 255, 70))
    elif kind == "crack":
        d.rounded_rectangle([cx - 86, cy - 20, cx + 86, cy + 40], 10, fill=(150, 226, 255))
        d.line([(cx - 40, cy - 20), (cx - 18, cy + 4), (cx - 36, cy + 18), (cx - 8, cy + 40)], fill=(255, 90, 60), width=8, joint="curve")
        d.line([(cx + 30, cy - 20), (cx + 12, cy + 8), (cx + 44, cy + 24), (cx + 22, cy + 40)], fill=(255, 90, 60), width=8, joint="curve")
        for ex in (-50, 0, 52): d.ellipse([cx + ex - 11, cy - 64, cx + ex + 11, cy - 42], fill=(226, 255, 70))
    elif kind == "bolt":
        pts = [(0, -96), (-52, 14), (-8, 14), (-30, 98), (56, -22), (6, -22), (34, -96)]
        d.polygon([(cx + x * 0.95, cy + y * 0.95) for x, y in pts], fill=ORANGE)
    elif kind == "shield":
        pts = [(0, -98), (78, -62), (74, 20), (0, 100), (-74, 20), (-78, -62)]
        d.polygon([(cx + x, cy + y) for x, y in pts], fill=WHITE)
        d.line([(cx - 34, cy + 4), (cx - 8, cy + 34), (cx + 38, cy - 28)], fill=ORANGE, width=18, joint="curve")

def content(n, kind, title, body, seed):
    im = bg(seed); d = ImageDraw.Draw(im)
    d.text((61, 101), f"0{n}", font=F(PB, 38), fill=ORANGE, anchor="lm"); d.text((112, 103), "/ 04", font=F(PM, 30), fill=GRAY, anchor="lm")
    chip_icon(im, 540, 400, kind)
    f = F(PB, 66); lines = wrap(d, title, f, 860); y = 700
    for ln in lines: d.text((540, y), ln, font=f, fill=WHITE, anchor="mm"); y += 80
    d.rounded_rectangle([540 - 48, y - 18, 540 + 48, y - 10], 4, fill=ORANGE)
    fb = F(PR, 42); y += 44
    for ln in wrap(d, body, fb, 820): d.text((540, y), ln, font=fb, fill=GRAY, anchor="mm"); y += 62
    im.alpha_composite(av, (72, 1112)); swipe(im); dots(im, n)
    return im.convert("RGB")

def wipe(img, box, thr=105):
    a = np.array(img); x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1].astype(np.float32)
    lum = sub.max(axis=2)
    m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = (lum > thr).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    out = cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)
    return Image.fromarray(out)

def cover():
    im = wipe(Image.open(R + "chips_1.jpg").convert("RGB"), (0, 0, 800, 490)).convert("RGBA"); d = ImageDraw.Draw(im)
    f = F(PB, 28); t = "OPEN vs CLOSED"; tw = d.textlength(t, font=f)
    d.rounded_rectangle([63, 70, 63 + tw + 52, 128], 29, fill=ORANGE); d.text((63 + 26, 99), t, font=f, fill=(24, 22, 50), anchor="lm")
    d.text((63, 236), "Open vs Closed", font=F(PB, 88), fill=WHITE, anchor="lm")
    d.text((63, 349), "AI models", font=F(PB, 88), fill=ORANGE, anchor="lm")
    d.text((63, 444), "What's the difference?", font=F(PR, 38), fill=GRAY, anchor="lm")
    return im.convert("RGB")

def closing():
    im = wipe(Image.open(R + "chips_6.jpg").convert("RGB"), (0, 0, 1080, 420)).convert("RGBA"); d = ImageDraw.Draw(im)
    d.text((540, 190), "Closed is easier.", font=F(PB, 84), fill=WHITE, anchor="mm")
    d.text((540, 300), "Open gives control.", font=F(PB, 84), fill=ORANGE, anchor="mm")
    return im.convert("RGB")


def fit(d, txt, p, maxw, hi):
    for sz in range(hi, 30, -2):
        if d.textlength(txt, font=F(p, sz)) <= maxw: return sz
def cover2(pill, l1, l2, sub):
    im = wipe(Image.open(R + "chips_1.jpg").convert("RGB"), (0, 0, 800, 490)).convert("RGBA"); d = ImageDraw.Draw(im)
    f = F(PB, 28); tw = d.textlength(pill, font=f)
    d.rounded_rectangle([63, 70, 63 + tw + 52, 128], 29, fill=ORANGE); d.text((63 + 26, 99), pill, font=f, fill=(24, 22, 50), anchor="lm")
    s1 = fit(d, l1, PB, 840, 88); s2 = fit(d, l2, PB, 840, 88)
    d.text((63, 236), l1, font=F(PB, s1), fill=WHITE, anchor="lm"); d.text((63, 349), l2, font=F(PB, s2), fill=ORANGE, anchor="lm")
    d.text((63, 444), sub, font=F(PR, 38), fill=GRAY, anchor="lm")
    return im.convert("RGB")
def closing2(l1, l2):
    im = wipe(Image.open(R + "chips_6.jpg").convert("RGB"), (0, 0, 1080, 420)).convert("RGBA"); d = ImageDraw.Draw(im)
    s1 = fit(d, l1, PB, 960, 84); s2 = fit(d, l2, PB, 960, 84)
    d.text((540, 190), l1, font=F(PB, s1), fill=WHITE, anchor="mm"); d.text((540, 300), l2, font=F(PB, s2), fill=ORANGE, anchor="mm")
    return im.convert("RGB")
def build(prefix, slides):
    for i, s in enumerate(slides, 1): s.save(f"{prefix}_{i}.jpg", quality=93)
    sh = Image.new("RGB", (540 * 3, 675 * 2))
    for i, s in enumerate(slides): sh.paste(s.resize((540, 675)), ((i % 3) * 540, (i // 3) * 675))
    sh.save(f"{prefix}_sheet.png")


# usage: python3 make_carousel.py spec.json outdir
# spec: {"prefix":"x","cover":{"pill":"","l1":"","l2":"","sub":""},
#        "slides":[{"icon":"cage|bolt|crack|text:XYZ|<chip kinds>","title":"","body":""} x4],
#        "closing":{"l1":"","l2":""}}
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    c = spec["cover"]; sl = spec["slides"]; cl = spec["closing"]
    slides = [cover2(c["pill"], c["l1"], c["l2"], c["sub"])]
    for i, x in enumerate(sl, 1): slides.append(content(i, x["icon"], x["title"], x["body"], 40 + i))
    slides.append(closing2(cl["l1"], cl["l2"]))
    for i, s_ in enumerate(slides, 1): s_.save(os.path.join(out, f"{spec['prefix']}_{i}.jpg"), quality=93)
    print("ok", len(slides))
