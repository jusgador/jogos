// Tabelas do jogo. Distâncias em metros do mapa, tempos em segundos.
export const AL = 'al', AX = 'ax';

// quanto cada munição machuca cada tipo de alvo
export const MULT = {
  bullet:  { inf: 1,   boat: .35, tank: .03, soft: .24, bunker: .04, air: .5, ship: 0,  obst: .1 },
  ap:      { inf: .45, boat: 1,   tank: 1,   soft: .85, bunker: .50, air: 0,  ship: .5, obst: .4 },
  he:      { inf: 1,   boat: .8,  tank: .40, soft: 1,   bunker: .45, air: .6, ship: .6, obst: .9 },
  flame:   { inf: 1.3, boat: .5,  tank: .30, soft: 1.5, bunker: 1.1, air: 0,  ship: 0,  obst: .6 },
  flak:    { inf: .8,  boat: .6,  tank: .10, soft: .5,  bunker: .05, air: 1,  ship: 0,  obst: .2 },
  charge:  { inf: 1,   boat: 1,   tank: 1.1, soft: 1.2, bunker: 1.3, air: 0,  ship: 0,  obst: 4 },
};

const W = (type, dmg, cd, range, o = {}) => ({ type, dmg, cd, range, acc: 1, ...o });

/** Soldados e veículos. move = fração da velocidade enquanto atira. siege = dano por segundo colado à torre. */
export const UNITS = {
  rifle:    { side: AL, cls: 'inf',  hp: 62,  speed: 3.7, w: W('bullet', 9, 1.0, 15, { acc: .8, snd: 'rifle' }), move: .6, siege: 5, bounty: 5 },
  engineer: { side: AL, cls: 'inf',  hp: 80,  speed: 4.0, w: W('charge', 75, 2.8, 7.5, { proj: 'grenade', splash: 2.2, groundOnly: 1 }), move: .55, siege: 12, bounty: 9, sapper: 1 },
  bazooka:  { side: AL, cls: 'inf',  hp: 62,  speed: 3.5, w: W('ap', 72, 3.2, 21, { proj: 'rocket', splash: 1.8, acc: .85 }), move: .25, siege: 9, bounty: 10 },
  mortarman:{ side: AL, cls: 'inf',  hp: 62,  speed: 3.2, w: W('he', 46, 3.6, 37, { proj: 'mortar', splash: 3.6, min: 8, structOnly: 1 }), move: 0, siege: 5, bounty: 12 },
  medic:    { side: AL, cls: 'inf',  hp: 72,  speed: 3.8, heal: 11, w: null, move: .8, siege: 0, bounty: 10 },
  para:     { side: AL, cls: 'inf',  hp: 74,  speed: 3.9, w: W('bullet', 10, .62, 14, { acc: .75, snd: 'smg' }), move: .6, siege: 8, bounty: 7 },
  sherman:  { side: AL, cls: 'tank', hp: 620, speed: 3.0, w: W('he', 78, 3.0, 25, { proj: 'shell', splash: 2.4, acc: .9 }), w2: W('bullet', 7, .3, 16, { acc: .5, snd: 'mg' }), move: .35, siege: 0, bounty: 60, r: 2.6 },
  croc:     { side: AL, cls: 'tank', hp: 900, speed: 2.3, w: W('flame', 14, .16, 11.5, { flame: 1 }), w2: W('bullet', 7, .3, 16, { acc: .5, snd: 'mg' }), move: .4, siege: 0, bounty: 110, r: 3 },
  gren:     { side: AX, cls: 'inf',  hp: 78,  speed: 3.8, w: W('bullet', 10, 1.0, 17, { acc: .8, snd: 'rifle' }), move: .5, siege: 0, bounty: 8 },
  pgren:    { side: AX, cls: 'inf',  hp: 78,  speed: 3.8, w: W('ap', 120, 5, 15, { proj: 'rocket', splash: 1.6, acc: .8 }), move: .5, siege: 0, bounty: 12 },
  panzer:   { side: AX, cls: 'tank', hp: 760, speed: 3.3, w: W('ap', 96, 2.9, 28, { proj: 'shell', splash: 1.8, acc: .92 }), w2: W('bullet', 8, .28, 17, { acc: .5, snd: 'mg' }), move: .35, siege: 0, bounty: 80, r: 2.6 },
};

