#!/usr/bin/env python3
"""Writes motion/index.html, the page with the motion work only.

Run after editing the list below:  python3 tools/build-motion.py  (needs ffprobe)
The media comes from tools/build-motion-media.py. Styles and script: motion/motion.css and motion/motion.js.
"""
import pathlib, re, subprocess, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = time.strftime('%Y%m%d%H%M')
EMAIL, WA = 'jmotionux@gmail.com', 'https://wa.me/51960280858'
IN = re.search(r'https://[a-z.]*linkedin\.com/in/[^"]+', (ROOT / 'index.html').read_text())[0]
SCOUT = re.search(r'https://iconscout\.com/contributors/[^"]+', (ROOT / 'index.html').read_text())[0]
EXT = 'target="_blank" rel="noopener"'

# bg and ink: the colours of the videos, so each project fills the screen edge to edge.
# rows: clips that share a line. fit: clips taller than the screen shrink to it. A clip is (file, caption, has sound); film is a video on YouTube with its cover
WORK = [
    dict(id='roll-lab', name='Roll Lab', meta='Motion Graphics · 2026 · Perú', bg='#151517', ink='#fff',
         text='An app that turns the video of a jiu-jitsu roll into a report. A launch film, and the product step by step.',
         rows=[[('motion/rolllab-launch', 'launch film', True)], [('motion/rolllab-how', 'how it works', True)]]),
    dict(id='ticlea', name='Ticlea', meta='Motion Graphics · 2020 to 2022 · Perú', bg='#e9f1ff', ink='#2f3170', side=True,
         text='A video that explains an app for planning bike routes in Lima. Storyboard and animation are mine.',
         rows=[[('motion/ticlea', 'full video', True)]]),
    dict(id='cometa', name='Cometa', meta='Motion Graphics · 2023 · México', bg='#e3ddfb', ink='#1d1f24', case='case-cometa',
         text='The presentation video of a platform that connects schools and parents: storyboard, illustration, animation and final composition.',
         film=('L2ZuBntUEeg', 'motion/cometa-2')),
    dict(id='gawq', name='Gawq', meta='Interaction Design · 2022 · USA', bg='#f2f7fa', ink='#1d1f24', case='case-gawq', fit=True,
         text='One motion language for a news app, from the logo to pull to refresh.',
         rows=[[('motion/gawq-logo', 'logo', False)], [('gawq/splash-screen', 'splash screen', False)], [('gawq/pull-to-refresh', 'pull to refresh', False)]]),
]

def probe(f):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height:format=duration', '-of', 'default=nw=1:nk=1', ROOT / 'assets' / f'{f}.mp4'], text=True).split()
    return int(o[0]), int(o[1]), round(float(o[2]), 2)

def size(img):
    return subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0:s=x', ROOT / 'assets/motion' / img], text=True).strip().split('x')[:2]

def clip(name, f, title, sound):
    w, h, d = probe(f); n = f.split('/')[-1]; sw, sh = size(f'strip-{n}.webp'); what = f'{name}, {title}'
    return f'''      <figure class="clip" style="--r:{w / h:.4f}">
        <button class="screen" type="button" aria-label="Pause {what}"><video src="../assets/{f}.mp4" poster="../assets/motion/poster-{n}.webp" width="{w}" height="{h}" muted loop playsinline preload="none"></video></button>
        <div class="strip"><img src="../assets/motion/strip-{n}.webp" alt="" width="{sw}" height="{sh}" loading="lazy"><b></b><input type="range" min="0" max="{d}" step="0.01" value="0" aria-label="Scrub through {what}"></div>
        <figcaption><span>{title}</span>{f'<button class="sound" type="button" aria-label="Sound of {what}" aria-pressed="false">sound on</button>' if sound else ''}</figcaption>
      </figure>'''

def project(p):
    nl = '\n'
    link = f' <a href="../minimal/{p["case"]}.html">read the case</a>' if p.get('case') else ''
    if 'film' in p:
        yt, still = p['film']
        body = f'''    <div class="film"><button class="screen" type="button" data-yt="{yt}" aria-label="Play the {p['name']} video"><img src="../assets/{still}.webp" alt="" width="1280" height="720" loading="lazy"><i></i></button></div>'''
    else:
        body = nl.join(f'    <div class="row">{nl}{nl.join(clip(p["name"], *c) for c in r)}{nl}    </div>' for r in p['rows'])
    return f'''  <section class="work{' side' if p.get('side') else ' fit' if p.get('fit') else ''}" id="{p['id']}" aria-labelledby="t-{p['id']}" style="--bg:{p['bg']};--ink:{p['ink']}">
    <div class="head"><h2 id="t-{p['id']}">{p['name']}</h2><div><p>{p['text']}{link}</p><p class="meta">{p['meta']}</p></div></div>
{body}
  </section>'''

