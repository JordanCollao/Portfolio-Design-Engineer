(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hover = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const root = document.documentElement;

  addEventListener('load', () => setTimeout(() => root.classList.add('ready'), 100));

  // SPLASH: once it has lifted, later animations stop waiting for it
  const splash = $('.splash');
  if (splash) splash.addEventListener('animationend', e => { if (e.animationName === 'lift') setTimeout(() => { delete root.dataset.splash; }, 1500); });

  // THEME: follows the system until the visitor picks one
  const btn = $('.theme');
  const label = () => {
    const t = 'switch to ' + (root.dataset.theme === 'dark' ? 'light' : 'dark') + ' mode';
    btn.setAttribute('aria-label', t); $('.tip', btn).textContent = t;
  };
  const flip = () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
    label();
  };
  btn.addEventListener('click', () => {
    if (!document.startViewTransition || reduce) return flip();
    const b = btn.getBoundingClientRect(), x = b.left + b.width / 2, y = b.top + b.height / 2;
    const far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    root.classList.add('wipe');
    const t = document.startViewTransition(flip);
    t.ready.then(() => root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${far}px at ${x}px ${y}px)`] },
      { duration: 700, easing: 'cubic-bezier(.45, 0, .25, 1)', pseudoElement: '::view-transition-new(root)' })).catch(() => {});
    t.finished.finally(() => root.classList.remove('wipe'));
  });
  label();

  // INDEX: mark the section being read
  const nav = $('.index'), links = $$('.index a[href^="#"]');
  const targets = links.map(a => document.getElementById(a.hash.slice(1)));
  let active = -2;
  function spy() {
    let k = -1;
    targets.forEach((t, i) => { if (t && t.getBoundingClientRect().top < innerHeight * .4) k = i; });
    if (scrollY > 0 && innerHeight + scrollY >= root.scrollHeight - 4) k = links.length - 1;
    if (k === active) return;
    active = k;
    links.forEach((a, i) => i === k ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    if (nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: k < 0 ? 0 : links[k].offsetLeft - nav.clientWidth / 2 + links[k].offsetWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
  }
  let tick = false;
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(() => { tick = false; spy(); }); } }, { passive: true });
  addEventListener('resize', spy); spy();

  // INTRO: one pitch per reader. Tabs with arrow keys, and a marker that slides under the active one
  const tabs = $$('.who button'), list = $('.who');
  const mark = () => {
    const t = tabs.find(t => t.getAttribute('aria-selected') === 'true');
    list.style.setProperty('--x', t.offsetLeft + 'px'); list.style.setProperty('--w', t.offsetWidth + 'px');
  };
  if (list) {
    mark(); addEventListener('resize', mark);
    document.fonts.ready.then(() => { mark(); requestAnimationFrame(() => list.classList.add('set')); });
  }
  const pick = i => { tabs.forEach((t, k) => {
    t.setAttribute('aria-selected', String(k === i)); t.tabIndex = k === i ? 0 : -1;
    document.getElementById(t.getAttribute('aria-controls')).classList.toggle('on', k === i);
  }); mark(); };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(i));
    t.addEventListener('keydown', e => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
      const n = (i + d + tabs.length) % tabs.length; pick(n); tabs[n].focus();
    });
  });

  // COPY EMAIL
  $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const out = $('span', b), was = b.dataset.copy;
    try { await navigator.clipboard.writeText(was); out.textContent = 'copied'; } catch (e) { location.href = 'mailto:' + was; }
    setTimeout(() => { out.textContent = was; }, 1400);
  }));

  // FILTERS: the cards that stay slide to their new place
  const cards = $$('#portfolio .card'), filters = $$('.filters button');
  filters.forEach(b => b.addEventListener('click', () => {
    if (b.getAttribute('aria-pressed') === 'true') return;
    const run = () => {
      filters.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      cards.forEach(c => { c.hidden = b.dataset.f !== 'all' && !c.dataset.tags.split(' ').includes(b.dataset.f); });
    };
    if (!document.startViewTransition || reduce) return run();
    cards.forEach((c, i) => { c.style.viewTransitionName = 'card-' + i; });
    document.startViewTransition(run).finished.finally(() => cards.forEach(c => { c.style.viewTransitionName = ''; }));
  }));

  // LAB: arrows move the row one view at a time
  const rail = $('#lab-rail');
  if (rail) {
    const arrows = $$('[data-go]');
    const ends = () => arrows.forEach(b => { b.disabled = +b.dataset.go < 0 ? rail.scrollLeft < 4 : rail.scrollLeft + rail.clientWidth > rail.scrollWidth - 4; });
    arrows.forEach(b => b.addEventListener('click', () => rail.scrollBy({ left: b.dataset.go * rail.clientWidth, behavior: reduce ? 'auto' : 'smooth' })));
    rail.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends();
  }

  // SELECTION BOX: travels between cards, links and the portrait, with the layer name on top.
  // On cards, motion projects also play.
  if (hover) {
    const frame = document.createElement('div');
    frame.className = 'frame'; frame.innerHTML = '<i></i><i></i><i></i><i></i><b></b><u></u>';
    frame.setAttribute('aria-hidden', 'true');
    document.body.append(frame);
    const name = $('b', frame), size = $('u', frame);
    let off;
    const hide = () => frame.classList.remove('on');
    const select = (el, g, label = '', dims = '') => {
      clearTimeout(off);
      const r = el.getBoundingClientRect(), fresh = !frame.classList.contains('on');
      if (fresh) frame.classList.remove('ready');
      name.textContent = label; size.textContent = dims;
      frame.style.width = r.width + g * 2 + 'px'; frame.style.height = r.height + g * 2 + 'px';
      frame.style.transform = `translate(${r.left + scrollX - g}px, ${r.top + scrollY - g}px)`;
      if (fresh) frame.offsetWidth;
      frame.classList.add('ready', 'on');
    };
    const release = () => { off = setTimeout(hide, 60); };
    $$('[data-frame]').forEach(el => {
      const on = () => select(el, 6, el.dataset.frame, el.dataset.size);
      el.addEventListener('pointerenter', on); el.addEventListener('pointerleave', release);
      el.addEventListener('focus', () => { if (el.matches(':focus-visible')) on(); }); el.addEventListener('blur', release);
    });
    $$('.card').forEach(c => {
      const shot = $('.shot', c), src = c.dataset.video;
      let v;
      const on = () => {
        select(shot, 7);
        if (src && !reduce) {
          if (!v) { v = document.createElement('video'); v.muted = v.loop = v.playsInline = true; v.src = src; shot.append(v); }
          v.currentTime = 0; v.play().then(() => { if (c.matches(':hover, :focus-visible')) v.classList.add('on'); }).catch(() => {});
        }
      };
      const out = () => {
        release();
        if (v) { v.classList.remove('on'); v.pause(); }
      };
      c.addEventListener('pointerenter', on);
      c.addEventListener('pointerleave', out);
      c.addEventListener('focus', () => { if (c.matches(':focus-visible')) on(); });
      c.addEventListener('blur', out);
    });
    addEventListener('resize', hide);
    if (rail) rail.addEventListener('scroll', hide, { passive: true });
    filters.forEach(b => b.addEventListener('click', hide));
  }

  // PAGE CHANGES: the clicked cover grows into the case cover, and shrinks back on the way home
  const page = u => { try { return new URL(u).pathname.split('/').pop().replace('.html', ''); } catch (e) { return ''; } };
  const nameCard = slug => {
    const c = slug && $(`.card[href*="${slug}.html"]`); if (!c) return;
    $$('.cover .shot').forEach(s => { s.style.viewTransitionName = 'none'; });
    $('.shot', c).style.viewTransitionName = 'cover';
  };
  const clear = () => $$('.shot').forEach(s => { s.style.viewTransitionName = ''; });
  const settle = t => { t.ready.catch(() => {}); t.finished.then(clear, clear); }; // a skipped transition is not an error
  addEventListener('pageswap', e => { if (e.viewTransition && e.activation && e.activation.entry) { nameCard(page(e.activation.entry.url)); settle(e.viewTransition); } });
  addEventListener('pagereveal', e => {
    if (!e.viewTransition || !window.navigation || !navigation.activation || !navigation.activation.from) return;
    if (!$('.cover')) { nameCard(page(navigation.activation.from.url)); settle(e.viewTransition); }
  });

  // CASE MEDIA: videos play while visible, images open full size
  const vids = $$('.media video');
  if (vids.length && !reduce) {
    const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause()), { threshold: .4 });
    vids.forEach(v => io.observe(v));
  }
  const zooms = $$('.zoom');
  if (zooms.length) {
    const d = document.createElement('dialog');
    d.innerHTML = '<button type="button" aria-label="Close image"><img alt=""></button>';
    document.body.append(d);
    d.addEventListener('click', () => d.close());
    zooms.forEach(z => z.addEventListener('click', () => { const i = $('img', z); $('img', d).src = i.src; $('img', d).alt = i.alt; d.showModal(); }));
  }

  // ICONSCOUT: the player loads when the section is near; each animation runs only while visible
  const tiles = $$('.lottie');
  if (tiles.length) {
    const load = src => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = rej; document.head.append(s); });
    const near = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return;
      near.disconnect();
      Promise.all([load('https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie_light.min.js'), load(tiles[0].closest('ul').dataset.src)]).then(() => {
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
        tiles.forEach(t => seen.observe(t));
      }).catch(() => {});
    }, { rootMargin: '600px' });
    near.observe(tiles[0].closest('ul'));
  }

  // LIMA TIME
  const clock = $('#clock');
  if (clock) {
    const f = new Intl.DateTimeFormat('en-US', { hour: 'numeric', minute: '2-digit', timeZone: 'America/Lima' });
    const set = () => { clock.textContent = f.format(new Date()).toLowerCase(); };
    set(); setInterval(set, 15000);
  }
})();
