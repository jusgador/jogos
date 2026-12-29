import { AL, AX, CARDS, STRUCTS, SEA_LANES, REAR_LANES } from './data.js';

const near = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

/** Comandante da defesa: adversário no modo ataque e robô de teste no modo defesa. */
export class DefenderAI {
  constructor(sim) {
    this.sim = sim; this.t = 0; this.threat = { inf: 1, tank: .15, air: .15 }; this.laneHeat = { W: 1, C: 1, E: 1, RW: .15, RE: .15 };
    if (sim.mode === 'attack') this.opening();
  }

  opening() {
    const s = this.sim;
    for (const l of SEA_LANES) { this.place('mg', l, .52); this.place('wire', l, .22); }
    for (const l of ['C', 'W', 'E']) this.place('pak', l, .58);
    for (const [ty, l, f] of [['mortar', 'C', .8], ['mines', 'W', .3], ['mines', 'E', .3], ['watch', 'C', .7], ['hogs', 'C', .28], ['flak', 'RW', .8], ['mg', 'C', .4]]) if (s.money.ax > 330) this.place(ty, l, f);
    if (s.diffName !== 'recruta') { s.money.ax += 420; this.place('casemate', 'C', .5); }
    for (const o of s.structs) o.building = 0;
  }

  /** Procura um lugar válido ao lado do setor, perto da fração f do caminho. */
  place(type, lane, f) {
    const s = this.sim, M = s.map, L = M.lanes[lane].len, S = STRUCTS[type];
    let best = null, bv = -1e9;
    for (let i = 0; i < 26; i++) {
      const q = L * Math.min(.93, Math.max(.08, f + (s.rnd() - .5) * .28)), side = s.rnd() < .5 ? -1 : 1;
      const p = M.at(lane, q, S.path ? 0 : side * (2.9 + S.r * .75 + s.rnd() * (type === 'mortar' ? 14 : 5)));
      if (s.siteError(type, p.x, p.z)) continue;
      let v = -Math.abs(q / L - f) * 20 + s.rnd() * 2;
      for (const o of s.structs) { const d = near(o, p); if (o.type === type && d < 12) v -= 4; if (d < 6) v -= 1.5; }
      if (v > bv) { bv = v; best = { ...p }; }
    }
    return best ? s.build(type, best.x, best.z) : 'sem lugar';
  }

  update(dt) {
    if ((this.t -= dt) > 0 || this.sim.over) return;
    this.t = 1.1;
    const s = this.sim, foes = s.units.filter((u) => u.side === AL);
    for (const k in this.threat) this.threat[k] *= .985;
    for (const k in this.laneHeat) this.laneHeat[k] *= .985;
    const seen = (l, inf, tank) => { this.threat.inf += inf * .012; this.threat.tank += tank * .05; this.laneHeat[l] += (inf + tank * 5) * .01; };
    for (const u of foes) { seen(u.lane, u.cls === 'inf' ? 1 : 0, u.cls === 'tank' ? 1 : 0); if (u.type === 'para') this.threat.air += .02; }
    for (const b of s.boats) if (b.state === 'in') seen(b.lane, b.type === 'lcvp' ? 5 : 0, b.type === 'lct' ? 1 : 0);
    for (const p of s.planes) if (p.side === AL) this.threat.air += .12;
    // emergências: infantaria e panzer para tapar brechas, artilharia nos aglomerados
    const deep = foes.filter((u) => u.state === 'walk' && s.map.lanes[u.lane].len - u.s < 42);
    if (deep.length) {
      const u = deep.reduce((a, b) => (b.s > a.s ? b : a)), tank = deep.some((x) => x.cls === 'tank'), p = s.map.at(u.lane, Math.min(u.s + 9, s.map.lanes[u.lane].len - 9));
      if (tank || deep.length > 6) s.sortie('panzer', p.x, p.z);
      if (deep.length > 3) s.sortie('gren', p.x, p.z);
    }
    const hit = s.bestStrike(AX, 8);
    if (hit && hit.v > 95 && s.money.ax > 210) { if (s.strike('barrage', hit.x, hit.z)) { if (hit.v > 130) s.strike('stuka', hit.x, hit.z); } }
    const T = s.tower;
    if (T.hp < T.maxHp * .5 && s.money.ax > 220) s.repair(T);
    for (const o of s.structs) if (o.hp < o.maxHp * .55 && s.repairCost(o) < s.money.ax * .5) s.repair(o);
    const reserve = foes.length ? 70 : 0;
    for (let i = 0; i < 2 && s.money.ax - reserve > 60; i++) if (!this.invest(s.money.ax - reserve)) break;
  }

