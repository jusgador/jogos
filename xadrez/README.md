# Xadrez do Clube

Xadrez para passar o tempo e para aprender, do primeiro movimento das peças às partidas dos campeões. Tudo num `index.html`: regras, motor de busca, peças em SVG próprio e sons gerados na hora.

## Modos

- **Contra o computador:** sete níveis, de Iniciante (≈400) a Mestre (≈2200), com ou sem relógio (1 min a 30 min, com ou sem incremento).
  - **Treino:** o treinador comenta cada lance seu (Melhor, Ótimo, Bom, Imprecisão, Erro, Capivarada, Brilhante, Lance de livro), explica ideias táticas e posicionais (captura, garfo, cravada, espeto, ataque descoberto, torre na 7ª/coluna aberta, peão passado, ameaça de mate, desenvolvimento…), avisa quando o adversário criou uma ameaça de mate ou captura, alerta quando há mate forçado em até 3 lances ou mate perdido, oferece **Raio-X das fugas do rei**, **Raio-X de trocas (atacantes × defensores)**, dica em dois passos com **Modo observador** para assistir à linha recomendada (automático ou passo a passo) ou executar a dica, desfazer e barra de avaliação.
  - **Valendo:** sem ajuda, conta para o rating (Elo, começando em 800).
- **Com um amigo:** os dois no mesmo aparelho, com relógio e opção de virar o tabuleiro a cada lance.
- **Revisão:** depois de qualquer partida, o motor analisa todas as posições e mostra precisão geral e por fase (abertura, meio-jogo e final), gráfico da avaliação, classificação de cada lance, alertas de mates perdidos, recomendação de estudo, **Modo observador** para ver a melhor linha sugerida no tabuleiro passo a passo ou automaticamente, e salva automaticamente os erros mais graves no caderno **Meus erros** para treinar depois. Em cada erro dá para voltar e procurar um lance melhor.
- **Aprender:** treze lições interativas em três níveis (peças, capturas, trocas e contagem, xeque e mate com Raio-X, lances especiais, princípios da abertura, táticas, defesa e segurança, mates básicos guiados, padrões de mate, como achar mates em 2, finais essenciais e estratégia prática). Cada lição retoma de onde você parou, tem índice de etapas clicável, **demonstrações animadas** passo a passo nas explicações teóricas e **Modo observador** nas práticas (automático ou lance a lance, com controle de velocidade e opção **Assumir daqui**, sem marcar a etapa como concluída). Inclui também o treino **Converter vantagem** (finais reais contra o computador), **Coordenadas** (30 s ou prática livre, com ou sem peças) e **Aberturas**.
- **Problemas:** 55 problemas com filtros por tema (Mate em 1, Mate em 2 diretos sem sacrifício, Mate em 2+ com sacrifícios, Táticas, Defesa, Mestres, Para revisar e **Meus erros** salvos das suas partidas), refutação visual de erros, Raio-X das fugas, Raio-X de trocas, dica progressiva em 3 passos e solução em **Modo observador** (automático ou passo a passo, com explicação de cada lance). Nos problemas de mate, um caminho diferente do da solução vale se o motor confirmar que ele também força o mate. **Relâmpago:** três minutos, três erros.
- **Partidas históricas:** de Légal (1750) a Kasparov × Topalov (1999), com comentários. Dá para assistir, jogar apenas os **momentos críticos** decisivos ou adivinhar a partida inteira (com botão de dica).
- **Aberturas:** explorador com o nome e a ideia de cada abertura e as continuações conhecidas, e treino em duas fases (**Guiada** e **De memória**) escolhendo jogar de brancas ou de pretas.
- **Analisar:** tabuleiro livre com o motor, colando FEN ou PGN.
- **Coordenadas:** ache o máximo de casas em 30 segundos ou treine sem relógio, com ou sem peças no tabuleiro.

## Controles

Clique na peça e na casa, ou arraste. Teclado: ← e → navegam pelos lances, H pede dica, V vira o tabuleiro, M liga e desliga o som, Esc abre o menu.

## Por dentro

- **Núcleo** (`<script id="nucleo">`): tabuleiro 0x88, geração de lances conferida por perft, SAN/FEN, avaliação com tabelas de posição por fase do jogo, estrutura de peões, mobilidade e técnica de mate com rei sozinho. Busca alfa-beta com aprofundamento iterativo, tabela de transposição (Zobrist), busca de quiescência, lance nulo, redução de lances tardios, killers e histórico.
- O mesmo código roda na página (regras) e em dois Web Workers criados a partir do texto do script: um joga e outro é o treinador.
- Os níveis fracos escolhem entre os lances com sorteio ponderado pela nota (e alguns lances ruins de propósito); os fortes pensam por tempo. Todos usam o livro de aberturas nos primeiros lances.
- Os dados (aberturas, partidas, problemas e lições) ficam em `ABERTURAS`, `HISTORICAS`, `PROBLEMAS` e `LICOES`, com os lances em SAN inglês; a tela mostra em português (R, D, T, B, C) ou inglês, conforme as opções.

O progresso fica no `localStorage` com o prefixo `xadrez-` (`xadrez-cfg`, `xadrez-progresso` e `xadrez-partida`, a partida em andamento).
