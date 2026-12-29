import * as THREE from 'three';
import { Batch } from './batch.js';
import { paint } from './assets.js';
import { STRUCTS, UNITS, LVL } from '../sim/data.js';

const M4 = () => new THREE.Matrix4(), lerp = (a, b, k) => a + (b - a) * k, lerpA = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
const r = (a, b) => a + (b - a) * Math.random();
const BARREL = { mg: [1.05, 1.9], pak: [1.02, 3.2], mortar: [1.6, .8], flak: [1.9, 2.4], casemate: [2.45, 4.2], watch: [5.9, 1.2], tower: [9, 5], sherman: [2.4, 3.4], croc: [2.1, 3.2], panzer: [2.3, 4.2] };

/** Desenha o estado da simulação e transforma os eventos dela em efeitos. */
export class View {
  constructor(scene, assets, fx, rig, sound) {
    this.scene = scene; this.models = assets.models; this.map = assets.map; this.fx = fx; this.rig = rig; this.sound = sound;
    this.batch = new Batch(scene, assets.models, paint(false)); this.vs = new Map(); this.corpses = []; this.onEvent = () => {};
    this.m = M4(); this.l = M4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ'); this.v = new THREE.Vector3(); this.s = new THREE.Vector3(1, 1, 1); this.col = new THREE.Color();
    this.rec = new Map(); this.barsInit(); this.linesInit(); this.ghost = null; this.sel = null; this.time = 0;
  }

  reset(sim) { this.sim = sim; this.vs.clear(); this.corpses.length = 0; this.fx.clear(); this.ghost = null; this.sel = null; this.rec.clear(); this.fall = null; this.lane = null; this.laneMesh.visible = false; }

  mat(x, y, z, rx, ry, rz, s = 1, out = this.m) { this.e.set(rx, ry, rz); this.q.setFromEuler(this.e); return out.compose(this.v.set(x, y, z), this.q, this.s.setScalar(s)); }
  loc(rx = 0, ry = 0, rz = 0, x = 0, y = 0, z = 0) { return this.mat(x, y, z, rx, ry, rz, 1, this.l); }

