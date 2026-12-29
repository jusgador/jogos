// O que muda conforme o aparelho. Computador e celular usam os mesmos modelos, regras e efeitos.
export const coarse = () => matchMedia('(pointer:coarse)').matches;
/** Aberto pelo atalho da tela inicial, sem as barras do navegador. */
export const installed = () => matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches || !!navigator.standalone;

/** tex = largura máxima da textura do terreno (0 = original). */
export const QUAL = { baixa: { pr: 1, shadow: 0, grass: 0, tex: 0 }, media: { pr: 1.25, shadow: 2048, grass: 3500, tex: 0 }, alta: { pr: 2, shadow: 4096, grass: 9000, tex: 0 } };
// tela pequena e densa: rende mais resolução do que sombra de 4096
export const QUAL_TOQUE = { baixa: { pr: 1.25, shadow: 0, grass: 0, tex: 2048 }, media: { pr: 1.5, shadow: 2048, grass: 3500, tex: 2048 }, alta: { pr: 2, shadow: 2048, grass: 9000, tex: 0 } };

/** Palpite inicial; se errar para cima, Game.lighten() corrige durante o jogo e o resultado fica guardado. */
export function guessLevel(n = navigator) {
  const ios = /iP(hone|ad|od)/.test(n.userAgent) || (n.platform === 'MacIntel' && n.maxTouchPoints > 1);
  if (ios) return 'media';      // o Safari não informa a memória e fecha abas pesadas
  const mem = n.deviceMemory || 8, cores = n.hardwareConcurrency || 8;
  return mem <= 3 || cores <= 4 ? 'baixa' : mem < 6 ? 'media' : 'alta';
}

/** Mantém a tela acesa durante a batalha. */
export const awake = {
  want: false, lock: null,
  async set(on) { this.want = on; try { if (on && !this.lock && !document.hidden) { this.lock = await navigator.wakeLock?.request('screen'); this.lock?.addEventListener('release', () => { this.lock = null; }); if (!this.want) this.lock?.release(); } else if (!on) await this.lock?.release(); } catch { /* sem suporte ou bateria fraca: a tela apaga como de costume */ } },
};
