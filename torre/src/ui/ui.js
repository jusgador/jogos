import { CARDS, STRUCTS, UNITS, WAVES, SEA_LANES, MULT } from '../sim/data.js';
import { CARD_TEXT, CARD_SHORT, LANE_NAME, TOWER_NAME, DIFF_NAME } from './text.js';

const icons = new Proxy({}, { get: (_, k) => new URL(`../assets/icons/${String(k)}.webp`, import.meta.url).href });
export const store = { get(k, d) { try { return JSON.parse(localStorage.getItem('torre.' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('torre.' + k, JSON.stringify(v)); } catch { /* sem armazenamento: só não lembra */ } } };
import { coarse, installed } from '../device.js';
const $ = (s, r = document) => r.querySelector(s);
const el = (h) => { const t = document.createElement('template'); t.innerHTML = h.trim(); return t.content.firstChild; };
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '['];
export const DECKS = { attack: ['rifle', 'engineer', 'bazooka', 'mortarman', 'medic', 'sherman', 'croc', '|', 'para', 'naval', 'p47', 'smoke'], defense: ['mg', 'watch', 'pak', 'mortar', 'flak', 'casemate', '|', 'wire', 'hogs', 'mines', '|', 'gren', 'panzer', 'barrage', 'stuka'] };
const MAPA = '<svg viewBox="0 0 20 20"><path d="M2 4l5-2 6 2 5-2v14l-5 2-6-2-5 2zM7 4.4v11.2M13 4.4v11.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>';
const PLAY = '<svg viewBox="0 0 20 20"><path d="M5 3l12 7-12 7z"/></svg>', PAUSE = '<svg viewBox="0 0 20 20"><path d="M4 3h4v14H4zM12 3h4v14h-4z"/></svg>', GEAR = '<svg viewBox="0 0 20 20"><path d="M2 4h16v2.4H2zM2 8.8h16v2.4H2zM2 13.6h16V16H2z"/></svg>';

export class UI {
  constructor(game) { this.g = game; this.root = $('#ui'); this.lab = $('#labels'); this.floats = []; this.msgs = []; this.edge = { top: 110, bot: 180 }; }
  /** Liga ou desliga o visual de toque; só entre telas, nunca no meio de uma. */
  skin() { document.body.classList.toggle('toque', this.g.touch); }
  /** Espaço ocupado em cima e embaixo, para rótulos e prévia ficarem na área livre. */
  edges() {
    if (!this.g?.touch || !this.hud) return; const t = $('#top', this.hud).getBoundingClientRect(), l = this.e.act.hidden ? this.e.cards : this.e.act;
    this.edge = { top: t.bottom + 22, bot: innerHeight - l.getBoundingClientRect().top + 26 };
  }

  // ---------------------------------------------------------------- menu
  menu() {
    this.skin(); const t = this.g.touch, full = t && document.fullscreenEnabled && !installed();
    this.root.innerHTML = ''; this.lab.innerHTML = ''; this.hud = null;
    const best = store.get('best', {}), rec = (m) => { const d = ['heroi', 'veterano', 'recruta'].find((k) => best[m + k]); return d ? `<em>Vencido no ${DIFF_NAME[d]}</em>` : ''; };
    const m = el(`<div id="menu"><header><h1>A Torre <br>da Normandia</h1><p class="sub">6 de junho de 1944. Uma praia, três saídas pela falésia e uma torre que enxerga tudo.</p></header>
      <div><div class="sides">
        <button class="side plate" data-m="defense"><img src="${icons.tower}" alt=""><strong>Defender a torre</strong><span>Erga ninhos, canhões e casamatas e resista a ${WAVES.length} ondas vindas do mar e da retaguarda.</span>${rec('defense')}</button>
        <button class="side plate" data-m="attack"><img src="${icons.lcvp}" alt=""><strong>Tomar a torre</strong><span>Desembarque tropas e tanques, salte pela retaguarda e derrube a torre antes que o tempo acabe.</span>${rec('attack')}</button>
      </div><div class="opts"><div><span class="lbl">Dificuldade</span><span class="seg" id="diff">${Object.entries(DIFF_NAME).map(([k, v]) => `<button data-d="${k}" aria-pressed="${k === this.g.diff}">${v}</button>`).join('')}</span></div>
        <button class="link" data-a="help">Como jogar</button><button class="link" data-a="set">Ajustes</button>${full ? '<button class="link" data-a="full">Tela cheia</button>' : ''}<button class="link" data-a="home">Jogos</button></div></div></div>`);
    m.addEventListener('click', (e) => {
      const b = e.target.closest('button'); if (!b) return; this.g.sound.start(); this.g.sound.click();
      if (b.dataset.d) { this.g.diff = b.dataset.d; store.set('diff', b.dataset.d); m.querySelectorAll('[data-d]').forEach((q) => q.setAttribute('aria-pressed', q === b)); }
      if (b.dataset.m) this.g.play(b.dataset.m); if (b.dataset.a === 'help') this.help(); if (b.dataset.a === 'set') this.settings(); if (b.dataset.a === 'full') this.full(); if (b.dataset.a === 'home') location.href = '../';
    });
    this.root.append(m);
  }

  full() { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen({ navigationUI: 'hide' }))?.catch(() => {}); }

  dialog(html, onClose) {
    const v = el(`<div class="veil"><div class="dlg plate" role="dialog" aria-modal="true">${html}</div></div>`); this.root.append(v);
    v.close = () => { v.remove(); onClose?.(); };
    v.addEventListener('click', (e) => { if (e.target.closest('[data-x]')) { this.g.sound.click(); v.close(); } });
    v.querySelector('button')?.focus({ preventScroll: true }); return v;
  }

  help(cb) {
    if (this.g.touch) return this.dialog(`<h2>Como jogar</h2><div class="help">
      <div><h3>Usar uma carta</h3><b>Toque na carta</b> e a prévia aparece no campo. <b>Toque no terreno</b> ou <b>arraste a prévia</b> para mudar de lugar e confirme. Tocar na própria prévia também confirma. <b>Segure a carta</b> para ler o que ela faz.</div>
      <div><h3>Defesa</h3>Arame, ouriços e minas vão <b>sobre os caminhos</b>; o resto, ao lado deles. Toque numa defesa para melhorar, reparar ou desmontar. Paraquedistas caem <b>atrás da torre</b>: guarde Flak e metralhadoras para lá.</div>
      <div><h3>Ataque</h3>Escolha o setor e toque nas tropas: elas desembarcam na hora. Engenheiros abrem obstáculos, bazucas e tanques calam os ninhos. Alcançar o muro e o alto da falésia rende verba extra.</div>
      <div><h3>Câmera</h3><b>Um dedo</b> move. <b>Dois dedos</b> aproximam com pinça, giram com torção e inclinam subindo ou descendo juntos.</div>
      </div><div class="btns"><button class="btn main" data-x>Entendi</button></div>`, cb);
    this.dialog(`<h2>Como jogar</h2><div class="help">
      <div><h3>Defesa</h3>Escolha uma carta e clique no terreno para construir. Arame, ouriços e minas vão <b>sobre os caminhos</b>; o resto, ao lado deles. Clique numa defesa para melhorar, reparar ou desmontar. Paraquedistas caem <b>atrás da torre</b>: guarde Flak e metralhadoras para lá.</div>
      <div><h3>Ataque</h3>Escolha o setor (Oeste, Centro ou Leste) e clique nas cartas para desembarcar. Fogo naval, P-47 e fumaça pedem um alvo no mapa. Engenheiros abrem obstáculos, bazucas e tanques calam os ninhos. Alcançar o muro e o alto da falésia rende verba extra.</div>
      <div><h3>Comandos</h3><b>Arrastar</b> move a câmera, <b>botão direito</b> gira, <b>roda</b> aproxima. <b>WASD</b> e <b>Q/E</b> também. <b>1 a 0</b> escolhem cartas, <b>Z X C</b> trocam o setor, <b>Espaço</b> pausa, <b>F</b> acelera, <b>Enter</b> antecipa a onda, <b>Shift</b> mantém a carta na mão, <b>Esc</b> cancela.</div>
      </div><div class="btns"><button class="btn main" data-x>Entendi</button></div>`, cb);
  }

  settings(cb) {
    const g = this.g, levels = [...(g.auto || coarse() ? [['auto', 'Automáticos']] : []), ['baixa', 'Leves'], ['media', 'Médios'], ['alta', 'Altos']], v = this.dialog(`<h2>Ajustes</h2><div class="set"><label for="vol">Volume</label><input id="vol" type="range" min="0" max="1" step=".05" value="${g.sound.vol}"><span>Gráficos</span><span class="seg">${levels.map(([k, n]) => `<button data-q="${k}" aria-pressed="${k === g.quality}">${n}</button>`).join('')}</span><span>Controles</span><span class="seg">${[['auto', 'Automáticos'], ['mouse', 'Mouse'], ['toque', 'Toque']].map(([k, n]) => `<button data-k="${k}" aria-pressed="${k === g.controls}">${n}</button>`).join('')}</span></div><p class="lead" id="qn" hidden></p><div class="btns"><button class="btn main" data-x>Pronto</button></div>`, cb);
    $('#vol', v).addEventListener('input', (e) => { g.sound.volume(+e.target.value); store.set('vol', +e.target.value); });
    v.addEventListener('click', (e) => { const k = e.target.closest('[data-k]'); if (!k) return; g.controls = k.dataset.k; store.set('controles', g.controls); v.querySelectorAll('[data-k]').forEach((b) => b.setAttribute('aria-pressed', b === k)); if (!g.playing) { g.touch = g.wantsTouch(); this.skin(); } else { const n = $('#qn', v); n.hidden = false; n.textContent = 'Os controles mudam na próxima partida.'; } });
    v.addEventListener('click', (e) => { const q = e.target.closest('[data-q]'); if (!q) return; store.set('q', q.dataset.q); store.set('nivel', undefined); v.querySelectorAll('[data-q]').forEach((b) => b.setAttribute('aria-pressed', b === q)); const n = $('#qn', v); n.hidden = false; n.textContent = q.dataset.q === g.quality ? 'Este já é o nível em uso.' : 'Vale na próxima vez que o jogo abrir.'; });
  }

  // ---------------------------------------------------------------- partida
  start(mode) {
    this.skin(); const touch = this.g.touch;
    this.root.innerHTML = ''; this.lab.innerHTML = ''; this.floats = []; this.msgs = []; this.mode = mode; const def = mode === 'defense';
    this.hud = el(`<div style="position:absolute;inset:0;pointer-events:none">
      <div id="top"><div class="chip plate" id="money"><div><small>Suprimentos</small><b class="num">0</b></div><small class="num" id="inc"></small></div>
        <div id="mid"><div class="chip plate"><div><small id="phL"></small><b class="num" id="ph"></b></div><div><small>${def ? 'Sua torre' : 'Torre inimiga'} <span class="num" id="twn"></span></small><div class="meter"><span id="tw"></span></div></div></div>${def ? '<button id="go"></button>' : ''}</div>
        <div id="ctl"><button class="plate" data-c="pause" aria-label="Pausar">${PAUSE}</button><button class="plate" data-c="speed" aria-label="Velocidade">1×</button>${touch ? `<button class="plate" data-c="map" aria-label="Mapa" aria-pressed="false">${MAPA}</button>` : `<button class="plate" data-c="menu" aria-label="Menu">${GEAR}</button>`}</div></div>
      <div id="radio" aria-live="polite"></div><canvas id="map" class="plate" width="400" height="320" aria-label="Mapa tático"></canvas>
      ${def ? '' : `<div id="lanes" class="plate" style="pointer-events:auto"><h5>Setor do desembarque</h5>${SEA_LANES.map((l, i) => `<button data-l="${l}">${LANE_NAME[l]}<span class="key">${'ZXC'[i]}</span></button>`).join('')}</div>`}
      <div id="info" class="plate" style="pointer-events:auto" hidden></div><div id="hint" class="plate" hidden></div><div id="tip" class="plate" hidden></div>${touch ? '<div id="act" class="plate" hidden><p><b></b> <span></span></p><button data-a="no" class="btn">Cancelar</button><button data-a="rep" class="btn" aria-pressed="false">Repetir</button><button data-a="ok" class="btn main">Confirmar</button></div>' : ''}
      <div id="deck"><div id="cards"></div></div></div>`);
    this.root.append(this.hud); const q = (s) => $(s, this.hud); this.e = { money: q('#money'), mb: q('#money b'), inc: q('#inc'), phL: q('#phL'), ph: q('#ph'), tw: q('#tw'), twn: q('#twn'), go: q('#go'), radio: q('#radio'), info: q('#info'), hint: q('#hint'), tip: q('#tip'), cards: q('#cards'), map: q('#map'), act: q('#act') };
    this.e.map.style.pointerEvents = 'auto'; this.cards = {}; let n = 0;
    for (const id of DECKS[mode]) {
      if (id === '|') { this.e.cards.append(el('<span class="gap"></span>')); continue; }
      const c = CARDS[id], k = KEYS[n++], b = el(`<button class="card plate"><span class="k">${k}</span><img src="${icons[c.icon]}" alt=""><span class="n">${touch && CARD_SHORT[id] || CARD_TEXT[id][0]}</span><span class="c num">${c.cost}</span><span class="cd"></span></button>`);
      if (touch) this.press(b, id); else b.addEventListener('click', (e) => this.g.card(id, e.shiftKey)); b.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') this.tip(id, b); }); b.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' || !touch) this.e.tip.hidden = true; });
      this.e.cards.append(b); this.cards[id] = { b, cd: $('.cd', b), key: k };
    }
    if (touch) this.touchHud(q);
    q('#ctl').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b?.dataset.c === 'map') { this.g.sound.click(); this.e.map.classList.toggle('on'); const on = this.e.map.classList.contains('on'); b.setAttribute('aria-pressed', on); this.hud.classList.toggle('mapa', on); this.tickT = 0; } else if (b) { this.g.sound.click(); this.g.control(b.dataset.c); } });
    this.e.go?.addEventListener('click', () => this.g.nextWave()); q('#lanes')?.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) this.g.setLane(b.dataset.l); });
    const mv = (e) => { if (e.buttons || e.type === 'pointerdown') { const r = this.e.map.getBoundingClientRect(); let u = (e.clientX - r.left) / r.width, v = (e.clientY - r.top) / r.height; if (def) { u = 1 - u; v = 1 - v; } this.g.rig.go(-100 + u * 200, -105 + v * 160 * 1.0); } };
    this.e.map.addEventListener('pointerdown', mv); this.e.map.addEventListener('pointermove', mv);
    this.bg = this.backdrop(def);
    this.wl = {}; for (const l of def ? [...SEA_LANES, 'RW', 'RE'] : SEA_LANES) { const w = el(`<div class="wl plate ${def ? '' : 'pick'}"></div>`); if (!def) { w.textContent = LANE_NAME[l]; w.addEventListener('click', () => this.g.setLane(l)); } this.lab.append(w); this.wl[l] = w; }
    this.waveShown = -1; this.sel = undefined; this.tickT = 0; this.edges();
  }

  /** Fundo do minimapa, desenhado uma vez por partida a partir da própria textura do terreno. */
  backdrop(flip) {
    const T = this.g.ground, I = T.image, c = document.createElement('canvas'); c.width = 400; c.height = 320; const x = c.getContext('2d');
    if (flip) { x.translate(400, 320); x.rotate(Math.PI); } if (!T.flipY) { x.translate(0, 320); x.scale(1, -1); }
    const k = (I.naturalWidth || I.width) / 300, H = I.naturalHeight || I.height; x.filter = 'saturate(.6) brightness(.8)'; x.drawImage(I, 50 * k, T.flipY ? 45 * k : H - 205 * k, 200 * k, 160 * k, 0, 0, 400, 320);
    if (!x.filter) { x.fillStyle = '#2a2a2055'; x.fillRect(0, 0, 400, 320); } return c;
  }

  // ---------------------------------------------------------------- toque
  touchHud(q) {
    const L = q('#lanes'); if (L) this.e.cards.append(L);
    this.e.act.addEventListener('click', (e) => { const a = e.target.closest('button')?.dataset.a; if (a === 'ok') this.g.confirm(); else if (a === 'no') { this.g.sound.click(); this.g.drop(); } else if (a === 'rep') { this.g.sound.click(); this.g.repeat = !this.g.repeat; this.act(); } });
    this.hud.addEventListener('contextmenu', (e) => e.preventDefault());
  }

  /** Toque usa a carta; segurar mostra a descrição. */
  press(b, id) {
    let t = 0, held = false, x = 0, y = 0; const off = () => { clearTimeout(t); t = 0; };
    b.addEventListener('pointerdown', (e) => { const open = !this.e.tip.hidden; this.tipOff(); held = false; x = e.clientX; y = e.clientY; off(); void open; t = setTimeout(() => { held = true; this.tip(id, b); navigator.vibrate?.(12); }, 360); });
    b.addEventListener('pointermove', (e) => { if (Math.hypot(e.clientX - x, e.clientY - y) > 12) off(); }); for (const k of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(k, off);
    b.addEventListener('click', () => { if (held) { held = false; return; } this.g.card(id); });
  }
  tipOff() { if (this.g.touch && this.e?.tip) this.e.tip.hidden = true; }

  /** Barra de confirmação: aparece enquanto há uma carta na mão. */
  act(err) {
    const A = this.e?.act; if (!A) return; const id = this.g.hold, g = this.g.view.ghost, was = A.hidden; A.hidden = !id; if (A.hidden !== was) { this.hud.classList.toggle('mao', !!id); this.edges(); } if (!id) return;
    const c = CARDS[id], bad = err || (typeof g?.err === 'string' ? g.err : g?.err ? 'Escolha um ponto sobre um caminho' : ''), poor = this.g.sim.money[c.side] < c.cost;
    if (err) this.actT = performance.now() + 1600; else if (performance.now() < (this.actT || 0) && !bad) return;
    A.classList.toggle('bad', !!bad); $('b', A).textContent = CARD_TEXT[id][0]; $('span', A).textContent = bad || (c.kind === 'build' ? 'Toque no terreno para mudar de lugar' : c.kind === 'sortie' ? 'Vai segurar este ponto' : 'Toque no alvo');
    const ok = $('[data-a=ok]', A), rep = $('[data-a=rep]', A); ok.textContent = `Confirmar ${c.cost}`; ok.disabled = !g || !!g.err || poor; rep.hidden = c.kind !== 'build'; rep.setAttribute('aria-pressed', !!this.g.repeat);
  }

  tip(id, b) {
    const c = CARDS[id], S = STRUCTS[id], U = UNITS[c.unit], w = S?.w || U?.w, rows = [];
    if (U) rows.push(['Vida', U.hp + (c.n > 1 ? ` × ${c.n}` : ''), ]); if (S) rows.push(['Resistência', S.hp]);
    if (w) { const d = w.dmg / w.cd * w.acc, a = (k) => Math.round(d * MULT[w.type][k]); rows.push(['Alcance', w.range + ' m']); if (S) rows.push(['Contra infantaria', a('inf') + '/s'], ['Contra tanque', a('tank') + '/s']); else rows.push(['Contra ninhos', a('soft') * c.n + '/s'], ['Contra tanque', a('tank') * c.n + '/s']); if (w.airRange) rows.push(['Alcance no ar', w.airRange + ' m']); }
    if (c.cd) rows.push(['Recarga', c.cd + ' s']);
    const t = this.e.tip; t.innerHTML = `<h4>${CARD_TEXT[id][0]}</h4><p>${CARD_TEXT[id][1]}</p><dl>${rows.map(([k, v]) => `<div><dt>${k} </dt><dd class="num">${v}</dd></div>`).join('')}</dl>`; t.hidden = false;
    const r = b.getBoundingClientRect(); if (this.g.touch) return; t.style.left = Math.max(10, Math.min(innerWidth - 300, r.left + r.width / 2 - 145)) + 'px';
  }

  say(text, good) {
    if (!this.hud) return; if (this.msgs.some((m) => m.text === text)) return;
    const n = el(`<div class="msg ${good ? 'good' : ''}"></div>`); n.textContent = text; this.e.radio.append(n); const o = { n, text, t: 4.6 }; this.msgs.push(o); if (this.msgs.length > (this.g.touch ? 1 : 2)) { this.msgs.shift().n.remove(); } this.g.sound.morse();
  }

  deny(text) { this.g.sound.error(); this.hint(text, true); this.hintT = 1.8; if (/insuf/.test(text)) { this.e.money.classList.remove('no'); void this.e.money.offsetWidth; this.e.money.classList.add('no'); } }
  hint(text, bad) { const h = this.e?.hint; if (!h) return; h.hidden = !text; if (text) { h.textContent = text; h.classList.toggle('bad', !!bad); } }

  float(x, y, z, text) { if (this.floats.length > 26) return; const n = el('<div class="fl num"></div>'); n.textContent = text; this.lab.append(n); this.floats.push({ n, x, y, z, t: 0 }); }

  place(n, x, y, z) {
    const v = this.g.project(x, y, z); if (!v) { n.style.visibility = 'hidden'; return; }
    n.style.visibility = this.g.touch && this.hud && v.y > innerHeight - this.edge.bot + 30 ? 'hidden' : ''; n.style.transform = `translate(${v.x.toFixed(1)}px,${v.y.toFixed(1)}px) translate(-50%,-50%)`;
  }

  /** Rótulo de setor: fica sempre à vista, encostado na borda quando o setor sai da tela. */
  pin(n, x, y, z) {
    const c = this.g.cam, v = (this._p ||= c.position.clone()).set(x, y, z).applyMatrix4(c.matrixWorldInverse), t = Math.tan(c.fov * Math.PI / 360), k = Math.max(.1, Math.abs(v.z)), W = innerWidth, H = innerHeight;
    let px = (1 + v.x / (k * t * c.aspect)) / 2 * W, py = (1 - v.y / (k * t)) / 2 * H; if (v.z > -1) py = H;
    const w = (n.offsetWidth || 80) / 2 + 14, top = this.g.touch ? this.edge.top : W < 640 ? 178 : 128, bot = this.g.touch ? this.edge.bot : W < 900 ? 160 : 196;
    n.style.transform = `translate(${Math.max(w, Math.min(W - w, px)).toFixed(1)}px,${Math.max(top, Math.min(H - bot, py)).toFixed(1)}px) translate(-50%,-50%)`;
  }

  frame(dt, sim) {
    for (const f of this.floats) { f.t += dt; f.y += dt * 2.4; this.place(f.n, f.x, f.y, f.z); f.n.style.opacity = Math.min(1, (1.1 - f.t) * 2.5); if (f.t > 1.1) f.n.remove(); }
    this.floats = this.floats.filter((f) => f.t <= 1.1); if (!this.hud) return;
    for (const m of this.msgs) { m.t -= dt; if (m.t < .4) m.n.classList.add('out'); if (m.t <= 0) m.n.remove(); } this.msgs = this.msgs.filter((m) => m.t > 0);
    if (this.hintT > 0 && (this.hintT -= dt) <= 0) this.g.refreshHint();
    const M = this.g.map; for (const l in this.wl) { const p = M.lanes[l].pts[l.startsWith('R') ? 6 : 0]; if (!this.wl[l].hidden) this[this.mode === 'defense' ? 'pin' : 'place'](this.wl[l], p.x, M.height(p.x, p.z) + 7, p.z); }
    if ((this.tickT -= dt) > 0) return; this.tickT = .1; this.tick(sim);
  }

  tick(sim) {
    const E = this.e, def = this.mode === 'defense', side = def ? 'ax' : 'al', cash = sim.money[side]; const set = (n, t) => { if (n.textContent !== t) n.textContent = t; };
    set(E.mb, String(Math.floor(cash))); set(E.inc, `+${sim.income[side].toFixed(1).replace('.', ',')}/s`);
    const f = sim.tower.hp / sim.tower.maxHp; E.tw.style.width = f * 100 + '%'; E.tw.style.background = f > .5 ? 'var(--ok)' : f > .25 ? 'var(--gold)' : 'var(--red)'; set(E.twn, Math.ceil(f * 100) + '%');
    if (def) {
      set(E.phL, sim.waveState === 'prep' ? 'Próxima onda em' : 'Onda'); set(E.ph, sim.waveState === 'prep' ? clock(Math.ceil(sim.waveT)) : `${sim.wave} de ${WAVES.length}`); E.go.hidden = sim.waveState !== 'prep' || !!sim.over;
      if (!E.go.hidden) { const h = `Chamar a onda ${sim.wave + 1}${sim.waveT > 1 ? `, +${Math.round(sim.waveT * 1.5)}` : ''}`; if (this.goT !== h) { this.goT = h; E.go.innerHTML = h + '<kbd>Enter</kbd>'; } }
      const key = sim.waveState === 'prep' ? sim.wave : -2; if (key !== this.waveShown) { this.waveShown = key; this.preview(sim, key); }
    } else { set(E.phL, 'Tempo restante'); set(E.ph, clock(Math.ceil(sim.timeLeft))); for (const l in this.wl) this.wl[l].classList.toggle('on', l === this.g.lane); this.hud.querySelectorAll('#lanes button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.l === this.g.lane)); }
    for (const id in this.cards) { const c = this.cards[id], cd = sim.cdLeft(id); c.b.classList.toggle('poor', cash < CARDS[id].cost); c.b.classList.toggle('sel', this.g.hold === id); c.cd.style.transform = `scaleY(${CARDS[id].cd ? cd / CARDS[id].cd : 0})`; }
    if (this.e.act && this.g.hold) this.act();
    this.info(sim); if (!this.e.act || this.e.map.classList.contains('on')) this.minimap(sim);
  }

  preview(sim, i) {
    for (const l in this.wl) this.wl[l].hidden = true; if (i < 0 || i >= WAVES.length) return; const by = {};
    for (const q of sim.waveList(i)) { const o = (by[q.lane] ||= {}); o[q.card] = (o[q.card] || 0) + CARDS[q.card].n; }
    for (const l in by) { const w = this.wl[l]; w.hidden = false; w.innerHTML = Object.entries(by[l]).map(([k, n]) => `<span><img src="${icons[k]}" alt="${CARD_TEXT[k][0]}">${n}</span>`).join(''); }
  }

  info(sim) {
    const s = this.g.sel, I = this.e.info; if (!s || s.hp <= 0) { if (s) this.g.select(null); I.hidden = true; this.sel = null; return; }
    const def = this.mode === 'defense', up = sim.upgradeCost(s), rp = sim.repairCost(s), sl = sim.sellValue(s), k = [s.id, s.lvl, rp, sim.money.ax >= up, sim.money.ax >= rp, s.kills].join(); if (this.sel === k) return; this.sel = k; I.hidden = false;
    const name = s.type === 'tower' ? TOWER_NAME : CARD_TEXT[s.type][0], obst = STRUCTS[s.type].path;
    I.innerHTML = `<h4>${name}</h4>${obst || s.type === 'tower' ? '' : `<div class="row">Nível<b class="num">${s.lvl} de 3</b></div>`}<div class="row">Resistência<b class="num">${Math.ceil(s.hp)} de ${Math.round(s.maxHp)}</b></div>${s.type === 'mines' ? `<div class="row">Minas restantes<b>${s.charges}</b></div>` : obst ? '' : `<div class="row">Baixas causadas<b class="num">${s.kills}</b></div>`}
      ${def ? `<div class="acts">${up ? `<button data-i="upgrade" ${sim.money.ax < up ? 'disabled' : ''}>Melhorar<span class="num">${up}</span></button>` : ''}<button data-i="repair" ${rp <= 0 || sim.money.ax < rp ? 'disabled' : ''}>Reparar<span class="num">${rp || ''}</span></button>${s.type === 'tower' ? '' : `<button data-i="sell">Desmontar<span class="num">+${sl}</span></button>`}</div>` : ''}`;
    I.onclick = (e) => { const b = e.target.closest('button'); if (!b) return; const r = sim[b.dataset.i](s); if (r) this.deny(r); else this.g.sound.click(); this.sel = null; if (b.dataset.i === 'sell') this.g.select(null); };
  }

  minimap(sim) {
    const c = this.e.map, x = c.getContext('2d'), W = c.width, H = c.height; x.save(); x.clearRect(0, 0, W, H); x.drawImage(this.bg, 0, 0); if (this.mode === 'defense') { x.translate(W, H); x.rotate(Math.PI); }
    const P = (a, b) => [(a + 100) / 200 * W, (b + 105) / 160 * H], dot = (a, b, r, col) => { const [u, v] = P(a, b); x.fillStyle = col; x.beginPath(); x.arc(u, v, r, 0, 7); x.fill(); };
    x.strokeStyle = '#1118'; x.lineWidth = 1; for (const s of sim.structs) { const [u, v] = P(s.x, s.z), r = s.type === 'tower' ? 9 : s.cls === 'obst' ? 3 : 5.5; x.fillStyle = s.type === 'tower' ? '#e8b84a' : s.cls === 'obst' ? '#8f8a74' : '#e6d9b0'; x.fillRect(u - r, v - r, r * 2, r * 2); x.strokeRect(u - r, v - r, r * 2, r * 2); }
    for (const u of sim.units) dot(u.x, u.z, u.cls === 'tank' ? 6.5 : 3.4, u.side === 'al' ? '#ff5b3d' : '#7fb4d8'); for (const b of sim.boats) dot(b.x, b.z, 5, '#ff5b3d'); for (const p of sim.planes) dot(p.x, p.z, 7, '#fff');
    const t = this.g.rig.t, [u, v] = P(t.x, t.z), y = -this.g.rig.yaw, d = 20 + this.g.rig.dist * .5; x.strokeStyle = '#fff'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(u, v); x.lineTo(u + Math.sin(y - .5) * -d * -1, v - Math.cos(y - .5) * d); x.moveTo(u, v); x.lineTo(u + Math.sin(y + .5) * d, v - Math.cos(y + .5) * d); x.stroke(); x.restore();
  }

  over(sim, win) {
    const o = sim.over, s = sim.stats, def = this.mode === 'defense', f = sim.tower.hp / sim.tower.maxHp; this.e.tip.hidden = true;
    const lead = def ? (win ? (f > .85 ? 'A praia ficou em silêncio. A torre mal foi arranhada.' : 'As ondas pararam. A torre está de pé, por pouco.') : `A torre caiu na onda ${sim.wave}.`) : win ? 'A torre veio abaixo. O caminho para o interior está aberto.' : `O tempo acabou com a torre a ${Math.ceil(f * 100)}%.`;
    const st = def ? [['Baixas causadas', s.killsAl], ['Tanques destruídos', s.tanksLost], ['Lanchas afundadas', s.boatsLost], ['Defesas perdidas', s.structsLost]] : [['Soldados e veículos em terra', s.landed], ['Baixas sofridas', s.killsAl], ['Defesas destruídas', s.structsLost], ['Tanques perdidos', s.tanksLost]];
    const v = this.dialog(`<h2>${win ? 'Vitória' : 'Derrota'}</h2><p class="lead">${lead}</p><div class="stats num">${[...st, ['Duração', clock(o.t)], ['Dificuldade', DIFF_NAME[sim.diffName]]].map(([k, q]) => `<div><b>${q}</b>${k}</div>`).join('')}</div><div class="btns"><button class="btn main" data-r="again">Jogar de novo</button><button class="btn" data-r="swap">${def ? 'Tentar o ataque' : 'Tentar a defesa'}</button><button class="btn" data-r="menu">Menu</button></div>`);
    v.addEventListener('click', (e) => { const b = e.target.closest('[data-r]'); if (!b) return; v.remove(); this.g.sound.click(); if (b.dataset.r === 'menu') this.g.toMenu(); else this.g.play(b.dataset.r === 'swap' ? (def ? 'attack' : 'defense') : this.mode); });
  }

  pause() {
    const v = this.dialog(`<h2>Pausa</h2><p class="lead">A batalha espera.</p><div class="btns"><button class="btn main" data-x>Continuar</button><button class="btn" data-r="help">Como jogar</button><button class="btn" data-r="set">Ajustes</button><button class="btn" data-r="again">Recomeçar</button><button class="btn" data-r="menu">Sair para o menu</button><button class="btn" data-r="home">Jogos</button></div>`, () => this.g.resume());
    v.addEventListener('click', (e) => { const r = e.target.closest('[data-r]')?.dataset.r; if (!r) return; this.g.sound.click(); if (r === 'help') this.help(); else if (r === 'set') this.settings(); else if (r === 'home') location.href = '../'; else { v.remove(); if (r === 'again') this.g.play(this.mode); else this.g.toMenu(); } }); this.pauseV = v;
  }
}
