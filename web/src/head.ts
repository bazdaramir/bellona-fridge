import type Lenis from 'lenis';
import { $, $$, clamp, reduced, smooth } from './util';

/** Header, menu and the line under the film. The giant BELLONA of the first screen travels up and becomes the logo. */
const DOCK = .072;
export function header(lenis: Lenis | null) {
  const head = $('#head'), big = $('#mark'), logo = $<HTMLAnchorElement>('.logo', head), film = $('#film'), chap = $('#chap'), items = $$<HTMLButtonElement>('button', chap), P = items.map((b) => +b.dataset.p!);
  let A = { x: 0, y: 0, w: 1 }, B = { x: 0, y: 0, w: 1 }, now = 0, cur = -2;
  const measure = () => { big.style.transform = ''; A = { x: big.offsetLeft, y: big.offsetTop, w: big.offsetWidth }; const h = $('svg', logo).getBoundingClientRect().height; B = { x: logo.offsetLeft, y: logo.offsetTop + (logo.offsetHeight - h) / 2, w: logo.offsetWidth }; at(now); };
  const at = (t: number) => {
    now = t; const e = reduced ? +(t > .06) : smooth(t, .004, DOCK), k = 1 + (B.w / A.w - 1) * e, end = smooth(e, .9, 1);
    if (!reduced) big.style.transform = `translate(${(B.x - A.x) * e}px,${(B.y - A.y) * e}px) scale(${k})`; big.style.opacity = String(1 - end); big.style.visibility = end >= 1 ? 'hidden' : 'visible'; logo.style.opacity = String(end);
    const c = smooth(t, .05, .09); chap.style.opacity = String(c); chap.style.visibility = c > .01 ? 'visible' : 'hidden'; chap.style.setProperty('--p', String(t));
    let i = -1; P.forEach((p, k) => { if (t >= (k ? (P[k - 1] + p) / 2 : .08)) i = k; }); if (i !== cur) { cur = i; items.forEach((b, k) => (k === i ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current'))); }
  };
  measure(); addEventListener('resize', measure); document.fonts?.ready.then(measure);
  // a chapter runs the film to its place instead of cutting to it
  items.forEach((b, k) => b.addEventListener('click', () => { const y = film.offsetTop + P[k] * (film.offsetHeight - innerHeight); if (lenis) lenis.scrollTo(y, { duration: clamp(Math.abs(P[k] - now) * 7, .9, 3.2), easing: (x) => x * x * (3 - 2 * x), force: true }); else scrollTo(0, y); }));

  let y = scrollY; addEventListener('scroll', () => { const n = scrollY; if (Math.abs(n - y) < 6) return; head.classList.toggle('hide', n > y && n > film.offsetHeight * .11); head.classList.toggle('solid', n > film.offsetHeight - innerHeight * .5); y = n; }, { passive: true }); head.addEventListener('focusin', () => head.classList.remove('hide'));

  const menu = $<HTMLDialogElement>('#menu'), open = $('#menu-open'); open.addEventListener('click', () => { menu.showModal(); lenis?.stop(); }); $('#menu-close').addEventListener('click', () => menu.close()); menu.addEventListener('close', () => lenis?.start());
  // capture: the menu is closed before the shared link handler moves the page
  menu.addEventListener('click', (e) => { if ((e.target as Element).closest('a')) menu.close(); }, true);

  const links = $$<HTMLAnchorElement>('#menu a, #head nav a'), secs = $$('main > section[id]'); const seen = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { const h = e.target.id === 'film' ? '#top' : '#' + e.target.id; links.forEach((a) => (a.getAttribute('href') === h ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'))); } }, { rootMargin: '-50% 0px -50% 0px' }); secs.forEach((s) => seen.observe(s));
  return { at };
}
