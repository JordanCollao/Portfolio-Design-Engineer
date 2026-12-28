#!/usr/bin/env python3
"""Builds the minimal version of the portfolio into minimal/.

Project, lab and playlist content is read from index.html, case-*.html and lab-*.html,
so edit the copy there and run:  python3 tools/build-minimal.py
The home copy that only exists in this version (intro, experience, about) is below.
Design: minimal/style.css. Behaviour: minimal/app.js. Neither is generated.
"""
import datetime, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'minimal'
V = datetime.datetime.now().strftime('%Y%m%d%H%M')
EMAIL, WA = 'jmotionux@gmail.com', 'https://wa.me/51960280858'
IN = 'https://www.linkedin.com/in/jordancollao/'
SCOUT = 'https://iconscout.com/contributors/jlossst'
CV = '../assets/EN_CV_Jordan-Collao_2026-last.pdf'
EXT = 'target="_blank" rel="noopener"'

FILTERS = [('all', 'all'), ('web', 'web'), ('app', 'apps'), ('motion', 'motion'), ('system', 'systems'), ('ai', 'ai')]
# Commented out on the main site, but shown in this version
SHOW_HERE = ['case-tastemakers']
TAGS = {'case-tastemakers': 'ai', 'case-hidroroots': 'web', 'case-progresol': 'app', 'case-unacem360': 'web',
        'case-cantera': 'motion', 'case-vitamin': 'system motion', 'case-gawq': 'app motion', 'case-cometa': 'motion'}
VIDEOS = {'case-cantera': '../assets/cantera/lottie-product-selection.mp4', 'case-gawq': '../assets/gawq/pull-to-refresh.mp4'}

PITCH = [
    ('everyone', ['I design interfaces and <span class="keyed">the motion inside them</span>, so products feel clear, accessible and responsive to every action.',
                  "I'm a designer from Perú who animates for a living."]),
    ('recruiters', ['Designing <span class="keyed">since 2018</span> with teams in Perú, Chile and the US. Today I work at Grupo UNACEM and publish on IconScout.',
                    "I'm based in Lima and open to work, on site or remote."]),
    ('design leads', ['I take ideas from the first experiment to the frontend: prototypes in code, motion tokens and interaction states, then <span class="keyed">commits and pull requests</span> with the development team.',
                      'I use AI early, for research synthesis, ideation and concept validation, and I document components together with how they move.']),
]
XP = [
    # Taste Makers is also hidden on the main site
    ('Mar 2026 to now', 'Taste Makers', 'LLM Trainer and Visual Design Evaluator', 'I turn UI structures into structured prompts, and review AI-generated designs against reference material for model training.'),
    ('2023 to now', 'Grupo UNACEM', 'UI Designer Specialist, now Design Engineer', 'Interfaces and components within a design system, Lottie and Rive animations for feedback, and motion specs for developer handoff.'),
    ('2022 to 2023', 'Cencosud S.A.', 'Design System Designer, Product Designer', 'Foundations and component documentation for the design system in Santiago, Chile. I also led the design squad.'),
    ('2021 to 2022', 'Auna', 'UX Motion, Visual and UI Designer', 'Component interactions for React, Android and iOS, with motion tokens and specs for the Vitamin design system.'),
    ('2020 to now', 'IconScout', 'Motion and AI Visual Contributor', 'Lottie animations and icons published as Chocolab Studio.'),
    ('2020 to 2021', 'Cajalab', 'UI Designer, Motion Graphic Designer', 'UI and style guide, component documentation and interactive prototypes in Framer and ProtoPie.'),
    ('2018 to 2020', 'Ludik', 'Visual Designer, Motion Designer', 'Branding, motion graphics and game UI for totems and activations.'),
]
EDU = [('Motion Magic', 'Ultimate Rive Course · 2025'), ('LottieFiles', 'After Effects, Figma, Framer and Webflow · 2025'),
       ('Interaction Design Foundation', 'Human-Computer Interaction · 2022'), ('Coderhouse', 'UX/UI Design · 2018 to 2020'),
       ('Instituto Sise', 'Graphic Design · 2012 to 2017')]

