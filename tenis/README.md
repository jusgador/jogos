# Campos Tennis

Jogo de tênis 3D feito com three.js (WebGPURenderer, com troca automática para WebGL 2). O jogo está em [index.html](index.html), e parte do visual são modelos do Blender em `modelos/`. O resto é procedural: a quadra, o cenário do Golf Ville, os rostos, as animações, as texturas e os sons.

Jogue online: https://jusgador.github.io/jogos/tenis/

## Como jogar

Abra pelo servidor de teste da raiz do repositório (ver o README de lá), em `http://localhost:8765/tenis/`. Aberto direto do disco, o jogo não carrega os modelos do Blender e usa o visual antigo. No celular, use o IP do PC na mesma rede Wi-Fi.

## Controles

- **Desktop:** WASD ou setas movem o jogador. O mouse (ou J/L/I/K) mira. Segure Espaço para carregar a força e solte na chegada da bola; a zona dourada do medidor dá o golpe perfeito. Shift faz slice e E faz drop shot e Q faz lob (com o adversário na rede). R mostra o replay, M liga e desliga o som, F mostra ou oculta o FPS e Esc pausa.
- **Na rede:** um toque em Espaço já faz o voleio, sem carregar força.
- **Saque:** segure Espaço para lançar a bola e solte perto do ponto mais alto.
- **Drop shot:** E (ou o botão DROP no celular) faz a deixadinha com um toque, curta e com slice, logo depois da rede. Do fundo da quadra ela é mais arriscada.
- **Lob:** quando o adversário sobe à rede, Q (ou o botão LOB, que só aparece nessa hora no celular) joga a bola por cima dele.
- **Celular:** joystick virtual e botões GOLPE, SLICE e DROP, mais o LOB quando o adversário está na rede.

## Recursos

- Quatro personagens: Leonardo, Ricardo, Beatriz e Lícia, com atributos diferentes.
- IA em três dificuldades (fácil, médio e difícil).
- Partida amistosa em melhor de 3 sets ou campeonato: três vitórias (quartas, semifinal e final) com 1 set por partida. No campeonato, os adversários são os outros três da turma ou três profissionais sorteados entre Djokovic (o mais forte), Nadal, Federer, Guga, Alcaraz e Monteiro (um degrau abaixo). O mais forte sorteado fica para a final.
- Partida curta (opcional, amistosa ou campeonato): 1 set de 4 games, com tie-break no 4-4.
- Campeonatos: Porto das Dunas Open, numa arena de praia aberta para o mar, com coqueiros, barracas de palha, jangadas, kitesurf e o toboágua do parque aquático; do outro lado, dunas com eólicas; Golf Ville Open, numa quadra de clube cercada por alambrado, sem plateia, entre outra quadra de tênis e uma poliesportiva; e Chicago Open, no Grant Park: ao norte, o Cloud Gate e o Pritzker Pavilion diante do skyline (Aon, Two Prudential, Crain, Aqua, St. Regis, Trump, Marina City, John Hancock); ao sul, a Buckingham Fountain, o Field Museum, a Willis Tower e o prédio vermelho da CNA; e ainda o trem elevado "L" passando e a roda-gigante do Navy Pier no lago Michigan. A partida amistosa é no estádio.
- Sala de troféus: uma taça própria por campeonato, em três metais conforme a dificuldade (bronze no Fácil, prata no Médio, ouro no Difícil) e o Grand Slam de cada dificuldade, ao vencer os três campeonatos nela ou acima.
- Raquetes especiais, só visuais, ganhas com títulos e feitos: Coqueiro (Porto das Dunas Open), Clube (Golf Ville Open), Neon (Chicago Open), Pneu (set sem perder games), Relâmpago (10 golpes perfeitos numa partida), Djoko (vencer o Djokovic), Prata (Grand Slam no Médio) e Dourada (Grand Slam no Difícil). No golpe perfeito, o rastro da bola sai na cor da raquete.
- Tudo fica guardado no navegador: títulos, troféus, raquetes, histórico (partidas, vitórias, derrotas, sets, games, sequências e retrospecto contra cada adversário) e o campeonato em andamento, com o placar gravado a cada ponto. No menu, "Continuar campeonato" retoma de onde parou.
- Regras oficiais: 15/30/40, vantagem, tie-break, 2º saque e troca de lado.
- Backhand com uma mão só para Ricardo, Federer e Guga (campo `umaMao` na ficha); os outros batem com as duas e soltam a esquerda no slice, na deixadinha e no voleio. É só visual: alcance e força não mudam.
- Física da bola com arrasto, efeito Magnus (topspin e slice), quique e rede.
- Replay em câmera lenta nos pontos de set e partida e, de vez em quando, nos pontos bonitos (ace, rally longo, winner de drop shot, lob, voleio ou golpe perfeito, quebra de saque).
- Quadra de piso rígido ou de saibro.

## Modelos do Blender

Vêm do Blender os quatro personagens, os seis profissionais, o juiz, a torcida, o estádio principal, as nuvens, as colinas e os cenários de Porto das Dunas (`praia.glb`) e de Chicago (`chicago.glb`) e as nove raquetes (`raquetes.glb`). As imagens do menu também: fotos das raquetes (`raquetes.webp`), das taças (`tacas.webp`) e retratos (`retrato_*.webp`). As arquibancadas e a torcida são as mesmas nas três arenas com estádio. O Golf Ville ainda é feito por código.

- Os modelos são gerados por scripts em `blender/` e exportados para `modelos/*.glb`. Para refazer, rode `blender/gerar.bat` (ou `gerar.bat guga nadal` para alguns). O caminho do Blender está no começo do arquivo.
- `personagem.py` monta qualquer personagem a partir da ficha dele em `fichas.py` (cores, roupa, nome nas costas, penteado). Os penteados e acessórios de cabeça estão em `cabelos.py`.
- `comum.py` tem as ferramentas: escultura por campos de distância, sombra gravada na cor dos vértices, esqueleto e compactação do GLB. As medidas usam os eixos do jogo.
- O esqueleto do personagem tem as mesmas juntas do boneco montado por código, e por isso usa as mesmas animações e o mesmo replay. Rosto e munhequeira continuam no `index.html`. As cordas da raquete, com o símbolo pintado, também.
- Para um personagem novo, crie a ficha em `fichas.py`, gere o modelo e ponha o nome dele no campo `modelo` em `CHARS` ou `PROS`.
- O jogo baixa primeiro o que o menu mostra, depois o resto da turma. Os profissionais e os cenários só baixam no campeonato em que aparecem; enquanto o cenário não chega, fica na tela o anterior.
- `praia.py` e `chicago.py` usam as ferramentas de `cenario.py`. Coqueiros, árvores, eólicas e cabines da roda-gigante são uma peça só, repetida pelo jogo nos lugares que o modelo informa. As fachadas de Chicago levam uma textura de janelas desenhada no `index.html`.
- `raquetes.py` e `tacas.py` modelam e já fotografam (`estudio.py` monta as luzes no Cycles). Os retratos saem com `gerar.bat retratos`; `rosto.py` repete neles o rosto que o jogo monta.
- Um modelo que não carregar é trocado pela versão antiga. Com `?classico` na URL, o jogo inteiro usa o visual antigo, para comparar.

## Desempenho

Ao carregar, o jogo mede o FPS. Se o WebGPU ficar abaixo de 45 FPS, ele passa a usar WebGL 2 e guarda essa escolha no navegador. Use `?webgpu` ou `?webgl` na URL para forçar um dos dois.
