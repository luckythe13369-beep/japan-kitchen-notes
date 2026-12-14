#!/usr/bin/env python3
"""Make Pinterest pins (1000x1500) for each genre. usage: python3 make_pins.py pins.json OUTDIR
pins.json: [{"slug":..., "headline":..., "subline":...}, ...]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genres import GENRES

HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/opentype/inter/"
RED = (232, 58, 48); CREAM = (255, 246, 234); NAVY = (28, 38, 48); WHITE = (255, 255, 255)
IMG = {"japanese-kitchen-knives": "knives", "japanese-rice-cookers": "rice", "japanese-kitchen-storage": "storage",
       "japanese-bento-boxes": "bento", "japanese-kitchen-gadgets-prep": "prep", "japanese-cleaning-tools": "cleaning",
       "japanese-luxury-kitchen-gifts": "luxury", "japanese-luxury-skincare": "skincare"}
W, H = 1000, 1500

def font(n, s): return ImageFont.truetype(F + n, s)

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def pin(spec, outdir):
    g = next(x for x in GENRES if x["slug"] == spec["slug"])
    lux = g["group"] == "Luxury"
    bg, accent, ink = ((24, 22, 20), (201, 164, 92), WHITE) if lux else (CREAM, RED, NAVY)
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    # top band
    d.rectangle([0, 0, W, 92], fill=accent)
    d.text((48, 26), "JAPAN'S TOP 5", font=font("InterDisplay-Black.otf", 38), fill=WHITE if not lux else (24, 22, 20))
    d.text((W - 48, 30), "Japan Kitchen Notes", font=font("InterDisplay-Bold.otf", 30), fill=WHITE if not lux else (24, 22, 20), anchor="ra")
    # headline
    y = 130
    hf = font("InterDisplay-Black.otf", 92)
    for ln in wrap(d, spec["headline"], hf, W - 96)[:3]:
        d.text((48, y), ln, font=hf, fill=ink); y += 100
    sf = font("InterDisplay-Medium.otf", 40)
    d.text((48, y + 6), spec["subline"], font=sf, fill=accent); y += 70
    # photo
    ph = Image.open(os.path.join(HERE, "assets", "img", IMG[g["slug"]] + ".jpg")).convert("RGB")
    ph = ph.resize((W, int(ph.height * W / ph.width)), Image.LANCZOS)
    py = max(y + 20, 470)
    im.paste(ph, (0, py)); py2 = py + ph.height
    # list
    y = py2 + 34
    nf = font("InterDisplay-Black.otf", 40); tf = font("InterDisplay-Bold.otf", 34)
    for i, it in enumerate(g["items"], 1):
        d.text((48, y), f"{i}", font=nf, fill=accent)
        name = it[0]
        while d.textlength(name, font=tf) > W - 150: name = name[:-2]
        if name != it[0]: name = name.rstrip() + "…"
        d.text((100, y + 4), name, font=tf, fill=ink); y += 56
    # footer
    d.rectangle([0, H - 84, W, H], fill=NAVY if not lux else accent)
    d.text((W // 2, H - 42), "See the full ranking  →", font=font("InterDisplay-Bold.otf", 34), fill=WHITE if not lux else (24, 22, 20), anchor="mm")
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, f"pin-{IMG[g['slug']]}.jpg")
    im.save(p, quality=88)
    return p

if __name__ == "__main__":
    for s in json.load(open(sys.argv[1])):
        print(pin(s, sys.argv[2]))
