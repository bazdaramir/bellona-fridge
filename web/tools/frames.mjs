// Encodes rendered PNG frames to AVIF and WebP and writes src/frames.json. node tools/frames.mjs [preview] [clip ...]
import sharp from 'sharp'; import fs from 'node:fs'; import path from 'node:path';
const a = process.argv.slice(2), pv = a.includes('preview'), only = a.filter((x) => x !== 'preview'), R = '../renders', src = pv ? `${R}/preview` : `${R}/final`, out = 'public/frames', FM = { desktop: [1920, 1080], mobile: [900, 1600] };
const REGION = JSON.parse(fs.readFileSync('tools/regions.json', 'utf8')); sharp.concurrency(2); sharp.cache(false);
const Q = { film: { desktop: [50, 70], mobile: [47, 66] }, def: { desktop: [52, 72], mobile: [49, 68] } };
const man = fs.existsSync('src/frames.json') ? JSON.parse(fs.readFileSync('src/frames.json', 'utf8')) : {}, total = {};
const INK = [0x10, 0x0c, 0x0a], LUT = INK.map((k) => Uint8Array.from({ length: 256 }, (_, v) => Math.round(v + k * (255 - v) / 255))); const jobs = []; const enc = async (p, o, q, W, H) => { fs.mkdirSync(path.dirname(o), { recursive: true }); // The set is #100C0A, not black: a screen blend lifts the empty dark to the page colour, so frames melt into the page and blacks do not band.
  if (fs.existsSync(o + '.avif') && fs.existsSync(o + '.webp') && fs.statSync(o + '.webp').mtimeMs > fs.statSync(p).mtimeMs) return;
  let m = sharp(p).removeAlpha(); if (pv) m = m.resize(W, H, { kernel: 'cubic', fit: 'fill' }); const px = await m.toColourspace('srgb').raw().toBuffer({ resolveWithObject: true }); for (let i = 0; i < px.data.length; i += 3) { px.data[i] = LUT[0][px.data[i]]; px.data[i + 1] = LUT[1][px.data[i + 1]]; px.data[i + 2] = LUT[2][px.data[i + 2]]; } if (px.info.channels !== 3) throw new Error(p); const { width, height, channels } = px.info, im = () => sharp(px.data, { raw: { width, height, channels } });          // not px.info itself: its premultiplied flag burns the colours
  // fine fixed grain in the darks only, then the best quality that stays under the size limit: smooth blacks, no flicker
  let s = 7; for (let i = 0; i < px.data.length; i += 3) { s = (s * 1103515245 + 12345) & 0x7fffffff; const l = px.data[i + 1]; if (l > 90) continue; const n = 2.5 * (1 - l / 90) * (((s >> 8) & 255) / 255 + ((s >> 16) & 255) / 255 - 1); for (let k = 0; k < 3; k++) px.data[i + k] = Math.max(0, Math.round(px.data[i + k] + n)); }
  const cap = width * height * .042, best = async (ext, qs, mk) => { let b; for (const x of qs) { b = await mk(x).toBuffer(); if (b.length <= cap) break; } fs.writeFileSync(o + ext, b); };
  await best('.avif', [82, 72, 62, q[0]], (x) => im().avif({ quality: x, effort: 4, chromaSubsampling: '4:2:0', bitdepth: 8 })); await best('.webp', [90, 82, q[1]], (x) => im().webp({ quality: x, effort: 4, smartSubsample: true }));
  const mean = [0, 0, 0]; for (let i = 0; i < px.data.length; i++) mean[i % 3] += px.data[i]; for (const e of ['.avif', '.webp']) { const { channels: c } = await sharp(o + e).stats(); if (c.some((v, k) => k < 3 && Math.abs(v.mean - mean[k] / (width * height)) > 4)) throw new Error('colour drift ' + o + e); }
};
for (const d of fs.existsSync(src) ? fs.readdirSync(src) : []) {
  const [clip, f] = d.split('_'); if (only.length && !only.includes(clip)) continue; const files = fs.readdirSync(`${src}/${d}`).filter((x) => /^\d+\.png$/.test(x)).sort(); if (!files.length) continue;
  const name = clip === 'turn' ? 'turn' : `${clip}-${f}`, [W, H] = clip === 'turn' ? [1120, 1400] : FM[f], r = REGION[clip]?.[f], w = r ? Math.round((r[1] - r[0]) * W) : W, h = r ? Math.round((r[3] - r[2]) * H) : H;
  man[name] = { n: files.length, w, h, ...(r ? { region: [r[0], +(1 - r[3]).toFixed(4), r[1], +(1 - r[2]).toFixed(4)] } : {}) };
  const E = `${R}/extra/${d}`, ex = fs.existsSync(E) ? fs.readdirSync(E).filter((x) => /^\d+_\d\d\.png$/.test(x)).sort() : [];   // true frames between the numbered ones
  if (ex.length) man[name].x = ex.map((x) => +x.slice(0, 4) * 100 + +x.slice(5, 7)); for (const x of ex) jobs.push(() => enc(`${E}/${x}`, `${out}/${name}/${x.slice(1, 7)}`, (Q[clip] || Q.def)[f], w, h));
  files.forEach((x, i) => jobs.push(() => enc(`${src}/${d}/${x}`, `${out}/${name}/${String(i).padStart(3, '0')}`, (Q[clip] || Q.def)[f] || Q.def.desktop, w, h)));
}
const S = fs.existsSync(`${R}/stills`) && !pv ? `${R}/stills` : `${R}/stills_pv`;
if ((!only.length || only.includes('stills')) && fs.existsSync(S)) for (const x of fs.readdirSync(S).filter((x) => /-(desktop|mobile)\.png$/.test(x))) {
  const n = x.slice(0, -4), f = n.endsWith('mobile') ? 'mobile' : 'desktop', fam = n.startsWith('family'), [W, H] = fam ? (f === 'mobile' ? [1080, 1440] : [2400, 1000]) : FM[f];
  if (n.startsWith('front-')) { man[n] = { n: 1, w: W, h: H }; jobs.push(() => enc(`${S}/${x}`, `${out}/${n}/000`, [62, 80], W, H)); } else jobs.push(() => enc(`${S}/${x}`, `public/stills/${n}`, [60, 78], W, H));
}
for (const f of ['desktop', 'mobile']) { const p = `${src}/film_${f}/0000.png`; if (fs.existsSync(p)) jobs.push(() => enc(p, `public/stills/film0-${f}`, [62, 80], ...FM[f])); }
fs.mkdirSync('public/stills', { recursive: true }); let k = 0; await Promise.all(Array.from({ length: 6 }, async () => { while (jobs.length) { await jobs.shift()(); if (++k % 100 === 0) console.log(k); } }));
fs.writeFileSync('src/frames.json', JSON.stringify(man));
for (const d of fs.readdirSync(out)) { const t = { avif: 0, webp: 0, n: 0 }; for (const x of fs.readdirSync(`${out}/${d}`)) { t[x.slice(-4)] += fs.statSync(`${out}/${d}/${x}`).size; t.n++; } total[d] = `${t.n / 2} frames, avif ${(t.avif / 1e6).toFixed(2)} MB (${(t.avif / t.n * 2 / 1e3).toFixed(0)} KB each), webp ${(t.webp / 1e6).toFixed(2)} MB`; } console.table(total);