ICONS = {
    'out': '<path d="M7 17 17 7M9 7h8v8"/>', 'left': '<path d="M20 12H4M10 6l-6 6 6 6"/>', 'right': '<path d="M4 12h16M14 6l6 6-6 6"/>', 'up': '<path d="M12 20V4M6 10l6-6 6 6"/>',
    'copy': '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M15 9V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h3"/>',
    'down': '<path d="M12 4v11M7 10.500l5 5 5-5M5 20h14"/>',
    'moon': '<path d="M20 14.500A8.500 8.500 0 0 1 9.500 4 8.500 8.500 0 1 0 20 14.500Z"/>',
    'sun': '<circle cx="12" cy="12" r="3.800"/><path d="M12 3v1.500M12 19.500V21M3 12h1.500M19.500 12H21M5.600 5.600l1.100 1.100M17.300 17.300l1.100 1.100M18.400 5.600l-1.100 1.100M6.700 17.300l-1.100 1.100"/>',
}
def icon(n, c=''): return f'<svg class="i {c}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[n]}</svg>'

def source(f):
    """A page without its HTML comments: whatever is hidden there stays hidden here, except the cards in SHOW_HERE."""
    keep = lambda m: m.group(1) if any('<a class="card' in m.group(1) and f'./{s}.html' in m.group(1) for s in SHOW_HERE) else ''
    return re.sub(r'<!--(.*?)-->', keep, f.read_text(), flags=re.S)

def one(p, s, d=''):
    m = re.search(p, s, re.S)
    return m.group(1).strip() if m else d

def fix(s):
    s = re.sub(r'(["\'(])\./(case|lab)-', r'\1../minimal/\2-', s)
    return re.sub(r'(?<!\.)\./assets/', '../assets/', s)

def webp_size(path):
    b = (ROOT / path).read_bytes()[:40]
    if b[12:16] == b'VP8X': return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    if b[12:16] == b'VP8L':
        n = int.from_bytes(b[21:25], 'little'); return (n & 0x3fff) + 1, (n >> 14 & 0x3fff) + 1
    return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff

VIDEO_SIZE = {'gawq': (1458, 1384), 'cantera': (564, 404)}

def sized(s):
    """Real width and height on case media, so the page does not jump while it loads."""
    s = re.sub(r'<img src="(\./assets/[^"]+\.webp)"', lambda m: m.group(0) + ' width="%d" height="%d"' % webp_size(m.group(1)), s)
    def video(m):
        size = VIDEO_SIZE.get(m.group(1))
        return m.group(0) + (' width="%d" height="%d"' % size if size else '')
    return re.sub(r'<video src="\./assets/([\w-]+)/[^"]+"', video, s)

def read_cards(html):
    out = []
    for cls, href, body in re.findall(r'<a class="card ([^"]*)" href="\./([\w-]+)\.html"[^>]*>(.*?)</a>', html, re.S):
        out.append(dict(slug=href, type=one(r'<div class="card-top"><span>(.*?)</span>', body), title=one(r'<h3>(.*?)</h3>', body),
                        text=one(r'<p>(.*?)</p>', body), img=fix(one(r'<img src="([^"]+)"', body)), meta=one(r'<span class="meta">(.*?)</span>', body)))
    return out

def card(c, eager=False):
    lab = c['slug'].startswith('lab')
    vid = f' data-video="{VIDEOS[c["slug"]]}"' if c['slug'] in VIDEOS else ''
    return f'''      <a class="card" href="../minimal/{c['slug']}.html" data-tags="{TAGS.get(c['slug'], 'lab')}"{vid}>
        <div class="shot"><img src="{c['img']}" alt="" width="1600" height="1000"{'' if eager else ' loading="lazy"'}></div>
        <h3>{c['title']}</h3>
{'' if lab else f'        <span class="meta">{c["meta"]}</span>' + chr(10)}      </a>'''

# Opening screen: first visit of the session, on the home only (not when arriving at a section)
SPLASH_FLAG = '''<script>(function () { try { var k = 'splash' + location.pathname.replace(/index\\.html|\\//g, ''); if (sessionStorage.getItem(k) || location.hash || matchMedia('(prefers-reduced-motion: reduce)').matches) return; sessionStorage.setItem(k, '1'); document.documentElement.dataset.splash = ''; } catch (e) {} })();</script>'''
SPLASH = '''<div class="splash" aria-hidden="true"><p>Jordan Collao<span>%s</span></p></div>'''

