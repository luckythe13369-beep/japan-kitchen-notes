#!/usr/bin/env python3
"""Static site builder for Japan Kitchen Notes. usage: python3 build.py OUTDIR"""
import sys, os, shutil, json, html, re
from urllib.parse import quote_plus
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import SITE, ARTICLE, RANKING, HOW_TO_CHOOSE
from genres import GENRES, KANJI, CONSIDER

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
B = SITE["base_url"]

def amazon_url(q):
    u = "https://www.amazon.com/s?k=" + quote_plus(q)
    if SITE["amazon_tag"]:
        u += "&tag=" + SITE["amazon_tag"]
    return u

# --- simple line icons (original), 64x64 viewBox, stroke = currentColor
IC = {
 "slicer": '<rect x="10" y="14" width="44" height="36" rx="6"/><path d="M16 30h32M20 36l6-6M28 36l6-6M36 36l6-6"/><path d="M54 24l6-4M54 40l6 4"/>',
 "cooker": '<rect x="10" y="22" width="44" height="30" rx="10"/><path d="M14 22c0-8 8-12 18-12s18 4 18 12"/><circle cx="32" cy="40" r="4"/><path d="M26 10h12"/>',
 "bento": '<rect x="18" y="8" width="28" height="48" rx="8"/><path d="M18 22h28M18 36h28M26 8V4h12v4"/>',
 "rack": '<rect x="8" y="6" width="30" height="52" rx="3"/><path d="M38 16h18v10H38M38 34h18v10H38"/><path d="M42 21h10M42 39h10"/>',
 "paddle": '<ellipse cx="32" cy="20" rx="12" ry="14"/><path d="M28 33l-2 19h12l-2-19"/><path d="M22 56h20"/>',
 "bag": '<path d="M14 22h36l-4 32H18z"/><path d="M24 22c0-8 4-12 8-12s8 4 8 12"/><path d="M20 34h24M21 42h22"/>',
 "pan": '<rect x="6" y="20" width="32" height="24" rx="3"/><path d="M38 32h20"/><path d="M12 28c4-2 8 2 12 0s8 2 10 0M12 36c4-2 8 2 12 0s8 2 10 0"/>',
 "chopsticks": '<path d="M14 58L44 6M22 58L50 8"/><path d="M40 40c4 4 10 4 14 0"/>',
 "dripper": '<path d="M14 14h36L38 38H26z"/><path d="M10 14h44M24 44h16v4H24zM18 52h28"/>',
 "peeler": '<path d="M20 58l8-26"/><rect x="18" y="10" width="28" height="22" rx="6"/><path d="M24 20h16"/>',
 "torch": '<rect x="22" y="28" width="18" height="30" rx="4"/><path d="M26 28v-8h14l8-6"/><path d="M52 10c3 2 3 6 0 8"/>',
 "bowl": '<path d="M8 26h48c0 16-10 26-24 26S8 42 8 26z"/><path d="M20 36h2M30 40h2M40 36h2"/>',
 "jar": '<rect x="16" y="18" width="32" height="38" rx="8"/><rect x="14" y="8" width="36" height="10" rx="3"/>',
 "broom": '<path d="M40 6L28 34"/><path d="M18 34h20l6 22H12z"/><path d="M20 44l-2 10M28 44v10M36 44l2 10"/>',
 "roller": '<rect x="10" y="10" width="40" height="18" rx="9"/><path d="M50 19h6v14H32v24"/>',
 "sponge": '<rect x="10" y="20" width="44" height="26" rx="5"/><path d="M10 30h44"/><circle cx="22" cy="38" r="2"/><circle cx="34" cy="40" r="2"/><circle cx="44" cy="37" r="2"/>',
 "teapot": '<path d="M14 30c0-8 8-12 18-12s18 4 18 12v10c0 8-8 14-18 14S14 48 14 40z"/><path d="M50 32l8-6M14 34c-6 0-8 6-4 10"/><path d="M22 18c0-8 20-8 20 0"/><circle cx="32" cy="10" r="2"/>',
 "toaster": '<rect x="8" y="20" width="48" height="32" rx="8"/><rect x="16" y="28" width="26" height="16" rx="3"/><circle cx="48" cy="34" r="3"/><path d="M14 52v4M50 52v4"/>',
 "mug": '<path d="M12 18h32v30c0 4-4 8-8 8H20c-4 0-8-4-8-8z"/><path d="M44 26h6c4 0 6 3 6 7s-2 7-6 7h-6"/>',
 "bottle": '<rect x="18" y="22" width="28" height="36" rx="6"/><path d="M26 22v-8h12v8M24 14h16"/><path d="M24 36h16"/>',
 "knife": '<path d="M6 40L44 12c6-2 10 2 8 8L20 44z"/><path d="M20 44l-6 10 8 2 6-10"/>',
}
def icon(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[name]}</svg>'

