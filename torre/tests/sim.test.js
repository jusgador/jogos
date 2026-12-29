import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { GameMap } from '../src/sim/map.js';
import { Sim, STEP } from '../src/sim/sim.js';
import { CARDS, STRUCTS, WAVES, MULT, UNITS, SEA_LANES } from '../src/sim/data.js';
import { CARD_TEXT } from '../src/ui/text.js';
import { play } from './balance.js';
import { guessLevel, QUAL, QUAL_TOQUE } from '../src/device.js';
import { CARD_SHORT } from '../src/ui/text.js';

const map = new GameMap(JSON.parse(readFileSync(new URL('../src/assets/terrain.json', import.meta.url))));
const mk = (mode = 'defense', o = {}) => { const s = new Sim(map, { mode, diff: 'veterano', seed: 3, ...o }); s.money.ax = s.money.al = 1e5; return s; };
const run = (s, sec, f) => { const all = []; for (let i = 0; i < sec / STEP; i++) { s.step(STEP); all.push(...s.events.splice(0)); if (f?.()) break; } return all; };
const beside = (s, type, lane, k) => { for (let d = 3; d < 30; d += .5) for (const q of [1, -1]) { const p = map.at(lane, map.lanes[lane].len * k, d * q); if (!s.siteError(type, p.x, p.z)) return { ...p }; } throw new Error('sem lugar'); };

test('toda carta tem texto, e todo tipo de alvo tem multiplicador', () => {
  for (const id in CARDS) assert.ok(CARD_TEXT[id], id);
  for (const w of Object.values(MULT)) for (const c of ['inf', 'boat', 'tank', 'soft', 'bunker', 'air', 'ship', 'obst']) assert.equal(typeof w[c], 'number');
  for (const w of WAVES) for (const [, card] of w.list) assert.equal(CARDS[card].side, 'al');
});

test('caminhos vão do mar (ou da retaguarda) até a torre', () => {
  for (const [k, l] of Object.entries(map.lanes)) {
    const a = l.pts[0], b = l.pts.at(-1);
    assert.ok(k.startsWith('R') ? a.z < -95 : a.z > 35);
    assert.ok(Math.hypot(b.x - map.tower.x, b.z - map.tower.z) < 13);
    for (let i = 1; i < l.pts.length; i++) assert.ok(map.height(l.pts[i].x, l.pts[i].z) > -1.3);
  }
});

test('regras de construção', () => {
  const s = mk(), p = map.at('C', 40);
  assert.match(s.build('mg', p.x, p.z), /caminho/);
  assert.match(s.build('mg', 0, 60), /combate|maré/);
  assert.match(s.build('wire', 25, -60), /caminho/);
  assert.equal(s.build('wire', p.x, p.z), null);
  assert.match(s.build('wire', p.x, p.z), /obstáculo/);
  const q = beside(s, 'mg', 'C', .5), cash = s.money.ax;
  assert.equal(s.build('mg', q.x, q.z), null); assert.equal(s.money.ax, cash - CARDS.mg.cost);
  assert.match(s.build('mg', q.x, q.z), /ocupado/);
  s.money.ax = 5; const e = beside(s, 'pak', 'W', .5); assert.match(s.build('pak', e.x, e.z), /insuficientes/);
});

test('melhorar, reparar e desmontar', () => {
  const s = mk(), q = beside(s, 'mg', 'C', .5); s.build('mg', q.x, q.z); const o = s.structs.at(-1);
  assert.equal(s.upgrade(o), null); assert.equal(s.upgrade(o), null); assert.equal(o.lvl, 3); assert.match(s.upgrade(o), /máximo/);
  o.hp = 100; assert.equal(s.repair(o), null); assert.equal(o.hp, o.maxHp);
  const c = s.money.ax; assert.equal(s.sell(o), null); assert.ok(s.money.ax > c); s.step(STEP); assert.ok(!s.structs.includes(o));
});

