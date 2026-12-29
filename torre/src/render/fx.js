import * as THREE from 'three';

const MAXP = 2600, r = (a, b) => a + (b - a) * Math.random();

function atlas() {
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S * 2;
  const g = c.getContext('2d'), im = g.createImageData(S * 2, S * 2);
  const h = (x, y) => { const q = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return q - Math.floor(q); };
  const n = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b; };
  const f = (x, y) => n(x, y) * .55 + n(x * 2.1, y * 2.1) * .28 + n(x * 4.3, y * 4.3) * .17;
  for (let y = 0; y < S * 2; y++) for (let x = 0; x < S * 2; x++) {
    const cx = x < S ? 0 : 1, cy = y < S ? 0 : 1, u = ((x % S) + .5) / S * 2 - 1, v = ((y % S) + .5) / S * 2 - 1, d = Math.hypot(u, v), k = (y * S * 2 + x) * 4;
    let a = 0, l = 255;
    if (!cx && !cy) { const q = f(u * 2.6 + 9, v * 2.6 + 4); a = Math.min(1, Math.max(0, (1 - d) * 2.1 - (1 - q) * .95 + .12)); a *= Math.max(0, 1 - d ** 6); l = 175 + 80 * f(u * 3 + 30, v * 3); }      // fumaça
    else if (cx && !cy) a = Math.max(0, 1 - d) ** 2;                                                                     // brilho
    else if (!cx) { const an = Math.atan2(v, u), e = .62 + .3 * n(an * 2.2 + 20, 3); a = d < e ? 1 : 0; l = 190 + 60 * n(u * 5 + 5, v * 5); }           // torrão
    else a = Math.max(0, 1 - Math.abs(d - .78) * 7) * .8;                                                                 // anel
    im.data[k] = im.data[k + 1] = im.data[k + 2] = l; im.data[k + 3] = a * 255;
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.premultiplyAlpha = false; return t;
}
export const PUFF = 0, GLOW = 1, CLOD = 2, RING = 3;

