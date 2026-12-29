# Spider

Paciência Spider em arquivo único (`index.html`): dois baralhos, dez colunas, com 1, 2 ou 4 naipes.

É da mesma família da [Paciência](../paciencia/): o que está marcado como **COMUM** é igual nos três jogos, e o README de lá explica a tela, os controles e as partes do arquivo. Aqui, `M` distribui o monte.

## O que é próprio daqui

- **Regras:** anda junto só o que está em sequência e no mesmo naipe. Não se distribui o monte com coluna vazia, a não ser que haja menos de dez cartas na mesa. A sequência completa sai sozinha.
- **Dica:** procura até seis jogadas à frente só com o que está à vista, sem espiar as cartas viradas. Cada plano melhora a mesa, abre uma carta ou distribui o monte, e por isso não anda em círculos. Seguindo só as dicas, venceu 28 de 30 partidas com 1 naipe e 3 de 24 com 2 naipes: ajuda, mas não garante a vitória.
- **Desafio do Dia:** sempre com 2 naipes. As partidas não são verificadas por resolvedor.
- **Colunas longas:** quando falta altura, o que já está em sequência no mesmo naipe encolhe mais que o resto.

## Dados salvos

Prefixo `spider-`: `config`, `save`, `stats` (um grupo por número de naipes) e `diario`.