/** Defesas. arc = meio-ângulo de tiro em graus em torno da frente (o mar). */
export const STRUCTS = {
  mg:       { r: 1.9, hp: 520,  arm: 'soft',   w: W('bullet', 12, .15, 23, { acc: .62, snd: 'mg', turn: 5 }) },
  watch:    { r: 1.9, hp: 360,  arm: 'soft',   w: W('bullet', 88, 2.1, 42, { acc: .95, snd: 'sniper', turn: 6, elite: 1 }) },
  pak:      { r: 2.4, hp: 640,  arm: 'soft',   w: W('ap', 125, 2.7, 36, { proj: 'shell', splash: 1.8, acc: .93, turn: 2.2 }) },
  mortar:   { r: 2.1, hp: 500,  arm: 'soft',   w: W('he', 60, 3.0, 46, { proj: 'mortar', splash: 4.2, min: 10, turn: 2.5 }) },
  flak:     { r: 2.6, hp: 660,  arm: 'soft',   w: W('flak', 17, .17, 25, { airRange: 58, acc: .62, snd: 'flak', turn: 4, tracer: 1 }) },
  casemate: { r: 5.2, hp: 2600, arm: 'bunker', w: W('he', 190, 5.0, 96, { proj: 'shell', splash: 5.2, acc: .85, arc: 62, turn: .9, big: 1, shipRange: 150 }) },
  wire:     { r: 2.4, hp: 260,  arm: 'obst', path: 1, slow: { inf: .34 } },
  hogs:     { r: 2.4, hp: 520,  arm: 'obst', path: 1, slow: { tank: .28 } },
  mines:    { r: 2.4, hp: 120,  arm: 'obst', path: 1, mines: { n: 5, dmg: 170, splash: 3.2 } },
  tower:    { r: 6,   hp: 3600, arm: 'bunker', w: W('bullet', 13, .2, 30, { acc: .6, snd: 'mg', turn: 9 }) },
};
export const LVL = { dmg: [1, 1.4, 1.95], hp: [1, 1.4, 1.9], range: [1, 1.07, 1.14], cost: [0, .8, 1.25] };
export const MAX_LVL = 3;

/** Cartas dos dois lados. key = atalho de teclado. */
export const CARDS = {
  // ataque
  rifle:    { side: AL, kind: 'squad', unit: 'rifle', n: 6, boat: 'lcvp', cost: 70,  cd: 2.5, icon: 'rifle' },
  engineer: { side: AL, kind: 'squad', unit: 'engineer', n: 4, boat: 'lcvp', cost: 85, cd: 5, icon: 'engineer' },
  bazooka:  { side: AL, kind: 'squad', unit: 'bazooka', n: 4, boat: 'lcvp', cost: 110, cd: 6, icon: 'bazooka' },
  mortarman:{ side: AL, kind: 'squad', unit: 'mortarman', n: 3, boat: 'lcvp', cost: 125, cd: 8, icon: 'mortarman' },
  medic:    { side: AL, kind: 'squad', unit: 'medic', n: 2, boat: 'lcvp', cost: 70, cd: 8, icon: 'medic' },
  sherman:  { side: AL, kind: 'squad', unit: 'sherman', n: 1, boat: 'lct', cost: 195, cd: 7, icon: 'sherman' },
  croc:     { side: AL, kind: 'squad', unit: 'croc', n: 1, boat: 'lct', cost: 340, cd: 18, icon: 'croc' },
  para:     { side: AL, kind: 'drop', unit: 'para', n: 8, cost: 220, cd: 32, icon: 'c47' },
  naval:    { side: AL, kind: 'strike', cost: 190, cd: 34, r: 8.5, icon: 'battleship' },
  p47:      { side: AL, kind: 'strike', cost: 150, cd: 28, r: 6, icon: 'p47' },
  smoke:    { side: AL, kind: 'strike', cost: 60,  cd: 18, r: 12, icon: 'shell' },
  // defesa
  mg:       { side: AX, kind: 'build', cost: 110, cd: 0, icon: 'mg' },
  watch:    { side: AX, kind: 'build', cost: 130, cd: 0, icon: 'watch' },
  pak:      { side: AX, kind: 'build', cost: 170, cd: 0, icon: 'pak' },
  mortar:   { side: AX, kind: 'build', cost: 180, cd: 0, icon: 'mortar' },
  flak:     { side: AX, kind: 'build', cost: 150, cd: 0, icon: 'flak' },
  casemate: { side: AX, kind: 'build', cost: 420, cd: 0, icon: 'casemate' },
  wire:     { side: AX, kind: 'build', cost: 35,  cd: 0, icon: 'wire' },
  hogs:     { side: AX, kind: 'build', cost: 45,  cd: 0, icon: 'hogs' },
  mines:    { side: AX, kind: 'build', cost: 55,  cd: 0, icon: 'mines' },
  gren:     { side: AX, kind: 'sortie', unit: 'gren', n: 5, mix: 'pgren', cost: 95, cd: 12, icon: 'gren' },
  panzer:   { side: AX, kind: 'sortie', unit: 'panzer', n: 1, cost: 270, cd: 24, icon: 'panzer' },
  barrage:  { side: AX, kind: 'strike', cost: 150, cd: 36, r: 8, icon: 'shell' },
  stuka:    { side: AX, kind: 'strike', cost: 190, cd: 45, r: 6, icon: 'stuka' },
};

