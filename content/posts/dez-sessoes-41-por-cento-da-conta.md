---
date: "2026-12-20"
description: "O debate de dezembro sobre custo de IA fala de preço por token e de roteamento entre modelos. Na minha conta, as dez sessões que fazem 41% do custo são todas Opus e todas longas, e o que pesa nelas é o contexto relido a cada mensagem."
tags: ["custo", "roteamento", "harness"]
slug: "dez-sessoes-41-por-cento-da-conta"
title: "Dez sessões, 41% do custo"
draft: false
summary: "O debate de dezembro sobre custo de IA fala de preço por token e de roteamento entre modelos. Na minha conta, as dez sessões que fazem 41% do custo são todas Opus e todas longas, e o que pesa nelas é o contexto relido a cada mensagem."
cover:
  image: "/og/dez-sessoes-41-por-cento-da-conta.png"
  alt: "Dez sessões, 41% do custo"
  relative: false
  hiddenInList: true
  hiddenInSingle: true
ShowToc: true
TocOpen: false
---
# Dez sessões, 41% do custo

> **Errata, 29 de dezembro de 2026.** Os totais de custo deste texto são cerca do dobro do que a recontagem por requisição encontra, sem contar subagentes. O meu hook de telemetria somava o uso uma vez por linha do log, não por requisição. Também contava de novo o que um fork, uma sessão copiada de outra, herda da origem.
>
> Publiquei US$ 5.022,90 em 1.404 sessões. Só 1.154 delas ainda têm transcript e puderam ser recontadas. Nessa base, US$ 4.978,06 viram US$ 2.374,19. Também nela:
>
> - As dez sessões mais caras somam 38,2% do custo, e as cem mais caras, 84,3%. Na mesma base, a conta antiga dava 41,7% e 86,0%.
> - Os valores de US$ 343 e US$ 327 não se sustentam. As duas sessões têm 2.199 e 2.074 requisições, não cerca de 4.000 mensagens. A segunda é um fork da primeira e acrescenta US$ 2,77.
> - Leitura de cache é 44,1% do custo, escrita é 38,4% (3,05% dos tokens) e saída é 17,5%.
>
> Os subagentes não entravam no registro. São mais US$ 536,49, em 28.754 requisições, fora dos US$ 2.374,19. Desses, US$ 63,80 são de Haiku 5.5, então a fatia de 0,6% que publiquei para ele está subestimada.
>
> Onde o texto diz "mensagens", leia linhas de log. Não recalculei os custos por mensagem, as demais fatias por modelo nem o perfil das dez sessões mais caras.
>
> A concentração do custo em poucas sessões continua, e o modelo continua pesando mais que o comprimento. Na regressão refeita com 1.092 sessões, o modelo sozinho explica 75% da variância do log do custo, e o comprimento, 56% (publiquei 71% e 47%). Os dois se sobrepõem. Dentro do Opus, o comprimento explica 91%, não 92% (N=221).
>
> A auditoria completa está em [O medidor também precisava de teste](/posts/o-medidor-tambem-precisava-de-teste/).

Dentro da mesma família de modelo, o comprimento da conversa explica a maior parte da diferença entre uma sessão barata e uma cara. Entre famílias diferentes, o modelo pesa mais que o comprimento. Somei 1.404 sessões de Claude Code registradas no meu vault desde agosto: dez delas respondem por 41% do custo total, calculado a preço de tabela da API.

Em dezembro li cinco textos sobre por que a conta de IA não cai quando o token barateia. Eles acertam o sintoma. O remédio que vendem, trocar para um modelo mais barato, mexe na parte da conta que no meu caso já era barata.

## O que os textos dizem

