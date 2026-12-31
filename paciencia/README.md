# Paciência

A paciência clássica (Klondike), em arquivo único (`index.html`). Vira 1 ou 3 cartas, com voltas ilimitadas no monte.

Paciência, [Spider](../spider/) e [FreeCell](../freecell/) são da mesma família. O que está marcado como **COMUM** no `index.html` (cartas, animação, toque, teclado, telas, som, estatísticas) é igual nos três: ao corrigir algo ali, repita a correção nos outros dois. O que é de cada jogo fica em **TEMA DESTE JOGO**, no script `regras` e em **DESTE JOGO**.

## Como funciona

- **Só partidas com solução** (ligado de início): o jogo embaralha até o resolvedor achar uma partida que ele consegue vencer. O **Desafio do Dia** (virar 1) usa a mesma busca, com limite em posições e não em tempo, para ser igual em todos os aparelhos.
- **Dica:** o resolvedor roda num Web Worker, conhece as cartas viradas e mostra um caminho até a vitória. Se percorrer todas as posições sem achar, avisa que daquela mesa não dá mais para vencer; se só parar no limite, diz que não achou o caminho e sugere uma jogada possível.
- **Completar:** aparece quando não há mais cartas viradas nas colunas (virando 3, também é preciso ter acabado o monte).

## Tela e aparência

- **Em pé e no computador:** monte, descarte e fundações em cima. No celular, a barra de baixo tem o botão de virar o monte, ao alcance do polegar.
- **Celular deitado:** monte e fundações vão para as laterais, e as colunas usam a altura toda.
- Carta com menos de 74 px de largura usa a face compacta: valor e naipe grandes, lado a lado no topo.
- **Aparência (em Ajustes):** 7 temas de mesa (*Salão Azul*, *Veludo Bordô*, *Grafite*, *Feltro*, *Nogueira*, *Noite OLED* e *Linho Claro*), 5 estilos de face (*Clássico*, *Moderno*, *Jumbo*, *Noturno* e *Vintage*), 6 versos de carta (incluindo *Do tema*, que acompanha as cores da mesa) e cores dos naipes (2, 4 ou daltônico), com prévia ao vivo e salvamento separado por jogo.

## Controles

- **Toque ou clique:** a carta vai sozinha para o melhor lugar. Em Ajustes, "Escolho onde" troca para tocar na carta e depois no destino. Arrastar funciona sempre.
- **Teclado:** setas escolhem a carta, `Enter` pega e solta, `M` vira o monte, `Z` desfaz, `Y` refaz, `H` dica, `C` completa, `Esc` menu.

## Dados salvos

Prefixo `paciencia-`: `config`, `save` (partida em andamento, com até 500 desfazeres), `stats` e `diario`.
