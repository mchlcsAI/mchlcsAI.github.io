---
date: "2026-12-29"
description: "Auditei meus cinco artigos sobre harness, contexto e custo. O medidor contava em dobro, a forma das conclusões resistiu e a pergunta que eu fazia mudou."
tags: ["agentes", "harness", "custo", "verificacao"]
slug: "o-medidor-tambem-precisava-de-teste"
title: "O medidor também precisava de teste"
draft: false
summary: "Auditei meus cinco artigos sobre harness, contexto e custo. O medidor contava em dobro, a forma das conclusões resistiu e a pergunta que eu fazia mudou."
cover:
  image: "/og/o-medidor-tambem-precisava-de-teste.png"
  alt: "O medidor também precisava de teste"
  relative: false
  hiddenInList: true
  hiddenInSingle: true
ShowToc: true
TocOpen: false
---
# O medidor também precisava de teste

Meu medidor de custo contava em dobro, e mesmo assim a forma das conclusões da minha série resistiu. Os dólares de [Dez sessões, 41% do custo](/posts/dez-sessoes-41-por-cento-da-conta/) não resistiram. Publiquei US$ 5.022,90. Nas 1.154 sessões que ainda têm transcript, US$ 4.978 dessa conta viram US$ 2.374 em requisições únicas.

O erro estava no hook de telemetria, o script que grava o uso ao fim de cada sessão. Ele somava o mesmo uso uma vez por linha do log. Também contava de novo o que um fork, uma sessão copiada de outra, herda da origem.

Auditei os cinco artigos que escrevi entre agosto e dezembro sobre harness (o conjunto de programas e regras em volta do modelo), contexto e custo. Um agente de código rodou a auditoria sobre os dados do meu vault, seguindo um roteiro meu. O teste que achou o erro principal foi acrescentado por ele.

## O caminho até aqui

Em 13 de agosto, em [CLAUDE.md é firmware](/posts/claude-md-e-firmware/), minha tese era que instrução sempre carregada é imposto. Cortei o arquivo de 6.230 para 4.551 bytes, 27%. Deixei uma dívida escrita no próprio texto: eu não tinha medido tokens.

Em 29 de agosto, em [O imposto de partida](/posts/o-imposto-de-partida/), a pergunta saiu do meu arquivo e foi para o harness inteiro. No harness-efficiency-bench, um benchmark público com o modelo fixo, o que separava os harnesses era o piso: o contexto carregado antes do primeiro turno.

Em 23 de setembro, em [Swapping the model is one line](/posts/swapping-the-model-is-one-line/), veio uma correção que fiz em mim mesmo. O effort é o nível de raciocínio pedido ao modelo. O teste entre níveis que chamei de "qualidade" media resposta certa no formato pedido. O pré-registro protegeu a regra de decisão, não a definição da métrica.

Em 20 de dezembro, em [Dez sessões](/posts/dez-sessoes-41-por-cento-da-conta/), olhei minhas próprias sessões. O que pesava era o contexto relido em conversas longas. Recomendei sessões curtas e admiti não saber se os subagentes entravam na conta.

No mesmo dia, em [A lição amarga poda decisão, não verificação](/posts/a-licao-amarga-poda-decisao/), separei duas coisas: o que diz ao modelo como trabalhar e o que confere o que ele entregou. Sobre os hooks, scripts que rodam fora do modelo e podem barrar uma ação, escrevi que o custo era latência e falso positivo. Não tinha medido nenhum dos dois.

## Dois regimes, não uma contradição

Agosto apontava o piso e dezembro apontava o histórico. Os dois textos medem regimes diferentes.

Chame o piso de F, o crescimento por requisição de g, o preço de leitura do cache de R e o de escrita de W. Uma sessão de n requisições custa:

```
C(n) = F·W + g·W·(n−1) + R·[F·(n−1) + g·(n−1)(n−2)/2] + (W−R)·Σ contexto nas reescritas
```

Contando escrita e reescritas, o histórico passa o piso perto de 38 requisições no Opus (N=162 sessões). No Sonnet são 36 (N=136) e no Haiku, 41 (N=104). O cálculo usa minhas sessões com 10 ou mais requisições, de uma só família de modelo e sem fork.

O benchmark que citei em agosto tem mediana de 6 a 10 turnos e é dominado pelo piso. Minhas sessões caras têm centenas de requisições e são dominadas pelo histórico. O ponto de cruzamento não diz quando vale recomeçar a sessão.

Também conferi o "70 vezes" de agosto. Ele vem do título de uma reportagem do The New Stack, e a fonte primária fala em 40 a 70 vezes. Os dois números que citei, 3.500 e 292 mil tokens, dão 83,4 vezes. O piso que chamei de 40 vezes maior é 37,1 vezes maior.

## O erro estava no instrumento