A [Dell](https://www.dell.com/en-us/blog/tokens-are-getting-cheaper-your-bill-isn-t-4-ways-to-take-control) cita uma queda de cerca de 80% no custo por token em um ano e fluxos agênticos usando de 10 a 15 vezes mais tokens que um chatbot. A [Kilo](https://blog.kilo.ai/p/token-creep-the-lifestyle-creep-of) chama isso de token creep: a Revolut baixou o custo de US$ 1,49 para US$ 0,49 por milhão de tokens e o gasto continuou subindo até a empresa otimizar o uso. Os dois textos vêm de quem vende a solução. Nenhum mostra a metodologia dos números no trecho que li.

Quatro dos cinco textos recomendam roteamento; a Kilo cita junto com cache. A [Fireworks](https://fireworks.ai/blog/hidden-cost-of-one-default-ai-model) analisou 1.259 tarefas e diz que 44% do gasto do modelo mais forte foi em tarefas que um modelo mais barato também completou. Um [texto da ByteByteGo](https://blog.bytebytego.com/p/how-spotify-used-portal-to-reduce) relata que a Spotify gastou 90% menos tokens do Claude em três cenários de leitura em lote, num monorepo Java de cerca de 162 mil linhas, ao delegar a leitura a um modelo mais barato. O [Copilot Fusion](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/) escolhe modelo a cada turno.

## O que meus dados dizem

Meu vault grava o uso de cada sessão no fim dela. Calculei o custo com preço de tabela da API, sem desconto de assinatura, então é uma estimativa do valor do trabalho, não do que paguei. O total dá US$ 5.022,90 em 1.404 sessões. A mediana é US$ 0,14. Seis sessões usaram um modelo local, sem preço de tabela, e entram na contagem com custo zero.

As dez sessões mais caras somam 41,3% do custo. As cem mais caras, 85,3%. As duas primeiras são do mesmo dia, 11 de dezembro: US$ 343 e US$ 327, cada uma com cerca de 4.000 mensagens.

Nas 235 sessões em que o Opus dominou o custo, o número de mensagens explica 92% da variação do custo, em escala logarítmica. No Haiku, explica 61%. Entre as 1.324 sessões com custo, saber o modelo explica 71%, e o número de mensagens, 47%. E a mensagem encarece com a sessão: numa sessão Opus de 31 a 100 mensagens, a mensagem mediana custa 4 centavos; acima de 1.000 mensagens, 8 centavos, porque o contexto relido sobe de 68 mil para 145 mil tokens.

E as dez mais caras se parecem entre si. Todas rodaram em Opus. Todas têm cache acima de 97%, então o prefixo não estava quebrando. A saída fica entre 0,4% e 0,6% da entrada, então o modelo não estava escrevendo demais. O que cresce é a entrada por mensagem: cerca de 176 mil tokens relidos a cada chamada nas duas maiores. Com Opus 5.5 a US$ 0,20 por milhão de tokens lidos do cache, isso dá cerca de 3,5 centavos por mensagem só para reler o contexto, antes de qualquer trabalho novo.

Separando por componente: leitura de cache é 96% dos tokens e 41% do custo. Escrita de cache é 3,5% dos tokens e 40% do custo. A saída fica com 19%.

## O que eu já tinha feito, e quanto rendeu

Em outubro passei a execução de tarefas para Haiku 5.5. O preço por token dele é 10% do Haiku 4.5. Como o tokenizador novo gera cerca de 30% mais tokens para o mesmo texto, segundo o guia de migração, o custo efetivo fica perto de 13% do Haiku 4.5. No meu teste com 22 tarefas curtas saiu ainda menos, cerca de 6% do custo por tarefa, porque o Haiku 4.5 não usava cache e escrevia mais. Foi uma boa decisão por tarefa.

Na conta total, Haiku 5.5 aparece com 0,6% do custo. Opus 5.5 aparece com 60%, e a família Opus inteira com cerca de 82%. Minha leitura é que o roteamento barateou a parte que já era barata. A parte cara é a sessão principal, longa, que relê tudo a cada turno.

## Onde o roteamento ajuda e onde atrapalha

No Copilot Fusion, a GitHub diz que trocar de modelo no meio da sessão re-cobra o histórico inteiro. Por isso o sistema prefere manter o modelo raiz. Num experimento, isso baixou as trocas de 52% para 37% dos turnos. Um roteador que escolhe modelo a cada turno precisa de uma regra para não rotear, porque, segundo a GitHub, o contexto acumulado pode valer mais que a diferença de preço entre modelos.

A Spotify chega ao mesmo lugar pelo outro lado. O ganho dela vem de tirar leitura volumosa da janela do modelo caro.

## O que fazer com isso

O remédio que meus dados apontam é chato: limpar o contexto entre tarefas sem relação e quebrar o trabalho longo em sessões curtas que passam um resumo adiante. Desconfio que ele não aparece como recomendação nos cinco textos que li porque não tem produto para vender.

O remédio tem custo. Sessão curta perde contexto. Reconstruir contexto também custa token e atenção. Uma sessão de 4.000 mensagens existe porque em algum momento continuar pareceu mais barato que recomeçar.

## O que ainda não sei

Não sei em que número de mensagens recomeçar passa a ser mais barato que continuar; o custo por mensagem é menor entre 31 e 100 mensagens, mas são medianas de tarefas diferentes, então isso é indício, não ponto de corte. Também não confirmei se o uso dos subagentes entra inteiro no registro de fim de sessão. Se não entra, a fatia do Haiku está subestimada.
