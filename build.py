#!/usr/bin/env python3
"""Build Pointy Face: content/*.html (front-matter, ---, body) -> docs/ (served by GitHub Pages).
Same content format as the sister sites. Photos: write [[img:<unsplash id>|alt text]] on its own line.
Shop links: {{amazon:search terms|Label}} or {{awin:<advertiser id>|<url>|Label}} – never raw links.
Guides dated in the future are held back until a build on/after that date (GitHub Action rebuilds daily)."""
import datetime, html, json, re, shutil, sys, urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).parent; CONTENT = ROOT / "content"; OUT = ROOT / "docs"
# ---- Brand config ----
BRAND = "Pointy Face"; DOMAIN = "pointyface.co.uk"
DOMAIN_LIVE = True       # pointyface.co.uk bought 22 Dec 2026 (Cloudflare, DNS only); writes docs/CNAME
TAGLINE = "Coats, collars and gifts for whippets, greyhounds and their people"
AMAZON_TAG = "pointynose-21"   # created 22 Dec 2026 on the shared Associates account
AWIN_PUBLISHER = "3120264"
GOATCOUNTER = "pointyface"; INSTAGRAM = ""; PINTEREST = ""; PIN_VERIFY = ""; BING_VERIFY = "60B8C9F50EE4570F7852DD110FA2BD3E"   # fill in when each account exists
# ----------------------
BASE = "" if DOMAIN_LIVE else "/pointy-face"
SITE = f"https://{DOMAIN}" if DOMAIN_LIVE else "https://walkthedinosaur.github.io/pointy-face"
LOGO = (ROOT / "static/logo.svg").read_text()
esc = html.escape
BORDERED = {"1549137942-36b74e670f12"}   # photos with a white frame: zoom past it
def photo(i, w=1200): return (f"https://images.unsplash.com/photo-{i}?fm=jpg&amp;q=75&amp;w={w}&amp;h={w*2//3}&amp;auto=format&amp;fit=crop&amp;crop=focalpoint&amp;fp-x=.52&amp;fp-y=.45&amp;fp-z=1.5" if i in BORDERED else f"https://images.unsplash.com/photo-{i}?fm=jpg&amp;q=75&amp;w={w}&amp;auto=format&amp;fit=crop")
def shop(url, label, ev): return f'<a href="{url}" rel="sponsored nofollow noopener" target="_blank" data-goatcounter-click="{ev}">{esc(label.strip())}</a>'
def parse(p):
    slug = "home" if p == CONTENT / "index.html" else p.stem
    raw = p.read_text()
    raw = re.sub(r"\{\{amazon:([^|}]+)\|([^}]+)\}\}", lambda m: shop(f"https://www.amazon.co.uk/s?k={urllib.parse.quote_plus(m[1].strip())}&amp;tag={AMAZON_TAG}", m[2], f"amazon-{slug}"), raw)
    raw = re.sub(r"\{\{awin:(\d+)\|([^|}]+)\|([^}]+)\}\}", lambda m: shop(f"https://www.awin1.com/cread.php?awinmid={m[1]}&amp;awinaffid={AWIN_PUBLISHER}&amp;ued={urllib.parse.quote(m[2].strip(), safe='')}", m[3], f"awin-{m[1]}-{slug}"), raw)
    raw = re.sub(r"\[\[img:([\w-]+)\|([^\]]+)\]\]", lambda m: f'<img class="section-img" src="{photo(m[1])}" alt="{esc(m[2])}" loading="lazy" width="1200" height="675">', raw)
    raw = raw.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    head, body = raw.split("\n---\n", 1)
    g = {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in head.strip().splitlines())}
    rel = p.relative_to(CONTENT); g.update(body=body, url="/" + str(rel).replace("index.html", ""), out=OUT / rel)
    return g
