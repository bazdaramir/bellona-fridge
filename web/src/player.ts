import { base, clamp, saver } from './util';
import manifest from './frames.json';
export type Clip = { n: number; w: number; h: number; region?: [number, number, number, number] };
export const CLIPS = manifest as unknown as Record<string, Clip>;

let ext: 'avif' | 'webp' = 'avif';
/** Compressed frames stay in memory; only a small window around the playhead is decoded. */
export class Frames {
  readonly n: number; readonly clip: Clip;
  private blobs: (Blob | undefined)[]; private bmp = new Map<number, ImageBitmap>(); private busy = new Set<number>(); private keep: number; private started = false; private want = 0; private last = -1; private dead = false;
  loaded = 0; onframe?: () => void;
  constructor(private name: string, keep = 14, private stride = saver ? 2 : 1) { this.clip = CLIPS[name]; this.n = this.clip.n; this.blobs = new Array(this.n); this.keep = keep; }
  private url(i: number) { return `${base}frames/${this.name}/${String(i).padStart(3, '0')}.${ext}`; }
  /** First frame, then every 8th, every 4th, then the rest. */
  private order() { const s = new Set<number>([0]); for (const k of [8, 4, 2, 1]) if (k >= this.stride) for (let i = 0; i < this.n; i += k) s.add(i); s.add(this.n - 1); return [...s]; }
  async load(par = 6) {
    if (this.started) return; this.started = true;
    const q = this.order(); await this.grab(q.shift()!);
    await Promise.all(Array.from({ length: par }, async () => { while (q.length && !this.dead) { let k = 0; if (this.loaded > this.n / 4) { let d = 1e9; for (let j = 0; j < Math.min(q.length, 400); j++) { const e = Math.abs(q[j] - this.want); if (e < d) { d = e; k = j; } } } await this.grab(q.splice(k, 1)[0]); } }));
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
  private trim() { while (this.bmp.size > this.keep) { let far = -1, d = -1; for (const k of this.bmp.keys()) { const e = Math.abs(k - this.want); if (e > d && k !== this.last) { d = e; far = k; } } if (far < 0) return; this.bmp.get(far)!.close(); this.bmp.delete(far); } }
  /** The decoded frame closest to i. Asks for i and its neighbours in the direction of travel. */
  at(i: number, dir = 1): ImageBitmap | undefined {
    i = clamp(Math.round(i), 0, this.n - 1); this.want = i;
    let j = i; if (!this.blobs[i]) for (let d = 1; d < this.n; d++) { if (this.blobs[i - d]) { j = i - d; break; } if (this.blobs[i + d]) { j = i + d; break; } }
    this.decode(j); for (let k = 1; k <= 4; k++) this.decode(clamp(i + k * (dir < 0 ? -1 : 1), 0, this.n - 1));
    let best = -1, d = 1e9; for (const k of this.bmp.keys()) { const e = Math.abs(k - i); if (e < d) { d = e; best = k; } }
    this.last = best; return best < 0 ? undefined : this.bmp.get(best);
  }
  /** Is this frame, or its neighbour when saving data, already here? */
  has(i: number) { i = clamp(Math.round(i), 0, this.n - 1); return !!this.blobs[i] || (this.stride > 1 && !!this.blobs[Math.min(i + 1, this.n - 1)]); }
  exact(i: number) { return this.last === Math.round(i); }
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
