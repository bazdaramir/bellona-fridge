import { $, $$, C, clamp, en, fa, near, reduced, visible } from './util';
import { Frames } from './player';
import { sfx } from './sound';

export function spin() {
  const el = $('#turn'), cv = $<HTMLCanvasElement>('canvas', el), cx = cv.getContext('2d')!; let fr: Frames | undefined, a = 0, v = 0, on = false, down = false, x0 = 0, last = -1, dirty = true;
  near(el, '120% 0px', () => { fr = new Frames('turn', 16); fr.onframe = () => { dirty = true; }; fr.load(); });
  const n = 72, say = () => { const d = Math.round((((a % n) + n) % n) * 5) % 360; el.setAttribute('aria-valuenow', String(d)); el.setAttribute('aria-valuetext', `${fa(d)} ${C.spin.value}`); };
  el.addEventListener('pointerdown', (e) => { down = true; x0 = e.clientX; v = 0; el.classList.add('grab'); if (e.pointerType === 'mouse') el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', (e) => { if (!down) return; const d = (e.clientX - x0) / Math.max(300, el.clientWidth) * n * .62; x0 = e.clientX; a += d; v = v * .6 + d * .4 * 60; dirty = true; });
  for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(k, () => { if (down) say(); down = false; el.classList.remove('grab'); });
  el.addEventListener('keydown', (e) => { const k = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (k) { e.preventDefault(); a = Math.round(a) + k; v = 0; dirty = true; say(); } });
  visible(el, (x) => { on = x; dirty = true; if (!x) fr?.rest(); }); let t0 = 0;
  const tick = (t: number) => { requestAnimationFrame(tick); const dt = Math.min(.05, (t - t0) / 1000); t0 = t; if (!on || !fr) return; if (!down && Math.abs(v) > .15) { a += v * dt; v *= Math.exp(-dt * (reduced ? 20 : 2.6)); dirty = true; if (Math.abs(v) <= .15) say(); } const i = ((Math.round(a) % n) + n) % n; if (i === last && !dirty) return; const b = fr.at(i, v); if (!b) return; cx.drawImage(b, 0, 0, cv.width, cv.height); cv.classList.add('on'); last = i; dirty = !fr.exact(i); };
  requestAnimationFrame(tick); return { get angle() { return a; }, stats: () => fr?.stats() };
}

const TINT: Record<string, string> = { cream: '#100C0A', graphite: '#0D0D0F', green: '#0A0F0B' };
export function finish() {
  const sec = $('#finish'), box = $('#fin'), names = C.finish.items.map(([k]) => k), pics = Object.fromEntries(names.map((k) => [k, $('.f-' + k, box)])); let now = 'cream', px = 0, py = 0, z = 1, anim: Animation | undefined;
  pics.cream.style.zIndex = '1';
  const set = (k: string, x?: number, y?: number) => {
    if (k === now) return; const r = box.getBoundingClientRect(); px = x ?? r.width / 2; py = y ?? r.height * .5; anim?.finish(); now = k; const p = pics[k]; p.style.zIndex = String(++z); const R = Math.hypot(Math.max(px, r.width - px), Math.max(py, r.height - py));
    if (!reduced) anim = p.animate([{ clipPath: `circle(0px at ${px}px ${py}px)` }, { clipPath: `circle(${R}px at ${px}px ${py}px)` }], { duration: 1050, easing: 'cubic-bezier(.45,.05,.2,1)' }); sec.style.setProperty('--tint', TINT[k]); document.documentElement.dataset.finish = k; $<HTMLInputElement>(`#finish input[value=${k}]`).checked = true; $('img', p).setAttribute('alt', `${C.finish.alt} ${C.finish.items.find(([a]) => a === k)![1]}`); names.filter((q) => q !== k).forEach((q) => $('img', pics[q]).setAttribute('alt', '')); const o = $<HTMLInputElement>(`#flow input[value=${k}]`); if (o) o.checked = true; sfx.tick();
  };
  $$<HTMLInputElement>('#finish input').forEach((i) => i.addEventListener('change', () => { const r = box.getBoundingClientRect(), s = i.nextElementSibling!.getBoundingClientRect(); set(i.value, clamp(s.x + s.width / 2 - r.x, 0, r.width), clamp(s.y + s.height / 2 - r.y, 0, r.height)); }));
  box.addEventListener('click', (e) => { const r = box.getBoundingClientRect(); set(names[(names.indexOf(now) + 1) % 3], e.clientX - r.x, e.clientY - r.y); }); return { get now() { return now; } };
}

/** Real dimensions in centimetres; 5 cm free on each side, above and behind. */
const D = { w: 91, h: 183, d: 74 }, FREE = 5, NEED = { w: D.w + 2 * FREE, h: D.h + FREE, d: D.d + FREE };
export function fit() {
  const svg = $('#fit-svg'), msg = $('#fit-msg'), F = C.fit, num = (v: number) => fa(+v.toFixed(1)).replace('.', '٫');
  const run = () => {
    const v = Object.fromEntries((['w', 'h', 'd'] as const).map((k) => { const i = $<HTMLInputElement>('#fit-' + k), n = parseFloat(en(i.value)); const ok = /^\d+(\.\d+)?$/.test(en(i.value)) && n >= 30 && n <= 400; i.setAttribute('aria-invalid', String(!ok)); return [k, ok ? n : NaN]; })) as Record<'w' | 'h' | 'd', number>;
    const bad = Object.values(v).some(Number.isNaN), miss = (['w', 'h', 'd'] as const).filter((k) => v[k] < NEED[k]);
    msg.className = bad ? 'bad' : miss.length ? 'no' : 'yes'; msg.innerHTML = bad ? `<p>${F.bad}</p>` : miss.length ? `<strong>${F.no}</strong>${miss.map((k) => `<p>${F.need[k].replace('{n}', num(NEED[k] - v[k]))}</p>`).join('')}` : `<strong>${F.yes}</strong><p>${F.yesMore}</p>`; if (bad) return;
    // one scale for both views
    const gap = 70, s = Math.min((900 - 3 * gap) / (Math.max(v.w, D.w) + Math.max(v.d, D.d)), (560 - 118) / Math.max(v.h, D.h)), base = 500, fw = Math.max(v.w, D.w) * s, dw = Math.max(v.d, D.d) * s, off = (900 - fw - dw - gap) / 2, cx = off + fw / 2, sx = off + fw + gap;
    const R = (x: number, y: number, w: number, h: number, c: string) => `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" class="${c}"/>`, dim = (x1: number, x2: number, y: number, t: string, c = '') => `<path class="dim ${c}" d="M${x1} ${y}H${x2}M${x1} ${y - 5}v10M${x2} ${y - 5}v10"/><text class="${c}" x="${(x1 + x2) / 2}" y="${y + 23}">${t}</text>`, vdim = (y1: number, y2: number, x: number, t: string, c = '') => `<path class="dim ${c}" d="M${x} ${y1}V${y2}M${x - 5} ${y1}h10M${x - 5} ${y2}h10"/><text class="${c}" transform="translate(${x - 10} ${(y1 + y2) / 2}) rotate(-90)">${t}</text>`;
    const mx = cx - D.w * s / 2, mt = base - D.h * s, c = (k: 'w' | 'h' | 'd') => (miss.includes(k) ? 'warn' : ''), wall = sx + v.d * s, bx = wall - (FREE + D.d) * s; // in the side view the wall is on the right
    svg.innerHTML = `<path class="floor" d="M${off - 24} ${base}H${sx + dw + 24}"/>` + R(cx - v.w * s / 2, base - v.h * s, v.w * s, v.h * s, 'space ' + (miss.includes('w') || miss.includes('h') ? 'warn' : '')) + R(mx - FREE * s, mt - FREE * s, (D.w + 2 * FREE) * s, (D.h + FREE) * s, 'free') + R(mx, mt, D.w * s, D.h * s, 'mac') + `<path class="line" d="M${cx} ${mt}V${base - 80 * s}M${mx} ${base - 80 * s}h${D.w * s}M${mx} ${base - 45 * s}h${D.w * s}"/>` + R(mx + 11 * s, base - 142.5 * s, 20 * s, 35 * s, 'nic') + dim(cx - v.w * s / 2, cx + v.w * s / 2, base + 16, num(v.w), c('w')) + vdim(base - v.h * s, base, off - 14 + Math.min(0, (fw - v.w * s) / 2), num(v.h), c('h'))
      + R(sx, base - v.h * s, v.d * s, v.h * s, 'space ' + (miss.includes('d') || miss.includes('h') ? 'warn' : '')) + R(bx, mt - FREE * s, NEED.d * s, NEED.h * s, 'free') + R(bx, mt, D.d * s, D.h * s, 'mac') + `<path class="line" d="M${bx + 7 * s} ${mt}V${base}"/><path class="wall" d="M${wall} ${base - v.h * s}V${base}"/>` + dim(sx, sx + v.d * s, base + 16, num(v.d), c('d')) + `<text class="cap" x="${cx}" y="26">${F.front}</text><text class="cap" x="${sx + dw / 2}" y="26">${F.side}</text>`;
  };
  $$('#fit-form input').forEach((i) => i.addEventListener('input', run)); $('#fit-form').addEventListener('submit', (e) => e.preventDefault()); run();
}

export function accordion() { $$<HTMLButtonElement>('.acc button').forEach((b) => b.addEventListener('click', () => { const o = b.getAttribute('aria-expanded') !== 'true', a = document.getElementById(b.getAttribute('aria-controls')!)!; b.setAttribute('aria-expanded', String(o)); a.classList.toggle('on', o); a.inert = !o; sfx.tick(); })); }

export function order(lock: (v: boolean) => void) {
  const O = C.order, dlg = $<HTMLDialogElement>('#flow'), st = $$('.st', dlg), next = $<HTMLButtonElement>('#flow-next'), back = $<HTMLButtonElement>('#flow-back'), q = $('#flow-q'), val = (k: string) => $<HTMLInputElement>('#o-' + k).value.trim(); let s = 0, edit = false, from: HTMLElement | undefined;
  const color = () => C.finish.items.find(([k]) => k === $<HTMLInputElement>('#flow input[name=o-finish]:checked').value)![1];
  const go = (i: number, focus = true) => {
    s = i; st.forEach((e, k) => { e.hidden = k !== i; }); q.textContent = O.q[i]; $('#flow-step').textContent = `${O.of.replace('{a}', fa(i + 1)).replace('{b}', fa(5))}: ${O.steps[i]}`; $<HTMLProgressElement>('progress', dlg).value = i + 1; next.textContent = i === 3 ? O.submit : i === 4 ? O.again : O.next; back.hidden = i === 0 || i === 4;
    if (i === 3) { const d = $('#o-review'); d.replaceChildren(...[[O.color, color(), 0], [O.city, val('city'), 1], [O.name, val('name'), 2], [O.mobile, fa(en(val('mobile'))), 2]].map(([a, b, k]) => { const r = document.createElement('div'), t = document.createElement('dt'), v = document.createElement('dd'), e = document.createElement('button'); t.textContent = a as string; v.textContent = b as string; e.type = 'button'; e.textContent = O.edit; e.setAttribute('aria-label', `${O.edit} ${a}`); e.addEventListener('click', () => { edit = true; go(k as number); }); r.append(t, v, e); return r; })); }
    if (focus) (i === 1 || i === 2 ? $<HTMLInputElement>('input', st[i]) : q).focus({ preventScroll: true });
  };
  const err = (k: 'city' | 'name' | 'mobile', bad: boolean) => { $('#e-' + k).textContent = bad ? O.err[k] : ''; $('#o-' + k).setAttribute('aria-invalid', String(bad)); return bad; };
  const valid = () => { if (s === 1 && err('city', val('city').length < 2)) return $('#o-city').focus(), false; if (s === 2) { const a = err('name', val('name').length < 2), b = err('mobile', !/^09\d{9}$/.test(en(val('mobile')).replace(/[\s-]/g, ''))); if (a || b) return $(a ? '#o-name' : '#o-mobile').focus(), false; } return true; };
  $('form', dlg).addEventListener('submit', (e) => { e.preventDefault(); if (s === 4) return dlg.close(); if (!valid()) return; sfx.click(); go(edit && s < 3 ? 3 : s + 1); edit = false; });
  back.addEventListener('click', () => { edit = false; go(s - 1); }); $('#flow-close').addEventListener('click', () => dlg.close()); dlg.addEventListener('close', () => { lock(false); if (s === 4) { $<HTMLFormElement>('form', dlg).reset(); s = 0; } from?.focus({ preventScroll: true }); });
  $$('#order-open, [data-order]').forEach((b) => b.addEventListener('click', () => { from = b; dlg.showModal(); lock(true); go(s === 4 ? 0 : s, false); q.focus(); }));
  for (const k of ['city', 'name', 'mobile'] as const) $('#o-' + k).addEventListener('input', () => err(k, false)); go(0, false);
}
