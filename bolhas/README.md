# Bolhas Arcanas

Shooter de bolhas tático em um único arquivo HTML, com 8 reinos temáticos, 40 fases artesanais, batalhas contra chefes, Desafio Diário e Modo Infinito.

## Modos de jogo

- **Campanha (40 fases em 8 reinos):** alterna entre cinco estilos de objetivo para evitar repetição:
  - **Clássico:** limpe as bolhas usando cortes no topo e grandes avalanches.
  - **Resgate:** liberte todas as Estrelas aprisionadas (estourando ou derrubando).
  - **Desafio (Quebra-Cabeça):** número enxuto de disparos com bombas e raios posicionados no tabuleiro. Fases com `fila` na tabela `FASES` têm sequência fixa de tiros, mostrada no lugar dos feitiços.
  - **Sobrevivência:** o teto desce periodicamente, exigindo ritmo e abertura de passagens.
  - **Chefe (a cada 5ª fase):** enfrente um Núcleo Guardião com barra de vida e poderes próprios. O chefe final (`furiaCiclo`) refaz o escudo e acelera com meia vida.
- **Desafio Diário:** gera um tabuleiro de 9 linhas (5–6 cores) e um modificador de desafio inédito todo dia (*Teto em Queda*, *Praga de Miasma*, *Mira Curta*, *Sobrecarga Arcana*, *Caça às Estrelas* ou *Duelo Puro*) com registro de sequência.
- **Modo Infinito:** descida contínua com ondas crescentes, novas cores e bolhas especiais.

## Bolhas especiais

- **Dupla Cor (Yin-Yang):** combina com qualquer uma das suas duas cores.
- **Acorrentada:** o primeiro match quebra as correntes; também cai inteira se perder o apoio acima ou for atingida por 5+ bolhas / feitiços.
- **Esfera de Aço:** não estoura por cor e bloqueia o feitiço Raio — derrube-a cortando o suporte superior ou destrua com Bomba, Bola de Fogo ou Raio do tabuleiro.
- **Congelada (Gelo):** estoure um grupo vizinho para derreter a casca de gelo.
- **Bomba e Raio no tabuleiro:** detonam reações em cadeia ao serem atingidos diretamente pelo disparo ou quando há estouros (combinações) adjacentes.
- **Camaleão:** muda de cor a cada disparo.
- **Miasma:** contamina uma bolha vizinha quando um disparo não estoura nada; estoure ao lado para eliminá-lo.
- **Relógio:** o número cai a cada disparo e, no zero, a bolha vira aço. Esse aço conta para limpar a fase e só sai caindo ou explodindo. Na tabela `FASES` é um dígito depois da cor (`R5`); não ponha aço na linha 0 dessas fases, porque um relógio parado encostado nele nunca cai.
- **Velada:** esconde a cor até um grupo estourar ao lado, mas já combina com a cor certa. Na tabela `FASES` é um `?` depois da cor (`R?`).
- **Portais:** o disparo que entra num sai pelo centro do outro, na mesma direção, uma vez por tiro. Na tabela `FASES` são dois `O`, fora da linha 0; não apoiam bolhas e descem com o teto.

## Feitiços Arcanos (Mana)

Combos e avalanches de disparos normais carregam a barra de **Mana** (até 100%, com teto por jogada; feitiços não geram Mana).

- **1 · Arco-Íris (45 mana):** curinga que combina com todas as cores ao redor.
- **2 · Bomba (65 mana):** explode 2 anéis, destruindo aço, correntes e gelo.
- **3 · Raio (80 mana):** arco horizontal de até 5 células, bloqueado por aço e que enfraquece gelo e correntes.
- **4 · Fogo (90 mana):** atravessa o tabuleiro em linha reta pulverizando tudo no caminho.

## Controles

- **Mouse:** mova para mirar, clique esquerdo para disparar, clique direito (ou botão de troca) para alternar entre o orbe atual e o próximo.
- **Celular (toque):** arraste na arena para mirar, solte para disparar; arraste para baixo (área inferior) para cancelar o tiro sem gastar.
- **Teclado:** `←`/`→` ou `A`/`D` miram (`Shift` para ajuste fino), `Espaço`/`↑`/`Enter` dispara, `S`/`C`/`Tab` troca o orbe, `1`–`4` armam feitiços, `P`/`Esc` pausa, `R` reinicia a fase.
