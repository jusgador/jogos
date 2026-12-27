# Golf Ville

Golfe 3D nos nove buracos do campo do Golf Ville. O jogo está no `index.html`: three.js por CDN; relevo, texturas, cenário e sons feitos por código. Os personagens são modelos do Blender, em `modelos/`.

## O campo

Tudo saiu do mapa do condomínio (800x461): greens, tees, bunkers, lagos, trilhas, prédios, ruas, postes e coqueiros estão nas coordenadas do mapa, em pixels, no começo do script. Uma escala só serve para todos os buracos, **1 pixel = 1,55 jarda**, e o mundo é um só: do buraco 6 dá para ver o 7, o lago e o mar.

| Buraco | Nome | Jardas |
|---|---|---|
| 1 | Rumo ao Mar | 198 |
| 2 | Laguinho | 130 |
| 3 | Ferradura | 137 |
| 4 | Cantinho | 134 |
| 5 | Contravento | 159 |
| 6 | As Dunas | 168 |
| 7 | Beira-lago | 155 |
| 8 | Travessia | 123 |
| 9 | A Piscina | 128 |

Todos são par 3 (par 27). Os nomes foram inventados para o jogo. O texto do mapa está borrado: nos buracos 2, 4 e 6 a distância foi escolhida entre as leituras possíveis pelo comprimento da linha desenhada. Para corrigir uma delas, mude só o `jd` do buraco em `BURACOS`: o tee sai dele, medido a partir do pino.

O entorno segue a imagem de satélite, alinhada ao mapa por pontos comuns (prédios e lagos), e não o projeto: ao sul dos buracos 3 e 4 os blocos não foram construídos, e há só um muro, o terreno seco e, ao longe, as eólicas. A sede fica atrás do tee do 6 e do green do 9, com a piscina de borda infinita virada para o campo e as quadras (`construirSede`). O contorno das piscinas vem do satélite e das fotos; a fachada da sede foi imaginada.

No satélite, parte do campo difere do mapa, e o jogo ainda segue o mapa: os bunkers têm outras formas, e a área do tee e do laguinho do buraco 2 é hoje um brejo.

O relevo não está no mapa. As ondulações, o caimento de cada green, a fundura dos bunkers e a faixa de grama aparada foram criados para o jogo, sempre iguais.

## Modos

- **Volta:** soma das tacadas, nos nove buracos, só no sul (1 a 5) ou só no norte (6 a 9). De um a quatro jogadores; cada um da turma pode jogar, ser do computador ou ficar de fora.
- **Skins:** cada buraco vale um ponto, e o empate acumula para o próximo.
- **Bandeira:** uma tacada por buraco. Vence quem somar menos distância; água ou fora de campo contam 60 m.
- **Treino:** um buraco, com repetição da última tacada.
- **Putting:** nove putts, de 3 a 32 m, nos seis copos do putting green, que fica ao lado das quadras e não entra na volta. Par 18. Sozinho, dá para repetir o putt, mas aí a volta não conta para o recorde. Os copos e as saídas estão em `COPOS` e `PUTTS`; a forma do green e do bunker vem do satélite, e as ondulações foram criadas para o jogo.

## Níveis

| | Toques | Vento | Marca de força |
|---|---|---|---|
| Iniciante | 2 | 4 a 11 km/h | conta vento, caimento e rolagem |
| Amador | 3 (2 no putt) | 8 a 19 km/h | só a distância |
| Profissional | 3 | 12 a 28 km/h | não há |

O nível também muda a mão da CPU (`MAO`), que faz em média uns 35, 31 e 26 na volta de nove buracos.

## Controles

- **Mirar:** arrastar para os lados, ou ← → (Shift: mais rápido).
- **Tacada:** botão TACADA ou Espaço para começar, fixar a força e, no terceiro toque, parar a agulha no verde. Segurar e soltar também fixa a força.
- **Taco:** ◀ ▶, ↑ ↓ ou a roda do mouse.
- **Efeito:** a bola branca, ou E. O ponto é onde o taco bate: embaixo freia, em cima rola mais, de um lado faz a curva para o outro.
- **V** vê de cima, **M** mostra o mapa do campo (também no menu e na pausa; tocar num buraco mostra os dados dele), **C** abre o cartão, **R** repete no treino, **P** ou Esc pausa. Segurar o clique ou o Espaço acelera a bola.

## Regras

Água: uma tacada de penalidade, e a bola sai da margem por onde entrou. Fora de campo (além da trilha que contorna o campo): uma tacada, do mesmo lugar. Limite de dez tacadas por buraco.

## Código

- `simular` calcula a jogada inteira de uma vez (arrasto, sustentação do efeito, vento, quique com atrito, rolamento, copo, haste, coqueiros e prédios) e devolve o caminho e os acontecimentos. O jogo só o reproduz, e por isso as câmeras sabem onde a bola vai cair.
- As velocidades dos tacos são calibradas ao abrir, para a barra ser linear na distância (`TACOS`).
- `resolver` acha a direção e a força para um alvo: serve à marca do Iniciante e à CPU.
- `pintarSuperficies` pinta a mesma planta para a máscara do shader, para a física e para o mapinha.
- O rosto e o boneco por código, que fica de reserva, vêm de `tenis/index.html`, pela Bocha; o swing, com os braços presos ao taco, é próprio (`animarFigura`).
- Aberto com `#teste` no endereço, o jogo expõe `window.golfe`, para testar pelo console.

## Modelos do Blender

- `blender/turma.py` gera os quatro personagens em `modelos/*.glb`, com os scripts de `tenis/blender/` (corpo, cabelos e esqueleto), que ele só lê. O que é do golfe: mãos fechadas em volta do cabo do taco, luva branca na esquerda, bermuda mais comprida e de cós mais fino, nada escrito nas costas e, na Lícia, nem viseira, nem mecha grisalha.
- Para refazer, rode `blender/gerar.bat` (ou `gerar.bat licia` para um só). Mudou o corpo ou o cabelo no tênis, rode aqui também.
- Na tacada, as mãos dos modelos giram com o taco e o punho dobra (`virarMao` e `braco`). A direção e o centro do cabo na mão estão em dois lugares, que precisam ser iguais: `GIRO` e `PEGA` no `turma.py`, `PUNHO` no `index.html`.
- O jogo baixa primeiro quem está na turma, depois os outros. Quem não carregar (ou demorar mais de 6 s) aparece com o boneco por código, e a troca acontece quando o modelo chega. Aberto direto do disco, ou com `?classico` na URL, o jogo usa só os bonecos por código.

## Dados salvos

Prefixo `golfe-` no `localStorage`: `golfe-config` (modo, turma, nível, horário, som, unidade, gráficos) e `golfe-recordes` (melhor volta por nível, holes in one, maior putt, melhor Bandeira, melhor Putting por nível).