def page(title, desc, slug, nav, main, role=''):
    """role is set on the home only: it is what the opening screen says."""
    return f'''<!DOCTYPE html>
<html lang="en">
<!-- Generated by tools/build-minimal.py: edit the source pages or the script, not this file -->
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<link rel="canonical" href="https://jordancollao.vercel.app/{slug}">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="../assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<script>(function () {{ var t; try {{ t = localStorage.getItem('theme'); }} catch (e) {{}} document.documentElement.dataset.theme = t || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); }})();</script>
{SPLASH_FLAG if role else ''}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../minimal/style.css?v={V}">
<script src="../minimal/app.js?v={V}" defer></script>
</head>
<body>
{SPLASH % role if role else ''}
<a class="skip" href="#main">Skip to content</a>
<header class="side">
  <a class="brand" href="{'#main' if role else '../minimal/index.html'}">Jordan Collao</a>
  <nav class="index{'' if role else ' inner'}" aria-label="{'Sections' if role else 'Sections of this page'}">
{nav}
  </nav>
  <div class="dock">
    <a class="talk" href="{WA}" {EXT}>let's talk {icon('out')}</a>
    <button class="theme" type="button" aria-label="switch theme">{icon('moon', 'moon')}{icon('sun', 'sun')}<span class="tip" aria-hidden="true"></span></button>
  </div>
</header>
<main id="main">
{main}
</main>
<footer class="foot">
  <span><b>Jordan Collao</b><span>Lima, Perú · <span id="clock"></span></span></span>
  <span><span>updated {datetime.date.today().strftime('%b %Y').lower()}</span><a href="#main">back to top {icon('up')}</a></span>
</footer>
</body>
</html>
'''

