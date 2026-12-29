import * as THREE from 'three';
import { loadAssets } from './render/assets.js'; import { World } from './render/world.js'; import { FX } from './render/fx.js'; import { View } from './render/view.js'; import { CameraRig } from './render/camera.js';
import { Sound } from './audio.js'; import { UI, store, DECKS } from './ui/ui.js'; import { LANE_NAME } from './ui/text.js';
import { Sim } from './sim/sim.js'; import { DefenderAI, AttackerAI } from './sim/ai.js'; import { CARDS, STRUCTS, SEA_LANES } from './sim/data.js';
import { QUAL, QUAL_TOQUE, coarse, guessLevel, awake, installed } from './device.js';

class Game {
  async init() {
    const load = document.createElement('div'); load.id = 'load'; load.innerHTML = '<b>Preparando o desembarque</b><i><span></span></i>'; document.body.append(load);
    this.controls = store.get('controles', 'auto'); this.touch = this.wantsTouch(); this.diff = store.get('diff', 'recruta');
    this.quality = store.get('q', coarse() ? 'auto' : 'media'); this.auto = this.quality === 'auto'; this.level = this.auto ? store.get('nivel', guessLevel()) : this.quality;
    const T = coarse() ? QUAL_TOQUE : QUAL, q = T[this.level] || T.media;
    const cv = this.cv = document.getElementById('c');
    try { this.r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }); } catch { load.innerHTML = '<b>Este navegador não abriu o WebGL</b><p>Ative a aceleração de hardware ou tente outro navegador.</p>'; return; }
    this.r.shadowMap.enabled = q.shadow > 0; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.toneMapping = THREE.ACESFilmicToneMapping; this.r.toneMappingExposure = .92; this.pr = Math.min(devicePixelRatio, q.pr);
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(42, 1, 1, 900); this.sound = new Sound(); this.sound.vol = store.get('vol', .7);
    let A; try { A = await loadAssets((p) => { load.querySelector('span').style.width = p * 100 + '%'; }, q.tex); } catch (e) { console.error(e); load.innerHTML = '<b>Os modelos não carregaram</b><p>Recarregue a página para tentar de novo.</p>'; return; }
    this.map = A.map; this.world = new World(this.scene, this.r, A, q); this.fx = new FX(this.scene, A.map); this.rig = new CameraRig(this.cam, cv, A.map); this.view = new View(this.scene, A, this.fx, this.rig, this.sound); this.view.onEvent = (e) => this.onEvent(e);
    this.ground = A.tex; this.ui = new UI(this); this.input(); this.recover(); for (const t of ['resize', 'fullscreenchange']) addEventListener(t, () => this.resize()); this.resize(); this.speed = 1; this.toMenu();
    this.last = performance.now(); this.slow = 0; this.r.setAnimationLoop(() => this.loop()); load.style.opacity = 0; load.style.pointerEvents = 'none'; setTimeout(() => load.remove(), 700);
  }

  resize() { const w = innerWidth, h = innerHeight; this.r.setPixelRatio(this.pr); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.fov = w < h ? 58 : 42; this.cam.updateProjectionMatrix(); this.ui.edges(); }
  wantsTouch() { return this.controls === 'toque' || (this.controls === 'auto' && coarse()); }

  /** Troca de aplicativo, ligação, bloqueio de tela e reinício da placa de vídeo. */
  recover() {
    for (const t of ['pointerup', 'click', 'keydown']) addEventListener(t, () => this.sound.wake(), { capture: true, passive: true });
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.sound.sleep(); else { this.sound.wake(); awake.set(this.touch && this.playing && !this.sim.over); } });
    this.cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = { paused: this.paused }; this.paused = true; this.ui.hint('Recuperando a imagem…'); });
    this.cv.addEventListener('webglcontextrestored', () => { this.world.ambient(this.r); this.paused = this.lost?.paused ?? false; this.lost = null; this.refreshHint(); this.last = performance.now(); });
    // o gesto de voltar do Android pausa a batalha em vez de sair da página
    addEventListener('popstate', () => { if (!this.playing || !this.touch) return; const v = document.querySelector('.veil [data-x]'); if (v) v.click(); else this.control('pause'); this.guard(); });
  }
  guard() { try { if (this.touch && history.state?.torre !== 1) history.pushState({ torre: 1 }, ''); } catch { /* arquivo local: sem histórico */ } }

  // ---------------------------------------------------------------- fluxo
  begin(mode, diff, seed) { this.sim = new Sim(this.map, { mode, diff, seed }); this.view.reset(this.sim); this.hold = null; this.sel = null; this.lane = 'C'; this.paused = false; this.endT = 0; this.ended = false; }

  toMenu() {
    this.touch = this.wantsTouch(); awake.set(false); this.begin('attack', 'veterano', Math.random() * 1e9 | 0); this.playing = false; this.ais = [new DefenderAI(this.sim), new AttackerAI(this.sim)]; for (let i = 0; i < 1500; i++) { this.sim.step(1 / 30); for (const a of this.ais) a.update(1 / 30); } this.sim.events.length = 0; this.sound.muted = true;
    this.rig.enabled = false; this.orbit = 0; this.rig.go(6, -6, 88, .5, .42, true); this.speed = 1; this.ui.menu();
  }

  /** No celular, entra em tela cheia ao começar; instalado pelo catálogo, já abre assim. */
  wide() { if (this.touch && !installed() && !document.fullscreenElement) document.documentElement.requestFullscreen?.({ navigationUI: 'hide' })?.catch(() => {}); }

  play(mode) {
    this.touch = this.wantsTouch(); awake.set(this.touch); this.wide(); this.guard(); this.repeat = false; this.begin(mode, this.diff, Math.random() * 1e9 | 0); this.playing = true; this.speed = 1; this.sound.muted = false; const def = mode === 'defense'; this.ais = def ? [] : [new DefenderAI(this.sim)]; this.sim.events.length = 0;
    this.rig.enabled = true; if (def) { this.rig.go(0, 0, 150, Math.PI, .55, true); this.rig.go(0, -10, 98, Math.PI, .82); } else { this.rig.go(0, 66, 130, 0, .35, true); this.rig.go(0, 14, 94, 0, .72); }
    if (this.touch) { const tall = innerHeight > innerWidth; if (def) this.rig.go(0, tall ? -14 : -12, tall ? 104 : 92, Math.PI, .9); else this.rig.go(0, tall ? 20 : 27, tall ? 104 : 90, 0, .82); }
    this.ui.start(mode); if (!def) this.setLane('C'); this.ui.say(def ? 'Vigia para a torre: frota à vista. Prepare as defesas antes da primeira onda.' : 'Comando para a praia: escolha o setor e comece o desembarque.', true);
    if (!store.get('seen', false)) { store.set('seen', true); this.paused = true; this.ui.help(() => { this.paused = false; }); }
  }

  control(c) { if (c === 'speed') { this.speed = this.speed >= 3 ? 1 : this.speed + 1; const b = document.querySelector('[data-c=speed]'); b.textContent = this.speed + '×'; b.classList.toggle('on', this.speed > 1); } else if (!this.paused && !this.sim.over) { this.paused = true; this.ui.pause(); } }
  resume() { this.paused = false; }
  nextWave() { if (this.sim.startWave()) this.sound.click(); }
  setLane(l) { this.lane = l; this.view.showLane(l); this.sound.click(); this.ui.tickT = 0; }

  // ---------------------------------------------------------------- cartas e cliques
  card(id, keep) {
    const c = CARDS[id], s = this.sim; if (this.paused || s.over) return; const e = s.canPay(id); if (this.hold === id) return this.drop(); if (e) return this.ui.deny(e + (s.cdLeft(id) > 0 ? `: ${Math.ceil(s.cdLeft(id))} s` : '')); this.sound.click(); this.select(null);
    if (c.kind === 'squad' || c.kind === 'drop') { this.drop(); const r = s.deploy(id, this.lane); if (r) this.ui.deny(r); return; }
    this.hold = id; this.keep = keep; this.refreshHint(); if (this.touch) this.offer(); else this.aim(this.mx, this.my); this.ui.tickT = 0;
  }
  drop() { this.hold = null; this.view.ghost = null; this.refreshHint(); if (this.ui.tickT) this.ui.tickT = 0; }
  refreshHint() { const c = CARDS[this.hold]; if (this.touch) { this.ui.hint(this.lost ? 'Recuperando a imagem…' : ''); this.ui.act(); return; } this.ui.hint(!c ? '' : c.kind === 'build' ? (STRUCTS[this.hold].path ? 'Clique sobre um caminho' : 'Clique no terreno para construir') : c.kind === 'sortie' ? 'Clique no ponto do caminho a segurar' : 'Clique no alvo'); }

  aim(x, y) {
    if (!this.hold || x === undefined) return; const p = this.rig.pick(x, y); if (!p) { this.view.ghost = null; return; } this.preview(p);
  }

  /** Mostra a carta da mão no ponto p do terreno. */
  preview(p) {
    const c = CARDS[this.hold];
    if (c.kind === 'build') { const o = {}, err = this.sim.siteError(this.hold, p.x, p.z, o); this.view.ghost = { kind: 'build', type: this.hold, x: o.x, z: o.z, rot: o.rot, err }; if (!this.touch && !(this.ui.hintT > 0)) { if (err) this.ui.hint(err, true); else this.refreshHint(); } }
    else if (c.kind === 'sortie') { const n = this.map.nearest(p.x, p.z), bad = n.d > 9, q = bad ? p : this.map.at(n.lane, n.s); this.view.ghost = { x: q.x, z: q.z, r: 3, err: bad }; } else this.view.ghost = { x: p.x, z: p.z, r: c.r };
    if (this.touch) this.ui.act();
  }

  // ---------------------------------------------------------------- toque: prévia primeiro, confirmação depois
  /** Põe a prévia no meio da área livre da tela; construções procuram o lugar válido mais próximo. */
  offer(from) {
    const E = this.ui.edge, p = from || this.rig.pick(innerWidth / 2, (E.top + innerHeight - E.bot) / 2), c = CARDS[this.hold]; if (!p) return;
    if (c.kind === 'build') for (let r = 0; r <= 42; r += 2) for (let i = 0, n = r ? 6 + r : 1; i < n; i++) {
      const a = i / n * 6.2832, x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
      if (!this.sim.siteError(this.hold, x, z) && this.inView({ x, z })) return this.preview({ x, z });
    }
    if (c.kind === 'sortie') { const n = this.map.nearest(p.x, p.z), q = this.map.at(n.lane, n.s); if (this.inView(q)) return this.preview(q); }
    this.preview(p);
  }

  spot(g) { return this.project(g.x, this.map.height(g.x, g.z) + 1, g.z); }
  inView(g) { const v = this.spot(g), E = this.ui.edge; return !!v && v.x > 14 && v.x < innerWidth - 14 && v.y > E.top - 6 && v.y < innerHeight - E.bot + 6; }

  /** Usa a carta no ponto da prévia. */
  confirm() {
    const g = this.view.ghost, id = this.hold; if (!g || !id || this.paused || this.sim.over) return;
    const e = this.sim.canPay(id) || this.commit(g.x, g.z); if (e) { this.sound.error(); this.ui.act(e); return; }
    this.sound.click(); if (this.repeat && CARDS[id].kind === 'build' && !this.sim.canPay(id)) this.offer({ x: g.x, z: g.z }); else this.drop(); this.ui.tickT = 0;
  }
  commit(x, z) { const id = this.hold, k = CARDS[id].kind; return k === 'build' ? this.sim.build(id, x, z) : k === 'sortie' ? this.sim.sortie(id, x, z) : this.sim.strike(id, x, z); }

  /** Dedo sobre a prévia: arrasta a prévia, mantendo a distância para o dedo não a esconder. */
  fingerDown(e) {
    const g = this.hold && this.view.ghost, v = g && this.spot(g), d = v ? Math.hypot(v.x - e.clientX, v.y - e.clientY) : 1e9; this.onGhost = d < 24;      // perto arrasta; só em cima confirma
    if (d > 46) return; const dx = v.x - e.clientX, dy = v.y - e.clientY; this.rig.grab = (x, y) => { const p = this.rig.pick(x + dx, y + dy); if (p) this.preview(p); };
  }
  fingerUp(e) {
    const drag = this.rig.moved > 0 || this.rig.multi, on = this.onGhost; this.rig.grab = null; this.onGhost = false; if (drag || this.paused || this.sim.over) return;
    if (!this.hold) return this.click(e.clientX, e.clientY); if (on) return this.confirm();
    const p = this.rig.pick(e.clientX, e.clientY); if (p) { this.preview(p); this.sound.click(); }
  }

  click(x, y, shift) {
    const p = this.rig.pick(x, y), s = this.sim; if (!p || this.paused || s.over) return;
    if (this.hold) {
      const id = this.hold, e = this.commit(p.x, p.z);
      if (e) return this.ui.deny(e); this.sound.click(); if (!(shift || this.keep) || s.canPay(id)) this.drop(); else this.aim(x, y); this.ui.tickT = 0; return;
    }
    // acerta a defesa cuja base ou corpo está sob o cursor
    const near = this.touch ? 36 : 24; let best = null, bd = 46; for (const o of s.structs) { const top = o.type === 'tower' ? 9 : o.type === 'watch' ? 4 : 1.2, v = this.project(o.x, o.y + top, o.z); if (!v) continue; const d = Math.hypot(v.x - x, v.y - y) - (o.type === 'tower' ? 45 : o.type === 'casemate' ? 20 : 0); if (d < bd && (d < near || Math.hypot(p.x - o.x, p.z - o.z) < o.r + 1)) { bd = d; best = o; } }
    this.select(best); if (best) this.sound.click();
  }
  select(s) { this.sel = s; this.view.sel = s; this.ui.tickT = 0; this.ui.sel = null; }

  input() {
    const c = this.cv; c.addEventListener('pointermove', (e) => { this.mx = e.clientX; this.my = e.clientY; if (this.playing && !this.touch) this.aim(e.clientX, e.clientY); });
    c.addEventListener('pointerdown', (e) => { this.ui.tipOff(); if (this.playing && this.touch && this.rig.ptr.size === 1) this.fingerDown(e); });
    c.addEventListener('pointerup', (e) => { if (this.touch) { if (this.playing && e.button === 0) this.fingerUp(e); return; } if (!this.playing || this.rig.moved > 6) return; if (e.button === 2) return this.hold ? this.drop() : this.select(null); if (e.button === 0) this.click(e.clientX, e.clientY, e.shiftKey); });
    addEventListener('keydown', (e) => {
      if (!this.playing || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.toLowerCase(), veil = document.querySelector('.veil');
      if (e.key === 'Escape') { if (veil) veil.querySelector('[data-x]')?.click(); else if (this.hold) this.drop(); else if (this.sel) this.select(null); else this.control('pause'); return; }
      if (veil) return; if (e.code === 'Space') { e.preventDefault(); this.control('pause'); } else if (k === 'f') this.control('speed'); else if (e.key === 'Enter' && e.target.tagName !== 'BUTTON') this.nextWave(); else if ('zxc'.includes(k) && this.sim.mode === 'attack') this.setLane(SEA_LANES['zxc'.indexOf(k)]);
      else { const id = Object.keys(this.ui.cards || {}).find((q) => this.ui.cards[q].key === e.key); if (id) this.card(id, e.shiftKey); }
    });
    document.addEventListener('visibilitychange', () => { if (document.hidden && this.playing && !this.paused && !this.sim.over) this.control('pause'); });
  }

  project(x, y, z) { const v = (this._v ||= new THREE.Vector3()).set(x, y, z).project(this.cam); return v.z > 1 || Math.abs(v.x) > 1.15 || Math.abs(v.y) > 1.15 ? null : { x: (v.x + 1) / 2 * innerWidth, y: (1 - v.y) / 2 * innerHeight }; }

  onEvent(e) {
    if (!this.playing) return; const u = this.ui, def = this.sim.mode === 'defense', s = this.sim;
    if (e.t === 'die' && def === (e.side === 'al')) u.float(e.x, e.y + 3, e.z, '+' + Math.round(e.bounty * (def ? 1 : 1)));
    if (e.t === 'wave') { const W = s.waveList(e.n - 1), rear = W.some((q) => q.lane.startsWith('R')), tank = W.some((q) => q.card === 'sherman' || q.card === 'croc'); u.say(e.n === e.total ? 'Última onda! Tudo o que eles têm vem agora.' : `Onda ${e.n}. ${rear ? 'Aviões de transporte rumo à retaguarda!' : tank ? 'Lanchas grandes na água: blindados a caminho.' : 'Lanchas de desembarque se aproximam.'}`); }
    if (e.t === 'waveend') u.say(`Onda ${e.n} repelida. Reforço de ${e.bonus} suprimentos.`, true);
    if (e.t === 'line') u.say(def ? (e.k === 'wall' ? 'Eles passaram do muro da praia!' : 'Inimigos no alto da falésia!') : `${e.k === 'wall' ? 'Muro da praia alcançado' : 'Falésia conquistada'}. Mais ${e.g} de suprimentos.`, !def);
    if (e.t === 'mark') { if (def && e.card === 'naval') u.say('Clarões no horizonte: fogo naval a caminho!'); if (!def && e.card === 'barrage') u.say('Artilharia inimiga: a marca amarela vai ser atingida.'); }
    if (e.t === 'air' && def && e.type === 'p47') u.say('Caças-bombardeiros mergulhando!'); if (e.t === 'air' && !def && e.type === 'stuka') u.say('Stuka em mergulho!');
    if (e.t === 'down') u.say(def ? 'Avião inimigo abatido!' : 'Perdemos um avião.', def); if (e.t === 'shipdown') u.say(def ? 'Contratorpedeiro afundado! O fogo naval perde força.' : 'A casamata afundou um contratorpedeiro.', def);
    if (e.t === 'ruin' && !def && !e.sold && CARDS[e.type]) u.float(e.x, e.y + 4, e.z, '+' + Math.round(CARDS[e.type].cost * .4));
    if (e.t === 'over') { this.drop(); this.select(null); this.view.showLane(null); this.endT = e.winner === 'al' ? 5.5 : 2.5; this.speed = 1; awake.set(false); if (e.winner === 'al') this.rig.go(this.map.tower.x, this.map.tower.z + 4, 62, this.rig.g.yaw, .45); }
  }

  loop() {
    const n = performance.now(), raw = (n - this.last) / 1000, dt = Math.min(.1, raw); this.last = n; const s = this.sim, run = this.paused ? 0 : dt * this.speed;
    if (run) { let left = run; while (left > 0) { const q = Math.min(left, 1 / 30); s.advance(q); for (const a of this.ais) a.update(q); left -= q; } }
    this.view.events(s.events);
    if (!this.playing) { this.orbit += dt; this.rig.g.yaw = .5 + Math.sin(this.orbit * .05) * .75; this.rig.g.dist = 84 + Math.sin(this.orbit * .07) * 14; if (s.over && (this.endT += dt) > 7) { const o = this.orbit; this.toMenuScene(); this.orbit = o; } }
    else if (s.over && !this.ended && (this.endT -= dt) <= 0) { this.ended = true; const win = (s.over.winner === 'ax') === (s.mode === 'defense'); if (win) { const b = store.get('best', {}); b[s.mode + s.diffName] = 1; store.set('best', b); } this.sound.horn(win); this.ui.over(s, win); }
    this.rig.update(dt); this.world.focus(this.rig.t, this.rig.dist); this.world.update(this.view.time); const E = this.sound.ear; E.x = this.rig.t.x; E.z = this.rig.t.z; E.d = this.rig.dist; E.flip = Math.cos(this.rig.yaw) < 0 ? -1 : 1;
    if (this.touch && this.hold && this.view.ghost && !this.rig.ptr.size && !this.inView(this.view.ghost)) this.offer();      // a prévia acompanha a câmera
    this.view.frameDraw(run, run); this.r.render(this.scene, this.cam); this.ui.frame(dt, s);
    // se a placa não acompanha, baixa a resolução aos poucos
    if (raw < .14) this.slow = this.slow * .98 + (raw > (this.auto ? .037 : .034) ? 1 : 0) * .02;      // acima disso é aba em segundo plano, não placa lenta
    if (this.auto && this.slow > .7) this.lighten(); else if (this.slow > .7 && this.pr > .7 && !document.hidden) { this.pr = Math.max(.7, this.pr * .85); this.slow = 0; this.resize(); }
  }

  /** Aparelho que não acompanha: corta primeiro a resolução que o olho não nota, depois sombra e grama. */
  lighten() {
    this.slow = 0; if (document.hidden) return; const W = this.world;
    if (this.pr > 1.35) this.pr = Math.max(1.35, this.pr * .85);
    else if (W.sun.castShadow) { W.sun.castShadow = false; W.sun.shadow.map?.dispose(); W.sun.shadow.map = null; store.set('nivel', 'baixa'); }
    else if (W.grass?.visible) W.grass.visible = false;
    else if (this.pr > .8) this.pr = Math.max(.8, this.pr * .88); else return;
    this.resize();
  }

  toMenuScene() { this.begin('attack', 'veterano', Math.random() * 1e9 | 0); this.ais = [new DefenderAI(this.sim), new AttackerAI(this.sim)]; }
}
void DECKS; void LANE_NAME;
const g = new Game(); g.init(); if (['localhost', '127.0.0.1'].includes(location.hostname)) window.jogo = g;      // só no servidor de teste
