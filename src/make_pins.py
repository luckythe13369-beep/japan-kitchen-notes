#!/usr/bin/env python3
"""Make Pinterest pins (1000x1500) for each genre. usage: python3 make_pins.py pins.json OUTDIR
pins.json: [{"slug":..., "headline":..., "subline":...}, ...]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genres import GENRES

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.environ.get("JKN_FONTS", "/home/user/fonts/")
WASHI = (245, 241, 232); SUMI = (31, 30, 27); GOLD = (184, 146, 90); GOLDL = (217, 190, 140); SHU = (181, 53, 42); MUTE = (122, 114, 102); PAPER = (251, 248, 242)
IMG = {"japanese-kitchen-knives": "knives", "japanese-rice-cookers": "rice", "japanese-kitchen-storage": "storage",
       "japanese-bento-boxes": "bento", "japanese-kitchen-gadgets-prep": "prep", "japanese-cleaning-tools": "cleaning",
       "japanese-luxury-kitchen-gifts": "luxury", "japanese-luxury-skincare": "skincare"}
W, H = 1000, 1500

def font(n, s, var=None):
    f = ImageFont.truetype(FD + n, s)
    if var: f.set_variation_by_name(var)
    return f

def seal(sz):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, sz - 1, sz - 1], sz // 9, fill=SHU)
    d.rounded_rectangle([sz * .09, sz * .09, sz * .91, sz * .91], sz // 18, outline=WASHI, width=max(2, sz // 40))
    f = font("ShipporiMincho-Bold.ttf", int(sz * .34))
    d.text((sz / 2, sz * .32), "台", font=f, fill=WASHI, anchor="mm"); d.text((sz / 2, sz * .68), "所", font=f, fill=WASHI, anchor="mm")
    return im

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def pin(spec, outdir):
    from genres import KANJI
    g = next(x for x in GENRES if x["slug"] == spec["slug"])
    lux = g["group"] == "Luxury"
    bg, ink, sub = (SUMI, WASHI, GOLDL) if lux else (WASHI, SUMI, MUTE)
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    # photo top
    ph = Image.open(os.path.join(HERE, "assets", "img", IMG[g["slug"]] + ".jpg")).convert("RGB")
    ph = ph.resize((int(ph.width * 640 / ph.height), 640), Image.LANCZOS)
    x0 = (ph.width - W) // 2; ph = ph.crop((x0, 0, x0 + W, 640)); im.paste(ph, (0, 0))
    s = seal(96); im.paste(s, (W - 48 - 96, 640 - 48), s)
    # text block
    y = 690
    d.text((60, y), KANJI[g["slug"]] + "  ·  JAPAN'S TOP 5", font=font("ShipporiMincho-Bold.ttf", 30), fill=GOLD); y += 62
    hf = font("Cormorant.ttf", 92, "SemiBold")
    for ln in wrap(d, spec["headline"], hf, W - 120)[:3]:
        d.text((60, y), ln, font=hf, fill=ink); y += 92
    y += 14
    d.text((60, y), spec["subline"], font=font("DMSans.ttf", 34), fill=sub); y += 64
    d.line([(60, y), (180, y)], fill=GOLD, width=3); y += 34
    tf = font("DMSans.ttf", 32); tf.set_variation_by_axes([500]) if False else None
    nf = font("Cormorant.ttf", 44, "SemiBold")
    for i, it in enumerate(g["items"], 1):
        name = it[0]
        while d.textlength(name, font=tf) > W - 200: name = name[:-2]
        if name != it[0]: name = name.rstrip() + "…"
        d.text((60, y - 6), f"0{i}", font=nf, fill=GOLD); d.text((130, y + 2), name, font=tf, fill=ink); y += 58
    # footer
    d.line([(60, H - 110), (W - 60, H - 110)], fill=GOLD, width=1)
    d.text((60, H - 70), "Japan Kitchen Notes", font=font("Cormorant.ttf", 40, "SemiBold"), fill=ink, anchor="lm")
    d.text((W - 60, H - 70), "See all five  →", font=font("DMSans.ttf", 30), fill=GOLD, anchor="rm")
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, f"pin-{IMG[g['slug']]}.jpg")
    im.save(p, quality=88)
    return p

if __name__ == "__main__":
    for s in json.load(open(sys.argv[1])):
        print(pin(s, sys.argv[2]))
