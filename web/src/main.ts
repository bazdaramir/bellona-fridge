import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { $, $$, C, reduced } from './util';
import { film } from './film';
import { machine } from './machine';
import { accordion, finish, fit, order, spin } from './sections';
import { sfx, toggle } from './sound';
import { play } from './play';

gsap.registerPlugin(ScrollTrigger); ScrollTrigger.config({ ignoreMobileResize: true }); document.documentElement.classList.add('js');
const lenis = reduced ? null : new Lenis({ lerp: .14, anchors: false });
if (lenis) { lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); }
const F = film(() => sfx.click()), M = machine(), S = spin(), N = finish(); fit(); accordion(); order((v) => (v ? lenis?.stop() : lenis?.start()));

// Links jump straight to their section: scrubbing 800vh of film on the way would only be a delay.
$$<HTMLAnchorElement>('a[href^="#"]').forEach((a) => a.addEventListener('click', (e) => { const t = $(a.getAttribute('href')!); if (!t) return; e.preventDefault(); const y = a.getAttribute('href') === '#top' ? 0 : t.getBoundingClientRect().top + scrollY; if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else scrollTo(0, y); history.replaceState(null, '', a.getAttribute('href')!); const h = $('h2,h1', t) as HTMLElement | null; if (h && t.id !== 'top') { h.tabIndex = -1; h.focus({ preventScroll: true }); } }));

const P = play(lenis, F);
const head = $('#head'); let y = scrollY; addEventListener('scroll', () => { const n = scrollY; if (Math.abs(n - y) < 6) return; head.classList.toggle('hide', n > y && n > 90); head.classList.toggle('solid', n > innerHeight * .5); y = n; }, { passive: true }); head.addEventListener('focusin', () => head.classList.remove('hide'));
const snd = $('#sound'); snd.addEventListener('click', async () => { const v = await toggle(); snd.setAttribute('aria-pressed', String(v)); snd.title = v ? C.nav.soundOn : C.nav.soundOff; });

if (!reduced) {
  $$('.strength, #end').forEach((s) => { gsap.fromTo($('img', s), { scale: 1.12 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: s, start: 'top bottom', end: 'bottom top', scrub: true } }); });
  $$('.strength h2, #end .huge').forEach((h) => { gsap.fromTo(h, { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 1.1, ease: 'power3.out', scrollTrigger: { trigger: h, start: 'top 88%', toggleActions: 'play none none reverse' } }); });
}
document.fonts?.ready.then(() => ScrollTrigger.refresh());
Object.assign(window, { __b: { F, M, S, N, P, lenis } });