SEAL = '''<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="3" y="3" width="58" height="58" rx="7" fill="#B5352A"/><rect x="8" y="8" width="48" height="48" rx="4" fill="none" stroke="#F5F1E8" stroke-width="1.6" opacity=".85"/><text x="32" y="30" text-anchor="middle" font-family="'Shippori Mincho',serif" font-size="19" font-weight="700" fill="#F5F1E8">台</text><text x="32" y="51" text-anchor="middle" font-family="'Shippori Mincho',serif" font-size="19" font-weight="700" fill="#F5F1E8">所</text></svg>'''
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=DM+Sans:wght@400;500;600&family=Shippori+Mincho:wght@500;700&display=swap">'
CHECKED = "December 2026"

def page(path, title, desc, body, extra_head="", depth=0, og=None, ogtype="website"):
    root = "../" * depth
    canon = B + "/" + path
    t = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="Japan Kitchen Notes">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og or (B + "/assets/og.png")}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@JPKitchenNotes">
<link rel="icon" href="{root}assets/icon.png">
{FONTS}
<meta name="theme-color" content="#1F1E1B">
<link rel="stylesheet" href="{root}assets/style.css">
{extra_head}
</head>
<body>
<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="{root}./">{SEAL}<span>Japan Kitchen Notes</span></a>
    <nav><a href="{root}#top5">Top 5 Rankings</a><a href="{root}about/">About</a><a href="{SITE["x"]}" rel="me">X</a><a class="nav-pin" href="https://www.pinterest.com/jpkitchennotes_jp/" rel="me">Pinterest</a></nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="fbrand">{SEAL}<span>Japan Kitchen Notes · The Art of Japanese Everyday Living</span></p>
    <p class="disc">Some links on this site go to Amazon. Japan Kitchen Notes may earn a commission from qualifying purchases made through them, at no extra cost to you. <a href="{root}disclosure/">Disclosure</a></p>
    <p><a href="{root}about/">About</a> · <a href="{root}privacy/">Privacy Policy</a> · <a href="{root}disclosure/">Affiliate Disclosure</a> · <a href="{SITE["x"]}">@JPKitchenNotes</a></p>
    <p class="small">© 2026 Japan Kitchen Notes. Illustrations are original or AI-generated and labeled. Product names are trademarks of their owners.</p>
  </div>
</footer>
</body>
</html>
'''
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(t)

def article():
    a = ARTICLE
    byid = {it["id"]: it for it in a["items"]}
    rows = [(i, byid[r[0]], r) for i, r in enumerate(RANKING, 1)]
    quick = "".join(f'<tr><td class="rk">{i}</td><td><a href="#{it["id"]}">{html.escape(it["name"])}</a></td><td><span class="badge">{html.escape(r[1])}</span></td></tr>' for i, it, r in rows)
    choose = "".join(f'<li><strong>{html.escape(t)}.</strong> {html.escape(d)}</li>' for t, d in HOW_TO_CHOOSE)
    cards = []
    for i, it, r in rows:
        cards.append(f'''
