#!/usr/bin/env python3
"""Build designbold.ca from the content folder.

Run:  python3 build.py

Reads   content/site.json
        content/projects/<NN-slug>/project.json   (one folder per project, shown in folder order)
        content/collections/<NN-slug>/project.json (Technical drawing, Sketchbook, ...)
Writes  index.html and work/<slug>/index.html

Only uses the Python standard library, so it runs anywhere Python 3 is installed.
"""
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / 'content'
TEMPLATES = ROOT / 'templates'

# Archivo + Geist Mono are self-hosted in assets/fonts (no Google Fonts request).


def esc(s):
    return html.escape(str(s), quote=True)


def load_folder(kind):
    items = []
    base = CONTENT / kind
    if not base.exists():
        return items
    for folder in sorted(p for p in base.iterdir() if p.is_dir()):
        f = folder / 'project.json'
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding='utf-8'))
        if data.get('hidden'):
            continue
        data['_dir'] = folder.relative_to(ROOT).as_posix()
        data['_kind'] = kind
        items.append(data)
    return items


# ---------- shoreline band (the trace band with the orange contour) ----------

def band_edge(x, w, base, k, ph):
    t = x / w
    amp = 1 - 0.08 * k
    return (base + k * 13 + amp * (18 * math.sin(2 * math.pi * t * 1.1 + 2.2 + ph)
                                   + 9 * math.sin(2 * math.pi * t * 2.9 + 0.4 + ph * 1.7 - 0.08 * k)
                                   + 4 * math.sin(2 * math.pi * t * 6.1 + 1.1 + ph * 2.3 + 0.15 * k)))


def band_svg(ph, w=1360, h=260, base=58, cls='rband', fill='rgba(247,245,239,0.9)', extra_style=''):
    xs = range(0, w + 1, 10)
    area = f'M0 {h} ' + ' '.join(f'L{x} {band_edge(x, w, base, 0, ph):.1f}' for x in xs) + f' L{w} {h} Z'
    out = [f'<path d="{area}" fill="{fill}"></path>']
    for k in range(5):
        d = 'M' + ' L'.join(f'{x} {band_edge(x, w, base, k, ph):.1f}' for x in xs)
        if k == 0:
            out.append(f'<path d="{d}" fill="none" stroke="#B4532A" stroke-width="2.4" vector-effect="non-scaling-stroke" pathLength="1" class="rline"></path>')
        else:
            out.append(f'<path d="{d}" fill="none" stroke="#3A4A3C" stroke-width="0.8" opacity="{0.34 - k * 0.05:.2f}" vector-effect="non-scaling-stroke"></path>')
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true"{extra_style}>'
            + ''.join(out) + '</svg>')


# ---------- shared pieces ----------

def head(site, title, desc, root, image=None):
    og = f'<meta property="og:image" content="{esc(root + image)}">' if image else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{og}
<link rel="icon" href="{root}assets/img/site/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/css/fonts.css">
<link rel="stylesheet" href="{root}assets/css/site.css">
</head>
<body>
'''


def nav(root, home=False):
    h = '#' if home else f'{root}index.html#'
    return f'''<header class="nav m">
  <a class="tagbox" href="{root}index.html">BEN ORBACH</a>
  <nav class="tagbox"><a href="{h}work">WORK</a><a href="{h}about">ABOUT</a><a href="{h}resume">RESUME</a><a href="{h}contact">CONTACT</a></nav>
</header>'''


def footer(site, root):
    mails = ''.join(f'<div class="mail"><span class="m muted">{esc(lbl.upper())}</span><a href="mailto:{esc(addr)}">{esc(addr)}</a></div>'
                    for lbl, addr in site['emails'])
    links = ''.join(f'<a href="{esc(u)}">{esc(t.upper())}</a>' for t, u in site.get('links', []))
    return f'''<footer id="contact" class="footer">
  <div class="wrap">
    <span class="m accent">LET'S TALK</span>
    <div class="mails">{mails}</div>
    <div class="m footmeta"><span>{esc(site['phone'])}</span>{links}<span>{esc(site['location'].upper())}</span><a href="{root}{esc(site['portfolio_pdf'])}">PORTFOLIO PDF</a><span>© 2026 BEN ORBACH</span></div>
  </div>
