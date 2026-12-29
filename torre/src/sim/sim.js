import { AL, AX, MULT, UNITS, STRUCTS, LVL, MAX_LVL, CARDS, BOATS, PLANES, SHIP_HP, DIFFS, WAVES, SEA_LANES, REAR_LANES } from './data.js';

export function rngOf(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const turnTo = (a, b, m) => { const d = wrap(b - a); return Math.abs(d) <= m ? b : a + Math.sign(d) * m; };
export const STEP = 1 / 30;
const LANDING = 1.5;       // onde a proa encosta na areia, em metros do caminho

/**
 * Batalha completa. mode: 'defense' (o ataque vem em ondas) ou 'attack' (o ataque compra tropas).
 * Tudo que o desenho e o som precisam saber sai em this.events, esvaziado por quem desenha.
 */
export class Sim {
  constructor(map, { mode = 'defense', diff = 'veterano', seed = 1 } = {}) {
    this.map = map; this.mode = mode; this.diffName = diff; this.diff = DIFFS[diff];
    this.rnd = rngOf(seed);
    this.t = 0; this.acc = 0; this.nid = 1; this.over = null;
    this.units = []; this.structs = []; this.projs = []; this.boats = []; this.planes = []; this.smokes = []; this.pending = [];
    this.events = [];
    const D = this.diff, def = mode === 'defense';
    this.money = { al: def ? 0 : D.atkMoney, ax: def ? D.money : D.aiStart };
    this.income = { al: def ? 0 : D.atkIncome, ax: def ? D.income : D.aiIncome };
    this.cds = {};
    this.stats = { killsAl: 0, killsAx: 0, structsLost: 0, structsBuilt: 0, boatsLost: 0, tanksLost: 0, landed: 0, spentAl: 0, spentAx: 0 };
    this.lines = { wall: false, crest: false };
    this.wave = 0; this.waveState = 'prep'; this.waveT = def ? 45 : 0; this.queue = [];
    this.timeLeft = def ? 0 : D.limit;
    this.addStruct('tower', map.tower.x, map.tower.z);
    this.tower = this.structs[0];
    this.tower.hp = this.tower.maxHp = def ? D.tower : D.aiTower;
    this.ships = [
      { id: this.nid++, side: AL, cls: 'ship', type: 'destroyer', x: -66, z: 104, y: 0, rot: 1.15, hp: SHIP_HP, maxHp: SHIP_HP, r: 6 },
      { id: this.nid++, side: AL, cls: 'ship', type: 'destroyer', x: 70, z: 110, y: 0, rot: -1.95, hp: SHIP_HP, maxHp: SHIP_HP, r: 6 },
      { id: this.nid++, side: AL, cls: 'far', type: 'battleship', x: 8, z: 172, y: 0, rot: 1.45, hp: 1e9, maxHp: 1e9, r: 12 },
    ];
  }

  ev(t, o) { if (this.events.length < 900) this.events.push({ ...o, t }); }
  r(a, b) { return a + (b - a) * this.rnd(); }

  // ---------------------------------------------------------------- compras
  cdLeft(card) { return Math.max(0, (this.cds[card] || 0) - this.t); }

  canPay(card) {
    const c = CARDS[card];
    if (this.over) return 'A batalha acabou';
    if (this.money[c.side] < c.cost) return 'Suprimentos insuficientes';
    if (this.cdLeft(card) > 0) return 'Ainda em preparo';
    return null;
  }

  pay(card) {
    const c = CARDS[card];
    this.money[c.side] -= c.cost;
    this.stats[c.side === AL ? 'spentAl' : 'spentAx'] += c.cost;
    if (c.cd) this.cds[card] = this.t + c.cd;
  }

  /** Motivo pelo qual não dá para construir ali, ou null. Obstáculos são encaixados no caminho (out.x, out.z, out.rot). */
  siteError(type, x, z, out = {}) {
    const S = STRUCTS[type], M = this.map;
    out.x = x; out.z = z; out.rot = 0;
    if (S.path) {
      const n = M.nearest(x, z);
      if (n.d > 6) return 'Obstáculos vão em cima de um caminho';
      const p = M.at(n.lane, n.s);
      out.x = p.x; out.z = p.z; out.rot = Math.atan2(p.tx, p.tz); out.lane = n.lane; out.s = n.s;
      if (M.lanes[n.lane].len - n.s < 9) return 'Perto demais da torre';
      if (n.s < 6) return SEA_LANES.includes(n.lane) ? 'Aqui a maré cobre' : 'Fora da área de combate';
      for (const o of this.structs) if (STRUCTS[o.type].path && Math.hypot(o.x - p.x, o.z - p.z) < 5) return 'Já há um obstáculo aqui';
      return null;
    }
    if (Math.abs(x) > 80 || z < -100 || z > 33) return 'Fora da área de combate';
    if (M.height(x, z) < .5) return 'Aqui a maré cobre';
    if (M.nearest(x, z).d < 2.7 + S.r * .75) return 'O caminho precisa ficar livre';
    if (Math.hypot(x - M.tower.x, z - M.tower.z) < 8.5 + S.r) return 'Perto demais da torre';
    if (M.slope(x, z) > (type === 'casemate' ? .75 : .95)) return 'Terreno íngreme demais';
    if (type === 'casemate' && z < -34) return 'A casamata precisa enxergar o mar';
    for (const o of this.structs) if (!STRUCTS[o.type].path && o.type !== 'tower' && Math.hypot(o.x - x, o.z - z) < STRUCTS[o.type].r + S.r + .3) return 'Espaço ocupado';
    for (const p of M.solid) if (Math.hypot(p.x - x, p.z - z) < p.r + S.r * .8) return 'Espaço ocupado';
    return null;
  }

  build(type, x, z) {
    const o = {}, e = this.canPay(type) || this.siteError(type, x, z, o);
    if (e) return e;
    this.pay(type);
    const s = this.addStruct(type, o.x, o.z, o.rot);
    s.lane = o.lane; s.s = o.s;
    s.building = 1.1;
    this.stats.structsBuilt++;
    this.ev('build', { x: s.x, y: s.y, z: s.z, r: s.r });
    return null;
  }

  addStruct(type, x, z, rot = 0) {
    const S = STRUCTS[type];
    const s = { id: this.nid++, kind: 'struct', side: AX, type, cls: S.arm, x, z, y: this.map.height(x, z), rot, aim: 0, pitch: 0, lvl: 1, hp: S.hp, maxHp: S.hp, r: S.r, cd: 0, scan: this.rnd() * .3, target: null, building: 0, fired: -9, kills: 0, charges: S.mines ? S.mines.n : 0, spent: CARDS[type]?.cost || 0 };
    this.structs.push(s);
    return s;
  }

  upgradeCost(s) { return s.type === 'tower' || STRUCTS[s.type].path || s.lvl >= MAX_LVL ? 0 : Math.round(CARDS[s.type].cost * LVL.cost[s.lvl] / 5) * 5; }
  repairCost(s) { return Math.ceil((1 - s.hp / s.maxHp) * (s.type === 'tower' ? 500 : s.spent * .5)); }
  sellValue(s) { return Math.floor(s.spent * .6 * (s.hp / s.maxHp)); }

  upgrade(s) {
    const c = this.upgradeCost(s);
    if (!c || s.hp <= 0) return 'Nível máximo';
    if (this.money.ax < c) return 'Suprimentos insuficientes';
    this.money.ax -= c; this.stats.spentAx += c; s.spent += c;
    const f = s.hp / s.maxHp;
    s.lvl++; s.maxHp = STRUCTS[s.type].hp * LVL.hp[s.lvl - 1]; s.hp = s.maxHp * Math.min(1, f + .25);
    this.ev('build', { x: s.x, y: s.y, z: s.z, r: s.r, up: 1 });
    return null;
  }

  repair(s) {
    const c = this.repairCost(s);
    if (c <= 0 || s.hp <= 0) return 'Nada a reparar';
    if (this.t - (s.hurt || -9) < 3) return 'Sob fogo: espere uma trégua';
    if (this.money.ax < c) return 'Suprimentos insuficientes';
    this.money.ax -= c; this.stats.spentAx += c; s.hp = s.maxHp;
    this.ev('build', { x: s.x, y: s.y, z: s.z, r: s.r, up: 1 });
    return null;
  }

  sell(s) {
    if (s.type === 'tower' || s.hp <= 0) return 'Não dá para desmontar';
    this.money.ax += this.sellValue(s);
    s.hp = 0; s.sold = true;
    this.ev('sell', { x: s.x, y: s.y, z: s.z });
    return null;
  }

  /** Desembarque ou salto. lane: setor de praia; para paraquedistas, lado da retaguarda. */
  deploy(card, lane, free = false) {
    const c = CARDS[card];
    if (!free) { const e = this.canPay(card); if (e) return e; this.pay(card); }
    if (c.kind === 'drop') { this.launch('c47', { lane: REAR_LANES.includes(lane) ? lane : REAR_LANES[lane === 'W' ? 0 : lane === 'E' ? 1 : this.rnd() * 2 | 0], n: c.n }); return null; }
    const B = BOATS[c.boat], slots = c.boat === 'lct' ? [-7, 7, 0] : [-4, 4, -9, 9, 0, -13.5, 13.5];
    const used = (o) => this.boats.reduce((a, b) => a + (b.lane === lane && Math.abs(b.off - o) < 5 ? 1 + (b.state === 'in' ? .5 : 0) : 0), 0);
    const off = slots.reduce((a, b) => (used(b) < used(a) ? b : a));
    const p = this.map.at(lane, 0), n = used(off);
    this.boats.push({ id: this.nid++, side: AL, cls: 'boat', type: c.boat, lane, off, x: p.x + off * 1.5, z: 128 + n * 13 + this.rnd() * 4, y: 0, rot: Math.PI, hp: B.hp, maxHp: B.hp, r: B.r, state: 'in', cargo: Array(c.n).fill(c.unit), out: 0, ramp: 0, tx: p.x + off, tz: p.z + 3.5 + Math.abs(off) * .12 });
    return null;
  }

  /** Contra-ataque: sai da torre e segura o ponto mais próximo do clique. */
  sortie(card, x, z) {
    const c = CARDS[card], e = this.canPay(card);
    if (e) return e;
    const n = this.map.nearest(x, z);
    if (n.d > 9) return 'Escolha um ponto sobre um caminho';
    this.pay(card);
    const L = this.map.lanes[n.lane].len;
    for (let i = 0; i < c.n; i++) this.spawn(i >= c.n - 2 && c.mix ? c.mix : c.unit, n.lane, L - 3 - (c.n > 1 ? this.rnd() * 3 : 0), c.n > 1 ? (i - (c.n - 1) / 2) * 1.1 : 0, { hold: Math.max(4, Math.min(n.s, L - 8)) + (i % 2) * 1.6 });
    this.ev('sortie', { card, x: this.map.tower.x, y: this.map.tower.y, z: this.map.tower.z });
    return null;
  }

  strike(card, x, z, free = false) {
    const c = CARDS[card];
    if (!free) { const e = this.canPay(card); if (e) return e; this.pay(card); }
    const y = this.map.height(x, z);
    this.ev('mark', { card, x, y, z, r: c.r, side: c.side });
    if (card === 'smoke') { this.pending.push({ t: this.t + 1.6, f: () => { this.smokes.push({ x, z, y, r: c.r, t: 0, T: 16 }); this.ev('smoke', { x, y, z, r: c.r }); } }); return null; }
    if (card === 'p47' || card === 'stuka') { this.launch(card, { x, z }); return null; }
    const naval = card === 'naval';
    const guns = naval ? this.ships.filter((s) => s.hp > 0) : [{ x: this.map.tower.x - 30, z: -150, rear: 1 }, { x: this.map.tower.x + 30, z: -150, rear: 1 }];
    const N = naval ? 4 + 3 * (guns.length - 1) : 9;
    for (let i = 0; i < N; i++) {
      const big = naval && i < 4, g = naval ? (big ? guns[guns.length - 1] : guns[i % (guns.length - 1)]) : guns[i % 2];
      this.pending.push({ t: this.t + .6 + i * .32, f: () => {
        const a = this.rnd() * 6.283, q = Math.sqrt(this.rnd()) * c.r, px = x + Math.cos(a) * q, pz = z + Math.sin(a) * q;
        this.fire({ kind: 'naval', from: { x: g.x, y: g.rear ? 45 : 6, z: g.z }, to: { x: px, y: this.map.height(px, pz), z: pz }, T: 2.4, arc: g.rear ? 30 : 42, w: { type: 'he', dmg: big ? 230 : naval ? 135 : 110, splash: big ? 5.4 : 4.4 }, side: c.side, ship: g.id });
        this.ev('gun', { ship: g.id, x: g.x, z: g.z, big });
      } });
    }
    return null;
  }

  launch(type, o) {
    const P = PLANES[type], M = this.map, p = { id: this.nid++, side: type === 'stuka' ? AX : AL, cls: 'air', type, hp: P.hp, maxHp: P.hp, speed: P.speed, r: 2.5, t: 0, bank: 0, rot: 0, pitch: 0, ...o };
    if (type === 'c47') {
      const a = M.at(o.lane, 2), west = o.lane === 'RW';
      p.x = west ? -175 : 175; p.z = a.z - 14; p.y = 44; p.dx = west ? 1 : -1; p.dz = 0; p.dropX = a.x; p.left = o.n; p.next = 0;
      this.ev('air', { type, x: a.x, z: a.z });
    } else {
      const s = type === 'stuka' ? -1 : 1, a = this.rnd() * .7 - .35;
      p.dx = Math.sin(a); p.dz = -Math.cos(a) * s; p.y = type === 'stuka' ? 52 : 30;
      p.x = o.x - p.dx * 150; p.z = o.z - p.dz * 150; p.tx = o.x; p.tz = o.z; p.bombs = 2; p.next = 0;
      this.ev('air', { type, x: o.x, z: o.z });
    }
    p.rot = Math.atan2(p.dx, p.dz);
    this.planes.push(p);
    return p;
  }

  spawn(type, lane, s, off, o = {}) {
    const U = UNITS[type], k = U.side === AL && this.mode === 'defense' ? this.diff.unitHp : 1;
    const p = this.map.at(lane, s, off);
    const u = { id: this.nid++, kind: 'unit', side: U.side, cls: U.cls, type, lane, s, off, toOff: off, dir: U.side === AL ? 1 : -1, x: p.x, z: p.z, y: 0, rot: Math.atan2(p.tx, p.tz), aim: 0, hp: U.hp * k, maxHp: U.hp * k, r: U.r || .5, cd: this.rnd() * U.w?.cd || 0, cd2: 0, scan: this.rnd() * .3, target: null, target2: null, vel: 0, fired: -9, fired2: -9, state: 'walk', phase: this.rnd() * 6, var: this.r(.9, 1.1), ...o };
    u.y = this.map.height(u.x, u.z);
    if (u.dir < 0) u.rot += Math.PI;
    this.units.push(u);
    return u;
  }

  // ---------------------------------------------------------------- combate
  inSmoke(x, z) { for (const s of this.smokes) if (Math.hypot(s.x - x, s.z - z) < s.r * Math.min(1, s.t / 1.5)) return true; return false; }

  fire(o) { this.projs.push({ id: this.nid++, t: 0, x: o.from.x, y: o.from.y, z: o.from.z, ...o }); }

  shoot(s, w, tg, muzzleY, dmg = w.dmg) {
    const ty = tg.y + (tg.cls === 'tank' ? 1.4 : tg.cls === 'inf' ? 1.2 : tg.cls === 'air' ? 0 : tg.type === 'tower' ? 5 : 1);
    const from = { x: s.x, y: s.y + muzzleY, z: s.z };
    const dist = Math.hypot(tg.x - s.x, tg.z - s.z);
    const smoky = this.smokes.length && (this.inSmoke(tg.x, tg.z) || this.inSmoke(s.x, s.z));
    const hit = this.rnd() < w.acc * (smoky ? .35 : 1);
    if (w.proj) {
      const T = w.proj === 'mortar' ? 1.5 + dist * .022 : w.proj === 'grenade' ? .75 : dist / (w.proj === 'rocket' ? 34 : 78) + .04;
      const to = { x: tg.x, y: ty, z: tg.z };
      if (tg.vel && w.proj === 'mortar') { to.x += Math.sin(tg.rot) * tg.vel * T * .8; to.z += Math.cos(tg.rot) * tg.vel * T * .8; }
      if (!hit) { const a = this.rnd() * 6.283, q = this.r(1.5, 4); to.x += Math.cos(a) * q; to.z += Math.sin(a) * q; }
      if (!hit || w.proj === 'mortar') to.y = Math.max(0, this.map.height(to.x, to.z));
      this.fire({ kind: w.proj, from, to, T, arc: w.proj === 'mortar' ? 9 + dist * .25 : w.proj === 'grenade' ? 2.5 : dist * .012, w: { ...w, dmg }, side: s.side, homing: hit && w.proj !== 'mortar' && w.proj !== 'grenade' ? tg : null, src: s, big: w.big });
    } else {
      if (hit) this.damage(tg, dmg, w.type, s);
      if (!w.flame) this.ev('tracer', { from, tx: tg.x, ty, tz: tg.z, hit, snd: w.snd, side: s.side, src: s.id });
    }
    this.ev('fire', { id: s.id, type: s.type, x: s.x, y: from.y, z: s.z, w: w.proj || w.snd || w.type, big: w.big, tx: tg.x, ty, tz: tg.z });
  }

  damage(e, dmg, type, src) {
    if (e.hp <= 0 || e.cls === 'far') return;
    if (e.building > 0) dmg *= .6;
    e.hp -= dmg * (MULT[type][e.cls] ?? 1);
    e.hurt = this.t;
    if (e.hp <= 0) {
      e.hp = 0;
      if (src && src.kills !== undefined) src.kills++;
      e.deathBy = type;
    }
  }

  explode(x, y, z, w, side, src, direct) {
    const foes = side === AL ? [this.structs, this.units] : [this.units, this.boats, this.ships];
    for (const L of foes) for (const e of L) {
      if (e.side === side || e.hp <= 0 || e.state === 'chute') continue;
      const d = Math.max(0, Math.hypot(e.x - x, e.z - z) - e.r);
      if (e === direct) this.damage(e, w.dmg, w.type, src);
      else if (w.splash && d < w.splash) this.damage(e, w.dmg * (1 - .65 * d / w.splash) * (direct ? .7 : 1), w.type, src);
    }
  }

  value(s, e, w, dist) {
    const m = MULT[w.type][e.cls] ?? 0;
    if (m <= .03 && !(w.type === 'bullet' && e.type === 'tower')) return -1;
    let v = m * 60 - dist * .7;
    if (e.cls === 'air') v += 120;
    if (e.dir === 1) v += e.s * .35;
    if (e.state === 'chute') v += 10;
    if (w.type === 'ap' && e.cls === 'tank') v += 60;
    if (w.elite && ['bazooka', 'mortarman', 'medic', 'engineer'].includes(e.type)) v += 70;
    if (w.structOnly && e.kind !== 'struct') v -= 40;
    if (e.type === 'tower') v = Math.max(0, v - 25);   // último recurso, mas sempre alvo
    if (e.side === AX && e.kind === 'unit') v += 25;
    if (e.cls === 'ship') v -= 80;
    if (w.big && e.cls === 'boat' && e.state === 'in') v += 90;
    return v;
  }

  scanFor(s, w, range) {
    let best = null, bv = -1;
    const smoky = this.smokes.length > 0, self = smoky && this.inSmoke(s.x, s.z);
    const lists = s.side === AX ? [this.units, this.boats, w.type === 'bullet' || w.type === 'flak' ? this.planes : null, w.shipRange ? this.ships : null] : [this.structs, this.units];
    const obst = UNITS[s.type]?.sapper;
    for (const L of lists) if (L) for (const e of L) {
      if (e.side === s.side || e.hp <= 0 || e.gone) continue;
      if (e.cls === 'obst' && !(obst && e.lane === s.lane)) continue;
      const air = e.cls === 'air', high = air || (e.state === 'chute' && e.y - s.y > 7);
      if (high && w.type !== 'bullet' && w.type !== 'flak') continue;
      const d = Math.hypot(e.x - s.x, e.z - s.z) - (e.r > 1 ? e.r : 0);
      const R = e.cls === 'ship' ? w.shipRange || 0 : (high || e.state === 'chute') && w.airRange ? w.airRange : range;
      if (d > R || (w.min && d < w.min)) continue;
      if (w.arc && Math.abs(wrap(Math.atan2(e.x - s.x, e.z - s.z) - s.rot)) > w.arc * Math.PI / 180) continue;
      if (smoky && !air && d > 9 && (self || this.inSmoke(e.x, e.z))) continue;
      const v = this.value(s, e, w, d);
      if (v > bv) { bv = v; best = e; }
    }
    return best;
  }

  valid(s, e, w, range) {
    if (!e || e.hp <= 0 || e.gone) return false;
    const d = Math.hypot(e.x - s.x, e.z - s.z) - (e.r > 1 ? e.r : 0);
    return d <= (e.cls === 'ship' ? w.shipRange : e.cls === 'air' || e.state === 'chute' ? w.airRange || range : range) + 1.5 && !(w.min && d < w.min);
  }

  // ---------------------------------------------------------------- passo
  advance(dt) {
    this.acc = Math.min(this.acc + dt, .4);
    while (this.acc >= STEP) { this.acc -= STEP; this.step(STEP); }
  }

  step(dt) {
    this.t += dt;
    if (!this.over) {
      this.money.al += this.income.al * dt; this.money.ax += this.income.ax * dt;
      if (this.mode === 'defense') this.stepWaves(dt);
      else if ((this.timeLeft -= dt) <= 0) { this.timeLeft = 0; this.end(AX, 'tempo'); }
    }
    for (let i = this.pending.length - 1; i >= 0; i--) if (this.pending[i].t <= this.t) this.pending.splice(i, 1)[0].f();
    for (const s of this.smokes) s.t += dt;
    this.smokes = this.smokes.filter((s) => s.t < s.T);
    for (const b of this.boats) this.stepBoat(b, dt);
    for (const p of this.planes) this.stepPlane(p, dt);
    for (const s of this.structs) this.stepStruct(s, dt);
    this.mark = {};
    for (const u of this.units) this.stepUnit(u, dt);
    this.stepProjs(dt);
    this.reap();
  }

  stepStruct(s, dt) {
    if (s.hp <= 0) return;
    const S = STRUCTS[s.type];
    if (s.building > 0) { s.building -= dt; return; }
    if (S.slow) {
      for (const u of this.units) if (u.side === AL && u.state === 'walk') {
        const f = S.slow[u.cls];
        if (Math.abs(u.x - s.x) < 3.4 && Math.abs(u.z - s.z) < 3.4 && Math.hypot(u.x - s.x, u.z - s.z) < 3.2) {
          if (f) u.slow = Math.min(u.slow ?? 1, f);
          this.damage(s, (u.cls === 'tank' ? (s.type === 'wire' ? 120 : 26) : 1.1) * dt / MULT.he.obst, 'he');
        }
      }
      return;
    }
    if (S.mines) {
      if ((s.cd -= dt) > 0) return;
      for (const u of this.units) if (u.side === AL && u.state === 'walk' && u.type !== 'engineer' && Math.hypot(u.x - s.x, u.z - s.z) < 2.6) {
        this.explode(u.x, u.y, u.z, { type: 'charge', dmg: S.mines.dmg, splash: S.mines.splash }, AX, s, u);
        this.ev('boom', { x: u.x, y: u.y, z: u.z, r: 2.6, kind: 'mine' });
        s.cd = .5;
        if (--s.charges <= 0) { s.hp = 0; s.spentUp = true; }
        break;
      }
      return;
    }
    const w = S.w, rg = w.range * LVL.range[s.lvl - 1];
    s.cd -= dt;
    if ((s.scan -= dt) <= 0) { s.scan = .3 + this.rnd() * .1; s.target = this.scanFor(s, w, rg); }
    const tg = s.target;
    if (!this.valid(s, tg, w, rg)) { s.target = null; return; }
    const d = Math.hypot(tg.x - s.x, tg.z - s.z), want = Math.atan2(tg.x - s.x, tg.z - s.z) - s.rot;
    s.aim = turnTo(s.aim, want, w.turn * dt);
    s.pitch += (Math.atan2(tg.y + 1 - s.y - 1.5, d) - s.pitch) * Math.min(1, dt * 6);
    if (s.cd <= 0 && Math.abs(wrap(want - s.aim)) < .12) {
      s.cd = w.cd * this.r(.92, 1.08); s.fired = this.t;
      this.shoot(s, w, tg, s.type === 'tower' ? 9 : s.type === 'watch' ? 6 : s.type === 'casemate' ? 2.4 : 1.2, w.dmg * LVL.dmg[s.lvl - 1]);
    }
  }

  stepUnit(u, dt) {
    if (u.hp <= 0) return;
    const U = UNITS[u.type], M = this.map;
    if (u.state === 'chute') {
      u.y -= 5.2 * dt; u.x += Math.sin(this.t + u.phase) * .5 * dt;
      const g = M.height(u.x, u.z);
      if (u.y <= g) {
        u.y = g; u.state = 'walk'; this.stats.landed++;
        const n = M.nearest(u.x, u.z, [u.lane]), p = M.at(u.lane, n.s);
        u.s = n.s; u.off = (u.x - p.x) * -p.tz + (u.z - p.z) * p.tx; u.toOff = this.r(-2, 2);
        this.ev('land', { x: u.x, y: u.y, z: u.z });
      }
      return;
    }
    const L = M.lanes[u.lane].len, w = U.w;
    u.cd -= dt; u.cd2 -= dt;
    if ((u.scan -= dt) <= 0) {
      u.scan = .32 + this.rnd() * .12;
      if (w) u.target = this.scanFor(u, w, w.range);
      if (U.w2) u.target2 = this.scanFor(u, U.w2, U.w2.range);
      if (U.heal) {
        u.target = null; let b = .97;
        for (const e of this.units) if (e.side === u.side && e.cls === 'inf' && e !== u && e.hp > 0 && e.hp / e.maxHp < b && Math.hypot(e.x - u.x, e.z - u.z) < 8) { b = e.hp / e.maxHp; u.target = e; }
      }
    }
    // ritmo da marcha
    let k = 1, tg = u.target;
    if (U.heal) { if (tg && tg.hp > 0 && tg.hp < tg.maxHp && Math.hypot(tg.x - u.x, tg.z - u.z) < 9) { tg.hp = Math.min(tg.maxHp, tg.hp + U.heal * dt); k = U.move; if (u.cd <= 0) { u.cd = 1; this.ev('heal', { x: tg.x, y: tg.y, z: tg.z }); } } }
    else if (this.valid(u, tg, w, w.range)) {
      const mob = tg.kind === 'unit';
      k = mob && Math.hypot(tg.x - u.x, tg.z - u.z) < w.range * .7 ? 0 : U.move;
      const want = Math.atan2(tg.x - u.x, tg.z - u.z) - (u.cls === 'tank' ? u.rot : 0);
      u.aim = turnTo(u.aim, want, (u.cls === 'tank' ? 2 : 8) * dt);
      if (u.cd <= 0 && Math.abs(wrap(want - u.aim)) < .25) {
        u.cd = w.cd * this.r(.85, 1.2); u.fired = this.t;
        if (w.flame) this.ev('flame', { id: u.id, x: u.x, y: u.y + 1.3, z: u.z, tx: tg.x, ty: tg.y + 1, tz: tg.z });
        this.shoot(u, w, tg, u.cls === 'tank' ? 2.4 : 1.3);
      }
    } else if (u.cls === 'tank') u.aim = turnTo(u.aim, 0, dt);
    if (U.w2 && u.cd2 <= 0 && this.valid(u, u.target2, U.w2, U.w2.range)) { u.cd2 = U.w2.cd * this.r(.8, 1.3); u.fired2 = this.t; this.shoot(u, U.w2, u.target2, 1.7); }
    if (u.dir > 0) {
      const left = L - u.s;
      if (left <= (u.cls !== 'tank' ? 1.2 : w.range > 20 ? 7 : 4) + u.phase * .25) {      // o canhão para antes e deixa a frente para o lança-chamas
        k = 0;
        if (U.siege && this.tower.hp > 0) {
          this.damage(this.tower, U.siege * dt / MULT.he.bunker, 'he', u);
          if (u.cd <= 0) { u.cd = 2; this.fire({ kind: 'grenade', from: { x: u.x, y: u.y + 1.4, z: u.z }, to: { x: this.tower.x + this.r(-3, 3), y: this.tower.y + 1, z: this.tower.z + Math.sign(u.z - this.tower.z) * 5 }, T: .8, arc: 2.5, w: { type: 'he', dmg: 0, splash: 0 }, side: AL }); }
        }
      }
      if (u.cls === 'tank') for (const o of this.units) if (o !== u && o.cls === 'tank' && o.side === u.side && o.lane === u.lane && o.hp > 0 && o.s > u.s && o.s - u.s < 7 && Math.abs(o.off - u.off) < 2.6) { k = 0; if (!u.shift) this.giveWay(o, u); break; }
      if (!this.lines.wall && u.z < 3 && !u.lane.startsWith('R')) this.line('wall');
      if (!this.lines.crest && u.z < -25 && !u.lane.startsWith('R')) this.line('crest');
    } else if (u.s <= u.hold) k = 0;
    else if (k === 0 && u.s > L - 12) k = .5;
    if (u.aside || u.shift) k = 0;
    u.vel += (U.speed * u.var * k * (u.slow ?? 1) - u.vel) * Math.min(1, dt * 5);
    u.slow = 1;
    if (u.vel < .03) u.vel = 0;
    u.s += u.vel * u.dir * dt;
    if (!u.shift) u.off += (u.toOff - u.off) * Math.min(1, dt * .35) * (u.vel > .2 ? 1 : 0);
    const p = M.at(u.lane, u.s, u.off, this._p ||= {});
    let face = Math.atan2(p.tx * u.dir, p.tz * u.dir);
    if (u.shift) {      // vira, sai de lado e endireita
      const d = u.toOff - u.off, q = Math.sign(d), side = Math.atan2(-p.tz * q, p.tx * q);
      if (Math.abs(d) < .05) { u.off = u.toOff; u.shift = false; }
      else { face = side; u.off += q * Math.min(Math.abs(d), U.speed * .6 * dt * Math.max(0, Math.cos(wrap(side - u.rot)))); }
    }
    u.x = p.x; u.z = p.z; u.y = M.height(u.x, u.z);
    u.rot = turnTo(u.rot, u.cls === 'inf' && this.t - u.fired < .9 ? u.aim : face, (u.cls === 'tank' ? 1.3 : 7) * dt);
    u.phase += u.cls === 'inf' ? 0 : 0;
  }

  /** Há lugar para o tanque u ir até off, sem sair do ponto do caminho em que está? */
  sideFree(u, off) {
    const p = this.map.at(u.lane, u.s, off), near = (o) => Math.hypot(o.x - p.x, o.z - p.z) < o.r + 1.4;
    if (this.map.solid.some(near) || this.structs.some((o) => o.cls !== 'obst' && near(o))) return false;
    const a = Math.min(u.off, off), b = Math.max(u.off, off);
    return !this.units.some((o) => o !== u && o.cls === 'tank' && o.lane === u.lane && o.hp > 0 && Math.abs(o.s - u.s) < 5 && (Math.abs(o.off - off) < 2.6 || (o.off > a && o.off < b)));
  }

  /** O ponto p, na beira do caminho em s, atrapalha as duas filas de tanques? Acontece por dentro das curvas. */
  onRoad(lane, s, p) {
    for (let k = -8; k <= 8; k++) for (const off of [-1.7, 1.7]) { const q = this.map.at(lane, s + k, off); if (Math.hypot(q.x - p.x, q.z - p.z) < 2.6) return true; }
    return false;
  }

  /** O tanque o parou para atacar a torre e u, de alcance curto, está preso atrás: o sai para a beira ou, se não pode, u troca de fila. */
  giveWay(o, u) {
    const T = this.tower, reach = (e) => UNITS[e.type].w.range;
    if (o.target !== T || u.target === T || o.shift || reach(u) >= 20) return;
    const yields = (e) => {
      if (reach(e) <= reach(u) || e.aside || e.shift || e.target !== T) return false;
      const q = Math.sign(e.off - u.off) || Math.sign(e.off) || 1, side = [q, -q].find((k) => this.sideFree(e, k * 4.5));
      if (!side) return false;
      const p = this.map.at(e.lane, e.s, side * 4.5);
      if (Math.hypot(p.x - T.x, p.z - T.z) - T.r < reach(e) - .5 && !this.onRoad(e.lane, e.s, p)) { e.toOff = side * 4.5; e.shift = e.aside = true; }
      return true;      // longe da torre ou numa curva, espera ele avançar
    };
    if (yields(o) || u.swapped) return;
    const to = u.off > 0 ? -1.7 : 1.7, row = this.units.filter((e) => e !== u && e.cls === 'tank' && e.lane === u.lane && e.hp > 0 && Math.abs(e.off - to) < 2.6);
    if (row.some((e) => e.s > u.s && reach(e) <= reach(u))) return;
    if (this.sideFree(u, to)) { u.toOff = to; u.shift = u.swapped = true; } else for (const e of row) if (Math.abs(e.s - u.s) < 5) yields(e);
  }

  line(k) {
    this.lines[k] = true;
    const g = k === 'wall' ? 150 : 220;
    if (this.mode === 'attack') this.money.al += g;
    this.ev('line', { k, g });
  }

  stepBoat(b, dt) {
    if (b.hp <= 0) return;
    const B = BOATS[b.type];
    if (b.state === 'in') {
      const dx = b.tx - b.x, dz = b.tz - b.z, d = Math.hypot(dx, dz), v = Math.min(B.speed, 1.5 + d * .9);
      b.vel = v; b.rot = turnTo(b.rot, Math.atan2(dx, dz), dt);
      if (d < .5) { b.state = 'out'; b.wait = .5; b.vel = 0; this.ev('beach', { x: b.x, z: b.z }); } else { b.x += dx / d * v * dt; b.z += dz / d * v * dt; }
    } else if (b.state === 'out') {
      b.ramp = Math.min(1, b.ramp + dt * 2.2);
      b.rot = turnTo(b.rot, Math.PI, dt);
      if ((b.wait -= dt) <= 0) {
        if (b.cargo.length) {
          const ty = b.cargo.pop(), inf = UNITS[ty].cls === 'inf';
          this.spawn(ty, b.lane, 0, 0, { off: b.off + (inf ? this.r(-1, 1) : 0), toOff: inf ? this.r(-2.4, 2.4) : (b.off < 0 ? -1.7 : 1.7) });
          this.stats.landed++; b.wait = inf ? .28 : 1.4;
        } else { b.state = 'back'; b.wait = 1; }
      }
    } else {
      b.ramp = Math.max(0, b.ramp - dt);
      b.z += B.speed * .6 * dt; b.vel = -B.speed * .6;
      if (b.z > 135) b.gone = true;
    }
  }

  stepPlane(p, dt) {
    p.t += dt;
    if (p.hp <= 0) {      // caindo em chamas
      p.fall = (p.fall || 0) + dt; p.y -= (6 + p.fall * 16) * dt; p.pitch = Math.min(.9, p.fall * .5); p.bank += dt * 1.6;
      p.x += p.dx * p.speed * dt; p.z += p.dz * p.speed * dt;
      if (p.y <= Math.max(0, this.map.height(p.x, p.z))) { p.gone = true; this.ev('boom', { x: p.x, y: Math.max(0, this.map.height(p.x, p.z)), z: p.z, r: 6, kind: 'plane' }); }
      return;
    }
    p.x += p.dx * p.speed * dt; p.z += p.dz * p.speed * dt;
    if (p.type === 'c47') {
      if (p.left > 0 && (p.x - p.dropX) * p.dx > -13 && (p.next -= dt) <= 0) {
        p.next = .13; p.left--;
        const u = this.spawn('para', p.lane, 0, 0, { state: 'chute' });
        u.x = p.x - p.dx * 4; u.y = p.y - 2; u.z = p.z + this.r(4, 15); u.rot = this.rnd() * 6;
      }
    } else {
      const d = (p.tx - p.x) * p.dx + (p.tz - p.z) * p.dz, g = Math.max(0, this.map.height(p.x, p.z));
      const cruise = p.type === 'stuka' ? 52 : 34, low = g + (p.type === 'stuka' ? 16 : 13);
      const want = d > 75 ? cruise : d > -4 ? low + (cruise - low) * Math.max(0, d / 75) ** 1.3 : Math.min(cruise + 10, low + (-d) * .6);
      const vy = (want - p.y) * 2.2;
      p.y += vy * dt; p.pitch += (Math.atan2(-vy, p.speed) - p.pitch) * Math.min(1, dt * 5);
      if (p.type === 'p47' && d < 62 && d > 6 && (p.next -= dt) <= 0) {
        p.next = .07;
        const f = Math.max(0, d - 14) * this.r(.75, 1.05), x = p.tx - p.dx * f + this.r(-1.6, 1.6), z = p.tz - p.dz * f + this.r(-1.6, 1.6), y = Math.max(0, this.map.height(x, z));
        this.explode(x, y, z, { type: 'bullet', dmg: 26, splash: 2 }, AL);
        this.ev('tracer', { from: { x: p.x, y: p.y - .3, z: p.z }, tx: x, ty: y, tz: z, hit: true, snd: 'mg', side: AL, strafe: 1 });
      }
      if (p.bombs > 0 && d < 21 - (2 - p.bombs) * 5) {
        p.bombs--;
        const x = p.tx + this.r(-2, 2), z = p.tz + this.r(-2, 2);
        this.fire({ kind: 'bomb', from: { x: p.x, y: p.y - 1, z: p.z }, to: { x, y: Math.max(0, this.map.height(x, z)), z }, T: .75, arc: 0, w: { type: 'he', dmg: p.type === 'stuka' ? 420 : 250, splash: 6.2 }, side: p.side });
      }
    }
    if (p.t > 4 && (Math.abs(p.x) > 190 || p.z < -190 || p.z > 210)) p.gone = true;
  }

  stepProjs(dt) {
    let n = 0;
    for (const p of this.projs) {
      p.t += dt;
      if (p.homing && p.homing.hp > 0) { p.to.x = p.homing.x; p.to.z = p.homing.z; }
      const k = Math.min(1, p.t / p.T), a = p.from, b = p.to;
      p.x = a.x + (b.x - a.x) * k; p.z = a.z + (b.z - a.z) * k; p.y = a.y + (b.y - a.y) * k + p.arc * 4 * k * (1 - k);
      if (k < 1) { this.projs[n++] = p; continue; }
      if (p.w.dmg) this.explode(b.x, b.y, b.z, p.w, p.side, p.src, p.homing);
      this.ev('boom', { x: b.x, y: b.y, z: b.z, r: p.kind === 'naval' || p.kind === 'bomb' ? 5 : p.big ? 4.2 : p.kind === 'mortar' ? 2.8 : p.kind === 'shell' ? 1.9 : 1.4, kind: p.kind, water: this.map.height(b.x, b.z) < -.15 && !p.homing });
    }
    this.projs.length = n;
  }

  reap() {
    let dirty = false;
    for (const u of this.units) if (u.hp <= 0) {
      dirty = true;
      const U = UNITS[u.type];
      if (u.side === AL) { this.stats.killsAl++; if (u.cls === 'tank') this.stats.tanksLost++; this.money.ax += U.bounty * (this.mode === 'defense' ? 1 : .35); } else { this.stats.killsAx++; this.money.al += U.bounty; }
      this.ev('die', { id: u.id, type: u.type, cls: u.cls, side: u.side, x: u.x, y: u.y, z: u.z, rot: u.rot, aim: u.aim, by: u.deathBy, chute: u.state === 'chute', bounty: U.bounty });
    }
    if (dirty) this.units = this.units.filter((u) => u.hp > 0);
    dirty = false;
    for (const s of this.structs) if (s.hp <= 0) {
      dirty = true;
      if (!s.sold && !s.spentUp) { this.stats.structsLost++; this.money.al += (CARDS[s.type]?.cost || 0) * (this.mode === 'attack' ? .4 : 0); }
      this.ev('ruin', { id: s.id, type: s.type, x: s.x, y: s.y, z: s.z, rot: s.rot, r: s.r, sold: s.sold || s.spentUp });
      if (s.type === 'tower') this.end(AL, 'torre');
    }
    if (dirty) this.structs = this.structs.filter((s) => s.hp > 0);
    dirty = false;
    for (const b of this.boats) if (b.hp <= 0 || b.gone) {
      dirty = true;
      if (b.hp <= 0) {
        this.stats.boatsLost++; this.stats.killsAl += b.cargo.length;
        this.money.ax += (BOATS[b.type].bounty + b.cargo.reduce((a, c) => a + UNITS[c].bounty, 0) * .7) * (this.mode === 'defense' ? 1 : .35);
        this.ev('sink', { type: b.type, x: b.x, y: 0, z: b.z, rot: b.rot, ramp: b.ramp });
      }
    }
    if (dirty) this.boats = this.boats.filter((b) => b.hp > 0 && !b.gone);
    for (const s of this.ships) if (s.hp <= 0 && !s.sunk) { s.sunk = this.t; this.money.ax += 200; this.ev('shipdown', { x: s.x, z: s.z, id: s.id }); }
    dirty = false;
    for (const p of this.planes) {
      if (p.hp <= 0 && !p.down) { p.down = true; this.stats.killsAl += p.left || 0; if (p.side === AL) this.money.ax += PLANES[p.type].bounty * (this.mode === 'defense' ? 1 : .35); this.ev('down', { type: p.type, x: p.x, y: p.y, z: p.z }); }
      if (p.gone) dirty = true;
    }
    if (dirty) this.planes = this.planes.filter((p) => !p.gone);
  }

  end(winner, why) {
    if (this.over) return;
    this.over = { winner, why, t: this.t };
    this.ev('over', this.over);
  }

  // ---------------------------------------------------------------- ondas do modo defesa
  /** Expande a onda i na lista de cartas já multiplicada pela dificuldade. */
  waveList(i) {
    const R = rngOf(i * 977 + 5), out = [];
    for (const [t, card, n, lane] of WAVES[i].list) {
      const m = Math.max(1, Math.round(n * this.diff.waveMul + (R() - .5) * .3));
      for (let k = 0; k < m; k++) out.push({ t: t + k * (card === 'croc' ? 7 : card === 'sherman' ? 5.5 : card === 'para' ? 3.5 : 3.2), card, lane: lane === '*' ? SEA_LANES[R() * 3 | 0] : lane === 'R' ? REAR_LANES[(k + i) % 2] : lane });
    }
    return out.sort((a, b) => a.t - b.t);
  }

  startWave() {
    if (this.wave >= WAVES.length || this.waveState === 'spawn' || this.over) return false;
    if (this.waveT > 1 && this.waveState === 'prep') this.money.ax += Math.round(this.waveT * 1.5);
    this.queue = this.waveList(this.wave); this.waveT = 0; this.waveState = 'spawn'; this.wave++;
    const W = WAVES[this.wave - 1];
    this.airQ = [];
    for (let i = 0; i < Math.round((W.naval || 0) * this.diff.strikes); i++) this.airQ.push({ t: this.r(8, 30) + i * 9, card: 'naval' });
    for (let i = 0; i < Math.round((W.p47 || 0) * this.diff.strikes); i++) this.airQ.push({ t: this.r(5, 34), card: 'p47' });
    this.ev('wave', { n: this.wave, total: WAVES.length });
    return true;
  }

  stepWaves(dt) {
    if (this.waveState === 'prep') { if ((this.waveT -= dt) <= 0) this.startWave(); return; }
    this.waveT += dt;
    while (this.queue.length && this.queue[0].t <= this.waveT) { const q = this.queue.shift(); this.deploy(q.card, q.lane, true); }
    for (let i = this.airQ.length - 1; i >= 0; i--) if (this.airQ[i].t <= this.waveT) {
      const q = this.airQ.splice(i, 1)[0], t = this.bestStrike(AL, q.card === 'naval' ? 8 : 6, .35);
      if (t) this.strike(q.card, t.x, t.z, true);
    }
    const alive = this.boats.some((b) => b.state !== 'back') || this.planes.some((p) => p.left > 0) || this.units.some((u) => u.side === AL);
    if (!this.queue.length && !alive && !this.airQ.length) {
      this.ev('waveend', { n: this.wave, bonus: 90 + this.wave * 20 });
      this.money.ax += 90 + this.wave * 20;
      if (this.wave >= WAVES.length) this.end(AX, 'ondas'); else { this.waveState = 'prep'; this.waveT = 22; }
    }
  }

  /** Ponto que mais dói bombardear, com um pouco de acaso. */
  bestStrike(side, r, fuzz = .2) {
    const foes = side === AL ? this.structs.filter((s) => s.cls !== 'obst' && s.type !== 'tower') : [...this.units.filter((u) => u.side === AL && u.state === 'walk'), ...this.boats.filter((b) => b.state !== 'back' && b.z < 70)];
    let best = null, bv = 0;
    for (const e of foes) {
      let v = 0;
      for (const o of foes) if (Math.hypot(o.x - e.x, o.z - e.z) < r) v += side === AL ? o.spent : o.cls === 'tank' ? 90 : o.cls === 'boat' ? 45 : 11;
      v *= 1 + (this.rnd() - .5) * 2 * fuzz;
      if (v > bv) { bv = v; best = { x: e.x + Math.sin(e.rot) * (e.vel || 0) * 2, z: e.z + Math.cos(e.rot) * (e.vel || 0) * 2, v }; }
    }
    return best;
  }
}