<section class="item" id="{it["id"]}">
  <div class="item-head">
    <div class="num">{i:02d}</div>
    <div class="art">{icon(it["icon"])}</div>
    <div>
      <p class="kicker"><span class="badge">{html.escape(r[1])}</span></p>
      <h2>{html.escape(it["name"])}</h2>
      <p class="brandline">{html.escape(it["kicker"])} · Brand: {html.escape(it["brand"])}</p>
    </div>
  </div>
  <h3>What it is</h3><p>{html.escape(it["what"])}</p>
  <h3>Why Japanese homes use it</h3><p>{html.escape(it["why"])}</p>
  <h3>Best for</h3><p>{html.escape(it["who"])}</p>
  <div class="know"><strong>Good to know:</strong> {html.escape(r[6])}</div>
  <p class="buy"><a class="btn amz" href="{amazon_url(it["search"])}" rel="sponsored nofollow noopener" target="_blank" data-item="{it["id"]}">Check price on Amazon</a></p>
</section>''')
    final = "".join(f'''<tr><td class="rk">{i}</td><td><a href="#{it["id"]}"><strong>{html.escape(it["name"])}</strong></a><br><span class="badge">{html.escape(r[1])}</span></td><td>{html.escape(r[2])}</td><td>{html.escape(r[3])}</td><td>{html.escape(r[4])}</td><td>{html.escape(r[5])}</td><td><a class="btn amz sm" href="{amazon_url(it["search"])}" rel="sponsored nofollow noopener" target="_blank">Amazon</a></td></tr>''' for i, it, r in rows)
    faq = "".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(ans)}</p></details>' for q, ans in a["faq"])
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": a["title"], "description": a["description"],
             "dateModified": a["updated"], "datePublished": a["updated"],
             "image": B + "/assets/og.png",
             "author": {"@type": "Organization", "name": SITE["name"], "url": B + "/"},
             "publisher": {"@type": "Organization", "name": SITE["name"]}},
            {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i, "name": it["name"], "url": f'{B}/{a["slug"]}/#{it["id"]}'}
                for i, it, r in rows]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]},
        ]}
    body = f'''
<article class="wrap narrow post">
  <p class="eyebrow">Japanese Kitchen Tools · Ranking</p>
  <h1>{html.escape(a["title"])}</h1>
  <p class="meta">Updated {a["updated"]} · By Japan Kitchen Notes, based in Japan</p>
  <p class="adnote">This post contains affiliate links. <a href="../disclosure/">Learn more</a>.</p>
  {hero_img("storage", a["title"], "../")}
  {"".join(f"<p class='lead'>{p}</p>" if j == 0 else f"<p>{p}</p>" for j, p in enumerate(a["intro"]))}
  <div class="toc"><p>Quick picks</p><table class="quick">{quick}</table></div>
  <section class="choose"><h2>How to choose Japanese kitchen gadgets</h2><ul>{choose}</ul></section>
  {"".join(cards)}
  <section class="ranking" id="ranking"><h2>Final ranking: Japanese kitchen gadgets compared</h2>
  <p class="small-note">Editorial ranking by Japan Kitchen Notes for US home cooks, based on everyday usefulness, how well each tool fits a non-Japanese kitchen, and ease of use. Not a sales ranking.</p>
  <div class="tablewrap"><table class="rank"><thead><tr><th>#</th><th>Product</th><th>Best for</th><th>Japan-ness</th><th>Ease of use</th><th>Why buy it</th><th></th></tr></thead><tbody>{final}</tbody></table></div></section>
  <section class="outro"><h2>The short version</h2>{"".join(f"<p>{p}</p>" for p in a["outro"])}</section>
  <section class="faq"><h2>FAQ</h2>{faq}</section>
</article>'''
    page(a["slug"] + "/", a["seo_title"], a["description"], body,
         extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>', depth=1, ogtype="article")

def home():
    a = ARTICLE
    byid = {it["id"]: it for it in a["items"]}
    preview = "".join(f'<a class="mini" href="{a["slug"]}/#{r[0]}"><b class="mrk">#{i}</b>{icon(byid[r[0]]["icon"])}<span>{html.escape(byid[r[0]]["name"])}</span></a>' for i, r in enumerate(RANKING, 1))
    body = f'''
