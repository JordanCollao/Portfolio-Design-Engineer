/* Reel and clips play while visible. The frames under a clip scrub it. */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clock = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

  // One player: a video, its range input and its playhead. paused = the visitor stopped it
  function player(video, range, head, screen) {
    const name = screen.getAttribute('aria-label').replace('Pause ', '');
    const end = +range.max;
    let paused = reduce, seen = false, dragging = false, want = null;
    const label = () => { screen.setAttribute('aria-label', (paused ? 'Play ' : 'Pause ') + name); screen.classList.toggle('paused', paused); };
    const draw = t => { head.style.left = t / end * 100 + '%'; range.value = t; range.setAttribute('aria-valuetext', clock(t)); };
    const run = () => { if (seen && !paused && !dragging) video.play().catch(() => {}); else video.pause(); };
    const loop = () => { if (!video.paused) { draw(video.currentTime); requestAnimationFrame(loop); } };
    // Seeks wait for the previous one, so a fast drag never piles up
    const seek = t => {
      draw(t);
      if (video.readyState < 1) { want = t; video.preload = 'auto'; video.load(); return; }
      if (video.seeking) { want = t; return; }
      video.currentTime = Math.min(t, video.duration - .04);
    };
    video.addEventListener('seeked', () => { if (want !== null) { const t = want; want = null; seek(t); } });
    video.addEventListener('loadedmetadata', () => { if (want !== null) { const t = want; want = null; seek(t); } run(); });
    video.addEventListener('play', () => requestAnimationFrame(loop));
    range.addEventListener('pointerdown', () => { dragging = true; run(); });
    addEventListener('pointerup', () => { if (dragging) { dragging = false; run(); } });
    addEventListener('pointercancel', () => { if (dragging) { dragging = false; run(); } });
    range.addEventListener('input', () => seek(+range.value));
    screen.addEventListener('click', () => { paused = !paused; label(); run(); });
    new IntersectionObserver(es => es.forEach(e => { seen = e.isIntersecting; run(); }), { threshold: .35 }).observe(video);
    label(); draw(0);
    return { seek, play() { paused = false; label(); run(); } };
  }

  // REEL: starts over when the splash opens
  const bar = $('.bar'), root = document.documentElement;
  $$('.reel').forEach(reel => {
    const films = $$('video', reel);
    let stopped = reduce, inView = false;
    const roll = () => films.forEach(f => { if (inView && !stopped) f.play().catch(() => {}); else f.pause(); });
    const say = () => { reel.setAttribute('aria-label', (stopped ? 'Play' : 'Pause') + ' the reel'); reel.classList.toggle('paused', stopped); };
    reel.addEventListener('click', () => { stopped = !stopped; say(); roll(); });
    new IntersectionObserver(es => { inView = es.at(-1).isIntersecting; roll(); }).observe(reel);
    // When the other first screen takes over, its videos were skipped at load: ask for them now
    matchMedia('(max-width: 640px)').addEventListener('change', () => { films.forEach(f => f.load()); roll(); });
    if ('splash' in root.dataset) $('.splash').addEventListener('animationstart', e => { if (e.animationName === 'up') films.forEach(f => { f.currentTime = 0; }); });
    say();
  });
  // It takes over from the contact button of the first screen, until the contact section. The arrow leaves on the first scroll
  const ctas = $$('.hero .cta'), end = $('#contact'), down = $('.down');
  const place = () => {
    const cta = ctas.find(c => c.offsetParent);
    bar.classList.toggle('on', cta.getBoundingClientRect().bottom < 0 && end.getBoundingClientRect().top > innerHeight * .5);
    down.classList.toggle('gone', scrollY > 60);
  };
  addEventListener('scroll', place, { passive: true }); addEventListener('resize', place); place();

  // CLIPS: one sound at a time
  const mutes = [];
  $$('.clip').forEach(c => {
    const v = $('video', c), sound = $('.sound', c);
    const clip = player(v, $('.strip input', c), $('.strip b', c), $('.screen', c));
    if (!sound) return;
    const set = on => { v.muted = !on; sound.setAttribute('aria-pressed', String(on)); sound.textContent = on ? 'sound off' : 'sound on'; };
    mutes.push(() => set(false));
    sound.addEventListener('click', () => { const on = v.muted; mutes.forEach(m => m()); set(on); if (on) clip.play(); });
  });

  // YOUTUBE: nothing loads from there until the visitor asks for the video
  $$('[data-yt]').forEach(b => b.addEventListener('click', () => {
    const f = document.createElement('iframe');
    f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.yt}?autoplay=1&rel=0`;
    f.title = b.getAttribute('aria-label').replace('Play ', ''); f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
    b.replaceWith(f); f.focus();
  }));

  // LOTTIE: one at a time. When it ends a round, the next one comes in from the right. The player loads when the section is near
  const box = $('#lottie'), big = $('.big', box), row = $('.thumbs', box), thumbs = $$('button', row), title = $('h3', box), toggle = $('[data-toggle]', box);
  const cells = thumbs.map(t => { const d = document.createElement('div'); d.setAttribute('role', 'img'); d.setAttribute('aria-label', t.getAttribute('aria-label')); big.append(d); return d; });
  const anims = [];
  let at = -1, still = reduce, inView = false, ready = false;
  const make = (el, i) => lottie.loadAnimation({ container: el, renderer: 'svg', loop: true, autoplay: false, animationData: JSON.parse(JSON.stringify(window.REEL_DATA[thumbs[i].dataset.file])) });
  const run = () => anims.forEach((a, i) => { if (i === at && inView && !still) a.play(); else a.pause(); });
  const say = () => { toggle.setAttribute('aria-label', (still ? 'Play' : 'Pause') + ' the animation'); toggle.classList.toggle('off', still); };
  function go(i) {
    if (!ready) return;
    i = (i + thumbs.length) % thumbs.length;
    if (i === at) return;
    cells.forEach((c, k) => { c.classList.toggle('off', k === at); c.classList.toggle('on', k === i); });
    if (at >= 0) { thumbs[at].removeAttribute('aria-current'); thumbs[at].style.removeProperty('--done'); }
    at = i;
    if (!anims[i]) {
      const a = anims[i] = make(cells[i], i);
      a.addEventListener('enterFrame', () => { if (at === i) thumbs[i].style.setProperty('--done', a.currentFrame / a.totalFrames); });
      a.addEventListener('loopComplete', () => { if (at === i) go(i + 1); });
    }
    anims[i].goToAndStop(reduce ? 120 : 0, true);
    thumbs[i].setAttribute('aria-current', 'true');
    row.scrollTo({ left: thumbs[i].offsetLeft - (row.clientWidth - thumbs[i].offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' });
    title.textContent = thumbs[i].getAttribute('aria-label');
    box.style.setProperty('--tint', thumbs[i].dataset.tint);
    run();
  }
  thumbs.forEach((t, i) => t.addEventListener('click', () => go(i)));
  $$('[data-step]', box).forEach(b => b.addEventListener('click', () => go(at + +b.dataset.step)));
  toggle.addEventListener('click', () => { still = !still; say(); run(); });
  // A sideways swipe on the large one changes it too
  let from = null;
  big.addEventListener('pointerdown', e => { from = e.clientX; });
  addEventListener('pointerup', e => { if (from !== null && Math.abs(e.clientX - from) > 40) go(at + (e.clientX < from ? 1 : -1)); from = null; });
  addEventListener('pointercancel', () => { from = null; });
  say();
  new IntersectionObserver(es => { inView = es.at(-1).isIntersecting; run(); }, { threshold: .15 }).observe(box);
  const load = src => new Promise((res, rej) => { const t = document.createElement('script'); t.src = src; t.onload = res; t.onerror = rej; document.head.append(t); });
  const near = new IntersectionObserver(es => {
    if (!es.some(e => e.isIntersecting)) return;
    near.disconnect();
    Promise.all([load('https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie_light.min.js'), load(box.dataset.src)]).then(() => {
      ready = true;
      thumbs.forEach((t, i) => make(t.firstElementChild, i).goToAndStop(120, true));
      go(0);
    }).catch(() => {});
  }, { rootMargin: '600px' });
  near.observe(box);
})();
