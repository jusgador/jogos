// Relevo, caminhos e regras de terreno. Sem three.js: roda igual no Node e no navegador.
export class GameMap {
  constructor(d) {
    Object.assign(this, { x0: d.x0, z0: d.z0, step: d.step, nx: d.nx, nz: d.nz, props: d.props });
    this.h = Float32Array.from(d.heights, (v) => v / 100);
    this.x1 = d.x0 + (d.nx - 1) * d.step;
    this.z1 = d.z0 + (d.nz - 1) * d.step;
    this.tower = { x: d.tower[0], y: d.tower[1], z: d.tower[2], r: 6 };
    this.lanes = {};
    for (const [k, p] of Object.entries(d.lanes)) this.lanes[k] = resample(p);
    this.solid = d.props.filter((p) => p[6] > 0).map((p) => ({ x: p[1], z: p[3], r: p[6] }));
  }

  height(x, z) {
    const fx = Math.min(Math.max((x - this.x0) / this.step, 0), this.nx - 1.001);
    const fz = Math.min(Math.max((z - this.z0) / this.step, 0), this.nz - 1.001);
    const i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, h = this.h, n = this.nx, o = j * n + i;
    return (h[o] * (1 - u) + h[o + 1] * u) * (1 - v) + (h[o + n] * (1 - u) + h[o + n + 1] * u) * v;
  }

  slope(x, z) {
    const e = 1.2;
    return Math.hypot(this.height(x + e, z) - this.height(x - e, z), this.height(x, z + e) - this.height(x, z - e)) / (2 * e);
  }

  /** Posição e tangente a s metros do começo do caminho, com deslocamento lateral. */
  at(lane, s, off = 0, out = {}) {
    const L = this.lanes[lane], P = L.pts;
    const c = Math.min(Math.max(s, 0), L.len - 1e-3), i = c | 0, t = c - i;
    const a = P[i], b = P[i + 1];
    const tx = b.x - a.x, tz = b.z - a.z, q = 1 / (Math.hypot(tx, tz) || 1);
    out.tx = tx * q; out.tz = tz * q;
    out.x = a.x + tx * t - out.tz * off;
    out.z = a.z + tz * t + out.tx * off;
    return out;
  }

  nearest(x, z, names = Object.keys(this.lanes)) {
    let best = { d: 1e9 };
    for (const k of names) {
      const P = this.lanes[k].pts;
      for (let i = 0; i < P.length; i++) {
        const d = Math.hypot(P[i].x - x, P[i].z - z);
        if (d < best.d) best = { d, lane: k, s: i };
      }
    }
    return best;
  }
}

function resample(p) {
  const pts = [{ x: p[0][0], z: p[0][1] }];
  let need = 1;
  for (let i = 1; i < p.length; i++) {
    let [ax, az] = p[i - 1];
    const [bx, bz] = p[i];
    let d = Math.hypot(bx - ax, bz - az);
    while (d >= need) {
      const t = need / d;
      ax += (bx - ax) * t; az += (bz - az) * t;
      pts.push({ x: ax, z: az });
      d -= need; need = 1;
    }
    need -= d;
  }
  return { pts, len: pts.length - 1 };
}
