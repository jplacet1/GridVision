# Inconsistências entre os documentos do Drive

Levantamento feito em 03/10/2026 comparando os 10 documentos em [fontes/](fontes/). Nada aqui é decisão oficial: cada item precisa ser resolvido pelo grupo e, depois, registrado em [contexto.md](contexto.md).

## Situação dos itens (atualizado em 20/11/2026)

| # | Item | Situação | Onde ficou registrado |
|---|---|---|---|
| 1 | Pivô do problema | Resolvido: vale o SR1 | contexto.md, Decisões |
| 2 | Teste de 19/09 | Resolvido em 05/10/2026: é o baseline PaddleOCR de 02/10 | contexto.md, Decisões |
| 3 | Meta de automação | Resolvido: 50% é piso, validado pela Neoenergia. Demais metas provisórias | contexto.md, Decisões |
| 4 | Rotulagem e tabela de evidência | Resolvido por substituição: pertenciam ao desenho antigo. Piloto de anotação de caixas é o próximo passo do SR1 | contexto.md |
| 5 | Volume e gatilho | Resolvido em 17/10/2026 pelo grupo: 70 mil leituras por mês chegam aos analistas; foto em toda visita. Não validado por escrito com a Neoenergia | contexto.md, Projeto |
| 6 | O "92%" | Resolvido em 03/10/2026 contra a base: vale a definição da Ideação (92,0%); a do slide de 29/08 está errada (4,9%) | contexto.md, Dados |
| 7 | Formato e tamanho da base | Resolvido em 03/10/2026: CSVs com `;` e dicionário xlsx, todos os números do SR1 batem | contexto.md, Dados |
| 8 | Classes de I2 contra detector | Resolvido pelo item 1: I2 descartada. Arquitetura final em aberto até o SR2 | contexto.md |
| 9 | Datas de entregáveis | Resolvido: vale o cronograma do Drive | contexto.md, Marcos |
| 10 | Nome do João Pedro | Resolvido | contexto.md, Grupo |
| 11 | Identificação da disciplina | Resolvido | contexto.md, Projeto |
| 12 | Descrição do problema | Resolvido pelo item 1 | contexto.md, Projeto |
| 13 | Perguntas ao cliente D1 a D5 | D1 a D5 resolvidos em 17/10/2026. Seguem abertas as perguntas da BU (tempo médio, tipos de medidor, precisão aceitável) | contexto.md, Projeto; Pendências |
| 14 | Ordem das verificações | Resolvido pelo item 1 (ordem do desenho antigo não vale) | fontes/README.md |
| 15 | Arquivos duplicados | Resolvido em 24/10/2026: cópias apagadas | proximo-passo.md, item 6 |
| 16 | Notion desatualizado desde 30/08 (status, fases após o SR1, tarefas) | Resolvido em 03/10/2026. Sobram 2 divergências pequenas | fontes/notion.md |
| 16b | Meta de 50% acima do teto de legibilidade (seção 16 abaixo) | Resolvido: negar a foto ilegível com certeza alta conta como resolvida (23/10/2026) e o Confere exige leitura e número (24/10/2026). A revisão cega de 11/11 mostrou que parte das negadas tem salvação; o novo limiar é o item 12h | contexto.md, 24/10 e 11/11 |

Os itens abaixo continuam descritos como foram encontrados. Leia junto com a tabela acima.

Siglas das fontes: BU (business-understanding), DU (data-understanding), IDE (ideacao), MAT (matriz-impacto-esforco), DEF (definicao-da-solucao), S29 (slides-29-08), KO (kickoff), SR1 (sr1), CRO (cronograma).

## Críticas (mudam o escopo do projeto)

### 1. O problema mudou entre o Kickoff e o SR1

- IDE, MAT, DEF, S29 e KO: o produto verifica se a foto combina com a **nota de ocorrência** (classificar o conteúdo com CNN, I2, e comparar com tabela de evidência, I3). O veredito é aprovada, reprovada ou revisar.
- SR1: o produto **lê o número do medidor e a leitura** da foto (detector de medidor, ID e visor, mais reconhecedor de caracteres). A nota de ocorrência "não vem junto" na operação. A saída é leitura, confere ou diverge, ou revisão.
- BU (18/08) já descrevia o problema como identificar informações nas imagens, mais próximo do SR1 do que do Kickoff.
- O site (a vitrine do projeto) fala em "automatizar parte do processo de leitura" e em reduzir o trabalho manual dos analistas. Isso também está alinhado ao SR1 e à BU, não ao desenho de veredito por nota. Só o Kickoff, a Ideação, a Matriz e a Definição seguem o desenho antigo.
- O SR1 assume o pivô sem dizer o que acontece com I2, I3, a tabela de evidência e a tela do auditor.