</footer>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
'''


def card(p, i, root):
    href = f'{root}work/{p["slug"]}/index.html'
    hero = p['hero']
    return f'''<article class="proj">
  <a class="cardlink" href="{href}" aria-label="View {esc(p['title'])}"></a>
  <img class="zoom rimg" src="{root}{p['_dir']}/images/{esc(hero['src'])}" alt="{esc(hero['alt'])}" loading="lazy" style="object-position: {esc(hero.get('card_position', hero.get('position', '50% 50%')))}">
  {band_svg(0.9 + i * 1.7)}
  <span class="m rtag tagbox">{i + 1:02d} / {esc(p['tag'].upper())}</span>
  <div class="rtxt">
    <div class="ttl"><h3>{esc(p['title'])}</h3><p>{esc(p['subtitle'])}</p></div>
    <div class="sum"><p>{esc(p['summary'])}</p><span class="m muted">{esc(p['card_meta'].upper())}</span></div>
    <a href="{href}" class="btn">VIEW PROJECT →</a>
  </div>
</article>'''


def tile(c, root):
    href = f'{root}work/{c["slug"]}/index.html'
    hero = c['hero']
    return f'''<a class="tile rv" href="{href}">
  <span class="tileimg"><img src="{root}{c['_dir']}/images/{esc(hero['src'])}" alt="{esc(hero['alt'])}" loading="lazy" style="object-position: {esc(hero.get('position', '50% 50%'))}"></span>
  <span class="tiletxt"><b>{esc(c['title'])}</b><span>{esc(c['summary'])}</span><span class="m">VIEW →</span></span>
</a>'''


# ---------- pages ----------

def build_home(site, projects, collections):
    root = ''
    hero_svg = (TEMPLATES / 'hero.svg.html').read_text(encoding='utf-8').replace('{{ROOT}}', root)
    slides = ''.join(
        f'<image class="slide{" on" if i == 0 else ""}" href="{root}assets/img/site/{esc(src)}" x="0" y="0" width="1440" height="900" '
        f'preserveAspectRatio="xMidYMid slice" mask="url(#fwm)"><title>{esc(alt)}</title></image>'
        for i, (src, alt) in enumerate(site.get('hero_images', [['hero-island.jpg', '']])))
    hero_svg = hero_svg.replace('{{HERO_SLIDES}}', slides)
    about_svg = (TEMPLATES / 'about-contours.svg.html').read_text(encoding='utf-8')
    cards = '\n'.join(card(p, i, root) for i, p in enumerate(projects))
    tiles = '\n'.join(tile(c, root) for c in collections)
    tiles_block = f'<div class="tiles">{tiles}</div>' if collections else ''
    hl = ''.join(f'<span>{esc(x)}</span>' for x in site['resume_highlights'])
    page = head(site, site['title'], site['description'], root, 'assets/img/site/hero-island.jpg') + f'''
<main>
<section id="top" class="hero">
  {hero_svg}
  {nav(root, home=True)}
  <div class="herobox">
    <div>
      <h1>{esc(site['name'])}</h1>
      <p class="lede">{esc(site['tagline'])}</p>
    </div>
    <div class="row wrapgap">
      <button type="button" class="btn ghost" id="redraw">REDRAW CONTOURS</button>
      <a href="#work" class="m">SCROLL TO THE WORK ↓</a>
    </div>
  </div>
</section>

<section id="work" class="work wrap">
  <div class="rv sechead">
    <h2>Selected work</h2>
    <span class="m">{len(projects):02d} PROJECTS · {esc(site['years'])} · <a href="{esc(site['portfolio_pdf'])}">PORTFOLIO PDF ↓</a></span>
  </div>
{cards}
{tiles_block}
</section>

<section id="about" class="about">
  {about_svg}
  <div class="wrap aboutgrid">
    <div class="rv panel big">
      <span class="m accent">ABOUT</span>
      <p>{esc(site['about'])}</p>
    </div>
    <div id="resume" class="rv panel">
      <span class="m accent">RESUME</span>
      <div class="m list">{hl}</div>
      <a href="{esc(site['resume_pdf'])}" class="btn" download>DOWNLOAD RESUME ↓</a>
    </div>
  </div>
