# Bastião do Norte

Jogo de estratégia e defesa de torres (Tower Defense) com fusão (merge), relíquias entre ondas, poderes do comandante e chefes de cerco, num único arquivo HTML.

## Modos de jogo

- **Campanha (4 biomas · 12 fases):** mapas artesanais em *Tundra Congelada*, *Desfiladeiro Rubro*, *Arquipélago Tempestuoso* e *Cidadela de Cinzas*, com caminhos simples e duplos convergentes, clima animado, chefes temáticos e avaliação de 1 a 3 estrelas.
- **Desafio Diário:** mapa e modificador inéditos todos os dias (*Corrida do Ouro*, *Cerco Relâmpago*, *Destino da Forja*, *Bênção do Comandante*, *Inverno Rigoroso* ou *Vanguarda de Elite*) com registro de sequência (*streak*).
- **Sobrevivência Infinita:** ondas crescentes em qualquer bioma, com relíquias contínuas e recorde de maior onda alcançada.

## Fusão (Merge) e as 5 Torres

- **🎲 Invocar (35g):** cria uma torre Nível 1 aleatória num espaço livre, acelerando fusões gastando menos ouro.
- **Escolha direta (45g–60g):** selecione um arquétipo na barra inferior e toque num espaço claro do mapa.
- **Fundir:** arraste uma torre sobre outra **do mesmo tipo e mesmo nível** (até o **Nível 5 — Mítica**). Torres compatíveis brilham em dourado ao selecionar ou arrastar. Arrastar para um espaço livre reposiciona a torre; arrastar sobre outra torre diferente troca as posições.

| Torre | Papel tático |
|---|---|
| **🏹 Balista** | Tiro rápido de longo alcance; Nv 3+ dispara múltiplas flechas com chance de crítico. |
| **💣 Morteiro** | Explosão em área que perfura armadura; Nv 3+ deixa o chão em chamas. |
| **❄️ Obelisco** | Desacelera inimigos em área e aplica vulnerabilidade; Nv 3+ pode congelar. |
| **⚡ Tesla** | Raio em cadeia entre vários inimigos, com dano bônus contra blindados. |
| **🔥 Forja** | Queima inimigos próximos e fortalece velocidade e dano das torres nas 8 células vizinhas. |

## Poderes do Comandante e Relíquias

- **☄️ Chuva de Brasas (`Q`):** toque no botão e depois no mapa para bombardear e incendiar uma área.
- **❄️ Nevasca Polar (`W`):** congela e desacelera todos os inimigos do campo.
- **📯 Grito de Guerra (`E`):** dobra a velocidade de ataque de todas as torres por 6 segundos.
- **Relíquias de Comando:** a cada 3 ondas, escolha uma entre 3 melhorias válidas pelo resto da batalha.

## Controles

- **Celular (toque):** toque para selecionar/construir, arraste uma torre para fundir ou reposicionar.
- **Computador:** mouse para construir/arrastar; `1`–`5` selecionam torres, `I` invoca aleatória, `Q`/`W`/`E` ativam poderes, `Enter` chama a próxima onda, `Espaço` alterna `1×/2×`, `P`/`Esc` pausa, `M` silencia o som.

## Dados salvos

Prefixo `bastiao-` no `localStorage`: `bastiao-progresso`, `bastiao-config`, `bastiao-diario` e `bastiao-infinito`.