Decidir: o que sobrevive do desenho antigo (I1, I6, I7, I8)? I2 e I3 foram abandonadas? O `contexto.md` hoje descreve o problema no formato antigo (Aprovado, Reprovado, Revisão manual).

### 2. I4 (ler dígitos) passou de "fora do MVP" a centro do projeto

- MAT, DEF e S29: I4 é esticada, esforço 5, só entra se o teste de 19/09 em 100 recortes der certo. S29 afirma que a resolução "inviabiliza" o OCR.
- SR1: leitura é o objetivo principal.
- Não há resultado do teste de 19/09 em nenhum documento. O único dado é o baseline de 02/10 (PaddleOCR na foto inteira: 42% no ID, 20% no display), que não é o mesmo teste (não usa recortes do visor).

### 3. Meta de automação: 40% ou 50%

- DEF: pelo menos 40% do lote resolvido sem auditor.
- S29: pelo menos 50%.
- As outras metas (revocação 0,85, precisão 0,70, 10 minutos para 3.500 fotos) coincidem. No SR1, essas metas não aparecem, e as métricas passam a ser localização, acerto exato e segurança.
- BU diz que os valores quantitativos "ainda deverão ser definidos" com a Neoenergia. Nenhum documento diz que o cliente validou as metas.

### 4. Cronograma de rotulagem não bate com a realidade do SR1

- DEF: tabela de evidência em 05/09 e 900 a 1.200 fotos rotuladas em 26/09; rotulagem começa na semana de 30/08.
- SR1 (02/10): "nenhuma caixa ou texto anotado" e o piloto de anotação ainda é próximo passo.
- A tabela de evidência de 05/09 não é mencionada em nenhum documento posterior. KO ainda lista "validar com a Neoenergia o critério de foto por nota" como próximo passo.
- MAT: "I6 e I1 até o Kickoff". Não há registro de entrega.

## Importantes (números e fatos)

### 5. Volume e gatilho do processo

- Site (home): 50 mil a 70 mil **leituras** por mês, a maioria manual, equipe de seis. BU fala em 70 mil **imagens**. Faixa e unidade diferem.
- BU: cerca de 70 mil imagens por mês, seis funcionários, fotos geradas quando a leitura está fora da faixa esperada (revisita).
- IDE e KO: todo cliente é visitado todo mês e **toda leitura** gera foto.
- DEF e MAT: lote diário de 3.500 fotos. A base tem 12.340 fotos em 4 dias (cerca de 3.085 por dia).
- DEF diz que hoje só parte das fotos é conferida (suposição S1, ainda aberta). S29 diz auditoria 100% manual "inviável". BU diz que as 70 mil são analisadas por seis pessoas.

Decidir: 70 mil é o total de fotos ou só as de revisita? A auditoria é por amostragem?

### 6. Interpretação do "92%" (suposição S2)

- IDE: "92% dos registros **cuja nota não exige foto** têm foto assim mesmo".
- S29: "92% das **fotos anexadas** referiam-se a notas que não exigiam foto".
- São denominadores diferentes e dão leituras opostas sobre o critério de foto. Conferir no CSV qual é o correto.

### 7. Formato e tamanho da base

- DU: planilhas .xlsx, cerca de 12 mil imagens, 4 pastas de cerca de 3.000, uma planilha por pasta.
- SR1: CSVs (com o problema do texto "NA"), 13.669 registros, 12.340 fotos, 4 lotes com datas (20, 21 e 22/05 e 03/07/2026).
- DU não traz os números exatos nem as datas. DU lista a coluna "Posicao do medidor lida"; DEF e SR1 falam em "leitura". Confirmar se são a mesma coisa.
- DU está incompleto (coluna de imagens com `___`) e não registra EDA, nem os achados do SR1.

### 8. Metas de I2 e classes da rede

- DEF: 4 classes (medidor, fachada ou portão, caixa fechada, outro) e F1 macro.
- SR1: detector de 3 regiões (medidor, ID, visor). Métricas são localização e acerto exato.
- Os dois desenhos não se somam sem uma decisão explícita.

### 9. Datas de entregáveis (DEF) contra o cronograma (CRO)

- DEF: modelo em 24/10, pipeline em 14/11, app em 21/11, relatório em 28/11.
- CRO: Data Preparation de 13/09 a 19/09 e baseline até 02/10 (sem rotulagem prevista). Modeling até 13/11, Deployment de 21/11 a 27/11.
- Faltam no CRO a rotulagem e o teste de OCR de 19/09 que DEF e MAT prometem.
- MAT: I5 (foto repetida) "depois do SR1". O SR1 não cita I5.