PHOTO = '<img class="photo" src="../assets/jordan-portrait.webp" alt="Jordan Collao" width="480" height="480">'
CONTACT = '<a class="cta" href="#contact">contact me</a>'
def icon(d): return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
# Two first screens, one per width: a tall reel beside the text, and on phones the role in large type over three loops.
# A video whose <source> does not match the width is never downloaded
WIDE, PHONE = '(min-width: 641px)', '(max-width: 640px)'
def video(f, media, cls=''): return f'<video{cls} muted loop playsinline preload="auto"><source src="../assets/motion/{f}.mp4" type="video/mp4" media="{media}"></video>'
loops = ''.join(video(f'loop-{n}', PHONE, f' class="{n}"') for n in ['launch', 'symbol', 'ticlea'])
hero = f'''<div class="hero wide">
      <div class="who">{PHOTO}<div><h1>Jordan Collao</h1><p>Motion Designer</p><p class="dim">Lima, Perú</p>{CONTACT}</div></div>
      <button class="reel" type="button" aria-label="Pause the reel">{video('reel-tall', WIDE)}</button>
    </div>
    <div class="hero phone">
      <div class="top"><h1><span>Motion</span> <span>Designer</span></h1>{PHOTO}</div>
      <div class="who"><div><p>Jordan Collao</p><p class="dim">Lima, Perú</p></div>{CONTACT}</div>
      <button class="reel" type="button" aria-label="Pause the reel">{loops}</button>
    </div>
    <a class="down" href="#roll-lab" aria-label="Go to the projects"><span>{icon('M12 4v16M5 13l7 7 7-7')}</span></a>'''

# Lottie: the file, and the tint the section takes while it plays. The names come from the home page
NAMES = dict(re.findall(r'data-file="([^"]+)"[^>]*><span class="n">[^<]*</span><span>([^<]+)</span>', (ROOT / 'index.html').read_text()))
LOTTIE = [('v1-startup-default-01', '#d3f1ec'), ('natural-05', '#def3d6'), ('v1-medical-add-06', '#d9e7f5'), ('ecommerce-check-06', '#d3f1ec'), ('v1-technology-dollar-01', '#dfe8ea'),
          ('productivity-check-01', '#e2e6fb'), ('education-add-01', '#d3f1ec'), ('v2-security-default-13', '#d9e7f5'), ('v1-technology-check-07', '#dfe8ea'), ('icon-search-05', '#eef6f5')]
html = f'''<!DOCTYPE html>
<html lang="en">
<!-- Generated by tools/build-motion.py: edit the script, not this file -->
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Jordan Collao | Motion Designer</title>
<meta name="description" content="Motion work by Jordan Collao: motion graphics, UX motion and Lottie.">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#000000">
<link rel="canonical" href="https://jordancollao.vercel.app/motion/">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="../assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<script>(function () {{ try {{ if (sessionStorage.getItem('splash-motion') || location.hash || matchMedia('(prefers-reduced-motion: reduce)').matches) return; sessionStorage.setItem('splash-motion', '1'); document.documentElement.dataset.splash = ''; }} catch (e) {{}} }})();</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../motion/motion.css?v={V}">
<script src="../motion/motion.js?v={V}" defer></script>
</head>
<body>
<div class="splash" aria-hidden="true"><i></i><i></i><p><span>Motion</span><span>Designer</span></p></div>
<a class="skip" href="#roll-lab">Skip to the projects</a>
<header class="bar"><a class="me" href="#top"><img src="../assets/jordan-avatar.webp" alt="" width="200" height="200">Jordan Collao</a>{CONTACT}</header>
<main>
  <section id="top" aria-label="Introduction">
    {hero}
  </section>

{(chr(10) * 2).join(project(p) for p in WORK)}

  <section class="lottie" id="lottie" aria-labelledby="t-lottie" style="--tint:{LOTTIE[0][1]}" data-src="../assets/iconscout/reel-data.js">
    <div class="txt">
      <div><h2 id="t-lottie">Lottie</h2><p>4,540 animations published on IconScout as Chocolab Studio. These are ten of them. <a href="{SCOUT}" {EXT}>browse the library</a></p></div>
      <div><h3>{NAMES[LOTTIE[0][0]]}</h3>
        <div class="controls" role="group" aria-label="Carousel">
          <button type="button" data-step="-1" aria-label="Previous animation">{icon('M20 12H4M11 5l-7 7 7 7')}</button>
          <button type="button" data-toggle aria-label="Pause the animation">{icon('M9 5v14M15 5v14')}{icon('M8 5l11 7-11 7z')}</button>
          <button type="button" data-step="1" aria-label="Next animation">{icon('M4 12h16M13 5l7 7-7 7')}</button>
        </div></div>
    </div>
    <div class="big"></div>
    <div class="thumbs" role="group" aria-label="Animations">
{chr(10).join(f'      <button type="button" data-file="{f}" data-tint="{c}" aria-label="{NAMES[f]}"><i></i></button>' for f, c in LOTTIE)}
    </div>
  </section>

  <section class="work end" id="contact" aria-labelledby="t-contact" style="--bg:#000;--ink:#fff">
    <h2 id="t-contact">Have something that needs to move?</h2>
    <ul>
      <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li><a href="{WA}" {EXT}>whatsapp</a></li>
      <li><a href="{IN}" {EXT}>linkedin</a></li>
      <li><a href="{SCOUT}" {EXT}>iconscout</a></li>
    </ul>
  </section>
</main>
</body>
</html>
'''
(ROOT / 'motion').mkdir(exist_ok=True)
(ROOT / 'motion/index.html').write_text(html)
print(f'motion/: {len(WORK)} projects, {len(LOTTIE)} Lotties')
