import { $, C, clamp, reduced } from './util';
import type Lenis from 'lenis';

/** Pace of the film when it plays itself: [seconds, position]. Quick through the dark, an even turn, no waiting in the middle; only the open layers rest a moment so their names can be read. */
const PACE: [number, number][] = [[0, 0], [1.3, .085], [6, .28], [9.1, .46], [11.4, .58], [13.4, .695], [15.4, .785], [17.6, .91], [19, 1]];
const END = PACE[PACE.length - 1][0];
// monotone cubic through the points, so the speed itself never jumps
const slope = PACE.map((_, i) => { if (i === 0) return .02; if (i === PACE.length - 1) return 0; const s = (k: number) => (PACE[k + 1][1] - PACE[k][1]) / (PACE[k + 1][0] - PACE[k][0]), a = s(i - 1), b = s(i); return (2 * a * b) / (a + b); });
const at = (t: number) => { t = clamp(t, 0, END); let i = 0; while (i < PACE.length - 2 && t > PACE[i + 1][0]) i++; const [t0, p0] = PACE[i], [t1, p1] = PACE[i + 1], h = t1 - t0, u = (t - t0) / h; return (1 + 2 * u) * (1 - u) ** 2 * p0 + u * (1 - u) ** 2 * h * slope[i] + u * u * (3 - 2 * u) * p1 + u * u * (u - 1) * h * slope[i + 1]; };
const when = (p: number) => { let a = 0, b = END; for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (at(m) < p) a = m; else b = m; } return (a + b) / 2; };

/** The play button moves the page itself, so scrolling, words and film always agree and the visitor can take over at any moment. */
export function play(lenis: Lenis | null, film: { pos: number; near?: (p: number) => boolean }) {
  const b = $<HTMLButtonElement>('#play'), tx = $('span', b), sec = $('#film'); let on = false, t = 0, last = 0, held = 0, raf = 0;
  if (reduced || !lenis) { b.hidden = true; return { get on() { return false; }, stop() {} }; }
  const len = () => sec.offsetHeight - innerHeight, prog = () => clamp((scrollY - sec.offsetTop) / len());
  const label = () => { const s = on ? C.film.pause : prog() > .985 ? C.film.replay : C.film.play; if (tx.textContent !== s) tx.textContent = s; b.classList.toggle('on', on); b.style.setProperty('--p', String(prog())); };
  const stop = () => { if (!on) return; on = false; cancelAnimationFrame(raf); label(); };
  const step = (n: number) => {
    if (!on) return; raf = requestAnimationFrame(step); const dt = Math.min(.05, (n - last) / 1000); last = n;
    // on a slow line wait a moment for the next pictures instead of showing old ones
    if (film.near && !film.near(at(t + .25)) && held < 6) { held += dt; return; } held = Math.max(0, held - dt * .5);
    t += dt; lenis.scrollTo(sec.offsetTop + at(t) * len(), { immediate: true, force: true }); label(); if (t >= END) stop();
  };
  const start = () => { on = true; held = 0; t = prog() > .985 ? 0 : when(prog()); last = performance.now(); raf = requestAnimationFrame(step); label(); };
  b.addEventListener('click', () => (on ? stop() : start()));
  addEventListener('wheel', stop, { passive: true }); addEventListener('pointerdown', (e) => { if (!b.contains(e.target as Node)) stop(); }, { passive: true });
  addEventListener('keydown', (e) => { if (!(e.target === b && (e.key === 'Enter' || e.key === ' ')) && !['Shift', 'Control', 'Alt', 'Meta', 'Tab'].includes(e.key)) stop(); });
  document.addEventListener('visibilitychange', () => document.hidden && stop()); addEventListener('resize', () => on && (t = when(prog()))); addEventListener('scroll', label, { passive: true }); label();
  return { get on() { return on; }, stop };
}