def build_home(html):
    cards = read_cards(html)
    work = [c for c in cards if c['slug'].startswith('case')]
    labs = [c for c in cards if c['slug'].startswith('lab')]
    tracks = re.findall(r'data-file="([^"]+)"[^>]*><span class="n">[^<]*</span><span>([^<]+)</span>', html)
    nl = '\n'
    nav = nl.join(f'    <a href="#{s}">{s}</a>' for s in ['portfolio', 'lab', 'about', 'experience', 'contact'])
    tabs = nl.join(f'      <button type="button" role="tab" id="tab-{i}" aria-controls="pitch-{i}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">for {w}</button>' for i, (w, _) in enumerate(PITCH))
    pitch = nl.join(f'      <div role="tabpanel" id="pitch-{i}" aria-labelledby="tab-{i}"{" class=on" if i == 0 else ""}>{"".join(f"<p>{p}</p>" for p in ps)}</div>' for i, (_, ps) in enumerate(PITCH))
    main = f'''  <section class="intro" aria-label="Introduction">
    <img class="avatar" data-frame="img" data-size="76 × 76" src="../assets/jordan-avatar.webp" alt="Jordan Collao" width="76" height="76">
    <h1>Jordan Collao</h1>
    <p class="role">Design Engineer · Lima, Perú</p>
    <p class="avail">open to work, Lima and remote</p>
    <div class="who" role="tablist" aria-label="Who is reading">
{tabs}
    </div>
    <div class="pitch">
{pitch}
    </div>
    <ul class="links">
      <li><a data-frame="linkedin" href="{IN}" {EXT}>linkedin</a></li>
      <li><a data-frame="github" href="https://github.com/JordanCollao" {EXT}>github</a></li>
      <li><a data-frame="iconscout" href="{SCOUT}" {EXT}>iconscout</a></li>
      <li><a data-frame="cv" href="{CV}" {EXT}>cv</a></li>
      <li><a data-frame="whatsapp" href="{WA}" {EXT}>whatsapp</a></li>
      <li><button class="copy" type="button" data-frame="email" data-copy="{EMAIL}" aria-label="Copy email {EMAIL}"><span aria-live="polite">{EMAIL}</span>{icon('copy')}</button></li>
    </ul>
  </section>

  <section class="work" id="portfolio" aria-label="Portfolio">
    <div class="filters" role="group" aria-label="Filter projects">
{nl.join(f'      <button type="button" data-f="{f}" aria-pressed="{str(f == "all").lower()}">{l}</button>' for f, l in FILTERS)}
    </div>
    <div class="grid">
{nl.join(card(c, i < 2) for i, c in enumerate(work))}
    </div>
  </section>

  <section class="sec" aria-labelledby="scout">
    <div class="head"><h2 id="scout">Chocolab Studio on IconScout</h2><a class="link" href="{SCOUT}" {EXT}>browse the library {icon('out')}</a></div>
    <p class="sub"><b>4,540</b> Lottie animations and <b>15,780</b> icons, published as an Elite Contributor. These are ten of them.</p>
    <ul class="lotties" data-src="../assets/iconscout/reel-data.js">
{nl.join(f'      <li><div class="lottie" data-file="{f}" role="img" aria-label="{t}"></div></li>' for f, t in tracks)}
    </ul>
  </section>

  <section class="sec" id="lab">
    <div class="head"><h2>lab</h2><div class="arrows"><button type="button" data-go="-1" aria-label="Previous tools" aria-controls="lab-rail">{icon('left')}</button><button type="button" data-go="1" aria-label="More tools" aria-controls="lab-rail">{icon('right')}</button></div></div>
    <p class="sub">Small tools I build. The public ones run in your browser, with no sign-up.</p>
    <div class="rail" id="lab-rail">
{nl.join(card(c) for c in labs)}
    </div>
  </section>

  <section class="sec" id="about">
    <div class="head"><h2>about</h2></div>
    <div class="rows">
      <div><span class="k">summary</span><p>Senior UX/UI and Interaction Designer focused on digital products where motion supports usability: affordances, micro-interactions and system states that reduce friction.</p></div>
      <div><span class="k">focus</span><p>UX Motion&nbsp;· Interaction Design&nbsp;· Design Systems&nbsp;· Design Engineering&nbsp;· Lottie Expert</p></div>
      <div><span class="k">tools</span><p>Figma&nbsp;· After Effects&nbsp;· Rive&nbsp;· LottieFiles&nbsp;· Framer&nbsp;· ProtoPie&nbsp;· HTML and CSS</p></div>
      <div><span class="k">education</span><ul class="edu">{''.join(f'<li>{a}<span>{b}</span></li>' for a, b in EDU)}</ul></div>
      <div><span class="k">download</span><div><a class="dl" href="{CV}" {EXT}>cv · English{icon('down')}</a></div></div>
    </div>
  </section>

  <section class="sec" id="experience">
    <div class="head"><h2>experience</h2><a class="link" href="{IN}" {EXT}>full experience on linkedin {icon('out')}</a></div>
    <div class="rows">
{nl.join(f'      <div><span class="k">{w}</span><div><h3>{c}</h3><span class="r">{r}</span><p class="d">{d}</p></div></div>' for w, c, r, d in XP)}
    </div>
  </section>

  <section class="sec contact" id="contact">
    <div>
      <h2>Have a product that needs to move? Write to me.</h2>
      <ul class="ways">
        <li><a data-frame href="{WA}" {EXT}><span class="k">whatsapp</span><span>+51 960 280 858</span>{icon('out')}</a></li>
        <li><button data-frame type="button" data-copy="{EMAIL}" aria-label="Copy email {EMAIL}"><i class="k" style="font-style:normal">email</i><span aria-live="polite">{EMAIL}</span>{icon('copy')}</button></li>
        <li><a data-frame href="{IN}" {EXT}><span class="k">linkedin</span><span>/in/jordancollao</span>{icon('out')}</a></li>
      </ul>
    </div>
    <img src="../assets/jordan-portrait.webp" alt="Portrait of Jordan Collao" width="480" height="480" loading="lazy">
  </section>'''
    return page('Jordan Collao | Design Engineer', 'Jordan Collao is a Design Engineer from Perú. Interfaces and the motion inside them, so products feel clear, accessible and responsive.', '', nav, main, role='Design Engineer')

def media(s):
    s = re.sub(r'<div class="case-image-block">\s*<div class="case-image-placeholder has-image">\s*<img src="([^"]+)" alt="([^"]*)"[^>]*>.*?<span class="case-image-label">(.*?)</span>\s*</div>\s*</div>',
               r'<figure class="media"><button class="zoom" type="button" aria-label="Open image full size"><img src="\1" alt="\2" loading="lazy"></button><figcaption>\3</figcaption></figure>', s, flags=re.S)
    s = re.sub(r'<div class="case-video-block">\s*<div class="case-video-frame[^"]*">\s*<video src="([^"]+)"[^>]*></video>\s*</div>\s*<p class="case-video-caption">(.*?)</p>\s*</div>',
               r'<figure class="media"><video src="\1" controls muted playsinline preload="metadata" loop></video><figcaption>\2</figcaption></figure>', s, flags=re.S)
    return s.replace('case-section-gallery', 'pair').replace('video-wrapper', 'embed')