test('toda tropa que chega à torre a machuca, menos o médico', () => {
  for (const type in UNITS) if (UNITS[type].side === 'al' && type !== 'medic') for (const lane in map.lanes) {
    const s = mk('attack'), u = s.spawn(type, lane, map.lanes[lane].len - 20, 0); u.hp = u.maxHp = 1e9;
    run(s, 40); assert.ok(s.tower.hp < s.tower.maxHp, `${type} em ${lane}`);
  }
});

test('Shermans em fila atiram todos na torre', () => {
  const s = mk('attack'), L = map.lanes.C.len, q = [-1.7, 1.7, 0].map((off, i) => s.spawn('sherman', 'C', L - 20 - i * 9, off));
  for (const u of q) u.hp = u.maxHp = 1e9;
  run(s, 60); for (const u of q) assert.equal(u.target, s.tower);
});

test('Crocodile alcança a torre mesmo com Shermans na frente', () => {
  for (const lane of SEA_LANES) for (const q of [1, -1]) for (const col of [['sherman', 'sherman', 'croc', 'croc'], ['croc', 'sherman', 'sherman', 'croc']]) {
    const s = mk('attack'), L = map.lanes[lane].len, us = col.map((t, i) => s.spawn(t, lane, L - 22 - i * 7.5, (i % 2 ? 1.7 : -1.7) * (i > 1 ? -q : q)));
    s.tower.hp = s.tower.maxHp = 1e8; for (const u of us) u.hp = u.maxHp = 1e9;
    run(s, 90); for (const u of us) assert.equal(u.target, s.tower, `${u.type} em ${lane}`);
  }
});

test('lancha desembarca a tropa, que marcha até a torre', () => {
  const s = mk('attack'); s.deploy('rifle', 'W'); run(s, 20); assert.equal(s.units.length, CARDS.rifle.n);
  run(s, 60); assert.ok(s.tower.hp < s.tower.maxHp);
});

test('paraquedistas caem atrás da torre e a Flak derruba o avião', () => {
  const s = mk('attack'); s.deploy('para', 'W'); run(s, 25); const p = s.units.filter((u) => u.type === 'para');
  assert.ok(p.length >= 6); assert.ok(p.every((u) => u.z < map.tower.z && u.lane === 'RW'));
  const t = mk('attack'); for (const k of [.2, .35, .5, .65]) { const q = beside(t, 'flak', 'RW', k); t.build('flak', q.x, q.z); }
  run(t, 2); for (let i = 0; i < 3; i++) t.launch('c47', { lane: 'RW', n: 8 });
  assert.ok(run(t, 20).some((e) => e.t === 'down'));
});

test('arame prende infantaria, ouriço prende tanque, minas explodem e engenheiro as limpa', () => {
  const time = (unit, ob) => { const s = mk('attack'); if (ob) { const p = map.at('C', 25); s.build(ob, p.x, p.z); } const u = s.spawn(unit, 'C', 15, 0); u.var = 1; run(s, 60, () => u.s > 32 || u.hp <= 0); return s.t; };
  assert.ok(time('rifle', 'wire') > time('rifle') * 1.4); assert.ok(time('sherman', 'hogs') > time('sherman') * 1.4); assert.ok(time('rifle', 'hogs') < time('rifle') * 1.1);
  const s = mk('attack'), p = map.at('C', 25); s.build('mines', p.x, p.z); s.spawn('rifle', 'C', 18, 0); assert.ok(run(s, 15).some((e) => e.t === 'boom' && e.kind === 'mine'));
  const z = mk('attack'); z.build('mines', p.x, p.z); const e = z.spawn('engineer', 'C', 12, 0); run(z, 25, () => !z.structs.some((o) => o.type === 'mines')); assert.ok(e.hp > 0); assert.ok(e.s < 40); assert.ok(!z.structs.some((o) => o.type === 'mines'));
});

test('MG serve contra infantaria e não contra tanque; Pak ao contrário', () => {
  const kill = (st, unit) => { const s = mk('attack'), q = beside(s, st, 'C', .5); s.build(st, q.x, q.z); s.step(STEP); s.structs.at(-1).hp = s.structs.at(-1).maxHp = 1e9; const u = s.spawn(unit, 'C', map.lanes.C.len * .45, 0); u.maxHp = u.hp = 1e6; run(s, 6); return (1e6 - u.hp) / UNITS[unit].hp; };
  assert.ok(kill('mg', 'rifle') > kill('pak', 'rifle')); assert.ok(kill('pak', 'sherman') > 5 * kill('mg', 'sherman'));
});

