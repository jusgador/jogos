// Todos os sons são sintetizados na hora com WebAudio; não há arquivos de áudio.
export class Sound {
  constructor() { this.vol = .7; this.last = {}; this.live = 0; this.ear = { x: 0, z: 0, d: 90 }; this.muted = true; }

  start() {
    if (this.ac) { this.wake(); return; }
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    const ac = this.ac = new A(); this.out = ac.createGain(); this.out.gain.value = this.vol;
    const cp = ac.createDynamicsCompressor(); cp.threshold.value = -16; cp.ratio.value = 6; this.out.connect(cp).connect(ac.destination);
    const n = ac.sampleRate * 2, b = this.nb = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    // mar e vento de fundo
    const s = ac.createBufferSource(); s.buffer = b; s.loop = true; const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420; const g = ac.createGain(); g.gain.value = .05; const l = ac.createOscillator(), lg = ac.createGain(); l.frequency.value = .11; lg.gain.value = .03; l.connect(lg).connect(g.gain); s.connect(f).connect(g).connect(this.out); s.start(); l.start();
  }

  /** Religa o som depois de uma ligação ou troca de aplicativo; o iPhone só aceita isso dentro de um toque. */
  wake() { if (this.ac && this.ac.state !== 'running') this.ac.resume().catch(() => {}); }
  sleep() { if (this.ac?.state === 'running') this.ac.suspend().catch(() => {}); }

  volume(v) { this.vol = v; if (this.out) this.out.gain.setTargetAtTime(v, this.ac.currentTime, .05); }
  gate(k, t) { const n = performance.now(); if (this.ac?.state !== 'running' || this.muted || this.live > 34 || n - (this.last[k] || 0) < t) return false; this.last[k] = n; return true; }
  att(x, z) { const d = Math.hypot(x - this.ear.x, z - this.ear.z); return Math.min(1, 38 / (22 + d)) * Math.min(1.1, 62 / (28 + this.ear.d)); }
  pan(x) { return Math.max(-.8, Math.min(.8, (x - this.ear.x) / 70 * (this.ear.flip || 1))); }