## Menores

### 10. Nome do integrante

"João Pedro Lacet" (S29), "João Pedro Lins" (KO, SR1), "João Pedro Lins Lacet Dias" (IDE, MAT, DEF). Definir a forma de uso nas apresentações.

### 11. Nome e identificação do grupo e da disciplina

`contexto.md` diz "Grupo 4" e "Projeto 4 (Dados)". Os documentos usam "Grupo G4", disciplina BD023, turma BD20262_4A, docente Erick Simões de Matos. O `contexto.md` não registra código, turma nem docente.

### 12. Problema descrito no `contexto.md`

Resultado "Aprovado, Reprovado ou Revisão manual, com motivo" segue DEF e KO. O SR1 usa "confere, diverge ou revisão". Depende do item 1.

### 13. Perguntas do cliente ainda sem resposta (D1 a D5, BU)

D1 a D5 esclarecidos em 17/10/2026 (ver `contexto.md`, seção Projeto). Seguem em aberto as perguntas da BU: em aberto o tempo médio atual, tipos de medidores mais frequentes, precisão aceitável e o que fica sempre humano. SR1 repete "qual taxa de acerto o cliente aceita".

### 14. Detalhes de ordem das verificações

DEF diz que "foto reprovada na verificação 1 não chega à rede neural", mas a ordem lista I6 (CSV) primeiro. S29 lista I5 no fluxo do MVP, apesar de I5 estar fora do MVP.

### 15. Arquivos duplicados no Drive

A pasta Apresentações tem "Copy of GridVision SR1.pdf" e "Copy of GridVision_Kickoff.pdf" (mesmos tamanhos dos originais). O Kickoff tem título interno "v2". O SR1 tem título interno "Recriação de slides GridVision". Convém definir qual é a versão oficial.

## Pontos que batem entre os documentos

- 31,8% abaixo do limiar de nitidez, amostra de 1.200 (IDE, S29, SR1).
- 296 registros com nota que exige foto e sem foto (IDE, MAT, S29, SR1).
- 12.340 fotos, sem EXIF (IDE, S29, SR1). 360x480 (MAT, S29, SR1).
- 61 notas no dicionário e 19 com exemplos, ou seja, 42 sem (IDE, DEF). Dois terços dos registros sem ocorrência (DEF) batem com as 9.109 notas nulas em 13.669 registros (SR1).
- Marcos 12/09, 03/10 e 05/12 (CRO, `contexto.md`). Links do Site, Notion e Drive (Links Úteis, `contexto.md`).
- Metas de revocação 0,85, precisão 0,70 e 10 minutos para 3.500 fotos (DEF, S29).

## 16. Meta acima do teto de legibilidade (18/10/2026)

A meta é resolver 50% das leituras sem analista, com erro zero. Medido em 200 fotos aleatórias de validação e teste: só 46% permitem ler leitura e número do medidor, e 56% só a leitura. Mesmo um modelo perfeito não chega a 50% se precisar das duas coisas. Ver `contexto.md`, 17 e 18/10.

## Pendências

| Item | O que falta | Responsável sugerido |
|---|---|---|
| 13 | Perguntas da BU (tempo médio de análise, tipos de medidor mais frequentes, precisão aceitável, o que fica sempre humano). D1 a D5, volume e gatilho da foto foram esclarecidos pelo grupo em 17/10/2026 | Grupo, com a Neoenergia |
| Metas | Definir valor-alvo para localização, acerto exato da leitura e segurança, e validar com a Neoenergia (item 11 da checklist) | Grupo, antes do SR2 |
| 17 | Termo "ACR" nas notas do atendimento de 17/10 (condição para a disciplina ser considerada entregue). Provável erro de fala ou transcrição | Grupo, confirmar com o professor |
| 18 | Códigos de função de consumo do display além do 03 e do 103 (103 confirmado pelo grupo em 20/11/2026; analógicos não têm função) | Grupo |
| Notion só | Dois itens do Kanban do Notion não estão na checklist: "Escolher a métrica oficial do número do medidor (38% igual ou 42% contido)" e "Investigar fotos sem registro no CSV (sufixo _001 a _008)". Decidir se entram e com que prioridade (20/11/2026). O Kanban também marcava o valor-alvo das métricas como concluído; voltou a não iniciado em 20/11, porque o item 11 segue a fazer | João Pedro |
