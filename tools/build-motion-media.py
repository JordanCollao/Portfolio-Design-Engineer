#!/usr/bin/env python3
"""Media for motion/: cuts the reel, the loops for phones and the strip of frames under every clip.

Run after changing a clip or the cuts below (needs ffmpeg and the folder originals/):  python3 tools/build-motion-media.py
Writes into assets/motion/: reel-tall.mp4, its first frame, loop-*, and strip-* and poster-* per clip.
"""
import concurrent.futures as cf, json, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
A, OUT = ROOT / 'assets', ROOT / 'assets/motion'
SRC = ROOT / 'originals'  # not in the repo: links to the full-size videos, so the reel stays sharp
# (file, start, seconds, x and y of the crop from 0 to 1)
TALL = [
    ('symbol', 1.0, 1.5, .5, .5), ('symbol', 3.0, 2.2, .5, .5), ('launch-tall', 5.0, 1.0, .5, .5), ('process-tall', 14.6, 1.3, .5, .5),
    ('ticlea', 14.2, 1.2, .5, .5), ('identity', 0.6, 2.4, .5, .5), ('launch-tall', 9.4, 1.8, .5, .12), ('process-tall', 35.0, 1.4, .5, .5),
    ('ticlea', 26.2, 1.0, .5, .5), ('symbol', 5.2, 2.3, .5, .5), ('launch-tall', 27.2, 1.5, .5, .5),
]
# Loops for the first screen on phones: width at 720 high, part of the frame to keep from the top, and the cuts (file, start, seconds, speed)
LOOPS = {
    'symbol': (576, 1, [('symbol', 3.0, 5.2, 1)]),
    # Dark launch film and light product film take turns. Whole scenes at their own speed: in as they start, out before they fade
    'launch': (1280, 1, [
        ('launch-wide', 4.65, 2.5, 1), ('process-wide', 16.45, 4.05, 1),   # Mira tu roll > the analysis, up to 100%
        ('launch-wide', 8.8, 3.25, 1), ('process-wide', 34.45, 2.3, 1),    # Tu BJJ, claro > the score
        ('launch-wide', 12.5, 3.2, 1), ('process-wide', 42.2, 2.5, 1),     # Mira cada momento > the control
        ('launch-wide', 19.5, 1.55, 1), ('process-wide', 37.0, 2.15, 1)]), # Tus numeros > the same chart in light
    # Clouds and phone, map, route, ride. Cropped above the captions, and it stops before the closing ad
    'ticlea': (720, .865, [('ticlea', 1.2, 2.5, 1.4), ('ticlea', 4.45, 1.4, 1.2), ('ticlea', 13.75, 2.2, 1.6), ('ticlea', 17.45, 1.9, 1.4), ('ticlea', 21.0, 3.6, 2)]),
}
# clip: frames in its strip
CLIPS = {'motion/rolllab-launch': 12, 'motion/rolllab-how': 12, 'motion/gawq-logo': 12, 'gawq/splash-screen': 8,
         'gawq/pull-to-refresh': 8, 'motion/ticlea': 12}

TAGS = ['-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']

def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def probe(f):
    o = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', f]))
    return o['streams'][0]['width'], o['streams'][0]['height'], float(o['format']['duration'])

def reel(name, cuts, w, h, tmp, ex):
    def cut(job):
        i, (f, start, secs, x, y) = job
        ff('-ss', start, '-i', SRC / f'{f}.mp4', '-vf', f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y},fps=30,setsar=1,format=yuv420p',
           '-an', '-frames:v', round(secs * 30), *TAGS, '-c:v', 'libx264', '-crf', 14, '-preset', 'veryfast', tmp / f'{name}{i:02}.mp4')
    list(ex.map(cut, enumerate(cuts)))
    (tmp / f'{name}.txt').write_text(''.join(f"file '{tmp}/{name}{i:02}.mp4'\n" for i in range(len(cuts))))
    out = OUT / f'reel-{name}.mp4'
    ff('-f', 'concat', '-safe', 0, '-i', tmp / f'{name}.txt', '-c:v', 'libx264', '-crf', 24, '-preset', 'medium', '-g', 30, '-pix_fmt', 'yuv420p', *TAGS, '-movflags', '+faststart', out)
    ff('-i', out, '-frames:v', 1, '-c:v', 'libwebp', '-q:v', 80, OUT / f'reel-{name}.webp')
    return name, round(probe(out)[2], 1), f'{out.stat().st_size / 1e6:.1f} MB'

def loop(name, w, keep, cuts):
    out, inputs, parts = OUT / f'loop-{name}.mp4', [], []
    for i, (f, start, secs, speed) in enumerate(cuts):
        inputs += ['-ss', start, '-t', secs, '-i', SRC / f'{f}.mp4']
        parts.append(f'[{i}:v]setpts=(PTS-STARTPTS)/{speed},fps=30,crop=iw*{keep}:ih*{keep}:(iw-ow)/2:0,scale={w}:720:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,crop={w}:720,setsar=1,format=yuv420p[v{i}];')
    ff(*inputs, '-filter_complex', ''.join(parts) + ''.join(f'[v{i}]' for i in range(len(cuts))) + f'concat=n={len(cuts)}[v]', '-map', '[v]', '-an',
       '-c:v', 'libx264', '-crf', 25, '-preset', 'medium', *TAGS, '-movflags', '+faststart', out)
    return out.name, round(probe(out)[2], 1), f'{out.stat().st_size / 1e6:.1f} MB'

def clip(c, n):
    src, short = A / f'{c}.mp4', c.split('/')[-1]
    w, h, d = probe(src)
    tw = 240 if w > h * 1.3 else 160 if w > h * .8 else 90
    th = round(tw * h / w / 2) * 2
    ff('-i', src, '-vf', f'fps={n}/{d:.4f}:round=up,scale={tw}:{th},tile={n}x1', '-frames:v', 1, '-c:v', 'libwebp', '-q:v', 72, OUT / f'strip-{short}.webp')
    ff('-ss', d * .4, '-i', src, '-frames:v', 1, '-vf', 'scale=min(iw\\,1280):-2', '-c:v', 'libwebp', '-q:v', 78, OUT / f'poster-{short}.webp')
    return c, w, h, round(d, 2), f'strip {tw * n}x{th}'

with tempfile.TemporaryDirectory() as t, cf.ThreadPoolExecutor(4) as ex, cf.ThreadPoolExecutor(3) as outer:
    t = pathlib.Path(t)
    jobs = [(reel, 'tall', TALL, 960, 1200, t, ex)] + [(loop, n, *a) for n, a in LOOPS.items()] + [(clip, c, n) for c, n in CLIPS.items()]
    only = sys.argv[1:]  # e.g. "tall" or "symbol": builds just those
    for j in [outer.submit(*j) for j in jobs if not only or any(o in j[1] for o in only)]: print(*j.result())
