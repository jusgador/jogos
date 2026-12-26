# Caderno da Forca

Jogo da forca bilíngue com estética de caderno escolar ilustrado sobre mesa 3D renderizada no **Blender 5.3 (Cycles)** — luz solar quente no modo **Normal** e luminária noturna no modo **Difícil** — com boneco estilo traço-e-bola em grafite animado traço a traço e som procedural de lápis no papel.

## Modos e idiomas
- **Português (PT-BR)**, **Inglês (EN)**, **Bilíngue (Misto PT + EN)** e **Bilíngue (Forca Dupla)**: na *Forca Dupla*, a mesma palavra aparece simultaneamente em português e em inglês, cada letra vale para as duas e você vence ao completar ambas (+30% de bônus).
- **Por Categorias:** 12 categorias curadas (~2.400 palavras PT/EN com tradução e definição): *Animais, Países & Lugares, Comida & Bebida, Natureza, Ciência & Espaço, Profissões, Objetos & Casa, Corpo Humano, Artes & Música, Esportes & Jogos, Tecnologia* e *Ações & Ideias*.
- **Modo Livre:** ~6.600 lemas calibrados por frequência (cruzando `fserb/pt-br`, `wordfreq-en-25000` e definições curtas extraídas dos dicionários `.mobi`).
- **Palavra do Dia:** desafio diário determinístico.
- **Normal (6 erros):** acentos agrupados (`A` revela `A/Á/Â/Ã`, `C` revela `C/Ç`), dica de definição gratuita e opção de revelar 1 letra (-1 coração).
- **Difícil (5 erros · ×2 pts):** vocabulário mais raro/difícil, mesa em iluminação noturna e dica de definição liberada apenas após 2 erros.

## Controles
- **Mouse / Toque:** clique ou toque nas letras desenhadas no caderno (layout alternável entre **A–Z** e **QWERTY** no menu).
- **Teclado físico:** digite `A`–`Z` (e `Ç`), `Enter` para próxima palavra, `Esc` para abrir/fechar o menu.

## Arquivos e persistência
- `index.html`: interface, motor de jogo, desenho vetorial em grafite e áudio procedural.
- `palavras.dat`: base unificada (~9.035 palavras com categorias, traduções e definições curtas) comprimida em gzip (~201 KB).
- `mesa-dia.webp` e `mesa-noite.webp`: cenários 3D renderizados em Cycles no Blender 5.3 (~75 KB juntos).
- Dados salvos no `localStorage` com prefixo `forca-`.
