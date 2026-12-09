import '@fontsource-variable/bricolage-grotesque/wdth.css';
import './style.css';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { chapterProgress, clamp01, stepOpacity } from './lib';
import { Sequence } from './sequence';
import anchors from './s5-anchors.json'; // written by the Blender scripts: where each Inside part ends up in the frame
import rings from './ring-anchors.json'; // written by blender/build_final.py: the two marigold rings once the product is set down

type Manifest = Record<string, { count: number }>;

const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const phone = matchMedia('(max-width: 760px)');
const tallPhone = matchMedia('(max-width: 760px) and (min-height: 780px)');
const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0);

// Without this class the page is the calm version: still images, all text visible, no pinning.
if (!reduced) start();

async function start() {
  let manifest: Manifest;
  try {
    manifest = await (await fetch('sequences/manifest.json')).json();
  } catch {
    return; // no sequences: stay on the calm version
  }
  root.classList.add('motion');
  gsap.registerPlugin(ScrollTrigger);

  // Damped scrolling: smooths the read of the scroll position, never takes it over.
  const lenis = new Lenis({ lerp: 0.1 });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add((t) => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);

  // Text flips from dark to light where the background passes mid-luminance (linear 0.18),
  // so it keeps at least 4.5:1 through the whole change.
  const FLIP = 0.7; // the graphite disc (.night) reaches the text at about this point
  const journey = document.querySelector<HTMLElement>('.scene--journey')!;
  const jointSection = document.querySelector<HTMLElement>('.joint');
  const links = [...document.querySelectorAll<HTMLAnchorElement>('.nav nav a')];
  const setNav = () => {
    const bottom = journey.getBoundingClientRect().bottom;
    const jr = jointSection?.getBoundingClientRect();
    const overJoint = !!jr && jr.top <= 48 && jr.bottom > 48; // the joint is dark like Room: the nav stays clear over it
    root.classList.toggle('dark', (journey.classList.contains('is-dark') && bottom > 48) || overJoint);
    root.classList.toggle('solid', bottom <= 48 && !overJoint); // past the journey the grounds vary: the nav carries its own
    // the last chapter's text leaves before the stage does, so nothing lingers under the nav
    journey.style.setProperty('--exit', clamp01(1 - (bottom - innerHeight * 0.45) / (innerHeight * 0.55)).toFixed(3));
    // the Room heading sits right under the nav: it is gone before the stage lets go, so it never slides under the bar
    journey.style.setProperty('--exit-head', clamp01((innerHeight * 1.22 - bottom) / (innerHeight * 0.2)).toFixed(3));
    // the nav names the chapter the visitor is in
    let current: HTMLAnchorElement | undefined;
    for (const a of links) {
      const target = document.querySelector<HTMLElement>(a.getAttribute('href')!)!;
      const y = chapterTargets.get(target)?.() ?? target.getBoundingClientRect().top + scrollY;
      if (y <= scrollY + innerHeight * 0.5) current = a;
    }
    for (const a of links) a === current ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current');
  };
  const chapterTargets = new Map<HTMLElement, () => number>(); // nav link target -> scroll position

  const seqs = new Map<string, Sequence>();
  document.querySelectorAll<HTMLElement>('[data-seq]').forEach((section) => {
    // shortcut: phone or desktop sequence is chosen once at load, reload after resizing across 760px
    const id = (phone.matches && section.dataset.seqM) || section.dataset.seq!;
    const seq = new Sequence(section.querySelector('canvas')!, `sequences/${id}`, manifest[id].count);
    seqs.set(section.dataset.seq!, seq);

    // A scene is one pinned stage. It either has chapters (text overlays that hand over to each
    // other while the same sequence keeps running) or is a single chapter itself.
    const chapters = [...section.querySelectorAll<HTMLElement>('.chapter')];
    const groups = chapters.length ? chapters : [section];
    const weights = groups.map((g) => Number(g.dataset.scroll ?? 1)); // scroll length in vh
    const seconds = groups.map((g) => Number(g.dataset.seconds ?? 1)); // share of the sequence
    const steps = groups.map((g) => [...g.querySelectorAll<HTMLElement>('.step')]);
    if (chapters.length) {
      section.style.setProperty('--len', `${sum(weights) + 100}vh`);
      chapters.forEach((ch, i) =>
        chapterTargets.set(ch, () => {
          const travel = section.offsetHeight - innerHeight;
          const into = i === 0 ? 0 : sum(weights.slice(0, i)) + weights[i] * 0.08; // a little way in: text is up
          return section.getBoundingClientRect().top + scrollY + (into / sum(weights)) * travel;
        }),
      );
    }

    // Staggered loading: a scene starts loading about one and a half screens before it arrives.
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          seq.load();
          io.disconnect();
        }
      },
      { rootMargin: '150% 0px' },
    );
    io.observe(section);

    const update = (p: number) => {
      const qs = chapterProgress(p, weights);
      seq.draw(sum(qs.map((q, i) => q * seconds[i])) / sum(seconds));
      groups.forEach((g, i) => {
        const q = qs[i];
        g.style.setProperty('--q', q.toFixed(4));
        if (chapters.length) {
          // chapters cross-fade at their borders; the first is there from the start, the last stays
          const o = (i === 0 ? 1 : clamp01(q / 0.04)) * (i === groups.length - 1 ? 1 : clamp01((1 - q) / 0.04));
          g.style.opacity = o.toFixed(3);
          g.style.visibility = o === 0 ? 'hidden' : 'visible';
        }
        for (const el of steps[i]) {
          const d = el.dataset;
          const m = phone.matches && d.inM !== undefined;
          // tall phones have room for all three Room notes: there they stack and stay
          const stays = m && tallPhone.matches && el.classList.contains('note');
          const o = stepOpacity(q, Number(m ? d.inM : d.in), Number(stays ? 2 : m ? d.outM : d.out));
          el.style.opacity = o.toFixed(3);
          el.style.transform = `translate3d(0, ${((1 - o) * 20).toFixed(1)}px, 0)`;
          el.inert = o < 0.5; // hidden steps are not reachable by keyboard or screen reader
        }
        if (g.dataset.ch === 'hero') section.style.setProperty('--hero', (1 - q).toFixed(4));
        if (g.dataset.ch === 'room') section.style.setProperty('--room', clamp01(q / 0.12).toFixed(3));
        if (g.dataset.ch === 'turn') {
          const t = clamp01((q * seconds[i] - 1) / 2); // background change: seconds 1 to 3 of the turn
          section.style.setProperty('--t', t.toFixed(3));
          section.classList.toggle('is-dark', t > FLIP);
          // the marigold rings pulse once, softly, when the product has been set down (second 7.55 of 8)
          const s = q * seconds[i];
          const up = clamp01((s - 7.2) / 0.35) * clamp01((8 - s) / 0.45);
          section.style.setProperty('--pulse', (up * up * (3 - 2 * up)).toFixed(3));
        }
      });
      setNav();
    };
    update(0);
    ScrollTrigger.create({
      trigger: section,
      start: 'top top',
      end: 'bottom bottom',
      onUpdate: (self) => update(self.progress),
      onRefresh: (self) => update(self.progress),
    });
  });
  document.querySelectorAll<HTMLElement>('.callout').forEach((el, k) => {
    for (const key of ['x', 'y', 'r'] as const) el.style.setProperty(`--${key}`, String(anchors[k][key]));
  });
  document.querySelectorAll<HTMLElement>('.rings i').forEach((el, k) => {
    for (const key of ['x', 'y', 'rx', 'ry'] as const) el.style.setProperty(`--${key}`, String(rings[k][key]));
  });
  lenis.on('scroll', setNav);

  // In-page links: chapters live inside the pinned stage, so they map to a scroll position.
  document.addEventListener('click', (e) => {
    const a = (e.target as Element).closest<HTMLAnchorElement>('a[href^="#"]');
    const target = a && document.querySelector<HTMLElement>(a.getAttribute('href')!);
    if (!target) return;
    e.preventDefault();
    lenis.scrollTo(chapterTargets.get(target)?.() ?? target);
  });

  // The joint: the visitor turns the cups. Same frames as the journey (seconds 9 to 17 of 22), no second download.
  const stage = document.querySelector<HTMLElement>('.joint__stage');
  const main = seqs.get('main');
  if (stage && main) {
    const input = stage.querySelector('input')!;
    const id = (phone.matches && 'main-m') || 'main';
    const seq = new Sequence(stage.querySelector('canvas')!, `sequences/${id}`, manifest[id].count, 1, main);
    const state = { v: 0 };
    const show = () => {
      input.value = String(Math.round(state.v * 1000));
      stage.style.setProperty('--v', state.v.toFixed(3));
      seq.draw((9 + 8 * state.v) / 22);
    };
    // "It clicks": on release the cups go to the nearer end, like the magnet would take them
    const click = (to = state.v < 0.5 ? 0 : 1) =>
      gsap.to(state, { v: to, duration: 0.25 + Math.abs(to - state.v) * 0.9, ease: 'power3.out', onUpdate: show, overwrite: true });
    const used = () => stage.classList.add('is-used');
    input.addEventListener('input', () => {
      gsap.killTweensOf(state);
      state.v = Number(input.value) / 1000;
      used();
      show();
    });
    input.addEventListener('change', () => click());
    input.addEventListener('keydown', (e) => {
      const to = ({ ArrowRight: 1, ArrowUp: 1, End: 1, ArrowLeft: 0, ArrowDown: 0, Home: 0 } as Record<string, number>)[e.key];
      if (to === undefined) return;
      e.preventDefault();
      used();
      click(to);
    });
    // dragging anywhere on the stage turns them too
    let from: { x: number; v: number } | null = null;
    stage.addEventListener('pointerdown', (e) => {
      if (e.target === input) return;
      from = { x: e.clientX, v: state.v };
      stage.setPointerCapture(e.pointerId);
      stage.classList.add('is-held');
      gsap.killTweensOf(state);
    });
    stage.addEventListener('pointermove', (e) => {
      if (!from) return;
      state.v = clamp01(from.v + (e.clientX - from.x) / (stage.clientWidth * 0.6));
      used();
      show();
    });
    const drop = () => {
      if (!from) return;
      from = null;
      stage.classList.remove('is-held');
      click();
    };
    stage.addEventListener('pointerup', drop);
    stage.addEventListener('pointercancel', drop);
    // first time on screen: a short nudge shows that it moves
    new IntersectionObserver(
      ([e], io) => {
        if (!e.isIntersecting) return;
        io.disconnect();
        main.load();
        show();
        if (!stage.classList.contains('is-used'))
          gsap.to(state, { v: 0.3, duration: 0.9, ease: 'power2.inOut', yoyo: true, repeat: 1, onUpdate: show });
      },
      { threshold: 0.5 },
    ).observe(stage);
  }

  // Colours: each colourway turns through 360 degrees by drag or arrow keys (72 rendered views, wraps around).
  document.querySelectorAll<HTMLElement>('.colour__spin').forEach((el, k) => {
    const id = el.dataset.spin!;
    const n = manifest[id]?.count;
    if (!n) return; // no turntable published: the still stays
    const seq = new Sequence(el.querySelector('canvas')!, `sequences/${id}`, n);
    const state = { f: 0, v: 0 }; // frame position (may run past either end) and speed in frames per tick
    const show = () => {
      const f = ((state.f % n) + n) % n;
      seq.draw(Math.min(f, n - 1) / (n - 1));
      const deg = Math.round((f / n) * 360) % 360;
      el.setAttribute('aria-valuenow', String(deg));
      el.setAttribute('aria-valuetext', `${deg} degrees`);
    };
    const coast = () => {
      state.f += state.v;
      state.v *= 0.94;
      show();
      if (Math.abs(state.v) < 0.02) gsap.ticker.remove(coast);
    };
    let from: { x: number; f: number; last: number } | null = null;
    el.addEventListener('pointerdown', (e) => {
      from = { x: e.clientX, f: state.f, last: e.clientX };
      el.setPointerCapture(e.pointerId);
      el.classList.add('is-held');
      gsap.ticker.remove(coast);
      gsap.killTweensOf(state);
      state.v = 0;
    });
    el.addEventListener('pointermove', (e) => {
      if (!from) return;
      state.f = from.f - ((e.clientX - from.x) / el.clientWidth) * n * 0.75; // one width of drag = three quarters of a turn
      state.v = (-(e.clientX - from.last) / el.clientWidth) * n * 0.75;
      from.last = e.clientX;
      show();
    });
    const drop = () => {
      if (!from) return;
      from = null;
      el.classList.remove('is-held');
      gsap.ticker.add(coast);
    };
    el.addEventListener('pointerup', drop);
    el.addEventListener('pointercancel', drop);
    el.addEventListener('keydown', (e) => {
      const d = ({ ArrowRight: 3, ArrowUp: 3, ArrowLeft: -3, ArrowDown: -3 } as Record<string, number>)[e.key];
      if (!d) return;
      e.preventDefault();
      gsap.to(state, { f: state.f + d, duration: 0.3, ease: 'power2.out', onUpdate: show });
    });
    new IntersectionObserver(
      ([e], io) => {
        if (!e.isIntersecting) return;
        io.disconnect();
        seq.load();
        show();
        // one slow turn of the head, one after the other, shows that they move
        gsap.to(state, { f: n / 6, duration: 1.4, delay: 0.6 + k * 0.5, ease: 'power2.inOut', yoyo: true, repeat: 1, onUpdate: show });
      },
      { threshold: 0.35 },
    ).observe(el);
  });

  // Specs: tiles rise once, numbers count up once.
  ScrollTrigger.batch('.tile', {
    start: 'top 88%',
    once: true,
    onEnter: (tiles) =>
      tiles.forEach((tile, i) => {
        gsap.delayedCall(i * 0.06, () => tile.classList.add('is-in'));
        tile.querySelectorAll<HTMLElement>('[data-count]').forEach((el) => {
          const end = Number(el.textContent);
          const v = { n: 0 };
          gsap.to(v, { n: end, duration: 1.2, ease: 'power2.out', onUpdate: () => (el.textContent = String(Math.round(v.n))) });
        });
      }),
  });

  // "Switch" tile: a short loop of the first second of the turn, only while it is on screen.
  const loopCanvas = document.querySelector<HTMLCanvasElement>('canvas[data-loop]');
  if (loopCanvas) {
    const big = loopCanvas.dataset.loop!;
    const id = phone.matches && manifest[`${big}-m`] ? `${big}-m` : big; // phones took the 2560 px frames here: 57 MB for one tile
    const seq = new Sequence(loopCanvas, `sequences/${id}`, manifest[id].count);
    const [from, to] = [9 / 22, 10.6 / 22]; // seconds 9 to 10.6 of the 22 s move
    const tick = (t: number) => seq.draw(from + (to - from) * (0.5 - 0.5 * Math.cos((t * Math.PI) / 2)));
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        seq.load();
        gsap.ticker.add(tick);
      } else gsap.ticker.remove(tick);
    }).observe(loopCanvas);
  }

  document.fonts.ready.then(() => ScrollTrigger.refresh());

  // ?debug: a small frame meter, to compare browsers and phones (worst gap between frames, slow frames, last 3 s)
  if (location.search.includes('debug')) {
    const box = document.body.appendChild(document.createElement('pre'));
    box.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:99;margin:0;padding:6px 8px;background:#000;color:#0f0;font:12px/1.3 monospace;pointer-events:none';
    let last = performance.now();
    let gaps: number[] = [];
    let total = { n: 0, slow: 0, worst: 0 };
    gsap.ticker.add(() => {
      const now = performance.now();
      gaps.push(now - last);
      last = now;
    });
    setInterval(() => {
      const worst = Math.max(0, ...gaps);
      const slow = gaps.filter((g) => g > 34).length;
      total = { n: total.n + gaps.length, slow: total.slow + slow, worst: Math.max(total.worst, worst) };
      box.textContent = `3s: ${gaps.length} frames, ${slow} slow, worst ${worst.toFixed(0)} ms\nall: ${total.n} frames, ${total.slow} slow, worst ${total.worst.toFixed(0)} ms\n${Sequence.mode}`;
      gaps = [];
    }, 3000);
  }
}
