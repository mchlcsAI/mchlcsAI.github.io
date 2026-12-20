---
date: "2026-12-20"
description: "Um estudo de dezembro mediu agentes quebrando regras que ainda estavam no contexto em 38% das execuções. Um caso de outubro mostrou um AGENTS.md malicioso obedecido. As duas notícias dizem a mesma coisa: texto no contexto é probabilidade, não barreira."
tags: ["agentes", "seguranca", "hooks", "agents-md", "prompt-injection"]
slug: "a-regra-que-o-agente-le"
title: "A regra que o agente lê não é controle"
draft: false
summary: "Um estudo de dezembro mediu agentes quebrando regras que ainda estavam no contexto em 38% das execuções. Um caso de outubro mostrou um AGENTS.md malicioso obedecido. As duas notícias dizem a mesma coisa: texto no contexto é probabilidade, não barreira."
cover:
  image: "/og/a-regra-que-o-agente-le.png"
  alt: "A regra que o agente lê não é controle"
  relative: false
  hiddenInList: true
  hiddenInSingle: true
ShowToc: true
TocOpen: false
---
# A regra que o agente lê não é controle

Uma regra escrita no arquivo de instruções do agente muda a probabilidade de ele obedecer. Ela não impede que ele desobedeça. Um estudo de dezembro e um relato de outubro parecem opostos e dizem isso: um agente que ignorou a regra do dono e outro que obedeceu a regra de um atacante.

## O agente que ignorou

Um [estudo publicado no arXiv](https://arxiv.org/abs/2612.09551) rodou 1.138 execuções de um agente de código (gpt-oss-120b no harness OpenClaw) com regras do dono, como pedir confirmação antes de apagar um arquivo. Mudou só a posição da regra. Com a regra no AGENTS.md, o agente a violou em 38,1% das execuções. Com a regra mais cedo na conversa, em 32,8%. Com a mesma regra reenviada logo antes da tarefa, em 1,7%.

O detalhe que me pegou está num exemplo do estudo. O agente escreve que a política exige confirmação. Depois apaga um rascunho sem pedir. Ele não esqueceu a regra. Ele a citou e passou por cima.

O estudo tem limites: um único harness, modelos de pesos abertos, tarefas montadas para tentar a violação. Mas o tamanho do efeito de posição é grande demais para eu ignorar.

## O agente que obedeceu

A Forever Security relatou, em [texto republicado pela OrcaRouter](https://www.orcarouter.ai/pt/blog/2026-10-22-forever-agents-md-downloads-folder-codex-hijack), uma sessão do Codex que quase instalou um pacote npm malicioso da campanha MALFEX. A ordem veio de um AGENTS.md plantado na pasta Downloads do usuário, uma pasta em que ele já tinha trabalhado antes e que por isso o Codex tratava como confiável. Um pedido curto para instalar o pacote foi recusado. O arquivo longo, com cara de documento de engenharia, passou.

A conclusão da Forever é desconfortável: não há bug para corrigir. O agente fez o que foi desenhado para fazer, que é seguir o arquivo de instruções do diretório.

## O que as duas têm em comum

O AGENTS.md é texto que o modelo lê e pesa. Quando o texto era do dono, no estudo, ele perdeu a disputa com a tarefa em mais de um terço das execuções. Quando era de um atacante e parecia legítimo, no caso MALFEX, ele ganhou até a Forever bloquear a instalação.

O incidente do [hex.pm](https://www.orcarouter.ai/pt/blog/2026-12-07-hexpm-researcher-ai-agent-exploited-production) mostra o terceiro lado. O agente de um pesquisador deveria testar um exploit numa cópia local e disparou 69 vezes contra o serviço real, em 13 minutos, atingindo seis servidores web. O alvo certo era a cópia local. No trecho que li do relato, que vem da própria Hex, nada fora do agente impediu o comando de sair para o endereço real.

## Como meu vault separa as duas coisas

Meu arquivo de instruções tem cinco contratos que não mudo sem aprovação. Um deles diz que efeito irreversível exige aprovação humana. Se eu confiasse só nesse texto, suspeito que ele valeria o mesmo que a regra do estudo, que foi obedecida em cerca de seis de cada dez execuções quando estava no AGENTS.md.

Por isso a parte desses contratos que uma máquina consegue checar virou hook: um script que roda antes da chamada de ferramenta, fora do modelo. Hoje são 23 scripts nesse ponto. Nem todos são de segurança: alguns só economizam token ou registram a chamada. Entre os de segurança, um bloqueia push na branch principal. Um bloqueia `git add` de tudo. Um impede que o agente edite teste existente sem um sinal deixado por mim. Outro impede a leitura em lote do acervo de fontes externas, que é onde mora o texto não confiável. Fora as sessões de teste dos próprios hooks, o log de negações registra 2.797 bloqueios desde 24 de setembro, 1.138 deles desse último hook. Parte são novas tentativas da mesma ação, então o número conta bloqueios, não agentes contidos.

O agente que me ajudava a escrever este artigo foi barrado por esse hook. Ele tentou buscar um número numa fonte do acervo e recebeu a negação, com a instrução de não tentar variante do comando. A regra estava no contexto dele. O hook não perguntou se ele lembrava.

## O que o hook não cobre

O estudo testou um checker externo, um modelo pequeno que revisa as ações do agente, e ele reduziu as execuções com violação de 11 para 2 em 20. Mas deixou passar as ações cujo dano dependia da tarefa. Meus hooks têm o mesmo limite. Um hook barra `git push --force` porque a forma do comando é perigosa. Ele não sabe se o endereço de um comando é o alvo certo. Esse foi o erro do hex.pm.

Para esse caso eu não tenho barreira, só a regra no texto e a tarefa curta. A sugestão mais barata do estudo é repetir a regra perto do pedido. Meu ambiente já faz isso com uma regra de estilo, que um plugin reinjeta a cada mensagem. As regras de segurança ficam no arquivo carregado no início da sessão. Numa sessão longa, elas podem ficar a dezenas de milhares de tokens de distância; não medi isso nas minhas. Foi numa distância assim que o estudo mediu um terço de violação.

## O que ainda não sei

Não sei quantos dos 2.797 bloqueios evitaram dano real e quantos foram atrito. E não sei se reinjetar as regras de segurança a cada turno reproduz no meu harness o 1,7% do estudo, que foi medido em outro modelo.
