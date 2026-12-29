import * as THREE from 'three';

const SLOP = 14;      // folga do dedo, em pixels, antes de um toque virar arrasto

/** Câmera de estratégia: arrastar move, botão direito gira, roda aproxima; no toque, um dedo move e dois giram e aproximam. */
export class CameraRig {
  constructor(cam, el, map) {
    this.cam = cam; this.el = el; this.map = map;
    this.t = new THREE.Vector3(0, 6, 0); this.yaw = 0; this.pitch = .85; this.dist = 90;
    this.g = { x: 0, z: 0, yaw: 0, pitch: .85, dist: 90 };      // alvo suave
    this.keys = new Set(); this.shake = 0; this.enabled = false; this.ptr = new Map(); this.moved = 0; this.multi = false; this.grab = null;
    el.addEventListener('contextmenu', (e) => e.preventDefault());
    el.addEventListener('wheel', (e) => { if (!this.enabled) return; e.preventDefault(); this.zoom(Math.exp(e.deltaY * (e.deltaMode ? .04 : .0011))); }, { passive: false });
    el.addEventListener('pointerdown', (e) => { el.setPointerCapture?.(e.pointerId); this.ptr.set(e.pointerId, { x: e.clientX, y: e.clientY, b: e.button, sx: e.clientX, sy: e.clientY, touch: e.pointerType !== 'mouse', go: false }); this.gest = null; if (this.ptr.size === 1) { this.moved = 0; this.multi = false; } else { this.multi = true; this.grab = null; for (const q of this.ptr.values()) q.go = true; } });
    const up = (e) => this.ptr.delete(e.pointerId);
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('pointermove', (e) => {
      const p = this.ptr.get(e.pointerId);
      if (!p || !this.enabled) return;
      const dx = e.clientX - p.x, dy = e.clientY - p.y;
      if (this.ptr.size > 2) { /* três dedos: nada a fazer */ } else if (this.ptr.size === 2) {
        const o = [...this.ptr.values()].find((q) => q !== p), a0 = Math.atan2(p.y - o.y, p.x - o.x), d0 = Math.hypot(p.x - o.x, p.y - o.y), a1 = Math.atan2(e.clientY - o.y, e.clientX - o.x), d1 = Math.hypot(e.clientX - o.x, e.clientY - o.y);
        this.two(Math.atan2(Math.sin(a1 - a0), Math.cos(a1 - a0)), Math.log(Math.max(10, d0) / Math.max(10, d1)), dy / 2); this.moved = 99;
      } else if (p.touch) {
        if (!p.go) { if (Math.hypot(e.clientX - p.sx, e.clientY - p.sy) < SLOP) return; p.go = true; this.moved = 99; if (!this.grab) { p.x = e.clientX; p.y = e.clientY; return; } }
        if (this.grab) this.grab(e.clientX, e.clientY); else { const k = this.g.dist * .0021; this.pan(-dx * k, -dy * k); }
      } else {
        this.moved += Math.abs(dx) + Math.abs(dy);
        if (this.moved > 6) { if (p.b === 2) { this.g.yaw -= dx * .005; this.g.pitch += dy * .004; } else { const k = this.g.dist * .0016; this.pan(-dx * k, -dy * k); } }
      }
      p.x = e.clientX; p.y = e.clientY;
    });
    addEventListener('keydown', (e) => { if (!e.ctrlKey && !e.metaKey && !e.altKey) this.keys.add(e.code); });
    addEventListener('keyup', (e) => this.keys.delete(e.code)); addEventListener('blur', () => { this.keys.clear(); this.ptr.clear(); this.grab = null; });
  }

  /** Dois dedos: pinça aproxima, giro só depois de uma torção clara, e subir ou descer juntos inclina. */
  two(turn, zoom, dy) {
    const q = this.gest ||= { turn: 0, zoom: 0, dy: 0, mode: 0, spin: false }; q.turn += turn; q.zoom += zoom; q.dy += dy;
    if (!q.mode) q.mode = Math.abs(q.zoom) > .09 || Math.abs(q.turn) > .16 ? 1 : Math.abs(q.dy) > 14 ? 2 : 0;
    if (q.mode === 2) this.g.pitch += dy * .006;
    else if (q.mode === 1) { this.zoom(Math.exp(zoom)); q.spin ||= Math.abs(q.turn) > .2; if (q.spin) this.g.yaw += turn; }
  }

