# Baduk (Go)

Jogo de **Baduk (Go)** em 3D no estilo de salão tradicional, num único arquivo HTML ([index.html](index.html)) com Three.js via CDN (`cdn.jsdelivr.net`). O goban de madeira *Kaya* com pés tradicionais, as pedras biconvexas de ardósia e concha, as tigelas (*goke*) com prisioneiros nas tampas, o tatame e o estalo característico das pedras são gerados proceduralmente por código.

## Modos

- **Contra CPU:** tabuleiros **9×9**, **13×13** e **19×19**, cinco níveis de força (de Iniciante a Mestre), escolha de cor, vantagem (*handicap* de 2 ou 4 pedras) e opção **Treino** (treinador, barra de avaliação, mapa de território em 3D, dica e desfazer) ou **Valendo**.
- **2 Jogadores:** partida local no mesmo aparelho, nos três tamanhos de tabuleiro.
- **Aprender (14 lições em 3 trilhas):** *Como se perdem pedras* (liberdades, grupo, duplo atari, escada, rede, olhos), *Como se proteger* (estender, conectar, capturar o atacante, dois olhos, abandonar) e *Como se ganha* (território, suicídio e Ko, passar e contar). Cada lição tem três passos: ver acontecer, fazer com ajuda e fazer sozinho. As brancas respondem, e o erro mostra a consequência antes de deixar tentar de novo.
- **Desafio final:** quem capturar primeiro vence, em 3 níveis, com o treinador ligado.
- **Problemas (10 Tsumego):** desafios de captura e vida-e-morte em 3D (Atari direto, Duplo Atari, Boca de Tigre, Dois Olhos, Matar no Canto, Rede/Geta, Snapback, Olho Falso, Escada/Shicho e Ponto Vital). Nos de perseguição (Rede, Snapback e Escada), o programa lê a posição: aceita qualquer lance que capture e, no erro, mostra por onde as brancas fogem.

## Treinador

No Treino, um painel ao lado do tabuleiro (embaixo dele, no celular em pé) acompanha a partida. A câmera encaixa o goban no espaço que sobra, para nenhum painel cobrir as interseções.

- **Perigo:** aponta o grupo em *atari* ou que pode ser perseguido até a captura, o ponto onde o adversário ataca e os lances que salvam (estender, conectar, capturar quem ataca, reforçar). Quando não há salvação, diz para abandonar o grupo.
- **Perda:** explica a captura, repete em câmera lenta (**Ver de novo**) e volta ao último momento em que ainda dava para salvar as pedras (**Voltar e salvar**).
- **Lance arriscado:** pede confirmação antes de um lance que fica em *atari* sem compensação ou que preenche o próprio olho.
- **Liberdades:** passar o mouse, clicar ou tocar numa pedra destaca o grupo e as liberdades. Verde: 3 ou mais; amarelo: 2; vermelho: 1. Azul marca o que você pode capturar.

A leitura (`readDangers`, `findSaves` e `moveRisk`, no bloco `nucleo`) cobre só perseguições em *atari*: grupo com 3 ou mais liberdades conta como fora de perigo imediato, mesmo que não tenha dois olhos.

## Escrever uma lição

As lições ficam em `LESSONS`, com pontos escritos como no tabuleiro (`'E5 D4'`). O formato dos quadros e dos objetivos está no comentário acima da lista. Os lances não são roteirizados: o programa julga qualquer jogada com `judgeHunt` (capturar), `judgeSave` (salvar) e `judgeEyes` (viver ou matar num espaço fechado). Ao criar uma posição, confira quais lances esses juízes aceitam: o exercício só ensina se o lance certo for um só.

## Regras e Contagem

- Regras oficiais com captura, proibição de suicídio, **Ko** e **Superko posicional**.
- Pontuação pelas **Regras Chinesas (Área)**: território cercado + pedras vivas no tabuleiro + *komi* (`6.5` em 9×9, `7.5` em 13×13 e 19×19, ou `0.5` em partidas com handicap).
- Após dois passes consecutivos, entra na **fase de marcação de pedras mortas**, com sugestão automática de grupos mortos e prévia de território em 3D — basta clicar em qualquer grupo para alternar vivo/morto e confirmar o resultado.
- Permite exportar a partida em formato padrão **SGF** (`.sgf`).

## Controles

- **Jogar (computador):** passe o mouse para visualizar a pedra fantasma e clique na interseção.
- **Jogar (celular):** nos tabuleiros 13×13 e 19×19 (configurável em *Opções*), o toque posiciona a pedra fantasma com deslocamento acima do dedo; ajuste arrastando e toque em **Confirmar** (ou toque novamente no mesmo ponto). Tocar numa pedra mostra o grupo e as liberdades.
- **Câmera 3D:** botão direito do mouse (ou arrastar fora/com 2 dedos) gira ao redor do goban; `Shift` + arrastar (ou botão do meio / 2 dedos) desloca a câmera; roda do mouse ou pinça controla o zoom.
- **Atalhos no teclado:** `V` alterna entre vista 3D e vista de cima, `R` centraliza a câmera, `T` mostra/oculta estimativa de território (Treino), `H` pede dica, `Z` desfaz lance (Treino), `P` passa a vez, `M` liga/desliga o som e `Esc` abre pausa/opções.

## Motor

- O núcleo de regras e o motor de IA (**MCTS + RAVE** com padrões 3×3 estilo MoGo e *playouts* táticos) vivem num único bloco `<script id="nucleo">`, rodado na página para validação instantânea e dentro de um **Web Worker** dedicado para manter a cena 3D a 60 FPS enquanto a CPU pensa.

## Dados salvos

Armazenados no `localStorage` com o prefixo `go-`:

- `go-cfg`: opções de partida, coordenadas, confirmação no toque, treinador (`atari`) e som.
- `go-partida`: partida em andamento para continuar depois.
- `go-progresso`: lições concluídas, nível vencido no desafio final, problemas Tsumego resolvidos e estatísticas.
