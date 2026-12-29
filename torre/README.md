# A Torre da Normandia

Jogo de torre em 3D no desembarque de 6 de junho de 1944. Dá para jogar dos dois lados:

- **Defender a torre:** 12 ondas vindas do mar e, por paraquedas, da retaguarda.
- **Tomar a torre:** desembarque com tempo limitado contra um comandante controlado pelo computador.

## Controles

| Computador | Ação |
|---|---|
| Arrastar, WASD | mover a câmera |
| Botão direito, Q/E | girar |
| Roda | aproximar |
| 1 a 0, `-`, `=`, `[` | escolher carta |
| Z X C | setor do desembarque (ataque) |
| Shift | manter a carta na mão |
| Espaço, F, Enter | pausar, acelerar, antecipar a onda |
| Esc | cancelar |

| Celular | Ação |
|---|---|
| Tocar numa carta | tropas desembarcam na hora; o resto mostra a prévia no campo |
| Tocar no terreno ou arrastar a prévia | mudar de lugar |
| Confirmar, ou tocar em cima da prévia | usar a carta |
| Segurar a carta | ler o que ela faz |
| Um dedo | mover a câmera |
| Dois dedos | aproximar, girar e inclinar |

## Organização

Diferente dos outros jogos, o código fica em módulos, e não num `index.html` único: os testes importam as regras direto no Node. Não há etapa de build; o que está na pasta é o que vai ao ar.

- `src/sim/`: regras, sem gráficos. `data.js` tem os números de equilíbrio; `sim.js`, a batalha; `ai.js`, os comandantes automáticos.
- `src/render/`: desenho com three.js (por CDN, no importmap do `index.html`). Cada peça de modelo é uma `InstancedMesh`.
- `src/ui/`, `src/audio.js`: interface e sons, estes sintetizados na hora. `toque.css` só vale com `body.toque`.
- `src/device.js`: o que muda conforme o aparelho.
- `src/assets/`: modelos, textura, relevo, ícones e fontes.

Dados salvos: chaves `torre.*` no `localStorage`.

## Testes

Dentro de `torre/`:

```bash
npm test                          # regras
npm run balance -- 14 defense     # robô contra robô, para medir a dificuldade
```

No servidor de teste, `window.jogo` dá acesso ao estado do jogo pelo console.

## Refazer os modelos

Modelos, relevo, textura e ícones são gerados por scripts. Dentro de `torre/`, com o `blender` no PATH:

```bash
blender --background --factory-startup --python blender/build_models.py     # models.glb e blender/modelos.blend
blender --background --factory-startup --python blender/build_terrain.py    # terrain.json e terrain.jpg
blender -b blender/modelos.blend --python blender/render.py -- icons src/assets/icons sherman panzer
```

O `modelos.blend` não vai para o git: o primeiro script o recria.