def jsonld(g):
    org = {"@type": "Organization", "name": BRAND, "url": SITE + "/", "logo": SITE + "/logo.svg"}
    if g["kind"] == "guide":
        d = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"], "datePublished": g["date"],
             "dateModified": g.get("updated", g["date"]), "image": [html.unescape(photo(g["hero"]))], "author": org, "publisher": org, "mainEntityOfPage": SITE + g["url"]}
    elif g["kind"] == "home": d = {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/"}
    else: return ""
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'
def page(g, inner):
    t = g["title"] if g["kind"] == "home" else g.get("seo_title", g["title"]); t = t if g["kind"] == "home" or len(t) > 46 else f"{t} | {BRAND}"
    social = "".join(f'<a href="{u}" rel="me">{n}</a>' for n, u in (("Instagram", INSTAGRAM), ("Pinterest", PINTEREST)) if u)
    out = f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t)}</title><meta name="description" content="{esc(g['description'])}">
{f'<meta name="p:domain_verify" content="{PIN_VERIFY}">' if PIN_VERIFY else ''}{f'<meta name="msvalidate.01" content="{BING_VERIFY}">' if BING_VERIFY else ''}<link rel="canonical" href="{SITE}{g['url']}">
<meta property="og:title" content="{esc(g['title'])}"><meta property="og:description" content="{esc(g['description'])}"><meta property="og:type" content="{'article' if g['kind']=='guide' else 'website'}"><meta property="og:url" content="{SITE}{g['url']}"><meta property="og:image" content="{photo(g.get('hero','1639117839026-3c58d7877fd6'))}">
{jsonld(g)}<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&amp;family=Figtree:wght@400;600;700&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="/style.css"></head>
<body><header class="site-header"><div class="wrap"><a class="brand" href="/">{LOGO}<span>{BRAND}</span></a><nav class="nav" aria-label="Main"><a href="/#guides">Guides</a><a href="/guides/whippet-greyhound-coat-size-guide-uk.html">Size guide</a><a href="/guides/whippet-greyhound-mugs-cushions-gifts-uk.html">Gifts</a><a href="/about.html">About</a></nav></div></header>
<main>{inner}</main>
<footer class="site-footer"><div class="wrap"><div>© {datetime.date.today().year} {BRAND}. {TAGLINE}.<br>As an Amazon Associate we earn from qualifying purchases.</div><nav aria-label="Footer"><a href="/disclosure.html">How we make money</a><a href="/editorial-policy.html">Editorial policy</a><a href="/privacy.html">Privacy</a>{social}</nav></div></footer>
{f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>' if GOATCOUNTER else ''}</body></html>"""
    return re.sub(r'(href|src)="/(?!/)', rf'\1="{BASE}/', out)
def render(g, guides):
    if g["kind"] == "guide":
        rest = sorted((o for o in guides if o is not g), key=lambda o: o["label"] != g["label"])[:3]
        rel = "".join(f'<li><a href="{o["url"]}"><img src="{photo(o["hero"],300)}" alt="" loading="lazy" width="300" height="200"><span>{esc(o["title"])}</span></a></li>' for o in rest)
        return f"""<article><header class="guide-head"><div class="wrap"><div><h1>{esc(g['title'])}</h1><p>{esc(g['description'])}</p><p class="disclosure"><strong>Ad</strong> – this guide contains affiliate links. If you buy through them we may earn a small commission, at no extra cost to you. <a href="/disclosure.html">How we make money</a>.</p></div><img src="{photo(g['hero'])}" alt="{esc(g['hero_alt'])}" width="1200" height="900"></div></header>
<div class="guide-body">{g['body']}<section class="related"><h2>Read next</h2><ul>{rel}</ul></section></div></article>"""
    if g["kind"] == "home":
        labels = list(dict.fromkeys(o["label"] for o in guides))
        chips = '<button class="chip on" data-f="">All guides</button>' + "".join(f'<button class="chip" data-f="{l}">{l}</button>' for l in labels)
        cards = "".join(f'<a class="card" href="{o["url"]}" data-label="{o["label"]}"><img src="{photo(o["hero"],700)}" alt="" loading="lazy" width="700" height="467"><div><small>{o["label"]}</small><h3>{esc(o["title"])}</h3><p>{esc(o["description"])}</p></div></a>' for o in guides)
        return g["body"].replace("<!--GUIDES-->", f"""<section class="wrap" id="guides"><h2 class="sec">All the guides</h2><div class="chips" role="group" aria-label="Filter guides">{chips}</div><div class="grid">{cards}</div></section>
<script>document.querySelectorAll('.chip').forEach(function(b){{b.onclick=function(){{var f=b.dataset.f;document.querySelectorAll('.chip').forEach(function(x){{x.classList.toggle('on',x===b)}});document.querySelectorAll('.card').forEach(function(c){{c.style.display=!f||c.dataset.label===f?'':'none'}})}}}})</script>""")
    extra = ""
    if g["kind"] == "links": extra = '<ul class="linklist">' + "".join(f'<li><a href="{o["url"]}?utm_source=social&amp;utm_medium=bio">{esc(o["title"])}</a></li>' for o in guides[:12]) + "</ul>"
    return f'<article class="narrow"><h1>{esc(g["title"])}</h1>{g["body"]}{extra}</article>'
def main():
    shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(ROOT / "static", OUT)
    today = datetime.datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    items = [g for g in map(parse, sorted(CONTENT.rglob("*.html"))) if g.get("date", "") <= today]
    guides = sorted((g for g in items if g["kind"] == "guide"), key=lambda g: (g["date"], -int(g.get("order", 99))), reverse=True)
    for g in items:
        g["out"].parent.mkdir(parents=True, exist_ok=True); g["out"].write_text(page(g, render(g, guides)))
    if DOMAIN_LIVE: (OUT / "CNAME").write_text(DOMAIN + "\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{g['url']}</loc>" + (f"<lastmod>{g.get('updated', g['date'])}</lastmod>" if g.get("date") else "") + "</url>\n" for g in items) + "</urlset>\n")
    print(f"Built {len(items)} pages ({len(guides)} guides)"); check()