  zoom(k) { this.g.dist *= k; }
  pan(rx, fz) { const s = Math.sin(this.g.yaw), c = Math.cos(this.g.yaw); this.g.x += rx * c + fz * s; this.g.z += -rx * s + fz * c; }
  go(x, z, dist = this.g.dist, yaw = this.g.yaw, pitch = this.g.pitch, snap = false) { Object.assign(this.g, { x, z, dist, yaw, pitch }); if (snap) { this.clamp(); Object.assign(this, { yaw, pitch: this.g.pitch, dist: this.g.dist }); this.t.set(x, Math.max(0, this.map.height(x, z)), z); } }
  clamp() { const g = this.g, c = THREE.MathUtils.clamp; g.x = c(g.x, -88, 88); g.z = c(g.z, -100, 112); g.dist = c(g.dist, 16, 175); g.pitch = c(g.pitch, .28, 1.45); }
  kick(x, z, p) { this.shake = Math.min(1.3, this.shake + p * Math.max(0, 1 - Math.hypot(x - this.t.x, z - this.t.z) / 85) * Math.min(1, 55 / this.dist)); }

  update(dt) {
    const g = this.g, K = this.keys;
    if (this.enabled) {
      const v = g.dist * .95 * dt, a = (p, q) => (K.has(p) || K.has(q) ? 1 : 0);
      const x = a('KeyD', 'ArrowRight') - a('KeyA', 'ArrowLeft'), z = a('KeyS', 'ArrowDown') - a('KeyW', 'ArrowUp');
      if (x || z) this.pan(x * v, z * v);
      if (K.has('KeyQ')) g.yaw -= 1.5 * dt; if (K.has('KeyE')) g.yaw += 1.5 * dt;
    }
    this.clamp();
    const k = 1 - Math.exp(-dt * 9);
    this.t.x += (g.x - this.t.x) * k; this.t.z += (g.z - this.t.z) * k; this.yaw += (g.yaw - this.yaw) * k; this.pitch += (g.pitch - this.pitch) * k; this.dist += (g.dist - this.dist) * k;
    this.t.y += (Math.max(0, this.map.height(this.t.x, this.t.z)) + 1 - this.t.y) * k;
    const c = Math.cos(this.pitch) * this.dist, p = this.cam.position;
    p.set(this.t.x + Math.sin(this.yaw) * c, this.t.y + Math.sin(this.pitch) * this.dist, this.t.z + Math.cos(this.yaw) * c);
    p.y = Math.max(p.y, Math.max(0, this.map.height(p.x, p.z)) + 2.5);
    this.shake = Math.max(0, this.shake - dt * 1.9);
    const s = this.shake * this.shake * .9; if (s) p.add(new THREE.Vector3((Math.random() - .5) * s, (Math.random() - .5) * s, (Math.random() - .5) * s));
    this.cam.lookAt(this.t);
  }

  /** Ponto do terreno sob o cursor (marcha pelo relevo, sem percorrer triângulos). */
  pick(cx, cy) {
    const r = this.el.getBoundingClientRect(), v = new THREE.Vector3((cx - r.left) / r.width * 2 - 1, 1 - (cy - r.top) / r.height * 2, .5).unproject(this.cam).sub(this.cam.position).normalize(), o = this.cam.position;
    let a = 0;
    for (let t = 2; t < 500; t += Math.max(.6, t * .006)) {
      const y = o.y + v.y * t;
      if (y < Math.max(0, this.map.height(o.x + v.x * t, o.z + v.z * t))) {
        let b = t; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if (o.y + v.y * m < Math.max(0, this.map.height(o.x + v.x * m, o.z + v.z * m))) b = m; else a = m; }
        return { x: o.x + v.x * b, z: o.z + v.z * b, y: o.y + v.y * b };
      }
      a = t;
    }
    return null;
  }
}