  // ---------------------------------------------------------------- barras de vida
  barsInit() {
    const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv);
    this.bP = new THREE.InstancedBufferAttribute(new Float32Array(400 * 4), 4); this.bQ = new THREE.InstancedBufferAttribute(new Float32Array(400 * 4), 4); g.setAttribute('aP', this.bP); g.setAttribute('aQ', this.bQ);
    this.bars = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false,
      vertexShader: 'attribute vec4 aP,aQ;varying vec2 u;varying vec4 q;void main(){u=uv;q=aQ;vec4 v=viewMatrix*vec4(aP.xyz,1.);float k=max(1.,-v.z/70.);v.xy+=position.xy*vec2(aP.w,.3)*k*vec2(1.,1.);gl_Position=projectionMatrix*v;}',
      fragmentShader: 'varying vec2 u;varying vec4 q;void main(){float b=step(.03,u.x)*step(u.x,.97)*step(.18,u.y)*step(u.y,.82);vec3 c=q.y>.5?mix(vec3(.75,.16,.10),vec3(.55,.68,.30),smoothstep(.15,.7,q.x)):mix(vec3(.75,.16,.10),vec3(.85,.80,.62),smoothstep(.15,.7,q.x));c=mix(vec3(.08,.08,.06),c,step(u.x,q.x)*b);gl_FragColor=vec4(c,.9);}' }));
    this.bars.frustumCulled = false; this.bars.renderOrder = 9; this.scene.add(this.bars);
  }
  bar(x, y, z, w, f, ally) { if (this.bn >= 400) return; const i = this.bn++ * 4; this.bP.array.set([x, y, z, w], i); this.bQ.array.set([f, ally ? 1 : 0, 0, 0], i); }

  // ---------------------------------------------------------------- círculos no chão e fita do setor
  linesInit() {
    const mk = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(260 * 3), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(260 * 2), 2)); const id = []; for (let i = 0; i < 129; i++) id.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); g.setIndex(id);
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color() }, t: { value: 0 }, d: { value: 0 }, a: { value: .8 } },
        vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: 'uniform vec3 c;uniform float t,d,a;varying vec2 u;void main(){float k=1.;if(d>.5){float q=fract(u.x-t*1.2-abs(u.y-.5)*.9);k=smoothstep(.0,.08,q)*smoothstep(.62,.5,q);}gl_FragColor=vec4(c,a*k);}' }));
      m.frustumCulled = false; m.renderOrder = 3; m.visible = false; this.scene.add(m); return m; };
    this.ring = mk(); this.ring2 = mk(); this.laneMesh = mk(); this.laneMesh.material.uniforms.d.value = 1; this.laneMesh.material.uniforms.a.value = .55; this.laneMesh.material.depthTest = true; this.marks = [];
    this.mkRing = mk;
  }

  circle(mesh, x, z, R, color, w = .3, arc = Math.PI, rot = 0) {
    const p = mesh.geometry.attributes.position, full = arc >= Math.PI, a0 = rot - arc, N = 130;
    for (let i = 0; i < N; i++) {
      // no setor de tiro, os extremos descem até o centro
      let a, q = 1; if (full) a = i / (N - 1) * Math.PI * 2; else { const t = i / (N - 1); if (t < .12) { a = a0; q = t / .12; } else if (t > .88) { a = rot + arc; q = (1 - t) / .12; } else a = a0 + (t - .12) / .76 * arc * 2; }
      for (let k = 0; k < 2; k++) { const rr = Math.max(0, R * q - k * w), px = x + Math.sin(a) * rr, pz = z + Math.cos(a) * rr; p.setXYZ(i * 2 + k, px, Math.max(0, this.map.height(px, pz)) + .25, pz); }
    }
    p.needsUpdate = true; mesh.material.uniforms.c.value.set(color); mesh.visible = true;
  }

  showLane(lane) {
    if (this.lane === lane) return; this.lane = lane; this.laneMesh.visible = !!lane; if (!lane) return;
    const L = this.map.lanes[lane].len, p = this.laneMesh.geometry.attributes.position, u = this.laneMesh.geometry.attributes.uv, o = {};
    for (let i = 0; i < 130; i++) { const s = i / 129 * (L - 4); for (let k = 0; k < 2; k++) { this.map.at(lane, s, k ? 1 : -1, o); p.setXYZ(i * 2 + k, o.x, this.map.height(o.x, o.z) + .3, o.z); u.setXY(i * 2 + k, s / 4, k); } }
    p.needsUpdate = u.needsUpdate = true; this.laneMesh.material.uniforms.c.value.set('#f0d9a0');
  }

  // ---------------------------------------------------------------- eventos
  events(list) {
    const fx = this.fx, S = this.sound;
    for (const e of list) {
      switch (e.t) {
        case 'boom':
          if (e.kind === 'grenade' && e.r < 1.5) e.r = 1.1;
          fx.boom(e.x, e.y, e.z, e.r, { water: e.water, dirt: e.z > 6 ? [.62, .52, .36] : undefined }); this.rig.kick(e.x, e.z, e.r * .13); S.boom(e.x, e.z, e.r, e.water); break;
        case 'tracer': {
          const far = Math.hypot(e.tx - e.from.x, e.tz - e.from.z), a = { ...e.from }, m = BARREL[this.typeOf(e.src)]; if (m) { const d = Math.max(1, far); a.x += (e.tx - a.x) / d * m[1]; a.z += (e.tz - a.z) / d * m[1]; a.y = e.from.y; }
          const miss = e.hit ? 0 : 1.3, b = { x: e.tx + r(-miss, miss), y: e.ty + r(-.2, .4), z: e.tz + r(-miss, miss) };
          if (e.snd !== 'mg' || Math.random() < .6 || e.strafe) fx.tracer(a, b, e.side === 'ax' ? [1.6, 1.15, .45] : [1.7, .55, .3]);
          if ((!e.hit || e.strafe) && Math.random() < .6) { const y = Math.max(0, this.map.height(b.x, b.z)); fx.p({ x: b.x, y: y + .1, z: b.z, vy: 1.6, drag: 2, life: .5, s0: .2, s1: .9, c: y > .05 ? [.66, .56, .4] : [.9, .93, .92], a: .55 }); }
          break;
        }
        case 'fire': this.muzzle(e); S.fire(e); break;
        case 'gun': { const s = this.sim.ships.find((q) => q.id === e.ship); if (s) { this.rec.set(s.id, this.time); const a = Math.atan2(-s.x * .5, -s.z); for (let i = 0; i < (e.big ? 3 : 1); i++) fx.muzzle(s.x + Math.sin(a) * 12 + (i - 1) * 2, e.big ? 9 : 5, s.z + Math.cos(a) * 12, Math.sin(a), .25, Math.cos(a), e.big ? 7 : 3.4); } S.naval(e); break; }
        case 'flame': { const dx = e.tx - e.x, dy = e.ty - e.y, dz = e.tz - e.z, d = Math.hypot(dx, dz) || 1, T = .5; for (let i = 0; i < 2; i++) fx.p({ x: e.x + dx / d * 3, y: e.y + r(-.1, .1), z: e.z + dz / d * 3, vx: dx / T * r(.7, 1) + r(-1, 1), vy: dy / T + 1.6, vz: dz / T * r(.7, 1) + r(-1, 1), g: -3, drag: .5, life: r(.45, .75), s0: .5, s1: r(2, 3.2), add: .8, c: [1.9, .6, .08], a: .9 }); if (Math.random() < .3) fx.puff(e.tx, e.ty, e.tz, 1.1, 1); break; }
        case 'die': this.die(e); break;
        case 'ruin': this.ruin(e); break;
        case 'sink': this.corpses.push({ kind: 'boat', ...e, T: 7, life: 0 }); fx.boom(e.x, .6, e.z, 3.4); fx.boom(e.x, 0, e.z, 3, { water: true }); fx.smokeAt(0, e.x, 1, e.z, 4, 1.4, 1, .8); this.rig.kick(e.x, e.z, .5); S.boom(e.x, e.z, 4); break;
        case 'shipdown': fx.boom(e.x, 4, e.z, 9, { decal: false }); fx.smokeAt(0, e.x, 4, e.z, 60, 4.5, 1, .9); S.boom(e.x, e.z, 9); break;
        case 'down': fx.boom(e.x, e.y, e.z, 2.5, { decal: false }); S.boom(e.x, e.z, 2.5); break;
        case 'build': for (let i = 0; i < 10; i++) { const a = r(0, 6.3); fx.p({ x: e.x + Math.cos(a) * e.r, y: e.y + .3, z: e.z + Math.sin(a) * e.r, vx: Math.cos(a) * 1.5, vz: Math.sin(a) * 1.5, vy: r(.3, 1.2), drag: 2, life: r(.6, 1.2), s0: .7, s1: 2.2, c: [.66, .57, .42], a: .5 }); } S.build(); break;
        case 'smoke': for (let i = 0; i < 3; i++) fx.boom(e.x + r(-5, 5), e.y, e.z + r(-5, 5), .8); break;
        case 'heal': fx.p({ x: e.x, y: e.y + 2, z: e.z, vy: 1, life: .7, s0: .5, s1: .9, cell: 1, add: 1, c: [.5, 1.6, .6] }); break;
        case 'land': fx.p({ x: e.x, y: e.y + .2, z: e.z, vy: .6, life: .7, s0: .6, s1: 2, c: [.6, .55, .4], a: .5 }); break;
        case 'beach': for (let i = 0; i < 12; i++) fx.p({ x: e.x + r(-2, 2), y: .3, z: e.z - 3 + r(-1, 1), vx: r(-2, 2), vy: r(1, 3.5), vz: r(-2, .5), g: -7, life: r(.5, 1), s0: .5, s1: 1.6, c: [.94, .96, .95], a: .7 }); break;
        case 'mark': { const m = this.mkRing(); this.circle(m, e.x, e.z, e.r, e.side === 'al' ? '#e6533c' : '#e8c454', .45); this.marks.push({ m, t: 0, T: e.card === 'smoke' ? 2 : 5 }); S.mark(e); break; }
        case 'air': S.plane(e.type); break;
        case 'over': if (e.why === 'torre') this.topple(); break;
      }
      this.onEvent(e);
    }
    list.length = 0;
  }

  typeOf(id) { return this.vs.get(id)?.type; }

  muzzle(e) {
    const d = Math.hypot(e.tx - e.x, e.tz - e.z) || 1, dx = (e.tx - e.x) / d, dz = (e.tz - e.z) / d, dy = (e.ty - e.y) / d, b = BARREL[e.type];
    this.rec.set(e.id, this.time);
    if (e.w === 'grenade' || e.w === 'flame') return;
    if (e.w === 'mortar') { this.fx.muzzle(e.x, e.y + .9, e.z, dx * .3, 1, dz * .3, 1); return; }
    const L = b ? b[1] : .9, big = e.w === 'shell' ? (e.big ? 4 : 2) : e.w === 'rocket' ? 1.1 : e.w === 'flak' ? .9 : .55;
    this.fx.muzzle(e.x + dx * L, e.y + dy * L, e.z + dz * L, dx, dy, dz, big);
    if (e.w === 'rocket') this.fx.muzzle(e.x - dx, e.y, e.z - dz, -dx, 0, -dz, 1);
  }

  die(e) {
    if (e.cls === 'inf') { this.corpses.push({ kind: 'inf', ...e, T: 9, life: 0, tilt: Math.random() < .5 ? 1 : -1, spin: r(-.6, .6), vy: e.by === 'he' || e.by === 'charge' ? r(4, 7) : 0, vx: e.by === 'he' ? r(-2, 2) : 0, vz: e.by === 'he' ? r(-2, 2) : 0, ph: r(0, 6) }); this.sound.hit(e); return; }
    this.corpses.push({ kind: 'tank', ...e, T: 16, life: 0, pop: Math.random() < .5 });
    this.fx.boom(e.x, e.y + 1, e.z, 4.2); this.fx.smokeAt(0, e.x, e.y + 2, e.z, 13, 1.7, 1, .8); this.rig.kick(e.x, e.z, .5); this.sound.boom(e.x, e.z, 4);
  }

  ruin(e) {
    if (e.type === 'tower') return;
    if (e.sold) { this.fx.p({ x: e.x, y: e.y + .5, z: e.z, vy: 1, life: 1, s0: 2, s1: 5, c: [.66, .57, .42], a: .5 }); return; }
    if (e.type === 'wire') { this.fx.boom(e.x, e.y, e.z, .8); return; }
    this.corpses.push({ kind: 'struct', ...e, T: 14, life: 0, tz_: r(-.25, .25), tx_: r(-.25, .25) });
    this.fx.boom(e.x, e.y + .5, e.z, 2 + e.r * .7); this.fx.smokeAt(0, e.x, e.y + 1, e.z, 11, 1.3, 1, .6); this.rig.kick(e.x, e.z, .6); this.sound.boom(e.x, e.z, 4);
  }

  topple() { this.fall = { t: 0, n: 0 }; this.sound.boom(this.map.tower.x, this.map.tower.z, 9); }

  // ---------------------------------------------------------------- quadro
  smooth(o, dt) {
    let v = this.vs.get(o.id);
    if (!v) { v = { x: o.x, y: o.y, z: o.z, rot: o.rot, aim: o.aim || 0, pitch: o.pitch || 0, walk: Math.random() * 6, type: o.type, tilt: 0, roll: 0 }; this.vs.set(o.id, v); }
    const k = 1 - Math.exp(-dt * 20), px = v.x, pz = v.z;
    v.x = lerp(v.x, o.x, k); v.y = lerp(v.y, o.y, k); v.z = lerp(v.z, o.z, k); v.rot = lerpA(v.rot, o.rot, k); v.aim = lerpA(v.aim, o.aim || 0, k); v.pitch = lerp(v.pitch, o.pitch || 0, k); v.d = Math.hypot(v.x - px, v.z - pz); v.f = this.frame; return v;
  }

  soldier(type, x, y, z, rot, walk, amp, o = {}) {
    const B = this.batch, bob = Math.abs(Math.sin(walk)) * .09 * amp, c = o.col;
    this.mat(x, y + bob - (o.crouch || 0), z, (o.lean || 0) + .1 * amp, rot, Math.sin(walk) * .04 * amp, 1.04); const m = this.m;
    B.draw(type, 'body', m, null, c);
    B.draw(type, 'arms', m, this.loc((o.arm || 0) + Math.sin(walk * 2) * .06 * amp, Math.sin(walk) * .1 * amp, 0, 0, 0, -(o.kick || 0) * .14), c);
    const s = Math.sin(walk) * .75 * amp;
    B.draw(type, 'legL', m, this.loc(s + (o.legs || 0), 0, 0), c); B.draw(type, 'legR', m, this.loc(-s + (o.legs || 0) * .6, 0, 0), c);
  }

  recoil(id, T = .22) { const t = this.time - (this.rec.get(id) ?? -9); return t < T ? 1 - t / T : 0; }

  tank(type, v, m, col, id) {
    const B = this.batch; B.draw(type, 'hull', m, null, col);
    const tm = this.t1 ||= M4(), p = this.models[type].parts.turret.pivot, g = this.models[type].parts.gun.pivot;
    B.draw(type, 'turret', m, this.loc(0, v.aim, 0), col);
    // o canhão gira em torno do eixo da torre, com recuo
    tm.makeTranslation(p.x, p.y, p.z).multiply(this.loc(0, v.aim, 0)).multiply(this.t2 ||= M4());
    const a = this.t3 ||= M4(); a.multiplyMatrices(m, tm).multiply(this.loc(0, 0, 0, -p.x, -p.y, -p.z));
    B.draw(type, 'gun', a, this.loc(0, 0, 0, 0, 0, -this.recoil(id, .35) * .5), col); void g;
  }

  frameDraw(dt, realDt) {
    const sim = this.sim, B = this.batch, fx = this.fx; this.time += dt; this.frame = (this.frame || 0) + 1; this.bn = 0; B.begin();
    const t = this.time, C = this.col;
    for (const s of sim.structs) this.struct(s, dt, t);
    for (const u of sim.units) {
      const v = this.smooth(u, dt), chute = u.state === 'chute';
      const hurt = t - 0 && sim.t - (u.hurt ?? -9) < .12; C.setScalar(hurt ? 1.5 : 1);
      if (u.cls === 'inf') {
        if (chute) { const sw = Math.sin(t * 1.4 + u.phase) * .14; this.mat(v.x, v.y, v.z, sw, v.rot, sw * .6); B.draw('chute', 'base', this.m); this.soldier(u.type, v.x, v.y, v.z, v.rot, t * 1.5 + u.phase, .25, { arm: -1.2, col: C }); }
        else {
          const sp = v.d / Math.max(dt, .001); v.walk += Math.min(v.d, .4) * 2.15; v.amp = lerp(v.amp || 0, Math.min(1, sp / 2.4), Math.min(1, dt * 8));
          const still = 1 - v.amp, water = Math.max(0, .0 - v.y);
          this.soldier(u.type, v.x, Math.max(v.y, -.75), v.z, v.rot, v.walk, v.amp, { crouch: still * .16, lean: still * .12, legs: still * -.35, arm: -.12 * still, kick: this.recoil(u.id), col: C });
          if (water > .05 && v.amp > .3 && Math.random() < dt * 5) fx.p({ x: v.x, y: .1, z: v.z, vy: 1, g: -3, life: .5, s0: .4, s1: 1.2, c: [.95, .97, .96], a: .5 });
        }
        if (u.hp < u.maxHp * .98) this.bar(v.x, v.y + 2.9, v.z, 1.3, u.hp / u.maxHp, u.side === 'al');
      } else {
        const f = 2, sx = Math.sin(v.rot), sz = Math.cos(v.rot), H = (a, b) => Math.max(-.6, this.map.height(a, b));
        const tl = Math.atan2(H(v.x - sx * f, v.z - sz * f) - H(v.x + sx * f, v.z + sz * f), 2 * f), rl = Math.atan2(H(v.x + sz * 1.3, v.z - sx * 1.3) - H(v.x - sz * 1.3, v.z + sx * 1.3), 2.6), k = Math.min(1, dt * 6);
        v.tilt = lerp(v.tilt, tl, k); v.roll = lerp(v.roll, rl, k);
        const sp = v.d / Math.max(dt, .001);
        this.mat(v.x, Math.max(v.y, -.6) + Math.sin(t * 23 + u.phase) * .015 * Math.min(1, sp), v.z, v.tilt - this.recoil(u.id, .3) * .03, v.rot, v.roll);
        this.tank(u.type, v, (this.tm ||= M4()).copy(this.m), C, u.id);
        if (sp > .6 && Math.random() < dt * 14) for (const q of [-1.2, 1.2]) fx.p({ x: v.x - sx * 2.8 + sz * q, y: Math.max(0, v.y) + .3, z: v.z - sz * 2.8 - sx * q, vx: -sx, vy: r(.4, 1), vz: -sz, drag: 1, life: r(.7, 1.4), s0: .5, s1: 2.1, c: v.y < .1 ? [.9, .93, .92] : [.62, .53, .38], a: .38 });
        if (u.hp < u.maxHp * .4 && Math.random() < dt * 8) fx.puff(v.x, v.y + 2.4, v.z, .8, 1, .2);
        this.bar(v.x, v.y + 4.6, v.z, 3, u.hp / u.maxHp, u.side === 'al');
      }
    }
    for (const b of sim.boats) this.boat(b, dt, t);
    for (const s of sim.ships) this.ship(s, dt, t);
    for (const p of sim.planes) this.plane(p, dt, t);
    for (const p of sim.projs) this.proj(p, dt);
    for (const s of sim.smokes) if (Math.random() < realDt * 26) { const a = r(0, 6.3), d = Math.sqrt(Math.random()) * s.r * .85, x = s.x + Math.cos(a) * d, z = s.z + Math.sin(a) * d; if (s.t < s.T - 2) fx.p({ x, y: this.map.height(x, z) + 1, z, vx: r(.1, .7), vy: r(.3, .8), life: r(3, 4.5), s0: 3, s1: r(6.5, 9), vr: r(-.2, .2), c: [.86, .86, .84], a: .62 }); }
    this.drawCorpses(dt); this.drawGhost(t);
    this.marks = this.marks.filter((k) => { k.t += dt; k.m.material.uniforms.a.value = (.55 + .4 * Math.sin(k.t * 9)) * Math.min(1, (k.T - k.t) * 2); if (k.t < k.T) return true; this.scene.remove(k.m); k.m.geometry.dispose(); k.m.material.dispose(); return false; });
    this.laneMesh.material.uniforms.t.value += realDt;
    B.end(); fx.update(dt);
    const g = this.bars.geometry; g.instanceCount = this.bn; this.bP.needsUpdate = this.bQ.needsUpdate = true;
    if (this.frame % 240 === 0) for (const [k, v] of this.vs) if (v.f < this.frame - 60) this.vs.delete(k);
  }

  struct(s, dt, t, ghost) {
    const B = this.batch, v = this.smooth(s, dt), C = this.col, ty = s.type;
    if (ty === 'tower') return this.towerDraw(s, dt, t);
    C.setScalar(this.sim.t - (s.hurt ?? -9) < .1 ? 1.35 : 1); if (s.lvl > 1) C.multiplyScalar(1 + (s.lvl - 1) * .04);
    const b = s.building > 0 ? Math.max(.05, 1 - s.building / 1.1) : 1, sc = 1 + (s.lvl - 1) * .07;
    this.e.set(0, v.rot, 0); this.q.setFromEuler(this.e); this.m.compose(this.v.set(v.x, v.y - (1 - b) * 1.5, v.z), this.q, this.s.set(sc, sc * b, sc)); this.s.set(1, 1, 1);
    this.gunStruct(ty, this.m, v.aim, v.pitch, this.recoil(s.id, ty === 'mg' || ty === 'flak' ? .09 : .35), C);
    if (s.hp < s.maxHp * .97 && !STRUCTS[ty].path) this.bar(v.x, v.y + (ty === 'watch' ? 8.6 : ty === 'casemate' ? 6 : 3.4), v.z, ty === 'casemate' ? 4 : 2.6, s.hp / s.maxHp, false);
    if (s.hp < s.maxHp * .35 && Math.random() < dt * 5) this.fx.puff(v.x, v.y + 1, v.z, .8, 1, .25);
  }

  gunStruct(ty, m, aim, pitch, rec, C) {
    const B = this.batch, P = this.models[ty].parts; B.draw(ty, 'base', m, null, C);
    if (!P.gun) return;
    B.draw(ty, 'gun', m, this.loc(0, aim, 0, 0, 0, 0), C);
    if (P.barrel) {
      const g = P.gun.pivot, a = (this.t3 ||= M4()).makeTranslation(g.x, g.y, g.z); a.premultiply(m).multiply(this.loc(0, aim, 0)).multiply(this.loc(0, 0, 0, -g.x, -g.y, -g.z));
      B.draw(ty, 'barrel', a, this.loc(-Math.max(-.3, Math.min(1.2, pitch)), 0, 0, 0, 0, -rec * (ty === 'casemate' ? .9 : ty === 'flak' ? .12 : .4)), C);
    }
  }

  towerDraw(s, dt, t) {
    const B = this.batch, f = s.hp / s.maxHp; let y = s.y, rx = 0, rz = 0;
    this.mat(s.x, y, s.z, rx, 0, rz); const m = (this.tw ||= M4()).copy(this.m);
    B.draw('tower', 'base', m); B.draw('tower', 'radar', m, this.loc(0, t * .5, 0)); B.draw('tower', 'flag', m, this.loc(0, .5 + Math.sin(t * 1.3) * .18, 0));
    if (f < .65 && Math.random() < dt * 7) this.fx.puff(s.x + 2, s.y + 9, s.z + 3, 1.4, 1, f < .35 ? .7 : .1);
    if (f < .4 && Math.random() < dt * 7) this.fx.puff(s.x - 3, s.y + 5, s.z + 3.5, 1.6, 1, .8);
    if (f < .99) this.bar(s.x, s.y + 24, s.z, 9, f, false);
  }

  boat(b, dt, t) {
    const v = this.smooth(b, dt), B = this.batch, big = b.type === 'lct', land = b.state === 'out', h = Math.max(0, this.map.height(v.x, v.z - 3) + .1), y = (big ? .35 : .15) + (land ? h * .6 : Math.sin(t * 1.7 + b.id) * .16);
    this.mat(v.x, y, v.z, (land ? -.03 : Math.sin(t * 1.9 + b.id * 2) * .035 - Math.min(.07, Math.abs(b.vel || 0) * .006)), v.rot, Math.sin(t * 1.3 + b.id) * .04 * (land ? .2 : 1));
    const m = (this.bm ||= M4()).copy(this.m); B.draw(b.type, 'hull', m); B.draw(b.type, 'ramp', m, this.loc(b.ramp * 1.75, 0, 0));
    const a = (this.t4 ||= M4());
    if (big) { if (b.cargo.length) { a.copy(m).multiply(this.loc(0, 0, 0, 0, .15, .8)); this.tank(b.cargo[0], { aim: 0 }, a, undefined, 0); } }
    else b.cargo.forEach((c, i) => { a.copy(m).multiply(this.loc(0, 0, 0, (i % 2 ? .65 : -.65), .1, 2.3 - (i >> 1) * 1.35)); const P = this.models[c].parts; for (const k in P) B.draw(c, k, a); });
    if (Math.abs(b.vel || 0) > 2 && Math.random() < dt * 22) { const s = Math.sin(v.rot), c = Math.cos(v.rot), k = b.vel > 0 ? -1 : 1, w = big ? 2.6 : 1.6, l = big ? 6.5 : 3.8; for (const q of [-w, w]) this.fx.p({ x: v.x + s * k * l * r(-1, 1) + c * q, y: .1, z: v.z + c * k * l * r(-1, 1) - s * q, vx: c * q * .5, vz: -s * q * .5, drag: .7, life: r(1.4, 2.6), s0: .8, s1: r(2.4, 3.8), c: [.93, .96, .95], a: .42 }); }
    if (b.hp < b.maxHp) this.bar(v.x, 4.5, v.z, big ? 4 : 2.6, b.hp / b.maxHp, true);
  }

  ship(s, dt, t) {
    const B = this.batch, big = s.type === 'battleship', P = this.models[s.type].parts, sink = s.sunk ? Math.min(1, (this.sim.t - s.sunk) / 38) : 0;
    if (sink >= 1) return;
    this.mat(s.x, (big ? -1 : -.4) + Math.sin(t * .7 + s.id) * .15 - sink * sink * 9, s.z, Math.sin(t * .5 + s.id) * .012 + sink * .28, s.rot, Math.sin(t * .6 + s.id) * .02 + sink * .5); const m = (this.sm ||= M4()).copy(this.m);
    const aim = Math.atan2(0 - s.x * .6, -s.z) - s.rot, rc = this.recoil(s.id, .5); if (sink) this.col.setScalar(.6); else this.col.setScalar(1);
    for (const k in P) if (k === 'hull') B.draw(s.type, k, m, null, this.col); else B.draw(s.type, k, m, this.loc(-.12, aim, 0, -Math.sin(aim) * rc * .8, 0, -Math.cos(aim) * rc * .8), this.col);
    if (!sink && Math.random() < dt * 1.6) this.fx.p({ x: s.x, y: big ? 14 : 5.5, z: s.z, vx: 1.6, vy: 1, life: r(4, 6), s0: big ? 2.5 : 1.2, s1: big ? 8 : 4, c: [.42, .42, .42], a: .24 });
    if (!big && s.hp < s.maxHp && !sink) { this.bar(s.x, 13, s.z, 9, s.hp / s.maxHp, true); if (s.hp < s.maxHp * .5 && Math.random() < dt * 4) this.fx.puff(s.x, 5, s.z, 2.4, 1, .4); }
  }

  plane(p, dt, t) {
    const v = this.smooth(p, dt), B = this.batch, P = this.models[p.type].parts; this.mat(v.x, v.y, v.z, v.pitch, v.rot, (p.bank || 0) + Math.sin(t * .9 + p.id) * .05, p.type === 'c47' ? 1.25 : 1.15); const m = this.m;
    B.draw(p.type, 'body', m); for (const k of ['prop', 'propL', 'propR']) if (P[k]) B.draw(p.type, k, m, this.loc(0, 0, t * 34));
    if (p.hp < p.maxHp * .5 || p.hp <= 0) this.fx.puff(v.x, v.y, v.z, p.hp <= 0 ? 1.5 : .8, 1, p.hp <= 0 ? .8 : .1);
    if (p.side === 'al' && p.hp > 0 && p.hp < p.maxHp) this.bar(v.x, v.y + 3, v.z, 4, p.hp / p.maxHp, true);
  }

  proj(p, dt) {
    const e = .02, k = Math.min(1, p.t / p.T + e), a = p.from, b = p.to, dy = (b.y - a.y) * e + p.arc * 4 * (k * (1 - k) - (k - e) * (1 - k + e)), dx = (b.x - a.x) * e, dz = (b.z - a.z) * e;
    const sc = p.kind === 'naval' ? 2.4 : p.kind === 'bomb' ? 1.5 : p.big ? 1.7 : p.kind === 'grenade' ? .5 : p.kind === 'shell' ? .9 : 1; this.mat(p.x, p.y, p.z, Math.atan2(-dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0, sc);
    this.batch.draw(p.kind === 'bomb' ? 'bomb' : 'shell', 'base', this.m);
    if (p.kind === 'rocket' || p.kind === 'naval' || p.big) this.fx.p({ x: p.x, y: p.y, z: p.z, life: p.kind === 'naval' ? .5 : .7, s0: .25 * sc, s1: 1.1, c: [.75, .73, .7], a: .4 });
    if (p.kind === 'shell' && !p.big) this.fx.p({ x: p.x, y: p.y, z: p.z, life: .06, s0: .8, s1: .5, cell: 1, add: 1, c: [2, 1.2, .4] });
  }

  drawCorpses(dt) {
    const B = this.batch, C = this.col;
    this.corpses = this.corpses.filter((c) => {
      c.life += dt; const k = Math.min(1, c.life * 3.2), sink = Math.max(0, c.life - c.T + 2) * .5; let y = c.y;
      if (c.kind === 'inf') {
        if (c.vy || c.air) { c.air = true; c.vy -= 14 * dt; c.h = Math.max(0, (c.h || 0) + c.vy * dt); if (c.h <= 0 && c.vy < 0) { c.vy = 0; c.vx = c.vz = 0; } c.x += c.vx * dt; c.z += c.vz * dt; y += c.h; }
        if (c.chute) { const g = Math.max(0, this.map.height(c.x, c.z)); c.y = Math.max(g, c.y - 11 * dt); y = c.y; if (y > g + .1) { this.mat(c.x, y, c.z, .5, c.rot, .4); B.draw('chute', 'base', this.m); } }
        C.setScalar(.82); y = Math.max(y, -.3);
        this.mat(c.x, y + .22 * k - sink, c.z, c.tilt * k * 1.5, c.rot + c.spin * k, 0); const m = (this.cm ||= M4()).copy(this.m); B.draw(c.type, 'body', m, null, C); B.draw(c.type, 'arms', m, this.loc(-.9 * k, 0, .3 * k), C); B.draw(c.type, 'legL', m, this.loc(.35 * k, 0, .15), C); B.draw(c.type, 'legR', m, this.loc(-.3 * k, 0, -.12), C);
      } else if (c.kind === 'tank') {
        C.setRGB(.24, .22, .2); this.mat(c.x, Math.max(y, -.6) - sink, c.z, .03, c.rot, c.pop ? .06 : -.04); const m = (this.cm ||= M4()).copy(this.m); const h = c.pop ? Math.max(0, 3.4 * c.life - 5 * c.life * c.life) : 0;
        const a = (this.cw ||= M4()).copy(m).multiply(this.loc(0, 0, 0, 0, 0, 0)); B.draw(c.type, 'hull', m, null, C); a.multiply(this.loc(c.pop ? .16 * k : 0, 0, c.pop ? .22 * k : 0, c.pop ? .5 * k : 0, h, 0)); B.draw(c.type, 'turret', a, this.loc(0, c.aim || 0, 0), C); if (!c.pop) B.draw(c.type, 'gun', a, this.loc(.14, 0, 0), C);
      } else if (c.kind === 'boat') { const q = Math.min(1, c.life / c.T); C.setScalar(.6); this.mat(c.x, .2 - q * q * 4.5, c.z, .35 * q, c.rot, .55 * Math.min(1, q * 2)); const m = (this.cm ||= M4()).copy(this.m); B.draw(c.type, 'hull', m, null, C); B.draw(c.type, 'ramp', m, this.loc(c.ramp * 1.75, 0, 0), C); }
      else { C.setRGB(.36, .32, .28); this.e.set(c.tx_, c.rot, c.tz_); this.q.setFromEuler(this.e); this.m.compose(this.v.set(c.x, y - .25 - sink * 1.5, c.z), this.q, this.s.set(1, c.type === 'watch' ? .22 : .55, 1)); this.s.set(1, 1, 1); B.draw(c.type, 'base', this.m, null, C); }
      return c.life < c.T + 1;
    });
    if (this.fall) {
      const f = this.fall, T = this.map.tower; f.t += dt; const q = Math.min(1, f.t / 4.2), e = q * q;
      if (f.t < 5 && (f.n -= dt) < 0) { f.n = .22; const a = r(0, 6.3); this.fx.boom(T.x + Math.cos(a) * 4, T.y + r(0, 14) * (1 - e), T.z + Math.sin(a) * 4, r(2.5, 5), { decal: false }); this.rig.kick(T.x, T.z, .6); this.sound.boom(T.x, T.z, 5); }
      C.setScalar(.6); this.mat(T.x, T.y - e * 14, T.z, e * .42, e * .3, e * .3); B.draw('tower', 'base', this.m, null, C);
      for (let i = 0; i < 26; i++) { const a = i * 2.4, d = 2 + (i * 1.37) % 7.5; C.setScalar(.75 + (i % 4) * .08); this.mat(T.x + Math.cos(a) * d, T.y - 1.8 + e * (1.9 - d * .05), T.z + Math.sin(a) * d, i, a, i * .7, 1.1 + (i % 5) * .42); B.draw('rock', 'base', this.m, null, C); } if (Math.random() < dt * 14) this.fx.puff(T.x + r(-4, 4), T.y + 2, T.z + r(-4, 4), 3, 1, .5);
    }
  }

  drawGhost(t) {
    const g = this.ghost; this.ring.visible = this.ring2.visible = false; const C = this.col;
    if (g) {
      const bad = !!g.err, pulse = 1 + Math.sin(t * 8) * .12; C.setRGB(bad ? 2.2 : .75, bad ? .5 : 1.7, bad ? .4 : .75).multiplyScalar(pulse);
      if (g.kind === 'build') { this.mat(g.x, this.map.height(g.x, g.z), g.z, 0, g.rot || 0, 0); this.gunStruct(g.type, (this.gm ||= M4()).copy(this.m), 0, .1, 0, C); const w = STRUCTS[g.type].w; if (w) this.range(g.type, g.x, g.z, 1, bad); }
      else this.circle(this.ring, g.x, g.z, g.r, bad ? '#d8402c' : '#ffd977', .5);
    } else if (this.sel && this.sel.hp > 0) { const s = this.sel; if (STRUCTS[s.type].w) this.range(s.type, s.x, s.z, s.lvl); else this.circle(this.ring, s.x, s.z, s.r + .6, '#f4e3b4', .3); }
  }

  range(type, x, z, lvl, bad) {
    const w = STRUCTS[type].w, k = LVL.range[lvl - 1]; this.circle(this.ring, x, z, w.range * k, bad ? '#d8402c' : '#f4e3b4', .35, w.arc ? w.arc * Math.PI / 180 : Math.PI);
    const b = w.airRange ? w.airRange * k : w.min; if (b) this.circle(this.ring2, x, z, b, w.airRange ? '#8fc3e0' : '#c98a5a', .3);
  }
}
void UNITS;