export const BOATS = {
  lcvp: { hp: 150, speed: 11, r: 2.6, bounty: 12, cap: 6 },
  lct:  { hp: 640, speed: 8.5, r: 4, bounty: 30, cap: 1 },
};
export const PLANES = { c47: { hp: 420, speed: 30, bounty: 60 }, p47: { hp: 210, speed: 46, bounty: 45 }, stuka: { hp: 1e9, speed: 40, bounty: 0 } };
export const SHIP_HP = 1500;

/** hp e waveMul só valem no modo defesa; aiIncome e aiStart, no modo ataque. */
export const DIFFS = {
  recruta:  { money: 720, income: 4.4, waveMul: .7, unitHp: .82, tower: 5200, atkMoney: 700, atkIncome: 13, aiStart: 1350, aiIncome: 5, aiTower: 7000, limit: 900, strikes: .5 },
  veterano: { money: 640, income: 4.8, waveMul: .9, unitHp: .87, tower: 4800, atkMoney: 640, atkIncome: 12.5,   aiStart: 1450, aiIncome: 5.6, aiTower: 6000, limit: 840, strikes: 1 },
  heroi:    { money: 600, income: 4.8, waveMul: 1.05, unitHp: .92, tower: 4600, atkMoney: 600, atkIncome: 12.5,  aiStart: 1650, aiIncome: 6.4, aiTower: 6600, limit: 780, strikes: 1.4 },
};

/** Ondas do modo defesa: [atraso, carta, quantas, setor]. Setor '*' = sorteado, 'R' = retaguarda. */
export const WAVES = [
  { list: [[0, 'rifle', 2, 'C']] },
  { list: [[0, 'rifle', 2, 'W'], [5, 'rifle', 1, 'C'], [9, 'engineer', 1, 'W']] },
  { list: [[0, 'rifle', 3, 'E'], [6, 'bazooka', 1, 'E'], [12, 'rifle', 2, 'C']], naval: 1 },
  { list: [[0, 'para', 1, 'R'], [6, 'rifle', 3, 'C'], [14, 'medic', 1, 'C']] },
  { list: [[0, 'sherman', 2, 'W'], [4, 'rifle', 3, 'W'], [12, 'engineer', 1, 'E']], naval: 1 },
  { list: [[0, 'rifle', 4, '*'], [8, 'mortarman', 2, 'C'], [12, 'bazooka', 2, 'E'], [18, 'medic', 1, 'C']], p47: 1 },
  { list: [[0, 'para', 2, 'R'], [8, 'sherman', 2, 'E'], [12, 'rifle', 4, '*']], naval: 1 },
  { list: [[0, 'sherman', 3, 'C'], [6, 'engineer', 3, '*'], [12, 'rifle', 5, '*'], [18, 'mortarman', 2, 'W']], naval: 1, p47: 1 },
  { list: [[0, 'croc', 1, 'W'], [3, 'rifle', 5, 'W'], [10, 'bazooka', 3, 'E'], [16, 'medic', 2, '*']], p47: 1 },
  { list: [[0, 'para', 3, 'R'], [6, 'sherman', 3, '*'], [14, 'rifle', 6, '*'], [22, 'engineer', 2, '*']], naval: 2 },
  { list: [[0, 'croc', 2, '*'], [6, 'sherman', 3, '*'], [14, 'rifle', 6, '*'], [20, 'mortarman', 3, '*']], naval: 1, p47: 2 },
  { list: [[0, 'sherman', 4, '*'], [4, 'rifle', 8, '*'], [10, 'para', 3, 'R'], [18, 'croc', 2, '*'], [24, 'bazooka', 4, '*'], [30, 'rifle', 6, '*'], [34, 'medic', 2, '*']], naval: 3, p47: 2 },
];
export const SEA_LANES = ['W', 'C', 'E'], REAR_LANES = ['RW', 'RE'];