<section class="hero">
  <div class="wrap">
    <p class="eyebrow light">From Japanese homes</p>
    <h1>Small kitchens.<br>Clever tools.</h1>
    <p class="sub">{html.escape(SITE["tagline"])} Written from Japan, for curious cooks everywhere.</p>
    <a class="btn big" href="{a["slug"]}/">Read: 10 Japanese kitchen gadgets</a>
  </div>
</section>
<section class="wrap">
  <h2 class="sec">Ranking: 10 best Japanese kitchen gadgets</h2>
  <div class="grid">{preview}</div>
</section>
<section class="wrap two">
  <div class="panel">
    <h2>Why Japanese kitchens?</h2>
    <p>Japanese apartments pack a full kitchen into a tiny footprint. Over decades that produced a whole culture of compact tools, vertical storage and small daily habits that make cooking easier in any home.</p>
    <p>This site collects them: what Japanese households actually use, how it works, and whether it is worth getting outside Japan.</p>
  </div>
  <div class="panel">
    <h2>Coming next</h2>
    <ul class="plain">
      <li>Japanese fridge organization: the vertical storage method</li>
      <li>Osoji: Japan's year-end deep clean, and the tools for it</li>
      <li>Bento basics for busy weekdays</li>
      <li>100-yen shop finds that are worth it</li>
    </ul>
    <p><a href="{SITE["x"]}">Follow @JPKitchenNotes on X</a> for new posts.</p>
  </div>
</section>'''
    page("", "Japan Kitchen Notes | Japanese Kitchen Gadgets, Storage Ideas and Home Habits", SITE["tagline"] + " Guides to the tools Japanese homes rely on.", body)

def simple(path, title, desc, inner):
    page(path, f"{title} | Japan Kitchen Notes", desc, f'<article class="wrap narrow post"><h1>{title}</h1>{inner}</article>', depth=1)

def legal():
    simple("about/", "About", "About Japan Kitchen Notes, a site about Japanese kitchen tools and storage ideas, written from Japan.", f'''
<p class="lead">Japan Kitchen Notes is a small, independent guide to the art of Japanese everyday living: the kitchen tools, quiet storage, crafted gifts and skincare that make Japanese homes work.</p>
<p>It is run by a person living in Japan who noticed that the things locals take for granted, like rice paddles that stand up, racks that stick to the fridge, and long cooking chopsticks, often surprise people abroad.</p>
<h2>How we choose</h2><p>Each collection has five picks. We look for items that are widely used or easy to find in Japan, available from Amazon.com, and genuinely useful day to day. Every pick lists who it suits and one honest thing to consider before buying, and we flag differences for US homes such as voltage and sizing.</p><p>Our guides explain what a tool does, why it is popular in Japan and who it suits. We describe products based on how they are commonly used in Japan and on manufacturer information. When we have personally used something, we say so; we never invent reviews or test results.</p>
<p>Find us on X at <a href="{SITE["x"]}">@JPKitchenNotes</a>, where we post short videos and tips. You can also reach us there by direct message.</p>''')
    simple("disclosure/", "Affiliate Disclosure", "How Japan Kitchen Notes earns money.", '''
<p>Japan Kitchen Notes is reader-supported. Some links on this site go to Amazon and other retailers. If you buy something through one of those links, we may earn a small commission at no extra cost to you.</p>
<p>Japan Kitchen Notes is applying to the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com. Once approved: As an Amazon Associate I earn from qualifying purchases.</p>
<p>Commissions never change what we recommend. We do not accept payment for placement, and we do not publish fake reviews or star ratings.</p>
<p>Prices and availability change often, so we do not list prices on this site. Check the retailer for current details.</p>''')
    simple("privacy/", "Privacy Policy", "Privacy policy for Japan Kitchen Notes.", '''
