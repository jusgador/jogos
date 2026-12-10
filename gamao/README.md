# Gamão

Jogo de **Gamão (Backgammon)** em 3D no estilo de salão tradicional, num único arquivo HTML ([index.html](index.html)) com Three.js via CDN (`cdn.jsdelivr.net`). A caixa de madeira nobre com dobradiças de latão, a marchetaria de madeira *Kaya*, jacarandá e mogno, as peças torneadas em marfim e ébano, os dados 3D, o cubo de dobra e os sons de madeira são gerados proceduralmente por código.

## Modos

- **Contra CPU:** partida única ou *matches* de **3**, **5** e **7 pontos**, cinco níveis de força (de *Iniciante* a *Mestre* com busca *expectimax 2-ply*), escolha de cor (Marfim, Ébano ou Sorteio), **Cubo de Dobra** opcional com **Regra de Crawford** e opção **Treino** (treinador, barra de avaliação, dicas táticas e desfazer turno) ou **Valendo**.
- **2 Jogadores:** partida local no mesmo aparelho, com suporte a *matches* e cubo de dobra.
- **Aprender (6 lições):** *Ponto de Ouro (Casa 5)*, *Bater Peça Exposta*, *Entrar da Barra*, *Construir Barreira (Prime)*, *Retirada Segura* e *Retirada com Dado Maior*.
- **Desafios (6 problemas táticos):** posições clássicas de abertura, ataque duplo, barreira de 6 casas, fuga com dupla, retirada sem deixar tiro e âncora dourada.

## Regras Oficiais

- Posição inicial de torneio com sorteio de abertura.
- Regras completas de captura (*blot* enviado à barra central) e entrada obrigatória da barra antes de mover outras peças.
- Obrigatoriedade de jogar o **maior número possível de dados** e, quando apenas um de dois dados distintos pode ser jogado, obrigatoriedade de usar o **dado maior**.
- Retirada (*bear-off*) com regra de dado exato e dado maior que a casa mais alta ocupada.
- Pontuação oficial: **Vitória simples** (`1×`), **Gamão** (`2×`, adversário sem nenhuma peça retirada) e **Backgammon** (`3×`, adversário sem retiradas e com peça na barra ou na casa interna do vencedor), multiplicados pelo **Cubo de Dobra** (`1×` até `64×`).

## Controles

- **Jogar (1 toque — padrão):** clique em **Jogar dados** (ou toque na mesa / `Espaço`). Um único clique/toque numa peça move pelo **dado ativo** (destacado em ouro). No computador, **clique curto com o botão direito** joga o 2º dado diretamente; no celular ou PC, toque nos **dados 3D** ou nos chips de dado no rodapé (ou `S` / `⇄ Inverter`) para alternar o dado ativo. Você também pode **arrastar e soltar** qualquer peça jogável diretamente para o destino desejado (incluindo movimentos combinados de 2 a 4 dados). Com **Confirmar fim de turno** em **Manual**, após usar todos os dados basta clicar nos **dados 3D no tabuleiro** (destacados em verde), nos chips de dado, em **✓ Confirmar** ou apertar `Espaço` para recolher os dados e passar a vez. Quem preferir pode alternar para o modo clássico **2 toques** em **Opções**.
- **Câmera 3D:** arrastar com o botão direito do mouse (ou arrastar fora do tabuleiro / 2 dedos) gira ao redor da caixa; `Shift` + arrastar desloca a câmera; roda do mouse ou pinça controla o zoom.
- **Atalhos no teclado:** `Espaço` rola dados / confirma turno, `V` alterna vista 3D / vista de cima, `R` centraliza a câmera, `S` inverte a ordem dos dados, `D` oferece dobra, `H` pede dica, `Z` desfaz lance, `M` liga/desliga o som e `Esc` abre pausa/opções.

## Dados salvos

Armazenados no `localStorage` com o prefixo `gamao-`:

- `gamao-cfg`: preferências de partida, piso do salão, coordenadas, confirmação de turno, contagem de pips e som.
- `gamao-partida`: partida em andamento para continuar depois.
- `gamao-stats`: lições concluídas, desafios resolvidos e placar acumulado.
