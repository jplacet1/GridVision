# Orientações para o SR2 (05/12/2026)

Fonte: mensagem do professor Erick Simões ao grupo, recebida em 03/12/2026. Cópia fiel do conteúdo, reorganizada em seções. Substitui o formato do SR2 dito no atendimento de 28/11 (ver [../contexto.md](../contexto.md)): o tempo agora é **10 minutos, não 8**.

## Objetivo

O SR2 é o momento de mostrar o que o grupo construiu. No SR1 a pergunta era "vocês sabem para onde estão indo?". Agora é "o que vocês entregaram e como isso resolve o problema?".

A apresentação tem dois objetivos ao mesmo tempo:

- **Pitch de venda:** convencer o cliente (a Neoenergia, que estará presente) de que a solução resolve um problema real e gera valor.
- **Pitch técnico:** mostrar aos avaliadores que o grupo tem competência técnica e que as decisões foram bem fundamentadas.

Falem sobre o que foi feito. Mostrem as funcionalidades mais importantes e deixem claro como o problema é resolvido.

## Logística

- Sábado, 05/12/2026, início às 9h para todos os grupos.
- Ordem de apresentação sorteada na hora ("no susto").
- **10 minutos** de apresentação, sem margem. Ao fim dos 10 minutos não há tempo nem para encerrar a fala: o professor muta o microfone de quem estiver falando e, se a pessoa insistir, remove da chamada.
- Tenham plano B. Se alguém cair ou esquecer a fala, segue o baile. O tempo não é pausado.
- Todos os integrantes ficam com a câmera aberta durante a apresentação. Nem todos precisam falar; o grupo decide.
- Depois dos 10 minutos: feedback geral, perguntas e discussão técnica, inclusive com o cliente. As perguntas podem ser dirigidas a qualquer integrante.

## Como montar a apresentação (a pizza)

Pizza grande de 8 fatias, massa rica, da Pizzaria Atlântico:

| Parte | Tamanho | Conteúdo |
|---|---|---|
| Problema | Uma azeitona | Já é conhecido pela turma, avaliadores e cliente. Não gastar tempo. No máximo, dizer qual parte do problema o grupo escolheu atacar. |
| Solução | Meia pizza | O que foi construído, o que faz e por que importa para a Neoenergia. Funcionalidades principais, fluxo de uso e impacto esperado. Aqui se vende. |
| Técnico | Meia pizza | Como foi construído: dados, modelos, experimentos, métricas, arquitetura, pipeline, deployment, decisões e trade-offs. Aqui se prova que sabe o que fez. |

A estrutura é "altamente hackeável". Quem quiser fazer diferente pode ("me surpreendam de novo!").

## Demonstração

- Demo ao vivo é bem-vinda, mas o grupo assume o risco (internet, servidor, modelo lento, login expirado). O tempo perdido com problema técnico sai dos 10 minutos.
- Sem demo ao vivo, não economizar em prints, GIFs e vídeos curtos do sistema em uso. O cliente precisa ver a solução funcionando, de um jeito ou de outro.

## Slides e Google Site

- Número de página em **todos** os slides (facilita as perguntas depois).
- Os slides ilustram a fala; não são a apresentação. O destaque é a fala.
- Google Site atualizado com as informações importantes e os links relevantes: repositório, aplicação, dashboards, documentação, vídeos de demonstração. O cliente e os avaliadores técnicos vão consultar depois, então o material precisa ser compreensível sem a fala.
- Se precisar, usar slides de apêndice depois do encerramento.

## Critérios de avaliação do pitch