test('casamata afunda lancha', () => {
  const s = mk('attack'); let ok = false;
  for (let x = -40; x <= 40 && !ok; x += 3) for (let z = -20; z < 14; z += 3) if (!s.siteError('casemate', x, z)) { s.build('casemate', x, z); ok = true; break; }
  assert.ok(ok); run(s, 2); for (const l of SEA_LANES) for (let i = 0; i < 3; i++) s.deploy('rifle', l, true); assert.ok(run(s, 12).some((e) => e.t === 'sink'));
});

test('bombardeios acertam o alvo e a fumaça protege', () => {
  for (const c of ['naval', 'p47']) { const s = mk('attack'), q = beside(s, 'mg', 'C', .5); s.build('mg', q.x, q.z); const o = s.structs.at(-1); run(s, 2); s.strike(c, q.x, q.z); run(s, 9); assert.ok(o.hp < o.maxHp * .6, c); }
  for (const c of ['barrage', 'stuka']) { const s = mk('attack'), p = map.at('C', 40); const u = s.spawn('sherman', 'C', 40, 0); u.var = 0; s.strike(c, p.x, p.z); run(s, 9); assert.ok(u.hp < u.maxHp, c); }
  const hurt = (smoke) => { const s = mk('attack'), q = beside(s, 'watch', 'C', .6); s.build('watch', q.x, q.z); const p = map.at('C', 40); if (smoke) s.strike('smoke', p.x, p.z); run(s, 3.5); const u = s.spawn('rifle', 'C', 40, 0); u.hp = u.maxHp = 1e5; u.var = 0; run(s, 9); return 1e5 - u.hp; };
  assert.ok(hurt(true) < hurt(false) * .5);
});

test('contra-ataque sai da torre e segura o ponto', () => {
  const s = mk(), p = map.at('E', 50); assert.equal(s.sortie('panzer', p.x, p.z), null); run(s, 40); const u = s.units[0]; assert.ok(Math.hypot(u.x - p.x, u.z - p.z) < 5);
});

test('fim de jogo: evento, vencedor e tempo', () => {
  const s = mk('attack'); s.damage(s.tower, 1e9, 'he'); const e = run(s, .1).find((q) => q.t === 'over'); assert.equal(e.winner, 'al'); assert.equal(e.why, 'torre');
  const t = mk('attack'); t.timeLeft = .05; run(t, .2); assert.equal(t.over.winner, 'ax');
});

test('partidas inteiras terminam e nada vira NaN', () => {
  for (const m of ['defense', 'attack']) { const r = play(m, 'recruta', 2); assert.ok(r.win); assert.ok(Number.isFinite(r.money)); assert.ok(Number.isFinite(r.tower)); }
});

test('nível gráfico inicial conforme o aparelho', () => {
  const g = (o) => guessLevel({ userAgent: 'Android', platform: 'Linux', maxTouchPoints: 5, ...o });
  assert.equal(g({ hardwareConcurrency: 8 }), 'alta');                        // Firefox não informa a memória
  assert.equal(g({ hardwareConcurrency: 8, deviceMemory: 4 }), 'media');
  assert.equal(g({ hardwareConcurrency: 8, deviceMemory: 2 }), 'baixa');
  assert.equal(g({ hardwareConcurrency: 4 }), 'baixa');
  assert.equal(g({ userAgent: 'iPhone', hardwareConcurrency: 6 }), 'media');
  assert.equal(g({ platform: 'MacIntel', hardwareConcurrency: 8 }), 'media');  // iPad que se apresenta como Mac
  for (const k of Object.keys(QUAL)) assert.ok(QUAL_TOQUE[k]);
});

test('nomes curtos existem só para cartas de verdade e cabem na carta', () => {
  for (const [k, v] of Object.entries(CARD_SHORT)) { assert.ok(CARDS[k], k); assert.ok(v.length <= 10, v); }
});
