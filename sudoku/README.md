# Sudoku

Jogo de Sudoku em arquivo único (`index.html`), com modos **Clássico 9×9**, **Mini 6×6** e **Desafio Diário**, classificação real por técnicas lógicas humanas, dicas explicativas em duas etapas, configurações completas de visualização e 5 temas visuais.

## Modos e níveis de dificuldade

Todos os tabuleiros gerados possuem **solução única** verificada por algoritmo bitmask e são classificados pelas técnicas lógicas exigidas:

### Clássico 9×9
- **Iniciante:** únicos evidentes (*Naked Singles*).
- **Fácil:** únicos ocultos (*Hidden Singles*) em linhas, colunas e blocos.
- **Médio:** pares/trios apontadores (*Pointing*), redução bloco-linha (*Claiming*) e pares nus (*Naked Pairs*).
- **Difícil:** pares ocultos (*Hidden Pairs*) e trios nus (*Naked Triples*).
- **Mestre:** poucas pistas, *X-Wing*, *XY-Wing* e deduções avançadas.

### Mini 6×6
- Grade 6×6 dividida em seis blocos 2×3, com os níveis **Mini Fácil**, **Mini Médio** e **Mini Difícil** — ideal para partidas rápidas.

### Desafio Diário e Código de Tabuleiro
- **Desafio Diário:** gera o mesmo tabuleiro 9×9 para cada data local (com calendário mensal e controle de sequência).
- **Importar / Exportar:** permite compartilhar ou colar códigos de 81 dígitos (9×9) ou 36 dígitos (6×6), validando solução única antes de iniciar.

## Temas visuais
1. **Papel & Tinta** — claro e quente, no estilo de jornal clássico.
2. **Noite do Clube** — escuro quente com detalhes em ouro.
3. **Ardósia & Menta** — escuro moderno de alto conforto noturno.
4. **Botânico** — claro sereno em tons de sálvia e musgo.
5. **Alto Contraste** — preto e branco puros com marcadores de acessibilidade.

## Configurações
- **Visualização:** destaque de linha/coluna/bloco, destaque de números iguais (inclusive nas notas), coordenadas (A–I / 1–9), contagem de dígitos restantes, ocultação de dígitos completos, estilo das notas (grade fixa ou compacto), tamanho dos números, cronômetro visível/oculto e redução de animações.
- **Auxílios e jogabilidade:** verificação de erros (*Apenas conflitos*, *Erro imediato* ou *Desligada*), limite opcional de 3 erros, limpeza automática de notas, preenchimento sob demanda de candidatos, modo de entrada (*Célula primeiro* ou *Dígito primeiro*) e layout do teclado.
- **Áudio e toque:** efeitos sonoros procedurais (Web Audio API) com volume ajustável e vibração tátil no celular.

## Atalhos de teclado (computador)
- `↑ ↓ ← →` ou `W A S D`: move a seleção no tabuleiro.
- `1–9` (ou `1–6` no Mini): insere dígito ou alterna nota.
- `Shift + 1–9`: alterna nota rapidamente sem mudar de modo.
- `N` ou `Espaço`: alterna o modo **Notas**.
- `Backspace`, `Delete` ou `0`: apaga a casa selecionada.
- `Ctrl+Z` / `Z` e `Ctrl+Y` / `Y`: desfazer e refazer.
- `H`: pedir dica lógica.
- `P` ou `Esc`: pausar / retomar.

## Armazenamento local
Todas as chaves salvas no `localStorage` usam o prefixo `sudoku-`: `sudoku-config`, `sudoku-save`, `sudoku-stats` e `sudoku-diario`.