1. **Clareza e estrutura.** Linha de raciocínio clara, da solução ao como foi construída. Sequência possível: recorte do problema → solução → demonstração → como funciona → resultados → limitações e próximos passos.
2. **Proposta de valor.** O cliente entende o que a solução faz, para quem serve e qual ganho traz para a operação.
3. **Domínio do projeto.** O grupo conhece o projeto inteiro e explica as principais decisões. Nem todos precisam do mesmo nível em tudo, mas deve haver compreensão compartilhada do todo.
4. **Capacidade de síntese.** Escolher o que mostrar em 10 minutos. Não é um relatório do semestre: é o que melhor demonstra valor e qualidade.
5. **Argumentação e justificativa.** Mais importante que "o que fizemos?" é "por que fizemos dessa forma?".
6. **Respostas aos questionamentos.** Discutir tecnicamente, explicar decisões, reconhecer limitações e responder com fundamento, tanto à banca quanto ao cliente.

## Critérios técnicos de avaliação

No SR1 a avaliação se concentrou nas primeiras etapas do CRISP-DM. Agora entra o ciclo completo.

1. **Do problema aos dados.** Continua clara a relação problema → necessidade → dados → abordagem técnica. Se o grupo voltou a etapas anteriores e mudou decisões desde o SR1, contar o que aprendeu e o que mudou.
2. **Modelagem.** Abordagens testadas (Machine Learning, Deep Learning, Visão Computacional), qual foi o baseline, o que funcionou, o que não funcionou e por que a abordagem final foi escolhida.
3. **Avaliação.** Métricas usadas e por que fazem sentido para o problema e para o cliente. Comparar com o baseline. Principalmente: o resultado é bom o suficiente para o uso que o cliente vai fazer dele?
4. **Deployment e MLOps.** Como a solução chega a quem vai usar: arquitetura, pipeline, versionamento de dados e modelos, reprodutibilidade, monitoramento, ou o que fizer sentido para a solução.
5. **Fundamentação das decisões.** Embasamento em literatura, documentação, experimentação, análise dos dados ou características do problema. Separar o que já se sabe, o que se está assumindo e o que ainda precisaria ser investigado.
6. **Limitações e próximos passos.** Reconhecer limitações, riscos e vieses, e dizer o que seria feito com mais tempo. É sinal de maturidade, não de fraqueza.
7. **Integração entre as disciplinas.** O projeto deve parecer uma única solução, não entregas separadas. Será observado como Deep Learning, Visão Computacional, MLOps e as demais disciplinas aparecem integradas no produto final.

## A lista do SR1

No SR1 o professor disse que não esperava modelo final, métricas finais, solução implementada, deployment, pipeline de MLOps, monitoramento nem todas as etapas do CRISP-DM concluídas, e pediu para guardar esses pontos para o SR2. No SR2, todos eles são esperados.

## Pergunta-guia

Ao fim da apresentação, duas pessoas devem conseguir responder "sim":

- **O cliente:** "Eu usaria essa solução?"
- **A banca:** "Este grupo tem competência técnica para ter construído isso e para sustentar as decisões que tomou?"

## Checklist de preparação

Derivada dos itens acima.

- [ ] Roteiro cabe em 10 minutos, cronometrado em ensaio (sem contar com margem).
- [ ] Problema em no máximo uma frase: qual parte o grupo atacou.
- [ ] Metade do tempo na solução (funcionalidades, fluxo de uso, impacto) e metade no técnico.
- [ ] Demo ao vivo com plano B pronto, ou prints, GIFs e vídeos curtos escolhidos antes.
- [ ] Número de página em todos os slides; apêndice depois do encerramento.
- [ ] Plano B se alguém cair: quem cobre a fala de quem.
- [ ] Câmeras de todos abertas.
- [ ] Baseline, métricas e comparação com o baseline; resposta para "é bom o suficiente para o cliente?".
- [ ] O que mudou desde o SR1 e por quê.
- [ ] Deployment e MLOps: arquitetura, pipeline, versionamento, reprodutibilidade, monitoramento.
- [ ] Integração com Deep Learning, Visão Computacional e MLOps visível como uma solução só.
- [ ] Limitações, riscos, vieses e próximos passos.
- [ ] Todos preparados para perguntas sobre qualquer parte do projeto.
- [ ] Google Site atualizado com repositório, aplicação, documentação e vídeos.