O Claude Code grava uma linha de log por bloco de conteúdo, e cada linha repete o uso da requisição. Meu hook somava linhas. São 83.264 linhas com uso para 44.715 requisições únicas.

Um transcript sintético mostra o defeito isolado. Ele tem 2 requisições em 3 linhas. O hook devolve 2.050 tokens de escrita, e o certo é 1.050.

O custo registrado pela própria CLI serve de controle externo. Em 1.012 sessões comparáveis, ele soma US$ 2.126,64. A conta por requisição única, com subagentes, dá US$ 2.046,05. Minha conta publicada dava US$ 3.096,23 nas mesmas sessões, sem incluir os subagentes.

A correção muda três coisas:

- Sem subagentes, as dez sessões mais caras somam 38,2% do custo (N=1.154). Publiquei 41,3% sobre 1.404 sessões; na base de 1.154, a conta antiga dava 41,7%.
- As duas sessões de "cerca de 4.000 mensagens" têm 2.199 e 2.074 requisições. A segunda é um fork da primeira e acrescenta US$ 2,77.
- Os subagentes não entravam no registro. São mais US$ 536,49 em 28.754 requisições, dos quais US$ 63,80 em Haiku 5.5.

A concentração do custo em poucas sessões permanece. Leitura de cache fica em 44,1% do custo, escrita em 38,4% e saída em 17,5%.

## Por que 3% dos tokens viram 38% do custo

A escrita de cache é 3,05% dos tokens e 38,4% do custo (N=1.154). No Opus 5.5, gravar no cache de 1 hora custa 40 vezes o preço de ler. Nas dez maiores sessões, 46,5% do custo de escrita é conteúdo novo. Outros 36,1% são reescrita depois de pausa acima de uma hora, e 12% são compactação.

Pausa de 5 a 60 minutos quase não pesa (0,8% do custo de escrita das dez maiores), porque o cache da sessão principal dura uma hora. A pausa é uma aproximação, medida entre blocos de resposta, porque o log não guarda a hora de envio.

Eu não tinha visto essa causa. A pausa longa no meio de uma sessão grande é um custo separado. A recomendação de sessão curta segue plausível, mas não foi testada: falta medir o custo de reconstruir o contexto.

Os números que publiquei, 71% para o modelo e 47% para o número de mensagens, somam 118% porque se sobrepõem. Os dois percentuais são da variância do log do custo. A parte comum é 25% na conta publicada (N=1.324) e 37% na corrigida (N=1.092). "O modelo pesa mais que o comprimento" continua certo, sem valer como causa.

## Onde medi mal

Meus "cerca de 1.558 tokens" do `CLAUDE.md` eram bytes divididos por 4. Um substituto de 6.229 bytes mede 2.718 tokens. A versão de 6.230 bytes nunca foi commitada, e contra o último estado no Git a redução é de 22,6%. Aplicado às 1.154 sessões, o corte valeria de US$ 9,47 a US$ 11,39, entre 0,40% e 0,48% do custo.

Os canários são tarefas de prova que conferem se o comportamento se manteve. Seis acertos em seis são compatíveis com uma regressão de até 45,9% (Clopper-Pearson, 95% bilateral). Para excluir mais de 10% sem nenhuma falha eu precisaria de 29 canários, no critério unilateral de 95%. Os registros brutos das 12 sessões não foram localizados.

No teste de effort, tratei 88 chamadas como independentes. Eram 22 tarefas com 4 repetições que quase sempre concordavam, o equivalente a 25 a 30 observações. Por tarefa, `low` contra `medium` dá p=0,50. A conclusão de que não há diferença detectável fica; o teste que usei sai. E 22 tarefas não bastavam para testar se `low` alcançava ao menos 95% da qualidade de `medium`, a regra que eu tinha pré-registrado.

O envelope marca onde começa e termina o texto não confiável que o modelo lê. Ele remove os caracteres invisíveis que declara, mas outros escapam: 57 de 170 caracteres de formatação, além de seletores de variação e preenchedores. Um texto malicioso pode imitar a marca de fechamento do envelope. Essa imitação não traz o id aleatório da marca verdadeira, e não medi se o modelo a aceitaria mesmo assim.

## Quanto custa a verificação que "não gasta token"

Foram 2.764 bloqueios em 88.037 chamadas de ferramenta, 3,14%, entre 24 de setembro e 29 de dezembro. Por estimativa, somados eles custaram entre US$ 13,17 e US$ 134,89. Numa amostra de 60, 53% eram falso positivo (intervalo de 40% a 66%): o ato acusado não estava no comando. O agente da auditoria fez os rótulos, sem segundo avaliador.

A média esconde dois comportamentos. O bloqueio que compara um tamanho com um limite acertou 14 de 14. O que interpreta texto de shell para barrar leitura em lote errou 17 de 19. São contagens pequenas e valem como indício. Em sessões de Opus com 200 requisições ou mais (407 bloqueios), o custo máximo estimado de um bloqueio tem mediana de US$ 0,07.