<p>Last updated: December 11, 2026</p>
<h2>What we collect</h2>
<p>This site does not ask you to create an account and does not collect your name, email address or payment details. It has no comment forms and no newsletter sign-up at this time.</p>
<p>The site is hosted on GitHub Pages. GitHub may log technical information such as your IP address for security and operations. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>.</p>
<h2>Cookies and third parties</h2>
<p>We do not set our own cookies. When you click a link to Amazon or another retailer, that site may set cookies to track the referral and your purchases, under its own privacy policy. See <a href="https://www.amazon.com/privacy">Amazon's Privacy Notice</a>.</p>
<h2>Analytics</h2>
<p>We may add privacy-friendly analytics in the future. If we do, this page will be updated.</p>
<h2>Contact</h2>
<p>Questions about privacy? Message us on X at <a href="https://x.com/JPKitchenNotes">@JPKitchenNotes</a>.</p>''')

def extras():
    urls = ["", ARTICLE["slug"] + "/"] + [g["slug"] + "/" for g in GENRES] + ["about/", "disclosure/", "privacy/"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f'  <url><loc>{B}/{u}</loc><lastmod>{ARTICLE["updated"]}</lastmod></url>\n' for u in urls) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {B}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    shutil.copytree(os.path.join(HERE, "assets"), os.path.join(OUT, "assets"), dirs_exist_ok=True)
    page("_404/", "Not found | Japan Kitchen Notes", "Page not found.", '<article class="wrap narrow post"><h1>Page not found</h1><p><a href="/japan-kitchen-notes/">Back to home</a></p></article>', depth=0)
    t = open(os.path.join(OUT, "_404", "index.html")).read().replace('href="assets/', 'href="/japan-kitchen-notes/assets/').replace('href="./"', 'href="/japan-kitchen-notes/"')
    t = re.sub(r'href="(about|privacy|disclosure|japanese-kitchen-gadgets)/', r'href="/japan-kitchen-notes/\1/', t)
    open(os.path.join(OUT, "404.html"), "w").write(t); shutil.rmtree(os.path.join(OUT, "_404"))


IMG = {"japanese-kitchen-knives": "knives", "japanese-rice-cookers": "rice", "japanese-kitchen-storage": "storage",
       "japanese-bento-boxes": "bento", "japanese-kitchen-gadgets-prep": "prep", "japanese-cleaning-tools": "cleaning",
       "japanese-luxury-kitchen-gifts": "luxury", "japanese-luxury-skincare": "skincare"}

def hero_img(name, alt, root):
    return f'<figure class="hero-img"><img src="{root}assets/img/{name}.jpg" alt="{html.escape(alt)}" width="800" height="450" data-pin-media="{B}/assets/pins/pin-{name}.jpg" data-pin-description="{html.escape(alt)}"><figcaption>AI-generated illustration. Not the exact products listed.</figcaption></figure>'

def share_bar(url, text, pin_img):
    q = quote_plus
    return (f'<div class="share"><span>Share</span>'
            f'<a class="sh pin" href="https://www.pinterest.com/pin/create/button/?url={q(url)}&media={q(pin_img)}&description={q(text)}" target="_blank" rel="noopener">Save to Pinterest</a>'
            f'<a class="sh x" href="https://x.com/intent/post?text={q(text)}&url={q(url)}&via=JPKitchenNotes" target="_blank" rel="noopener">Post on X</a></div>')

FOLLOW = f'''<section class="follow"><div><p class="eyebrow">Daily notes from Japan</p><h2>One small Japanese kitchen idea a day</h2><p>Storage tricks, rice habits and the tools Japanese homes actually use, posted on X. Short, useful, no spam.</p></div><a class="btn" href="https://x.com/intent/follow?screen_name=JPKitchenNotes" target="_blank" rel="noopener">Follow @JPKitchenNotes</a></section>'''

AUTHOR = f'<section class="author">{SEAL}<div><h2>A note from Japan</h2><p>Japan Kitchen Notes is curated by a writer who lives in Japan. Picks are based on research into what is popular here, availability for US shoppers, reputation and features. We do not claim to have personally tested every item, and we never invent reviews or star ratings. Please check the retailer listing for current details before you buy.</p></div></section>'

def genre_page(g):
    items = g["items"]
    quick = "".join(f'<tr><td class="rk">{i}</td><td><a href="#p{i}">{html.escape(it[0])}</a></td><td><span class="badge">{html.escape(it[2])}</span></td></tr>' for i, it in enumerate(items, 1))
    cards = "".join(f'''
