import { base, clamp, saver } from './util';
import manifest from './frames.json';
export type Clip = { n: number; w: number; h: number; region?: [number, number, number, number]; x?: number[] };   // x: extra frames between the numbered ones, in hundredths of a frame
export const CLIPS = manifest as unknown as Record<string, Clip>;

let ext: 'avif' | 'webp' = 'avif';
/** Compressed frames stay in memory; only a small window around the playhead is decoded. */
export class Frames {
  readonly n: number; readonly clip: Clip; private seq: number[]; private N: number;       // seq: where every picture sits, counted in base frames
  private blobs: (Blob | undefined)[]; private bmp = new Map<number, ImageBitmap>(); private busy = new Set<number>(); private keep: number; private started = false; private want = 0; private last = -1; private dead = false; private dir = 1; private pos = 0; private rate = 0; private grid = .125;       // grid: distance between the pictures in use, in base frames; wider when the film runs over more pictures than the screen can show
  loaded = 0; onframe?: () => void;
  constructor(private name: string, keep = 14, private stride = saver ? 2 : 1) { this.clip = CLIPS[name]; this.n = this.clip.n; this.seq = [...Array.from({ length: this.n }, (_, i) => i), ...(stride > 1 ? [] : (this.clip.x || []).map((v) => v / 100))].sort((a, b) => a - b); this.N = this.seq.length; this.blobs = new Array(this.N); this.keep = keep; }
  /** Index of the last picture at or before position p. */
  private idx(p: number) { let a = 0, b = this.N - 1; while (a < b) { const m = (a + b + 1) >> 1; if (this.seq[m] <= p + 1e-6) a = m; else b = m - 1; } return a; }
  /** The next picture at least one grid step away from picture i. */
  private next(i: number, dir: number) { const x = this.seq[i] + dir * (this.grid - .01); let j = clamp(i + dir, 0, this.N - 1); while (j > 0 && j < this.N - 1 && (this.seq[j] - x) * dir < 0) j += dir; return j; }
  private near(p: number) { const a = this.idx(p), b = Math.min(a + 1, this.N - 1); return this.seq[b] - p < p - this.seq[a] ? b : a; }
  private url(i: number) { const p = this.seq[i], w = Math.floor(p + 1e-6), h = Math.round((p - w) * 100); return `${base}frames/${this.name}/${String(w).padStart(3, '0')}${h ? '_' + String(h).padStart(2, '0') : ''}.${ext}`; }
  /** First frame, then every 8th, every 4th, then the rest; the extra ones between them come last. */
  private order() { const s = new Set<number>([0]), at = (p: number) => this.idx(p); for (const k of [8, 4, 2, 1]) if (k >= this.stride) for (let i = 0; i < this.n; i += k) s.add(at(i)); s.add(this.N - 1); return [...s]; }
  private extras() { return this.seq.map((_, i) => i).filter((i) => this.seq[i] % 1 > 1e-6).sort((a, b) => (Math.abs(this.seq[a] % 1 - .5) - Math.abs(this.seq[b] % 1 - .5)) || a - b); }
  async load(par = 6) {
    if (this.started) return; this.started = true;
    const q = this.order(); await this.grab(q.shift()!);
    const run = (q: number[]) => Promise.all(Array.from({ length: par }, async () => { while (q.length && !this.dead) { let k = 0; if (this.loaded > this.n / 4) { let d = 1e9; for (let j = 0; j < Math.min(q.length, 400); j++) { const e = Math.abs(q[j] - this.want); if (e < d) { d = e; k = j; } } } await this.grab(q.splice(k, 1)[0]); } }));
    await run(q); await run(this.extras());
  }
  private async grab(i: number, retry = 1): Promise<void> {
    try {
      const r = await fetch(this.url(i)); if (!r.ok) throw new Error(String(r.status)); const b = await r.blob();
      if (i === 0 && ext === 'avif') try { (await createImageBitmap(b)).close(); } catch { ext = 'webp'; return this.grab(0); }
      this.blobs[i] = b; this.loaded++; if (Math.abs(i - this.want) < 5 || this.bmp.size === 0) this.decode(i);
    } catch { if (retry && !this.dead) { await new Promise((r) => setTimeout(r, 600)); return this.grab(i, retry - 1); } }
  }
  private decode(i: number) {
    const b = this.blobs[i]; if (!b || this.bmp.has(i) || this.busy.has(i) || this.busy.size > 5) return; this.busy.add(i);
    createImageBitmap(b).then((m) => { this.busy.delete(i); if (this.dead) return m.close(); this.bmp.set(i, m); this.trim(); this.onframe?.(); }, () => this.busy.delete(i));
  }
  private trim() { while (this.bmp.size > this.keep) { let far = -1, d = -1; for (const k of this.bmp.keys()) { const e = Math.abs(k - this.want) * ((k - this.want) * this.dir < 0 ? 3 : 1); if (e > d && k !== this.last) { d = e; far = k; } } if (far < 0) return; this.bmp.get(far)!.close(); this.bmp.delete(far); } }
  /** The decoded frame closest to i. Asks for i and its neighbours in the direction of travel. */
  at(i: number, dir = 1): ImageBitmap | undefined {
    return this.pick(this.near(clamp(i, 0, this.n - 1)), dir);
  }
  /** Two neighbours around p and how far p is from the first to the second, when both are decoded. Call once per screen frame. */
  pair(p: number, dir = 1): { a: ImageBitmap; b: ImageBitmap; k: number } | undefined {
    p = clamp(p, 0, this.n - 1); const S = this.seq, r = this.idx(p); this.rate += (Math.min(2, Math.abs(p - this.pos)) - this.rate) * .25; this.pos = p; this.grid = .125; while (this.grid < 2 && this.grid * 1.1 < this.rate) this.grid *= 2;
    let i = this.idx(Math.floor(p / this.grid + 1e-6) * this.grid + .006), j = Math.max(this.next(i, 1), Math.min(r + 1, this.N - 1)); if (i > r) i = r; while (i > 0 && !this.blobs[i] && p - S[i] < 2) i--; while (j < this.N - 1 && !this.blobs[j] && S[j] - p < 2) j++;
    this.dir = dir < 0 ? -1 : 1; this.want = p - S[i] > S[j] - p ? j : i; this.decode(this.want); this.decode(i); this.decode(j); this.pick(this.want, dir);
    // the closest decoded ones on both sides will do, as long as they are not far apart
    if (!this.bmp.has(i) || !this.bmp.has(j)) { const far = Math.max(.5, S[j] - S[i]) + 1e-6; let x = -1, y = this.N; for (const k of this.bmp.keys()) { if (k <= r && k > x) x = k; if (k > r && k < y) y = k; } if (x < 0 || y >= this.N || S[y] - S[x] > far) return; i = x; j = y; }
    if (i === j) return; return { a: this.bmp.get(i)!, b: this.bmp.get(j)!, k: (p - S[i]) / (S[j] - S[i]) };
  }
  private pick(i: number, dir: number): ImageBitmap | undefined {
    this.want = i; this.dir = dir < 0 ? -1 : 1; let j = i; if (!this.blobs[i]) for (let d = 1; d < this.N; d++) { if (this.blobs[i - d]) { j = i - d; break; } if (this.blobs[i + d]) { j = i + d; break; } }
    this.decode(j); for (let k = 0, q = i; k < 4; k++) this.decode(q = this.next(q, this.dir));
    let best = -1, d = 1e9; for (const k of this.bmp.keys()) { const e = Math.abs(k - i); if (e < d) { d = e; best = k; } }
    this.last = best; return best < 0 ? undefined : this.bmp.get(best);
  }
  /** Is this frame, or its neighbour when saving data, already here? */
  has(p: number) { const i = this.idx(Math.round(clamp(p, 0, this.n - 1))); return !!this.blobs[i] || (this.stride > 1 && !!this.blobs[Math.min(i + 1, this.N - 1)]); }
  exact(p: number) { return this.last === this.near(clamp(p, 0, this.n - 1)); }
  get ready() { return this.loaded >= Math.ceil(this.n / 8); }
  /** Frees decoded pictures while the section is off screen. */
  rest() { for (const [k, m] of this.bmp) if (k !== this.last) { m.close(); this.bmp.delete(k); } }
  stats() { return { decoded: this.bmp.size, blobs: this.loaded, bytes: this.blobs.reduce((a, b) => a + (b?.size || 0), 0) }; }
  destroy() { this.dead = true; for (const m of this.bmp.values()) m.close(); this.bmp.clear(); this.blobs = []; }
}

export type Fit = { x: number; y: number; w: number; h: number };
/** object-fit: cover, in css pixels. */
export const cover = (iw: number, ih: number, w: number, h: number): Fit => { const s = Math.max(w / iw, h / ih); return { w: iw * s, h: ih * s, x: (w - iw * s) / 2, y: (h - ih * s) / 2 }; };
export const size = (c: HTMLCanvasElement) => { const d = Math.min(devicePixelRatio || 1, 2), w = c.clientWidth, h = c.clientHeight, W = Math.round(w * d), H = Math.round(h * d); if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } return { w, h, d }; };
