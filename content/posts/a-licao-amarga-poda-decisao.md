---
date: "2026-12-20"
description: "Os harnesses mínimos de dezembro mostram que dá para apagar quase tudo que decide pelo modelo. Eles não mostram que dá para apagar o que confere o modelo, e a cobertura que li não separa as duas coisas."
tags: ["agentes", "harness", "verificacao", "custo", "hooks"]
slug: "a-licao-amarga-poda-decisao"
title: "A lição amarga poda decisão, não verificação"
draft: false
summary: "Os harnesses mínimos de dezembro mostram que dá para apagar quase tudo que decide pelo modelo. Eles não mostram que dá para apagar o que confere o modelo, e a cobertura que li não separa as duas coisas."
cover:
  image: "/og/a-licao-amarga-poda-decisao.png"
  alt: "A lição amarga poda decisão, não verificação"
  relative: false
  hiddenInList: true
  hiddenInSingle: true
ShowToc: true
TocOpen: false
---
# A lição amarga poda decisão, não verificação

Os harnesses mínimos que apareceram em dezembro mostram que dá para apagar quase tudo que decide pelo modelo. Eles não mostram que dá para apagar o que confere o modelo. A cobertura que li sobre esses resultados mede score e custo, mas não separa as duas coisas. Suspeito que muita gente vai cortar a parte errada por causa disso.

Meu vault roda um harness pesado: seis agentes, 70 skills, 23 hooks que rodam antes das chamadas de ferramenta. Se a tese do harness mínimo vale inteira, eu sou o anti-padrão.

## O que os resultados dizem

O [Freehand](https://arxiv.org/abs/2612.02442) é um harness com um shell, memória própria e um medidor de orçamento. O resto fica com o modelo. Segundo o resumo do paper, ele supera o harness de fábrica de cada modelo (Codex, Claude Code e Gemini CLI) nas 11 configurações com modelos de fronteira, com 5,1 pontos a mais em média e 45% menos custo. O paper traz uma ressalva: com modelos de nível inferior, os harnesses de fábrica voltam a vencer.

Philipp Schmid contou [numa palestra](https://www.youtube.com/watch?v=AnUH-wLTizU) uma versão caseira do mesmo resultado. Um agente com uma única ferramenta, bash, empatou em score com versões de muitas ferramentas e custou cerca de metade por tarefa. Ele mesmo avisa que rodou cada tarefa uma vez só, então o empate pode ser ruído.

E um [relato do The New Stack](https://thenewstack.io/bash-only-agent-harness/) atribui à Anthropic um teste com padrões ruins plantados num harness de suporte de 44 tickets. Um ritual de verificação subiu o custo por ticket em cerca de 23%. Um revisor a cada chamada de ferramenta subiu em cerca de 89%. Não consegui reabrir esse texto para conferir os números; eles vêm do meu resumo da fonte. O mesmo relato recomenda rodar avaliação antes e depois de cada corte, e isso é verificação fora do modelo.

## O que cada um deles corta

Olhe a lista do que o Freehand remove: prompts de workflow, suíte de ferramentas dedicadas, timeouts fixos, compactação por limite. Num run do Terminal-Bench 4, um timeout fixo de 30 segundos gerou 334 chamadas de polling. Tudo isso é decisão sobre como fazer o trabalho, tomada antes de o modelo ver a tarefa. Nada disso confere se o trabalho saiu certo.

A lista da Anthropic é diferente. O ritual de verificação e o revisor a cada chamada são verificação. Mas são verificação feita pelo próprio modelo, dentro do contexto, gastando token a cada passo. O número mede o custo desse ritual. Ele não mede quantos erros o ritual pegou, e num benchmark de brinquedo com 44 tickets pode não haver erro nenhum para pegar.

Um gate que nunca dispara parece custo puro. Isso não prova que ele seja desnecessário, só que o teste não plantou o erro que ele existe para barrar.

## O que eu já cortei

Concordo com metade da tese porque já fiz essa metade. Em agosto o vault tinha 22 agentes despacháveis. Uma decisão registrada em 20 de agosto cortou para quatro, e o resto virou skill ou script. Hoje são seis. Também tirei 27%, em bytes, do arquivo de instrução que carrega em toda sessão. Era procedimento sobre como trabalhar. Esse trecho migrou para os documentos donos de cada assunto e só carrega quando a tarefa pede. Não sei se um modelo melhor dispensaria até isso.

## O que eu não corto, e por quê

Em novembro contei as execuções do meu agente executor em Haiku 5.5: 431 desde outubro. Cinco pararam por falha de capacidade, cerca de 1,2%, e esse número é piso, porque sucesso falso não aparece como parada. As cinco eram de disciplina, não de raciocínio. Uma usou SHA-1 onde o pedido dizia SHA-256. Um teste escreveu no diretório de logs de produção. Outra sobrescreveu um arquivo não versionado.

Suspeito que um modelo mais forte erre menos isso. Não vejo por que erraria zero. E o custo de um erro desses cai fora da tarefa: num log de produção, num arquivo que não volta. O tipo de verificação que barra esse caso é um hook que roda fora do modelo. Ele não entra no prompt. Quando passa em silêncio, não gasta token. Só custa contexto no dia em que bloqueia.

Verificação dentro do contexto, como mandar o modelo conferir o próprio trabalho antes de responder, é decisão sobre como trabalhar. Essa parte a lição amarga pode podar. Verificação fora do contexto, como teste ou hook, não compete com o modelo por atenção nem por token. Ela confere o resultado. Não vejo ganho de capacidade que torne isso dispensável enquanto o erro cair fora da tarefa.

## O custo que sobra

Hook tem custo, só que é outro: latência e falso positivo. Hoje mesmo um hook meu me barrou quando tentei ler em lote um arquivo arquivado para conferir um número deste texto. O bloqueio me mandou para a fonte primária no arXiv, que era o lugar certo. Mas na semana em que um hook bloqueia demais, a tentação é desligá-lo inteiro. Aí a verificação some junto com o atrito.

A regra que sigo: tudo que diz ao modelo como trabalhar é candidato a corte a cada modelo novo. Tudo que confere o que ele entregou só sai se eu provar, com um negativo plantado, que outro gate pega o mesmo erro.

## O que ainda não sei

Nunca rodei meu próprio harness contra uma versão mínima nas mesmas tarefas, então não sei quanto das 70 skills é estrutura que um modelo bom ignoraria. E o Freehand diz que modelos de nível inferior ainda ganham com o harness de fábrica. Meu executor roda num modelo pequeno, então suspeito que parte da estrutura ainda se paga para ele, mas não medi.
