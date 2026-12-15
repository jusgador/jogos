# Scrabble do Clube

Jogo de palavras cruzadas bilíngue no tabuleiro 15×15, 100% offline no navegador, com a turma do clube (**Ricardo**, **Lícia**, **Beatriz**, **Leonardo** e outros jogadores).

## Três modos de idioma
- **Português:** saco oficial com 120 peças (inclui **Ç** e 3 curingas) e base offline de ~250 mil palavras (`dict-pt.dat`, construída a partir do VERO/LibreOffice PT-BR e `fserb/pt-br`). Acentos gráficos são ignorados (ex.: *café* = `CAFE`).
- **Inglês:** saco oficial com 100 peças (inclui `K`, `W`, `Y` e 2 curingas) e base offline de ~168 mil palavras (`dict-en.dat`).
- **Bilíngue (PT + EN):** palavras em português e inglês cruzam livremente no mesmo tabuleiro, com etiquetas `[PT]`, `[EN]` e `[PT·EN]` e opção de **Bônus Bilíngue (+5 pts)** ao alternar o idioma da jogada anterior.

A interface também alterna livremente entre Português e Inglês (`PT / EN`).

## Modos de partida
- **Jogar no Clube:** escolha quem você representa e enfrente 1 a 3 adversários (no nível natural de cada personagem ou com dificuldade global: *Fácil*, *Médio*, *Difícil* ou *Mestre*).
- **Passar o Aparelho:** 2 a 4 jogadores no mesmo dispositivo, com cortina de privacidade entre turnos e opção de **Modo Desafio** (permite blefar; o próximo jogador pode desafiar).
- **Solo & Treino:** pratique vocabulário com dicas da IA (`💡`) e consulta livre ao dicionário (`🔎`).

## Controles
- **Toque / Clique:** toque numa casa vazia para posicionar o cursor (`→` horizontal / `↓` vertical; toque de novo para virar) e toque nas letras da bandeja — ou digite diretamente no teclado do computador (`Backspace` desfaz, `Enter` confirma, `Espaço` alterna direção, `Esc` recolhe).
- **Arrastar e soltar:** arraste peças da bandeja para o tabuleiro (ou entre casas da bandeja para reordenar).
- **Celular:** use o botão **🔍 Zoom** para aproximar o tabuleiro e arrastar com precisão.

## Arquivos e persistência
- `index.html`: interface, regras, áudio procedural e motor de IA (LCRS Trie + Appel-Jacobson em Web Worker inline).
- `dict-pt.dat` e `dict-en.dat`: dicionários front-coded comprimidos com gzip (~384 KB no total), descomprimidos localmente via `DecompressionStream`.
- Dados salvos no `localStorage` com prefixo `scrabble-`.
