/** Every sound is synthesised. Nothing plays until the visitor turns it on. */
let ac: AudioContext | undefined, out: GainNode, hum: GainNode | undefined, noise: AudioBuffer, on = false, temp = 4;
const boot = () => {
  ac = new AudioContext(); out = ac.createGain(); out.gain.value = 0; const c = ac.createDynamicsCompressor(); out.connect(c).connect(ac.destination);
  noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  hum = ac.createGain(); hum.gain.value = 0; hum.connect(out); for (const [f, g] of [[50, .5], [100, .22], [151, .07], [24, .3]]) { const o = ac.createOscillator(), k = ac.createGain(); o.frequency.value = f; k.gain.value = g; o.connect(k).connect(hum); o.start(); }
  const n = ac.createBufferSource(), l = ac.createBiquadFilter(), g = ac.createGain(); n.buffer = noise; n.loop = true; l.type = 'lowpass'; l.frequency.value = 240; g.gain.value = .10; n.connect(l).connect(g).connect(hum); n.start(); level(temp);
};
const burst = (t: number, dur: number, f: number, q: number, g: number, type: BiquadFilterType = 'bandpass', f2 = f) => { if (!ac || !on) return; const s = ac.createBufferSource(), b = ac.createBiquadFilter(), k = ac.createGain(), a = ac.currentTime + t; s.buffer = noise; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, a); b.frequency.exponentialRampToValueAtTime(f2, a + dur); k.gain.setValueAtTime(0, a); k.gain.linearRampToValueAtTime(g, a + .004); k.gain.exponentialRampToValueAtTime(.0001, a + dur); s.connect(b).connect(k).connect(out); s.start(a, Math.random()); s.stop(a + dur + .02); };
const tone = (t: number, dur: number, f: number, g: number, f2 = f) => { if (!ac || !on) return; const o = ac.createOscillator(), k = ac.createGain(), a = ac.currentTime + t; o.frequency.setValueAtTime(f, a); o.frequency.exponentialRampToValueAtTime(f2, a + dur); k.gain.setValueAtTime(0, a); k.gain.linearRampToValueAtTime(g, a + .003); k.gain.exponentialRampToValueAtTime(.0001, a + dur); o.connect(k).connect(out); o.start(a); o.stop(a + dur + .02); };
/** Colder means the compressor works harder. */
export const level = (t: number) => { temp = t; if (hum && ac) hum.gain.setTargetAtTime(.05 + (8 - t) / 7 * .11, ac.currentTime, .4); };
export const sfx = {
  click: () => { burst(0, .025, 3200, 3, .22); tone(0, .03, 1900, .05); },
  tick: () => burst(0, .014, 4200, 5, .12),
  release: () => { burst(0, .10, 420, .9, .45, 'lowpass', 160); burst(.03, .30, 900, .5, .07, 'bandpass', 400); },
  shut: () => { tone(0, .20, 92, .55, 46); burst(0, .09, 300, .7, .5, 'lowpass', 120); burst(.012, .05, 1500, 1, .05); },
  rail: () => { burst(0, .85, 700, 1.2, .10, 'bandpass', 1300); burst(.82, .06, 260, .8, .25, 'lowpass'); },
  ice: () => { for (let i = 0; i < 9; i++) { const t = .22 + i * .085 + Math.random() * .04; tone(t, .10 + Math.random() * .08, 2300 + Math.random() * 2600, .06); burst(t, .035, 5200, 4, .14); } },
};
export const toggle = async (v = !on) => { if (v && !ac) boot(); on = v; if (ac) { if (v) await ac.resume(); out.gain.setTargetAtTime(v ? .8 : 0, ac.currentTime, .08); } if (v) sfx.click(); return on; };
document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : on && ac.resume(); });
