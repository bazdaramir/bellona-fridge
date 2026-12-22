import content from './content.fa.json';
export const C = content;
export const fa = (n: number | string) => String(n).replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[+d]);
export const en = (s: string) => s.replace(/[۰-۹]/g, (d) => String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d))).replace(/[٠-٩]/g, (d) => String('٠١٢٣٤٥٦٧٨٩'.indexOf(d))).replace(/[٫،,]/g, '.').trim();
export const $ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document) => r.querySelector(s) as T;
export const $$ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document) => [...r.querySelectorAll(s)] as T[];
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (x: number, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const saver = !!(navigator as any).connection?.saveData;
export type Fmt = 'desktop' | 'mobile';
export const fmt = (): Fmt => (innerWidth <= innerHeight ? 'mobile' : 'desktop');
export const base = import.meta.env.BASE_URL;
/** Runs cb once when the element is within `margin` of the screen. */
export const near = (el: Element, margin: string, cb: () => void) => { const o = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); cb(); } }, { rootMargin: margin }); o.observe(el); };
/** Tracks whether the element is on screen. */
export const visible = (el: Element, cb: (v: boolean) => void) => new IntersectionObserver((e) => cb(e[e.length - 1].isIntersecting)).observe(el);
