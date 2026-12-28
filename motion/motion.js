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

  // LOTTIE: the player loads when the section is near; each animation runs only while visible
  // The list repeats once and moves from right to left. Buttons step or stop it, and it can be dragged
  const list = $('.lotties'), belt = $('.belt'), toggle = $('[data-toggle]');
  [...list.children].forEach(t => { const c = t.cloneNode(); c.setAttribute('aria-hidden', 'true'); list.append(c); });
  let x = 0, rest = 0, still = reduce, held = null, onScreen = false, before = 0;
  const show = () => { toggle.setAttribute('aria-label', (still ? 'Play' : 'Pause') + ' the carousel'); toggle.classList.toggle('off', still); };
  const step = now => {
    const dt = Math.min(now - before, 50); before = now;
    // rest: what is left of a step, eased out
    const go = Math.abs(rest) < .5 ? rest : rest * (1 - Math.exp(-dt / 130));
    rest -= go; x += go;
    if (!still && held === null && !rest) x += dt * .06;
    const half = list.scrollWidth / 2; x = (x % half + half) % half;
    list.style.transform = `translate3d(${-x}px, 0, 0)`;
    if (onScreen) requestAnimationFrame(step);
  };
  new IntersectionObserver(es => { const was = onScreen; onScreen = es.at(-1).isIntersecting; if (onScreen && !was) { before = performance.now(); requestAnimationFrame(step); } }).observe(belt);
  $$('[data-step]').forEach(b => b.addEventListener('click', () => { rest += b.dataset.step * list.firstElementChild.offsetWidth * (innerWidth > 640 ? 2 : 1); if (reduce) { x += rest; rest = 0; } }));
  toggle.addEventListener('click', () => { still = !still; show(); });
  belt.addEventListener('pointerdown', e => { held = e.clientX; rest = 0; belt.setPointerCapture(e.pointerId); });
  belt.addEventListener('pointermove', e => { if (held !== null) { x += held - e.clientX; held = e.clientX; } });
  ['pointerup', 'pointercancel'].forEach(n => belt.addEventListener(n, () => { held = null; }));
  show();
  const load = src => new Promise((res, rej) => { const t = document.createElement('script'); t.src = src; t.onload = res; t.onerror = rej; document.head.append(t); });
  const near = new IntersectionObserver(es => {
    if (!es.some(e => e.isIntersecting)) return;
    near.disconnect();
    Promise.all([load('https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie_light.min.js'), load(list.dataset.src)]).then(() => {
      const anims = new Map();
      const seen = new IntersectionObserver(es => es.forEach(e => {
        let a = anims.get(e.target);
        if (e.isIntersecting && !a) {
          const data = window.REEL_DATA[e.target.dataset.file]; if (!data) return;
          a = lottie.loadAnimation({ container: e.target, renderer: 'svg', loop: true, autoplay: false, animationData: JSON.parse(JSON.stringify(data)) });
          anims.set(e.target, a);
          if (reduce) a.goToAndStop(120, true);
        }
        if (a && !reduce) e.isIntersecting ? a.play() : a.pause();
      }));
      $$('.lottie').forEach(t => seen.observe(t));
    }).catch(() => {});
  }, { rootMargin: '600px' });
  near.observe(list);
})();