Também testei se o texto sempre carregado repete regras que os hooks já barram. A auditoria achou três trechos, 94 tokens. Os corpos das skills, instruções carregadas sob demanda, ficaram fora da análise, assim como 55 das 121 descrições. O peso está em outro lugar: a lista de 121 skills custa 11.812 tokens, 6,9 vezes o `CLAUDE.md`.

No texto sobre a lição amarga citei dois testes numa base de tickets de suporte: um ritual de verificação, medido nos 44 tickets, subiu o custo em cerca de 23%, e um revisor, em cerca de 89%. Os números conferem com a fonte primária, ["Unhobbling agent harnesses"](https://claude.dev/blog/unhobbling-agent-harnesses/) (Lance Martin, claude.dev, 8 de dezembro de 2026), mas o link que usei é de outro texto. O revisor é um modelo separado, não o próprio modelo se conferindo. A fonte diz que o ritual não trouxe ganho de desempenho e que o revisor não melhorou a acurácia. Ela não diz em quantos tickets o revisor rodou, nem informa a acurácia desses dois testes, repetições ou variância.

## Onde mudei de ideia

1. Eu olhava o que está no prompt. Agora olho também o ritmo da conversa: piso decide sessões curtas, e histórico, reescrita e pausa decidem as longas.
2. Eu media e publicava. Nesta auditoria o medidor também levou teste. Atualização de 29/12: o hook e o filtro foram corrigidos depois deste texto; o filtro ainda deixa passar letras parecidas de outros alfabetos e alguns caracteres raros.
3. Eu dizia que um hook só custa contexto no dia em que bloqueia, e não sabia quantas vezes ele bloqueava sem motivo. Na amostra, foi mais da metade.

Mantenho duas regras. A de agosto: atribuir donos em vez de apagar linhas. A de dezembro: só tirar um bloqueio quando outro pega o mesmo erro.

## O que a auditoria não recupera

Para 250 sessões não há mais transcript. Elas somam US$ 44,74 publicados e ficam sem correção. O `CLAUDE.md` original nunca foi commitado, e os registros dos canários não foram localizados.

## Confirmações e correções

| Afirmação publicada | Teste | Situação |
|---|---|---|
| US$ 5.022,90 em 1.404 sessões | Contagem por requisição, N=1.154 | Corrigida: US$ 4.978,06 viram US$ 2.374,19 na mesma base |
| Dez sessões somam 41,3% | N=1.154, sem subagentes | Ajustada: 38,2% |
| Escrita de cache: 3,5% dos tokens, 40% do custo | N=1.154 | Confirmada: 3,05% e 38,4% |
| Modelo 71%, mensagens 47% | Decomposição conjunta | Qualificada: 25% em comum (37% na corrigida) |
| `CLAUDE.md`: cerca de 1.558 tokens | Contagem pela CLI | Corrigida: 2.718 no substituto |
| 6 canários preservaram o comportamento | Clopper-Pearson | Evidência fraca |
| Consumo variou 70 vezes | Conferência da fonte | Qualificada: 40 a 70 vezes |
| Piso 40 vezes maior | 26.000/700 | Ajustada: 37,1 vezes |
| `low` e `medium` sem diferença | Teste pareado por tarefa | Confirmada, com outro teste |
| Envelope remove invisíveis | Casos plantados | Parcial |
| Custo do hook é latência e falso positivo | Log e amostra de 60 | Parcial: falso positivo alto, latência não medida, há custo em tokens |
| 23%, 89%, 44 tickets | Fonte primária | Números certos, link errado |

## Scripts e amostras

| Scripts | N |
|---|---|
| `extrair.py`, `t0_dedup.py`, `t0_cli.py`, `t_negativos.py` | 1.154 sessões com transcript; 1.012 comparáveis; 2 requisições sintéticas no teste negativo |
| `t1_escrita.py`, `t1_r2.py` | 10 maiores, 220 Opus, 1.077 com requisição própria; 1.324 publicadas e 1.092 corrigidas na regressão |
| `t2_tokens.py`, `t2_economia.py` | 4 versões do arquivo; 41.763 requisições |
| `t3_regimes.py` | 162 Opus, 136 Sonnet, 104 Haiku |
| `t4_effort.py` | 22 tarefas × 4 repetições × 3 níveis |
| `t5_unicode.py` | 170 caracteres de formatação |
| `t6_extrair.py`, `t6_hooks.py`, `t6_skills.py` | 88.037 chamadas; 2.764 bloqueios; 121 skills |

## O que ainda não sei

Não sei em que ponto recomeçar a sessão fica mais barato que continuar, nem se o agente encontra sozinho um procedimento que saiu do `CLAUDE.md`. Também não sei se um fechamento forjado engana o modelo, nem se um segundo avaliador daria a mesma taxa de falso positivo.
