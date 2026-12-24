import { $, $$, C, clamp, fa, fmt, near, reduced, smooth, visible, type Fmt } from './util';
import { CLIPS, Frames, cover, size, type Fit } from './player';
import { Mist } from './mist';
import { level, sfx } from './sound';
import track from './track.json';
type Part = 'doors' | 'drawer' | 'ice' | 'inside';
type TD = { frames: { d: number[]; f: number }[]; hit: Record<'doors' | 'drawer' | 'niche' | 'body', number[]> };
const T = (track as unknown as { doors: Record<Fmt, TD> }).doors, M = C.machine, FPS = 25;

/** matrix3d that maps a w x h box onto four corners (tl, tr, br, bl). */
function quad(w: number, h: number, p: number[]) {
  const [x0, y0, x1, y1, x2, y2, x3, y3] = p, dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, D = dx1 * dy2 - dx2 * dy1 || 1e-6, g = (sx * dy2 - dx2 * sy) / D, k = (dx1 * sy - sx * dy1) / D;
  return `matrix3d(${[(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, 0, g / w, (x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1].map((v) => v.toFixed(7)).join()})`;
}
export function machine() {
  const sec = $('#machine'), stage = $('#stage'), cv = $<HTMLCanvasElement>('#m-canvas'), cx = cv.getContext('2d', { alpha: false })!, disp = $('#disp'), deg = $('#deg'), dial = $('#dial'), alarm = $('#alarm'), ping = $('#ping'), say = $('#say'), mist = new Mist($<HTMLCanvasElement>('#m-mist'));
  let f: Fmt = fmt(), clips: Record<string, Frames> = {}, active: Part | null = null, pos = 0, dir = 1, queue: Part | null = null, loop = 0, temp = 4, on = false, dirty = true, openAt = 0, fade = 0, fit: Fit = { x: 0, y: 0, w: 1, h: 1 }, loading = false, haze = 0;
  const btn = (p: Part) => $<HTMLButtonElement>(`[data-act=${p}]`), end = (p: Part) => (p === 'inside' ? CLIPS['xin-' + f].n : CLIPS[p + '-' + f].n) - 1;
  const load = () => { if (loading) return; loading = true; for (const k in clips) clips[k].destroy(); clips = {}; for (const [k, keep] of [['front', 1], ['doors', 12], ['drawer', 8], ['ice', 10], ['xin', 6], ['xloop', 16]] as const) { const c = clips[k] = new Frames(`${k}-${f}`, keep); c.onframe = () => { dirty = true; }; } clips.front.load().then(() => clips.doors.load()).then(() => Promise.all([clips.drawer.load(3), clips.ice.load(3)])).then(() => clips.xin.load()).then(() => clips.xloop.load()); };
  const labels = () => {
    const up = (p: Part) => active === p && dir > 0; for (const [p, a, b] of [['doors', M.doorsOpen, M.doorsClose], ['drawer', M.drawerOpen, M.drawerClose], ['inside', M.inside, M.insideClose]] as const) { $('span', btn(p)).textContent = up(p) ? b : a; btn(p).setAttribute('aria-pressed', String(up(p))); } btn('ice').setAttribute('aria-pressed', String(up('ice')));
  };
  const tell = (p: Part, o: boolean) => { say.textContent = (M.say as Record<string, string>)[p + (o ? 1 : 0)]; };
  const begin = (p: Part) => { active = p; dir = 1; pos = 0; loop = 0; fade = 0; if (p === 'doors') sfx.release(); if (p === 'drawer') sfx.rail(); if (p === 'ice') sfx.ice(); if (p === 'inside') sfx.click(); if (p !== 'ice' && p !== 'inside') setTimeout(() => sfx.tick(), 60); labels(); dirty = true; };
  const back = () => { if (dir < 0) return; dir = -1; if (active === 'drawer') sfx.rail(); if (active === 'inside') pos = Math.min(pos, end('inside')); labels(); dirty = true; };
  /** One part at a time: a second tap turns the same part round from its current frame, another part waits for it to close. */
  function act(p: Part) {
    if (!loading) load(); if (!active) return begin(p);
    if (active === p) { queue = null; if (dir > 0) back(); else { dir = 1; if (p === 'doors') sfx.release(); if (p === 'drawer') sfx.rail(); labels(); } return; }
    queue = p; back();
  }
  const setTemp = (t: number, quiet = false) => { t = clamp(Math.round(t), 1, 8); if (t === temp) return; temp = t; const s = `${fa(t)} ${M.degree}`; $('b', deg).textContent = fa(t); $('#t-out').textContent = s; dial.setAttribute('aria-valuenow', String(t)); dial.setAttribute('aria-valuetext', s); deg.classList.remove('bump'); void deg.offsetWidth; deg.classList.add('bump'); level(t); if (!quiet) sfx.tick(); dirty = true; };

  const at = (p: number[]) => { const o: number[] = []; for (let i = 0; i < p.length; i += 2) o.push(fit.x + p[i] * fit.w, fit.y + p[i + 1] * fit.h); return o; };
  function place() {
    const F = T[f].frames, k = active === 'doors' ? clamp(Math.round(pos), 0, F.length - 1) : 0, q = F[k], p = at(q.d), away = q.f < .22, body = at(T[f].hit.body);
    if (away) { const w = Math.max(92, (at(F[0].d)[2] - at(F[0].d)[0]) * 1.25), h = w * .45, x = f === 'mobile' ? body[0] : Math.max(12, fit.x + .298 * fit.w - w - 14), y = f === 'mobile' ? body[1] - h - 14 : body[1] + (body[3] - body[1]) * .19; disp.style.transform = `translate(${x}px,${y}px) scale(${w / 200})`; dial.style.transform = `translate(${x + w / 2}px,${y + h / 2}px)`; dial.style.width = `${w}px`; dial.style.height = `${Math.max(48, h)}px`; }
    else { disp.style.transform = quad(200, 90, p); const w = Math.max(56, p[2] - p[0]), h = Math.max(48, p[5] - p[1]); dial.style.width = `${w}px`; dial.style.height = `${h}px`; dial.style.transform = `translate(${(p[0] + p[4]) / 2}px,${(p[1] + p[5]) / 2}px)`; }
    disp.classList.toggle('float', away); sec.classList.toggle('away', away); disp.style.opacity = active === 'inside' ? String(1 - .75 * clamp(pos / 15)) : String(away ? smooth(q.f, .22, -.2) : smooth(q.f, .22, .5));
  }
  /** Clips cover only the part of the picture that changes; their edges melt into the still, because the light in the room changes too. */
  const pc = document.createElement('canvas'), px = pc.getContext('2d')!;
  function feather(b: ImageBitmap, r: number[], W: number, H: number) {
    if (pc.width !== W || pc.height !== H) { pc.width = W; pc.height = H; } px.globalCompositeOperation = 'copy'; px.drawImage(b, 0, 0, W, H); px.globalCompositeOperation = 'destination-out'; const e = Math.min(W, H) * .075;
    const cut = (x0: number, y0: number, x1: number, y1: number) => { const g = px.createLinearGradient(x0, y0, x1, y1); for (let k = 0; k <= 6; k++) { const t = k / 6; g.addColorStop(t, `rgba(0,0,0,${1 - t * t * (3 - 2 * t)})`); } px.fillStyle = g; px.fillRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0) || W, Math.abs(y1 - y0) || H); };
    if (r[0] > 0) cut(0, 0, e, 0); if (r[2] < 1) cut(W, 0, W - e, 0); if (r[1] > 0) cut(0, 0, 0, e); if (r[3] < 1) cut(0, H, 0, H - e); return pc;
  }
  function draw() {
    const { w, h, d } = size(cv), c = CLIPS['front-' + f]; fit = cover(c.w, c.h, w, h); dirty = false;
    const put = (n: string, i: number, a = 1) => {
      const F = clips[n], b = F?.at(i, dir); if (!b) { dirty = true; return; } if (!F.exact(i)) dirty = true; const r = F.clip.region, box = (r || [0, 0, 1, 1]), X = (fit.x + box[0] * fit.w) * d, Y = (fit.y + box[1] * fit.h) * d, W = (box[2] - box[0]) * fit.w * d, H = (box[3] - box[1]) * fit.h * d;
      cx.globalAlpha = a; if (r) cx.drawImage(feather(b, r, Math.round(W), Math.round(H)), X, Y, W, H); else cx.drawImage(b, X, Y, W, H); cx.globalAlpha = 1;
    };
    cx.imageSmoothingQuality = 'high'; put('front', 0);
    if (active === 'inside') { if (pos >= end('inside')) put('xloop', Math.floor(loop) % CLIPS['xloop-' + f].n); else put('xin', pos); }
    else if (active === 'ice') put('ice', dir > 0 ? pos : end('ice'), 1 - fade); else if (active) put(active, pos);
    place(); if (clips.front.stats().decoded) cv.classList.add('on');
  }
  function step(dt: number) {
    if (active) {
      const e = end(active);
      if (active === 'ice' && dir < 0) { fade += dt / .35; dirty = true; if (fade >= 1) done(); }
      else if (dir > 0 && pos < e) { const was = pos; pos = Math.min(e, pos + dt * FPS); dirty = true; if (was < e && pos === e) { tell(active, true); openAt = performance.now(); if (active === 'doors') sfx.tick(); } }
      else if (dir < 0) { pos = Math.max(0, pos - dt * FPS * 1.12); dirty = true; if (pos === 0) { if (active === 'doors' || active === 'drawer') sfx.shut(); done(); } }
      if (active === 'inside' && dir > 0 && pos >= e) { loop += dt * (11 + (8 - temp) * 3.4); dirty = true; }
    }
    const late = active === 'doors' && dir > 0 && pos >= end('doors') && performance.now() - openAt > alarmAfter; if (late !== alarm.classList.contains('on')) { alarm.classList.toggle('on', late); deg.classList.toggle('off', late); alarm.textContent = late ? M.alarm : ''; if (late) sfx.click(); }
  }
  let alarmAfter = 20000;
  function done() { const p = active!; active = null; pos = 0; fade = 0; tell(p, false); const q = queue; queue = null; labels(); dirty = true; if (q) begin(q); }

  // ---- touch: a tap acts on the part under the finger; swipes keep scrolling the page
  const where = (e: MouseEvent): Part | null => {
    const r = cv.getBoundingClientRect(), u = (e.clientX - r.left - fit.x) / fit.w, v = (e.clientY - r.top - fit.y) / fit.h, H = T[f].hit, inn = (b: number[], m = 0) => u > b[0] - m && u < b[2] + m && v > b[1] - m && v < b[3] + m;
    if (active === 'inside') return inn(H.body, .02) ? 'inside' : null; if (!(active === 'doors' && pos > 6) && inn(H.niche, .008)) return 'ice'; if (active === 'drawer' && inn([H.drawer[0] - .02, H.drawer[1] - .03, H.drawer[2] + .02, H.drawer[3] + .12])) return 'drawer'; if (inn(H.drawer)) return 'drawer';
    const s = active === 'doors' ? .16 : 0; return inn([H.doors[0] - s, H.doors[1] - .02, H.doors[2] + s, H.doors[3]]) ? 'doors' : null;
  };
  stage.addEventListener('click', (e) => { if (dial.contains(e.target as Node)) return; const p = where(e); const r = stage.getBoundingClientRect(); ping.style.transform = `translate(${e.clientX - r.left}px,${e.clientY - r.top}px)`; ping.classList.remove('go'); void ping.offsetWidth; ping.classList.add('go'); if (p) { act(p); draw(); } });
  stage.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') stage.style.cursor = where(e) ? 'pointer' : ''; });
  let y0 = 0, t0 = 0, drag = false;
  dial.addEventListener('pointerdown', (e) => { drag = true; y0 = e.clientY; t0 = temp; dial.setPointerCapture(e.pointerId); disp.classList.add('hot'); dial.classList.add('hot'); sfx.tick(); e.preventDefault(); dial.focus({ preventScroll: true }); });
  dial.addEventListener('pointermove', (e) => { if (drag) setTemp(t0 + (y0 - e.clientY) / 22); });
  for (const k of ['pointerup', 'pointercancel']) dial.addEventListener(k, () => { drag = false; disp.classList.remove('hot'); dial.classList.remove('hot'); });
  dial.addEventListener('keydown', (e) => { const k = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); setTemp(temp + k); } else if (e.key === 'Home') { e.preventDefault(); setTemp(1); } else if (e.key === 'End') { e.preventDefault(); setTemp(8); } });
  $$('[data-act]').forEach((b) => b.addEventListener('click', () => act(b.dataset.act as Part))); $$('[data-t]').forEach((b) => b.addEventListener('click', () => { setTemp(temp + +b.dataset.t!); say.textContent = `${fa(temp)} ${M.degree}`; }));

  near(sec, '150% 0px', load); visible(sec, (v) => { on = v; dirty = true; if (!v) for (const k in clips) clips[k].rest(); });
  let to = 0; addEventListener('resize', () => { clearTimeout(to); to = window.setTimeout(() => { if (fmt() !== f) { f = fmt(); active = null; queue = null; pos = 0; loading = false; labels(); load(); } dirty = true; }, 120); });
  let last = performance.now(); const tick = (t: number) => { requestAnimationFrame(tick); const dt = Math.min(.05, (t - last) / 1000); last = t; if (!on || !loading) return; step(dt); if (dirty) draw();
    const o = active === 'doors' ? smooth(pos / 39, .25, .9) : 0; if (o > 0 || haze > 0) { haze = o; const b = at(T[f].hit.body), W = cv.clientWidth, H = cv.clientHeight, bw = b[2] - b[0], bh = b[3] - b[1]; mist.draw(reduced ? 3 : t / 1000, o, (8 - temp) / 7, [(b[0] + bw * .06) / W, (b[1] + bh * .03) / H, (b[2] - bw * .06) / W, (b[1] + bh * .535) / H]); } };
  requestAnimationFrame(tick);
  return { act, setTemp, get state() { return { active, pos, dir, queue, temp, haze, alarm: alarm.classList.contains('on') }; }, set alarmAfter(v: number) { alarmAfter = v; }, stats: () => Object.fromEntries(Object.entries(clips).map(([k, c]) => [k, c.stats()])) };
}