  noise({ f = 800, f1 = f, q = .7, type = 'lowpass', t = .2, g = .3, x, z, at = 0, a = .002 }) {
    const ac = this.ac, T = ac.currentTime + at, s = ac.createBufferSource(), fl = ac.createBiquadFilter(), e = ac.createGain(), p = ac.createStereoPanner(), v = g * (x === undefined ? 1 : this.att(x, z)); if (v < .004) return;
    s.buffer = this.nb; fl.type = type; fl.Q.value = q; fl.frequency.setValueAtTime(f, T); fl.frequency.exponentialRampToValueAtTime(Math.max(30, f1), T + t); e.gain.setValueAtTime(0, T); e.gain.linearRampToValueAtTime(v, T + a); e.gain.exponentialRampToValueAtTime(.0008, T + t); p.pan.value = x === undefined ? 0 : this.pan(x);
    s.connect(fl).connect(e).connect(p).connect(this.out); this.live++; s.onended = () => this.live--; s.start(T, Math.random() * 1.5); s.stop(T + t + .02);
  }
  tone({ f = 200, f1 = f, type = 'sine', t = .2, g = .2, x, z, at = 0, a = .003 }) {
    const ac = this.ac, T = ac.currentTime + at, o = ac.createOscillator(), e = ac.createGain(), v = g * (x === undefined ? 1 : this.att(x, z)); if (v < .004) return;
    o.type = type; o.frequency.setValueAtTime(f, T); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), T + t); e.gain.setValueAtTime(0, T); e.gain.linearRampToValueAtTime(v, T + a); e.gain.exponentialRampToValueAtTime(.0008, T + t);
    o.connect(e).connect(this.out); this.live++; o.onended = () => this.live--; o.start(T); o.stop(T + t + .02);
  }

  fire(e) {
    const { x, z } = e;
    switch (e.w) {
      case 'rifle': if (this.gate('rifle', 55)) this.noise({ f: 3200, f1: 500, t: .13, g: .22, x, z }); break;
      case 'smg': if (this.gate('smg', 70)) this.noise({ f: 2300, f1: 600, t: .07, g: .16, x, z }); break;
      case 'mg': if (this.gate('mg', 62)) this.noise({ f: 1900, f1: 420, t: .075, g: .2, x, z }); break;
      case 'sniper': if (this.gate('sn', 90)) { this.noise({ f: 4200, f1: 300, t: .32, g: .34, x, z }); } break;
      case 'flak': if (this.gate('flak', 75)) { this.noise({ f: 1100, f1: 200, t: .12, g: .26, x, z }); this.tone({ f: 170, f1: 60, t: .09, g: .16, x, z }); } break;
      case 'mortar': if (this.gate('mt', 60)) { this.tone({ f: 210, f1: 70, t: .2, g: .34, x, z }); this.noise({ f: 700, f1: 160, t: .14, g: .14, x, z }); } break;
      case 'rocket': if (this.gate('rk', 60)) this.noise({ f: 900, f1: 3200, type: 'bandpass', t: .45, g: .3, x, z, a: .03 }); break;
      case 'shell': if (this.gate('sh', 50)) { const b = e.big ? 1.7 : 1; this.noise({ f: 1500, f1: 90, t: .4 * b, g: .42 * b, x, z }); this.tone({ f: 130, f1: 34, t: .32 * b, g: .42 * b, x, z }); } break;
      case 'flame': if (this.gate('fl', 170)) this.noise({ f: 520, f1: 300, type: 'bandpass', t: .34, g: .26, x, z, a: .06 }); break;
    }
  }
  boom(x, z, r, water) { if (!this.gate('b' + (r > 3 ? 1 : 0), 45)) return; const k = Math.min(1.5, .35 + r * .17); this.noise({ f: water ? 1500 : 1000, f1: 50, t: .55 + r * .17, g: .5 * k, x, z }); if (r > 1.3) this.tone({ f: 95, f1: 24, t: .45 + r * .09, g: .55 * k, x, z }); }
  naval(e) { if (this.gate('nv', 110)) { this.noise({ f: 420, f1: 40, t: 1.3, g: e.big ? .5 : .3 }); this.tone({ f: 60, f1: 22, t: .9, g: e.big ? .45 : .25 }); } }
  mark(e) { if (this.gate('mk', 200) && e.card !== 'smoke') this.tone({ f: 1500, f1: 380, t: 2.2, g: .05, at: .5, a: .4 }); }
  plane(k) { if (!this.gate('pl', 400)) return; const big = k === 'c47'; for (const f of big ? [72, 75, 108] : [105, 111, 158]) this.tone({ f: f * 1.1, f1: f * .8, type: 'sawtooth', t: big ? 7 : 5, g: .045, a: 2 }); if (k === 'stuka') this.tone({ f: 420, f1: 1150, type: 'sawtooth', t: 2.6, g: .05, at: 1.2, a: 1 }); }
  hit() {}
  build() { if (this.gate('bd', 80)) for (let i = 0; i < 3; i++) this.noise({ f: 1300, f1: 300, type: 'bandpass', t: .08, g: .3, at: i * .1 }); }
  click() { if (this.gate('ck', 30)) this.noise({ f: 2600, f1: 1200, type: 'bandpass', q: 3, t: .04, g: .35 }); }
  error() { if (this.gate('er', 150)) this.tone({ f: 150, f1: 120, type: 'square', t: .14, g: .08 }); }
  morse() { if (this.gate('ms', 900)) [0, .09, .18, .36, .54].forEach((a, i) => this.tone({ f: 760, t: i > 2 ? .13 : .05, g: .05, at: a, a: .004 })); }
  horn(win) { if (this.ac?.state !== 'running') return; (win ? [392, 523, 659, 784] : [330, 311, 262, 196]).forEach((f, i) => { this.tone({ f, type: 'sawtooth', t: i === 3 ? 1.6 : .34, g: .1, at: i * .3, a: .03 }); this.tone({ f: f / 2, type: 'triangle', t: i === 3 ? 1.6 : .34, g: .16, at: i * .3, a: .03 }); }); }
}