def build_inner(f):
    html, lab = source(f), f.stem.startswith('lab')
    hero = one(r'<section class="c-hero"(.*?)</section>', html)
    body = one(r'<section class="case-body">(.*?)</section>', html)
    parts, nav = [], [f'    <a class="back" href="../minimal/index.html#{"lab" if lab else "portfolio"}">{icon("left")}{"lab" if lab else "portfolio"}</a>']
    names = dict(re.findall(r'<li><a href="#([\w-]+)">(.*?)</a></li>', html))
    chunks = body.split('<div class="case-section" id="')[1:]
    for i, ch in enumerate(chunks):
        sid, inner = ch.split('">', 1)
        if i == len(chunks) - 1: inner = inner.rstrip()[:-len('</div>')]
        inner = inner.rstrip()
        assert inner.endswith('</div>'), (f.name, sid)
        inner = re.sub(r'<span class="case-section-label">.*?</span>\s*', '', inner[:-len('</div>')])
        inner = inner.rstrip() + '</div>' * (inner.count('<div') - inner.count('</div>'))  # tolerate an unclosed div in the source
        inner = sized(media(inner)).replace(' class="case-section-title"', '')
        assert 'class="case-' not in inner and inner.count('<div') == inner.count('</div>'), (f.name, sid)
        parts.append(f'  <section class="part" id="{sid}">\n        {inner.strip()}\n  </section>')
        nav.append(f'    <a href="#{sid}">{names.get(sid, sid)}</a>')
    state = one(r'<span class="state[^"]*">(.*?)</span>', hero)
    kind = one(r'<span class="eyebrow mono">.*?/ \d+ · (.*?)</span>', hero)
    live = ' class="live"' if 'class="state live"' in hero else ''
    if lab: state = state.split(' · ')[0]
    btns = ''.join(f'<a class="btn" href="{h}" {EXT}>{t.strip()} {icon("out")}</a>' for h, t in re.findall(r'<a class="pill[^"]*" href="(http[^"]+)"[^>]*>(.*?)<span', html[html.index('<main'):], re.S) if 'wa.me' not in h)
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', hero, re.S))
    img, alt = re.search(r'<img src="([^"]+)" alt="([^"]*)"', hero).groups()
    more = [dict(c) for c in read_cards(html)]
    main = f'''  <article class="case">
    <p class="kind"><span>{kind}</span><span{live}>{state}</span></p>
    <h1>{one(r'<h1[^>]*>(.*?)</h1>', hero)}</h1>
    <p class="lede">{one(r'<p class="lede">(.*?)</p>', hero)}</p>
    {f'<div class="cta">{btns}</div>' if btns else ''}
    <dl class="facts">{facts}</dl>
    <figure class="cover"><div class="shot"><img src="{img}" alt="{alt}" width="1600" height="1000"></div></figure>
{chr(10).join(parts)}
  </article>
  <section class="sec" aria-labelledby="more">
    <div class="head"><h2 id="more">more {'experiments' if lab else 'projects'}</h2><a class="link" href="../minimal/index.html#{'lab' if lab else 'portfolio'}">see all</a></div>
    <div class="{'rail' if lab else 'grid'}">
{chr(10).join(card(c) for c in more)}
    </div>
  </section>'''
    return page(one(r'<title>(.*?)</title>', html), one(r'<meta name="description" content="([^"]*)"', html), f.name, '\n'.join(nav), fix(main))

OUT.mkdir(exist_ok=True)
home = source(ROOT / 'index.html')
# Only the projects and tools shown on the home get a page; pages for hidden ones are removed
shown = [ROOT / f"{c['slug']}.html" for c in read_cards(home)]
for old in OUT.glob('*.html'):
    if old.name != 'index.html' and old.name not in {f.name for f in shown}: old.unlink()
(OUT / 'index.html').write_text(build_home(home))
for f in shown: (OUT / f.name).write_text(build_inner(f))
print(f'minimal/: home + {len(shown)} pages')