  invest(cash) {
    const s = this.sim, n = {}, cover = {};
    for (const o of s.structs) { n[o.type] = (n[o.type] || 0) + o.lvl; if (o.type !== 'tower') { const l = o.lane || s.map.nearest(o.x, o.z).lane; cover[l] = (cover[l] || 0) + o.spent; } }
    const T = this.threat, c = (k) => n[k] || 0;
    const want = { mg: (T.inf * 1.5 + 2) / (1 + c('mg')), pak: (T.tank * 3.2 + .8) / (1 + c('pak')), mortar: (T.inf * .9 + .8) / (1 + c('mortar') * 1.3), watch: (T.inf * .5 + .5) / (1 + c('watch') * 1.4), flak: (T.air * 2.4 + .25) / (1 + c('flak') * 1.3), casemate: (.7 + T.tank * .6) / (1 + c('casemate') * 2.2), wire: .8 / (1 + c('wire') * .8), mines: .8 / (1 + c('mines') * .7), hogs: (T.tank * .8) / (1 + c('hogs')) };
    let lane = null, lv = -1;
    for (const l in this.laneHeat) { const v = (this.laneHeat[l] + .1) / (200 + (cover[l] || 0)); if (v > lv) { lv = v; lane = l; } }
    const type = Object.keys(want).reduce((a, b) => (want[b] > want[a] ? b : a));
    if (type === 'flak' && s.rnd() < .7) lane = REAR_LANES[s.rnd() * 2 | 0];
    if (type === 'casemate') lane = lane.startsWith('R') ? 'C' : lane;
    // com a base montada, melhorar rende mais que espalhar
    if (s.structs.length > 11 && s.rnd() < .55) {
      const up = s.structs.filter((o) => { const k = s.upgradeCost(o); return k && k <= cash; }).sort((a, b) => b.kills - a.kills)[0];
      if (up) return !s.upgrade(up);
    }
    if (CARDS[type].cost > cash) return false;
    const rear = lane.startsWith('R');
    const f = { mg: rear ? .5 : .5, pak: .58, mortar: .75, watch: .66, flak: .6, casemate: .5, wire: rear ? .4 : .25, mines: rear ? .45 : .35, hogs: .3 }[type];
    return !this.place(type, lane, f + (s.rnd() - .5) * .16);
  }
}

/** Comandante do ataque com verba própria: usado na demonstração do menu e nos testes de equilíbrio. */
export class AttackerAI {
  constructor(sim) { this.sim = sim; this.t = 0; this.lane = 'C'; this.plan = 0; }

  update(dt) {
    if ((this.t -= dt) > 0 || this.sim.over) return;
    this.t = 1;
    const s = this.sim, m = s.money.al;
    if (s.t > this.plan) {
      const v = {}; for (const l of SEA_LANES) v[l] = s.rnd() * 260;
      for (const o of s.structs) if (o.type !== 'tower') { const l = s.map.nearest(o.x, o.z, SEA_LANES).lane; v[l] += o.spent; }
      this.lane = SEA_LANES.reduce((a, b) => (v[b] < v[a] ? b : a)); this.plan = s.t + 55; this.step = 0; this.push = 480;
    }
    const hit = s.bestStrike(AL, 8);
    const mine = s.units.filter((u) => u.side === AL).length;
    if (mine > 6 && hit && hit.v > 230 && m > 260) { if (s.strike('naval', hit.x, hit.z) && hit.v > 200) s.strike('p47', hit.x, hit.z); }
    const flak = s.structs.filter((o) => o.type === 'flak').length;
    if (m > 330 && flak < 3 && s.rnd() < .25) s.deploy('para', s.rnd() < .5 ? 'RW' : 'RE');
    if (this.step === 0 && m < this.push && s.t > 5) return;      // junta verba e ataca em massa
    const seq = ['sherman', 'rifle', 'engineer', 'rifle', 'bazooka', 'sherman', 'medic', 'rifle', 'mortarman', 'croc'];
    for (let i = 0; i < 3; i++) {
      const c = seq[this.step % seq.length];
      if (s.cdLeft(c) > 3) { this.step++; continue; }
      if (s.deploy(c, this.lane)) break;
      this.step++;
    }
  }
}
