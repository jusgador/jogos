# FreeCell

FreeCell em arquivo único (`index.html`), com partidas numeradas de 1 a 1.000.000.

É da mesma família da [Paciência](../paciencia/): o que está marcado como **COMUM** é igual nos três jogos, e o README de lá explica a tela, os controles e as partes do arquivo.

## O que é próprio daqui

- **Numeração:** o mesmo gerador do FreeCell do Windows; a partida 1 daqui é a partida 1 de lá. As oito partidas conhecidas como sem solução nessa faixa (lista `SEM_SOLUCAO`) nunca são sorteadas; escolhidas pelo número, geram um aviso.
- **Sequências:** quantas cartas andam juntas depende das células e colunas vazias: (células vazias + 1) × 2 para cada coluna vazia, sem contar a de destino.
- **Subir cartas sozinhas** (ligado de início): sobe a carta que não faz mais falta na mesa. Desfazer volta a jogada inteira, com as cartas que subiram.
- **Dica:** o resolvedor mostra um caminho até a vitória e avisa quando já não há nenhum.
- **Desafio do Dia:** uma partida numerada por data.

## Dados salvos

Prefixo `freecell-`: `config`, `save`, `stats`, `diario` e `recentes` (últimas partidas jogadas).