<section class="item" id="p{i}">
  <div class="item-head">
    <div class="num">{i:02d}</div>
    <div class="art">{icon(it[7])}</div>
    <div><p class="kicker"><span class="badge">{html.escape(it[2])}</span></p><h2>{html.escape(it[0])}</h2><p class="brandline">Brand: {html.escape(it[1])}</p></div>
  </div>
  <p>{html.escape(it[3])}</p>
  <p class="bf"><strong>Best for:</strong> {html.escape(it[4])}</p>
  <p class="consider"><strong>Consider:</strong> {html.escape(CONSIDER[it[0]])}</p>
  <p class="buy"><a class="btn amz" href="{amazon_url(it[6])}" rel="sponsored nofollow noopener" target="_blank">Check price on Amazon</a></p>
</section>''' for i, it in enumerate(items, 1))
    final = "".join(f'<tr><td class="rk">{i}</td><td><strong>{html.escape(it[0])}</strong><br><span class="badge">{html.escape(it[2])}</span></td><td>{html.escape(it[4])}</td><td>{html.escape(it[5])}</td><td><a class="btn amz sm" href="{amazon_url(it[6])}" rel="sponsored nofollow noopener" target="_blank">Amazon</a></td></tr>' for i, it in enumerate(items, 1))
    others = "".join(f'<a class="mini pic" href="../{o["slug"]}/"><img src="../assets/img/{IMG[o["slug"]]}.jpg" alt="" loading="lazy"><span>Top 5 {html.escape(o["short"])}</span></a>' for o in GENRES if o is not g)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": g["title"], "dateModified": ARTICLE["updated"], "datePublished": ARTICLE["updated"], "image": f'{B}/assets/img/{IMG[g["slug"]]}.jpg', "description": g["intro"], "mainEntityOfPage": f'{B}/{g["slug"]}/',
         "author": {"@type": "Organization", "name": SITE["name"], "url": B + "/"}, "publisher": {"@type": "Organization", "name": SITE["name"], "logo": {"@type": "ImageObject", "url": B + "/assets/icon.png"}}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": B + "/"}, {"@type": "ListItem", "position": 2, "name": g["short"], "item": f'{B}/{g["slug"]}/'}]},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": it[0], "url": f'{B}/{g["slug"]}/#p{i}'} for i, it in enumerate(items, 1)]}]}
    body = f'''
<article class="wrap narrow post">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> › <a href="../#top5">Japan's Top 5</a> › <span>{html.escape(g["short"])}</span></nav>
  <p class="eyebrow">Japan's Top 5 · {html.escape(g["group"])}</p>
  <h1>{html.escape(g["title"])}</h1>
  <p class="meta">Last checked {CHECKED} · Curated in Japan by Japan Kitchen Notes</p>
  <p class="adnote">This post contains affiliate links. <a href="../disclosure/">Learn more</a>.</p>
  {hero_img(IMG[g["slug"]], g["title"], "../")}
  <p class="lead">{html.escape(g["intro"])}</p>
  {share_bar(f'{B}/{g["slug"]}/', g["title"], f'{B}/assets/pins/pin-{IMG[g["slug"]]}.jpg')}
  <div class="criteria"><h2>How we chose</h2><ul><li>Widely used or easy to find in Japanese homes and stores</li><li>Available to ship from Amazon.com</li><li>Clear everyday benefit, with honest trade-offs noted</li><li>US-friendly: we flag voltage, sizing and care differences</li></ul></div>
  <div class="toc"><p>The Top 5 at a glance</p><table class="quick">{quick}</table></div>
  {cards}
  <section class="ranking" id="ranking"><h2>Final ranking: {html.escape(g["short"])}</h2>
  <div class="tablewrap"><table class="rank"><thead><tr><th>#</th><th>Product</th><th>Best for</th><th>Why buy it</th><th></th></tr></thead><tbody>{final}</tbody></table></div>
  <p class="small-note">Editorial picks by Japan Kitchen Notes, based on what is popular and widely used in Japan and available on Amazon.com. Not a sales ranking. No product was sent to us for free.</p></section>
  <div class="know"><strong>Good to know:</strong> {html.escape(g["tip"])}</div>
  {share_bar(f'{B}/{g["slug"]}/', g["title"], f'{B}/assets/pins/pin-{IMG[g["slug"]]}.jpg')}
  {AUTHOR}
  {FOLLOW}
  <section class="more"><h2>More Japan's Top 5</h2><div class="grid">{others}</div></section>