def check():
    """Fails the build on broken internal links, untagged shop links, missing disclosures, repeated lead photos or sister-brand names."""
    bad = []; heroes = {}
    for p in sorted((CONTENT / "guides").glob("*.html")):
        m = re.search(r"^hero: *(\S+)", p.read_text(), re.M)
        if m and m[1] in heroes: bad.append(f"{p.name}: lead photo already used by {heroes[m[1]]}; pick another with tools/photos.py")
        elif m: heroes[m[1]] = p.name
    for p in OUT.rglob("*.html"):
        t = p.read_text(); r = p.relative_to(OUT)
        if re.search(r"\{\{|\[\[img", t): bad.append(f"{r}: unreplaced shortcode")
        if re.search(r"rented\s*nest|saddle (&amp;|and) sundry|loop (&amp;|and) fader|ledgerly", t, re.I): bad.append(f"{r}: sister brand name")
        for u in re.findall(r'(?:href|src)="(/[^/"][^"]*|/)"', t):
            f = OUT / re.split(r"[?#]", u[len(BASE):])[0].lstrip("/"); f = f / "index.html" if f.is_dir() else f
            if not f.exists(): bad.append(f"{r}: broken link {u}")
        shops = [a for a in re.findall(r"<a\b[^>]*>", t) if "amazon.co.uk" in a or "awin1.com" in a]
        for a in shops:
            if "sponsored" not in a or ("amazon.co.uk" in a and f"tag={AMAZON_TAG}" not in a): bad.append(f"{r}: bad shop link {a[:90]}")
        if r.parts[0] == "guides" and (not shops or "<strong>Ad</strong>" not in t): bad.append(f"{r}: guide needs a shop link and Ad label")
    for b in bad: print("FAIL", b)
    print("checks OK" if not bad else f"{len(bad)} FAIL"); sys.exit(bool(bad))
if __name__ == "__main__": main()
