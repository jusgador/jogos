# Sinuca3D

Jogo de sinuca e bilhar em 3D num único arquivo HTML ([index.html](index.html)), com Three.js via CDN (`cdn.jsdelivr.net`). A mesa, as bolas, o taco, as texturas, a iluminação do salão e os efeitos sonoros são gerados proceduralmente por código, sem imagens nem áudios externos.

## Modos de jogo

- **Bola 8:** após a abertura, a primeira bola encaçapada define lisas (1–7) ou listradas (9–15). Limpe o seu grupo e encaçape a bola 8 para vencer. Faltas dão bola na mão em qualquer ponto da mesa.
- **Bola 9:** losango de nove bolas. A primeira bola tocada é sempre a menor da mesa; quem encaçapa continua, e vence quem encaçapar a 9 numa tacada sem falta. Depois do contato, alguma bola precisa cair ou ir à tabela. Falta dá bola na mão.
- **Par × Ímpar:** a primeira bola encaçapada, até na abertura, define os grupos; a 8 fica por último. Quem toca primeiro na bola errada deixa o adversário tirar da mesa, com um toque, uma bola dele; branca na caçapa dá bola na mão. Bolas próprias que caem numa falta voltam.
- **Contagem ("61"):** de 2 a 4 jogadores. Cada bola vale o seu número e vence quem chegar a 61. Branca na caçapa: as bolas da tacada voltam, o jogador perde a última que tinha feito e o adversário joga de trás da linha.
- **Três jogadores:** grupos 1 a 5, 6 a 10 e 11 a 15. Depois da abertura, quem encaçapar na caçapa cantada escolhe o seu grupo. Derrube as bolas dos outros: quem fica sem bolas sai, e vence o último.
- **Mata-mata:** de 2 a 6 jogadores, cada um com uma bola secreta. Toque primeiro na menor bola da mesa; quem tiver a sua encaçapada está fora, e vence o último vivo.
- **Sinuca brasileira:** sete bolas, de 1 (vermelha) a 7 (preta). A bola da vez é a de menor valor e sai da mesa ao cair; depois dela vem a livre, em qualquer bola, que vale os seus pontos e volta à marca (errar dá os pontos dela ao adversário). Falta vale a bola em jogo, no mínimo 4. Na abertura, a vermelha tem de ser tocada e não pode cair. Encerra com 28 pontos de vantagem ou mesa vazia.
- **Carioquinha:** quatro amarelas contra quatro azuis, duas bolas intercaladas em cada tabela e a branca no centro. A primeira bola tocada dá a cor de quem tacou. Falta dá duas chances ao adversário; encaçapar a última bola dele dá a vitória a ele.
- **Snooker:** encaçape uma vermelha (1 pt) e depois uma colorida (amarela 2, verde 3, marrom 4, azul 5, rosa 6, preta 7), que volta à marca enquanto houver vermelhas. Quando acabarem as vermelhas, limpe as coloridas em ordem. Permite escolher mesas com **6**, **10** ou **15** vermelhas.
- **Blitz:** modo arcade de 2 minutos. Qualquer bola vale pontos; encaçapar em tacadas seguidas aumenta o multiplicador até ×8 e limpar a mesa soma +1.000 pontos e +20 segundos. Derrubar a branca desconta 5 segundos.

Em todos os modos, menos o **Blitz**, é possível jogar contra a CPU em três níveis (**Fácil**, **Profissional** e **Mestre**) ou com amigos no mesmo aparelho. Nos modos para três ou mais, ou todos os adversários são CPU, ou todos são pessoas. Também há quatro cores de pano disponíveis (**Azul torneio**, **Verde clássico**, **Vermelho veludo** e **Ardósia noturna**).

Bola 9, Par × Ímpar, Contagem, Sinuca brasileira, Carioquinha, Três jogadores e Mata-mata vieram da [Sinuca de Bico](../sinuca/), com a regra padrão de cada uma. Não vieram as variantes, as duplas nem o push out da Bola 9. As regras são uma cópia adaptada: uma correção num jogo tem de ser feita também no outro.

## Código dos modos

A tabela `MODES`, no `index.html`, descreve cada modo: mesa (`kind`), jogo de bolas (`set`), valor das bolas (`val`) e, nos modos que vieram da Sinuca de Bico, as funções `init` (arrumação), `legal` (bolas da vez), `apply` (aplica a tacada), `ai` (nota extra para a CPU), `hud` e `centro` (placar) e `dica` (aviso do turno). O estado próprio do modo fica em `G.m`, que a CPU copia a cada tacada simulada: guarde ali só dados simples. Bola 8, Snooker e Blitz ainda têm as regras dentro de `applyShot`.

Para três ou mais jogadores: `jog` dá o mínimo e o máximo, `G.out` marca os eliminados e `nextOf` acha o próximo da vez (nunca use `1-G.turn` num modo novo). `canta` pede a caçapa cantada (`G.call`), `G.choose` espera a escolha do grupo e `mask` esconde da CPU o que ela não pode saber, como as bolas secretas dos outros no Mata-mata.

## Controles

- **Olhar ao redor da mesa:** cada turno pode começar com visão afastada (configurável em *Configurações*). Arraste para girar em torno da mesa, use pinça ou a roda do mouse para dar zoom e arraste com dois dedos (ou botão direito) para deslocar a câmera.
- **Mirar:** clique ou toque na bola desejada para se posicionar atrás do taco. Arraste para ajustar a direção; para ajuste fino use a faixa **MIRA FINA** (no toque), as setas `←` `→` (com `Shift` para precisão extra) ou a roda do mouse.
- **Tacar:** puxe a barra de força à direita para baixo e solte (arraste para o lado para cancelar), ou segure `Espaço` e solte.
- **Efeito na branca:** clique/toque na bola branca no canto inferior esquerdo (ou tecla `S`) e arraste o ponto vermelho — cima dá siga, baixo dá puxeta, lados dão efeito lateral nas tabelas (`X` centraliza).
- **Bola na mão:** após faltas ou no início, arraste a bola branca até uma posição válida antes de tacar.
- **Tirar uma bola (Par × Ímpar):** depois da falta do adversário, toque numa bola sua para tirá-la da mesa; só então dá para tacar.
- **Atalhos no teclado:** `L` alterna entre olhar a mesa e mirar, `V` alterna entre câmera 3D e vista de cima, `↑` `↓` aproximam/afastam a câmera, `S` abre o efeito, `X` zera o efeito, `M` liga/desliga o som e `Esc` abre a pausa.

## Dados salvos

Armazenados no `localStorage` com o prefixo `sinuca3d-`:

- `sinuca3d-opts`: modo, adversário, quantidade de vermelhas e cor do pano selecionados no menu.
- `sinuca3d-settings`: som, tipo de linha de mira, câmera inicial do turno e visão de mira.
- `sinuca3d-rec`: partidas jogadas, vitórias por modo/nível, recorde do Blitz, maior tacada no Snooker e total de bolas encaçapadas.