</article>'''
    page(g["slug"] + "/", g["title"] + " | Japan Kitchen Notes", g["intro"][:155], body, og=f'{B}/assets/img/{IMG[g["slug"]]}.jpg',
         extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>', depth=1, ogtype="article")

def home2():
    groups = {}
    for g in GENRES: groups.setdefault(g["group"], []).append(g)
    label = {"Kitchen": ("Kitchen", "台所", "Knives, rice, bento and everyday prep tools."),
             "Home": ("Home & Storage", "暮らし", "Small-space storage and the cleaning tools Japanese homes swear by."),
             "Luxury": ("Luxury & Gifts", "贈物", "Crafted pieces and J-beauty worth giving, or keeping.")}
    secs = ""
    for k in ["Kitchen", "Home", "Luxury"]:
        cards = "".join(f'''<a class="gcard" href="{g["slug"]}/"><img class="gimg" src="assets/img/{IMG[g["slug"]]}.jpg" alt="" loading="lazy" width="800" height="450"><div class="gbody"><p class="gk"><span class="jp">{KANJI[g["slug"]]}</span> Japan's Top 5</p><h3>{html.escape(g["short"])}</h3><ol>{"".join(f"<li>{html.escape(it[0])}</li>" for it in g["items"][:3])}</ol><span class="more-l">See all five →</span></div></a>''' for g in groups[k])
        t, jp, sub = label[k]
        secs += f'<section class="wrap"><h2 class="sec"><span class="jp">{jp}</span>{t}</h2><p class="sec-sub">{sub}</p><div class="ggrid">{cards}</div></section>'
    body = f'''
<section class="hero">
  <div class="kanji" aria-hidden="true">日々の道具</div>
  <div class="wrap">
    <p class="eyebrow light">The Art of Japanese Everyday Living</p>
    <h1>A little more <em>Japan</em><br>in everyday life.</h1>
    <p class="sub">Five Japanese favorites per collection, chosen in Japan: kitchen tools, quiet storage, crafted gifts and J-beauty. No endless scrolling.</p>
    <a class="btn big" href="#top5">Explore the collections</a>
  </div>
</section>
<section class="wrap"><div class="promise">
  <div><b>Curated in Japan</b><span>Picked from what Japanese homes really use</span></div>
  <div><b>Honest notes</b><span>Every pick lists a trade-off. No fake reviews</span></div>
  <div><b>US-friendly</b><span>Voltage, sizing and care differences flagged</span></div>
</div></section>
<div id="top5"></div>
{secs}
<section class="wrap two">
  <div class="panel">
    <h2>The big list</h2>
    <p>Prefer everything in one place? Read <a href="{ARTICLE["slug"]}/">10 Best Japanese Kitchen Gadgets for Small Kitchens</a>, with a full comparison table.</p>
  </div>
  <div class="panel">
    <h2>How we choose</h2>
    <p>We live in Japan and pick items that are popular here and easy to buy on Amazon.com. We note the downsides too, and we never invent reviews, test results or star ratings. <a href="about/">More about us</a>.</p>
  </div>
</section>
<div class="wrap">{FOLLOW}</div>'''
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": SITE["name"], "url": B + "/"},
        {"@type": "Organization", "name": SITE["name"], "url": B + "/", "logo": B + "/assets/icon.png", "sameAs": [SITE["x"], "https://www.pinterest.com/jpkitchennotes_jp/"]}]}
    page("", "Japan Kitchen Notes | The Art of Japanese Everyday Living: Japan's Top 5 Picks", "Japan's Top 5 kitchen tools, storage ideas, crafted gifts and J-beauty, curated in Japan for shoppers in the US and worldwide.", body,
         extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>')

os.makedirs(OUT, exist_ok=True)
home2(); article(); legal()
for g in GENRES: genre_page(g)
extras()
print("built", OUT)