export class FX {
  constructor(scene, map) {
    this.map = map; this.ps = []; this.scene = scene;
    const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv);
    const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAXP * k), k).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
    this.aP = at('aP', 4); this.aQ = at('aQ', 4); this.aC = at('aC', 4);
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { t: { value: atlas() } },
      vertexShader: `attribute vec4 aP,aQ,aC;varying vec2 u;varying vec4 c;varying float ad,lt;void main(){
        float s=sin(aQ.x),k=cos(aQ.x);vec2 p=position.xy;vec2 q=vec2(p.x*k-p.y*s,p.x*s+p.y*k)*aP.w;
        vec4 v=viewMatrix*vec4(aP.xyz,1.);v.xy+=q;if(aQ.y<2.)v.z+=aP.w*.18;gl_Position=projectionMatrix*v;
        u=(uv+vec2(mod(aQ.y,2.),floor(aQ.y/2.)))*.5;c=aC;ad=aQ.z;lt=.72+.5*clamp(q.y/aP.w+.5,0.,1.);}`,
      fragmentShader: `uniform sampler2D t;varying vec2 u;varying vec4 c;varying float ad,lt;void main(){vec4 x=texture2D(t,u);float a=x.a*c.a;if(a<.004)discard;gl_FragColor=vec4(c.rgb*x.r*mix(lt,1.,ad),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        gl_FragColor=vec4(gl_FragColor.rgb*a,a*(1.-ad));
      }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; scene.add(this.mesh);
    // traçantes
    const tg = new THREE.BoxGeometry(.07, .07, 1); this.tr = new THREE.InstancedMesh(tg, new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }), 260);
    this.tr.setColorAt(0, new THREE.Color()); this.tr.frustumCulled = false; this.tr.renderOrder = 4; scene.add(this.tr); this.trs = [];
    // crateras
    const dg = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), dc = document.createElement('canvas'); dc.width = dc.height = 128; const x = dc.getContext('2d');
    for (let i = 0; i < 130; i++) { const a = Math.random() * 6.28, d = Math.random() ** .7 * 50, s = r(5, 20) * (1 - d / 75), z = x.createRadialGradient(64 + Math.cos(a) * d, 64 + Math.sin(a) * d, 0, 64 + Math.cos(a) * d, 64 + Math.sin(a) * d, s); z.addColorStop(0, `rgba(38,30,22,${.32 * (1 - d / 60)})`); z.addColorStop(1, 'rgba(38,30,22,0)'); x.fillStyle = z; x.fillRect(0, 0, 128, 128); }
    this.dec = new THREE.InstancedMesh(dg, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(dc), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), 160);
    this.dec.count = 0; this.di = 0; this.dec.frustumCulled = false; this.dec.renderOrder = 0; scene.add(this.dec);
    this.lights = [0, 1].map(() => { const l = new THREE.PointLight('#ffb060', 0, 45, 1.6); scene.add(l); return l; });
    this.o = new THREE.Object3D(); this.emitters = [];
  }

  clear() { this.ps.length = 0; this.trs.length = 0; this.emitters.length = 0; this.dec.count = 0; this.di = 0; }

  p(o) { if (this.ps.length < MAXP) this.ps.push({ t: 0, vx: 0, vy: 0, vz: 0, g: 0, drag: 1, life: 1, s0: 1, s1: 2, rot: Math.random() * 6.3, vr: 0, cell: PUFF, add: 0, c: [1, 1, 1], a: 1, ...o }); }

  flash(x, y, z, i) { const l = this.lights.reduce((a, b) => (a.intensity < b.intensity ? a : b)); l.position.set(x, y + 2, z); l.intensity = i; }

  decal(x, z, s) {
    if (this.map.height(x, z) < .1) return;
    const e = 1, n = new THREE.Vector3(this.map.height(x - e, z) - this.map.height(x + e, z), 2 * e, this.map.height(x, z - e) - this.map.height(x, z + e)).normalize();
    this.o.position.set(x, this.map.height(x, z) + .07, z); this.o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); this.o.rotateY(Math.random() * 6); this.o.scale.setScalar(s); this.o.updateMatrix();
    this.dec.setMatrixAt(this.di, this.o.matrix); this.di = (this.di + 1) % 160; this.dec.count = Math.max(this.dec.count, this.di || 160); this.dec.instanceMatrix.needsUpdate = true;
  }

  boom(x, y, z, R, { water, dirt = [.36, .29, .2], decal = true } = {}) {
    const q = R / 3;
    if (water) {
      for (let i = 0; i < 10 + R * 5; i++) { const a = r(0, 6.28), v = r(.2, 1.4) * R * .5; this.p({ x: x + Math.cos(a) * R * .2, y: .2, z: z + Math.sin(a) * R * .2, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: r(5, 13) * Math.sqrt(q + .3), g: -14, life: r(.9, 1.7), s0: R * .3, s1: R * .85, c: [.92, .95, .95], a: .75 }); }
      this.p({ x, y: .3, z, life: 1.2, s0: R, s1: R * 4, cell: PUFF, c: [.95, .97, .96], a: .4 });
      return;
    }
    this.p({ x, y: y + R * .3, z, life: .16, s0: R * 3.2, s1: R * 4.4, cell: GLOW, add: 1, c: [2.6, 1.35, .42], a: 1 });
    for (let i = 0; i < 5 + R * 2.2; i++) { const a = r(0, 6.28), v = r(.3, 1.1) * R; this.p({ x, y: y + R * .2, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: r(.5, 2.4) * R * .6, drag: 3, life: r(.25, .5), s0: R * .55, s1: R * 1.15, add: .75, c: [r(1.5, 2.2), r(.42, .8), .07], a: 1 }); }
    for (let i = 0; i < 4 + R * 2; i++) { const a = r(0, 6.28), v = r(.2, 1) * R * .8, k = r(.7, 1.2); this.p({ x, y: y + R * .3, z, vx: Math.cos(a) * v + .8, vz: Math.sin(a) * v, vy: r(1.2, 3) * Math.sqrt(R), drag: 1.7, life: r(1.4, 3.2) * (.6 + q * .4), s0: R * .6, s1: R * r(1.5, 2.4), vr: r(-.5, .5), c: [.2 * k, .185 * k, .165 * k], a: .62 }); }
    for (let i = 0; i < 5 + R * 4; i++) { const a = r(0, 6.28), v = r(.3, 1.5) * R; this.p({ x, y: y + .1, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: r(4, 11) * Math.sqrt(q + .25), g: -17, drag: .3, life: r(.8, 1.5), s0: r(.12, .4) * Math.sqrt(q + .3), s1: r(.1, .3) * Math.sqrt(q), cell: CLOD, vr: r(-9, 9), c: dirt, a: 1 }); }
    for (let i = 0; i < 3 + R; i++) { const a = r(0, 6.28); this.p({ x, y: y + .2, z, vx: Math.cos(a) * R * 1.8, vz: Math.sin(a) * R * 1.8, vy: r(.2, 1), drag: 2.6, life: r(.8, 1.6), s0: R * .5, s1: R * 1.6, c: [.55, .46, .34], a: .4 }); }
    if (decal) this.decal(x, z, R * 2.3);
    if (R > 1.5) this.flash(x, y, z, 90 * R);
  }

  muzzle(x, y, z, dx, dy, dz, s) {
    this.p({ x: x + dx * s * .4, y: y + dy * s * .4, z: z + dz * s * .4, life: .07, s0: s * 1.5, s1: s * 1.1, cell: GLOW, add: 1, c: [2.6, 1.6, .6] });
    if (s > .9) { for (let i = 0; i < 5; i++) this.p({ x, y, z, vx: dx * r(2, 9) + r(-1, 1), vy: dy * 5 + r(0, 1.2), vz: dz * r(2, 9) + r(-1, 1), drag: 3, life: r(.5, 1.2), s0: s * .4, s1: s * 1.4, c: [.62, .59, .54], a: .5 }); if (s > 1.8) this.flash(x, y, z, 60 * s); }
  }

  tracer(a, b, col, life) {
    if (this.trs.length > 255) return;
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, L = Math.hypot(dx, dy, dz) || 1;
    this.trs.push({ a, d: [dx / L, dy / L, dz / L], L, t: 0, v: 150, c: col });
  }

  smokeAt(id, x, y, z, T, s, dark = 1, fire = 0) { this.emitters.push({ id, x, y, z, T, t: 0, s, dark, fire, k: 0 }); }

  puff(x, y, z, s, dark = 1, fire = 0) {
    const g = dark ? r(.1, .2) : r(.62, .8);
    this.p({ x: x + r(-.3, .3) * s, y, z: z + r(-.3, .3) * s, vx: r(.6, 1.4), vy: r(1.6, 2.8), vz: r(-.4, .4), drag: .15, life: r(2.2, 4), s0: s * .6, s1: s * r(2, 3.2), vr: r(-.4, .4), c: [g, g * .97, g * .93], a: dark ? .5 : .55 });
    if (fire && Math.random() < fire) this.p({ x: x + r(-.4, .4) * s, y: y - .1, z: z + r(-.4, .4) * s, vy: r(1.5, 3), life: r(.3, .6), s0: s * .8, s1: s * .3, add: .85, c: [1.8, .55, .08], a: .95 });
  }

  write(p, n, dt, P, Q, C) {
      const f = Math.exp(-p.drag * dt); p.vx *= f; p.vz *= f; p.vy = p.vy * f + p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.vr * dt;
      if (p.cell === CLOD && p.vy < 0) { const h = this.map.height(p.x, p.z); if (p.y < h) { p.y = h; p.vx = p.vz = p.vy = p.g = p.vr = 0; } }
      const k = p.t / p.life, i = n * 4;
      P[i] = p.x; P[i + 1] = p.y; P[i + 2] = p.z; P[i + 3] = p.s0 + (p.s1 - p.s0) * (1 - (1 - k) * (1 - k));
      Q[i] = p.rot; Q[i + 1] = p.cell; Q[i + 2] = p.add;
      C[i] = p.c[0]; C[i + 1] = p.c[1]; C[i + 2] = p.c[2]; C[i + 3] = p.a * (p.cell === CLOD ? 1 : Math.min(1, p.t * 14 + .25) * (1 - k) ** (p.add ? .8 : 1.2));
  }

  update(dt) {
    let n = 0; const P = this.aP.array, Q = this.aQ.array, C = this.aC.array;
    for (const e of this.emitters) { e.t += dt; e.k -= dt; if (e.k <= 0) { e.k = .11; this.puff(e.x, e.y, e.z, e.s * (1 - .5 * e.t / e.T), e.dark, e.fire * (1 - e.t / e.T)); } }
    this.emitters = this.emitters.filter((e) => e.t < e.T);
    // o que brilha vai por último, para não sumir atrás da fumaça
    let na = 0; const glow = this.gl ||= []; glow.length = 0;
    for (const p of this.ps) {
      p.t += dt; if (p.t >= p.life) continue; if (p.add) { glow[na++] = p; continue; }
      this.write(p, n, dt, P, Q, C); this.ps[n++] = p;
    }
    for (let i = 0; i < na; i++) { this.write(glow[i], n, dt, P, Q, C); this.ps[n++] = glow[i]; }
    this.ps.length = n; this.mesh.geometry.instanceCount = n;
    for (const a of [this.aP, this.aQ, this.aC]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
    let m = 0; const o = this.o, c = new THREE.Color();
    for (const t of this.trs) {
      t.t += dt; const h = Math.min(t.L, t.t * t.v), l = Math.min(3.4, h); if (t.t * t.v > t.L + 2) continue;
      const q = h - l / 2; o.position.set(t.a.x + t.d[0] * q, t.a.y + t.d[1] * q, t.a.z + t.d[2] * q); o.lookAt(t.a.x + t.d[0] * 999, t.a.y + t.d[1] * 999, t.a.z + t.d[2] * 999); o.scale.set(1, 1, Math.max(.2, l)); o.updateMatrix();
      this.tr.setMatrixAt(m, o.matrix); this.tr.setColorAt(m, c.setRGB(...t.c)); this.trs[m++] = t;
    }
    this.trs.length = m; this.tr.count = m; this.tr.instanceMatrix.needsUpdate = true; this.tr.instanceColor.needsUpdate = true;
    for (const l of this.lights) l.intensity *= Math.exp(-dt * 11);
  }
}