</section>
</main>
''' + footer(site, root)
    (ROOT / 'index.html').write_text(page, encoding='utf-8')


def figure_html(f, img_base):
    size = f.get('size', 'half')
    fit = f.get('fit', 'cover')
    ratio = f.get('ratio')
    style = f' style="aspect-ratio: {esc(ratio)}"' if ratio else ''
    pos = f' style="object-position: {esc(f["position"])}"' if f.get('position') else ''
    src = f'{img_base}{esc(f["src"])}'
    return (f'<figure class="fig {size} rv">'
            f'<a class="box {fit}" href="{src}"{style}><img src="{src}" alt="{esc(f["alt"])}" loading="lazy"{pos}></a>'
            f'<figcaption class="m">{esc(f.get("caption", "").upper())}</figcaption></figure>')


def build_page(site, p, idx, seq):
    root = '../../'
    img = f'{root}{p["_dir"]}/images/'
    hero = p['hero']
    facts = ''.join(f'<dt>{esc(a.upper())}</dt><dd>{esc(b)}</dd>' for a, b in p.get('facts', []))
    tag = p.get('tag', p.get('subtitle', ''))
    num = f'{idx + 1:02d} / ' if p['_kind'] == 'projects' else ''
    secs = []
    for s in p.get('sections', []):
        hd = f'<h2>{esc(s["heading"])}</h2>' if s.get('heading') else ''
        tx = f'<p>{esc(s["text"])}</p>' if s.get('text') else ''
        intro = f'<div class="sectxt rv">{hd}{tx}</div>' if (hd or tx) else ''
        figs = ''.join(figure_html(f, img) for f in s.get('figures', []))
        secs.append(f'<section class="psec wrap">{intro}<div class="grid">{figs}</div></section>')
    # next / previous
    nxt = seq[(seq.index(p) + 1) % len(seq)]
    nhero = nxt['hero']
    nextblock = f'''<section class="next wrap">
  <a class="nextcard" href="{root}work/{nxt['slug']}/index.html">
    <img src="{root}{nxt['_dir']}/images/{esc(nhero['src'])}" alt="" loading="lazy" style="object-position: {esc(nhero.get('position', '50% 50%'))}">
    {band_svg(2.3, base=96, cls='nband')}
    <span class="nexttxt"><span class="m">NEXT</span><b>{esc(nxt['title'])} →</b></span>
  </a>
  <a class="m back" href="{root}index.html#work">← ALL WORK</a>
</section>'''
    page = head(site, f'{p["title"]} | Ben Orbach', p.get('summary', ''), root, f'{p["_dir"]}/images/{hero["src"]}') + f'''
<main class="project">
<section class="phero">
  <img src="{img}{esc(hero['src'])}" alt="{esc(hero['alt'])}" style="object-position: {esc(hero.get('position', '50% 50%'))}">
  {band_svg(1.4, w=1440, h=420, base=96, cls='pband')}
  {nav(root)}
  <div class="pherotxt wrap">
    <span class="m tagbox">{num}{esc(tag.upper())}</span>
    <h1>{esc(p['title'])}</h1>
    <p class="lede">{esc(p.get('subtitle', ''))}</p>
  </div>
</section>
<section class="pintro wrap">
  <p class="rv">{esc(p.get('intro', ''))}</p>
  {f'<dl class="facts m rv">{facts}</dl>' if facts else ''}
</section>
{''.join(secs)}
{nextblock}
</main>
''' + footer(site, root)
    out = ROOT / 'work' / p['slug']
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(page, encoding='utf-8')


def main():
    site = json.loads((CONTENT / 'site.json').read_text(encoding='utf-8'))
    projects = load_folder('projects')
    collections = load_folder('collections')
    build_home(site, projects, collections)
    seq = projects + collections
    for i, p in enumerate(projects):
        build_page(site, p, i, seq)
    for i, c in enumerate(collections):
        build_page(site, c, i, seq)
    # remove pages for projects that were deleted from content/
    work = ROOT / 'work'
    keep = {p['slug'] for p in seq}
    if work.exists():
        for d in work.iterdir():
            if d.is_dir() and d.name not in keep:
                for f in d.iterdir():
                    f.unlink()
                d.rmdir()
    print(f'Built index.html and {len(seq)} pages: ' + ', '.join(p['slug'] for p in seq))


if __name__ == '__main__':
    main()
