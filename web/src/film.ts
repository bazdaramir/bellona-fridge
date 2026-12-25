import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { $, $$, C, base, clamp, fmt, reduced, smooth, visible, type Fmt } from './util';
import { Frames, cover, size, CLIPS } from './player';
import track from './track.json';
type TF = { d: number[]; f: number; l?: Record<string, number[]> };
const T = track as unknown as { film: Record<Fmt, { frames: TF[] }> };

export function film(click: () => void, onpos: (t: number) => void) {
  const sec = $('#film'), cv = $<HTMLCanvasElement>('#film-canvas'), cx = cv.getContext('2d', { alpha: false })!, beats = $$('.beat'), svg = $('#lines') as unknown as SVGSVGElement, labs = $$('#labels li'), shade = $('.shade');
  let f: Fmt = fmt(), fr: Frames | undefined, goal = 0, pos = 0, on = true, dirty = true, clicked = false, seen = 0;
  const words = (t: number) => { for (const b of beats) { const a = +b.dataset.from!, z = +b.dataset.to!, e = .016; const o = Math.min(a <= 0 ? 1 : clamp((t - a) / e), z > 1 ? 1 : clamp((z - t) / e)); b.style.opacity = String(o); if (b.classList.contains('b-fresh')) shade.style.opacity = String(o); b.style.visibility = o > .01 ? 'visible' : 'hidden'; b.style.setProperty('--rise', `${(1 - o) * (t < (a + z) / 2 ? 26 : -26)}px`); } };

  if (reduced) { // six stills with fades
    const box = $('.stills'), at = [0, .24, .42, .54, .74, 1]; sec.classList.add('still');
    const fill = () => { const n = CLIPS['film-' + f].n; box.innerHTML = at.map((t) => { const p = `${base}frames/film-${f}/${String(Math.round(t * (n - 1))).padStart(3, '0')}`; return `<picture><source srcset="${p}.avif" type="image/avif"><img src="${p}.webp" alt=""></picture>`; }).join(''); }; fill();
    const show = (t: number) => { const i = at.reduce((b, x, k) => (Math.abs(x - t) < Math.abs(at[b] - t) ? k : b), 0); $$('picture', box).forEach((p, k) => p.classList.toggle('on', k === i)); words(t); onpos(t); labels(t, i === 4 ? .74 : -1); };
    ScrollTrigger.create({ trigger: sec, start: 'top top', end: 'bottom bottom', onUpdate: (s) => show(s.progress) }); show(0);
    addEventListener('resize', () => { if (fmt() !== f) { f = fmt(); fill(); } show(goal); }); return { get pos() { return goal; }, stats: () => null };
  }

  function labels(t: number, force = -1) {
    const { from, to } = C.film.labels, o = force >= 0 ? 1 : Math.min(clamp((t - from) / .02), clamp((to - t) / .02)); svg.style.opacity = $('#labels').style.opacity = String(o); $('#labels').style.visibility = o > .01 ? 'visible' : 'hidden'; if (o <= .01) return;
    const F = T.film[f].frames, k = Math.round((force >= 0 ? force : t) * (F.length - 1)), L = F[k].l; if (!L) return; const w = cv.clientWidth || innerWidth, h = cv.clientHeight || innerHeight, c = CLIPS['film-' + f], q = cover(c.w, c.h, w, h);
    const P = labs.map((e) => { const p = L[e.dataset.k!]; return { e, x: q.x + p[0] * q.w, y: q.y + p[1] * q.h, W: e.offsetWidth, tx: 0, ty: 0, top: true }; });
    // labels sit in clear rows above and below the parts, each straight over its own point as far as the neighbours allow
    const m = f === 'mobile', low = m ? ['comp', 'fan'] : ['comp', 'fan']; for (const p of P) p.top = !low.includes(p.e.dataset.k!);
    for (const top of [true, false]) {
      const R = P.filter((p) => p.top === top).sort((a, b) => a.x - b.x), gap = m ? 14 : 34; let edge = m ? 14 : 40; for (const p of R) { p.tx = Math.max(edge, p.x - p.W / 2); edge = p.tx + p.W + gap; }
      let lim = w - (m ? 14 : 40); for (const p of [...R].reverse()) { p.tx = Math.min(p.tx, lim - p.W); lim = p.tx - gap; } R.forEach((p, i) => { p.ty = top ? h * (m ? .125 : .13) + (m ? (i % 2) * 40 : 0) : h * (m ? .86 : .89); });
    }
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`); svg.innerHTML = P.map((p) => { const lx = p.tx + p.W / 2, ly = p.top ? p.ty + 30 : p.ty - 6; return `<path d="M${lx} ${ly}L${p.x} ${p.y}"/><circle cx="${p.x}" cy="${p.y}" r="3"/>`; }).join('');
    for (const p of P) p.e.style.transform = `translate(${p.tx}px,${p.ty}px)`;
  }
  const start = () => { fr?.destroy(); f = fmt(); fr = new Frames('film-' + f, f === 'mobile' ? 12 : 14); fr.onframe = () => { dirty = true; }; fr.load(); dirty = true; };
  // While the film moves, two neighbours are mixed, so it glides on any screen rate; at rest one clean picture stays.
  const draw = (dir: number, live: number) => {
    const { w, h, d } = size(cv), i = pos * (fr!.n - 1), p = live > 0 ? fr!.pair(i, dir) : undefined, b = p ? p.a : fr!.at(i, dir); if (!b) return; const q = cover(b.width, b.height, w, h); q.y += (h - q.h) / 2 * (1 - smooth(pos, .02, .09)); /* on low screens the opening shows the foot of the picture: the lit seam stays above the lettering */ if (b.height > b.width) { const up = Math.min(0, .14 * q.h - 164 - (w - 40) / 6.2) * (1 - smooth(pos, .02, .09)); q.y += up; if (up) { cx.fillStyle = '#100c0a'; cx.fillRect(0, 0, w * d, h * d); } } /* same on phones, see --up in style.css */ const put = (m: ImageBitmap) => cx.drawImage(m, q.x * d, q.y * d, q.w * d, q.h * d); cx.imageSmoothingQuality = 'high';
    if (p) { const k = p.k + (Math.round(p.k) - p.k) * (1 - live); if (k < .97) put(p.a); if (k > .03) { cx.globalAlpha = k >= .97 ? 1 : k; put(p.b); cx.globalAlpha = 1; } dirty = live < 1; } else { put(b); dirty = !fr!.exact(i) && !!fr; }
    cv.classList.add('on'); seen++;
  };
  start(); ScrollTrigger.create({ trigger: sec, start: 'top top', end: 'bottom bottom', onUpdate: (s) => { goal = s.progress; } });
  visible(sec, (v) => { on = v; if (!v) fr?.rest(); dirty = true; }); let to = 0; addEventListener('resize', () => { clearTimeout(to); to = window.setTimeout(() => { if (fmt() !== f) start(); dirty = true; }, 120); });
  let t0 = performance.now(); const tick = (t: number) => { requestAnimationFrame(tick); const dt = Math.min(.1, (t - t0) / 1000); t0 = t; if (!on || !fr) return; const dl = goal - pos, was = pos * (fr.n - 1); pos = Math.abs(dl) < 1e-5 ? goal : pos + dl * (1 - Math.exp(-dt / .17)); const v = Math.abs(pos * (fr.n - 1) - was) / Math.max(dt, .004), live = clamp((v - .4) / 2.5); if (v > .02 || dirty) draw(dl, live); if (dl !== 0 || dirty) { words(pos); onpos(pos); labels(pos); } if (!clicked && pos > .012) { clicked = true; click(); } };
  words(0); labels(0); requestAnimationFrame(tick);
  return { get pos() { return pos; }, near: (p: number) => !!fr?.has(p * (fr.n - 1)), stats: () => ({ ...fr!.stats(), seen }) };
}
