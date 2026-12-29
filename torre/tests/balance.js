// Batalhas entre robôs, para medir o equilíbrio. node tests/balance.js [partidas] [filtro]
import { readFileSync } from 'node:fs';
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';
import { GameMap } from '../src/sim/map.js';
import { Sim, STEP } from '../src/sim/sim.js';
import { DefenderAI, AttackerAI } from '../src/sim/ai.js';

export function play(mode, diff, seed) {
  const map = new GameMap(JSON.parse(readFileSync(new URL('../src/assets/terrain.json', import.meta.url))));
  const s = new Sim(map, { mode, diff, seed }), d = new DefenderAI(s), a = mode === 'attack' ? new AttackerAI(s) : null;
  let maxU = 0;
  while (!s.over && s.t < 2400) { s.step(STEP); d.update(STEP); a?.update(STEP); s.events.length = 0; maxU = Math.max(maxU, s.units.length); }
  const n = {}; for (const o of s.structs) n[o.type] = (n[o.type] || 0) + 1;
  return { mode, diff, seed, win: s.over?.winner, t: Math.round(s.t), tower: Math.round(s.tower.hp / s.tower.maxHp * 100), wave: s.wave, maxU, money: Math.round(s.money.ax), n, st: s.stats };
}
if (isMainThread && process.argv[1]?.endsWith('balance.js')) {
  const N = +(process.argv[2] || 8), f = process.argv[3] || '';
  const jobs = ['defense', 'attack'].flatMap((m) => ['recruta', 'veterano', 'heroi'].map((d) => [m, d])).filter((j) => j.join('-').includes(f));
  await Promise.all(jobs.map(([m, d]) => new Promise((ok, no) => new Worker(new URL(import.meta.url), { workerData: { m, d, N } }).on('message', (R) => {
    const w = R.filter((r) => r.win === (m === 'defense' ? 'ax' : 'al')).length;
    console.log(`${m} ${d}: jogador-robô vence ${w}/${N} | t ${R.map((r) => r.t).join(' ')} | torre% ${R.map((r) => r.tower).join(' ')} | onda ${R.map((r) => r.wave).join(' ')} | máx un. ${Math.max(...R.map((r) => r.maxU))} | verba ${R.map((r) => r.money).join(' ')}\n   ${JSON.stringify(R[0].n)} ${JSON.stringify(R[0].st)}`);
  }).on('error', no).on('exit', ok))));
} else if (!isMainThread && workerData?.N) parentPort.postMessage(Array.from({ length: workerData.N }, (_, i) => play(workerData.m, workerData.d, i + 1)));
