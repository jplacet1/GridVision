# Legibilidade v2: CNN do visor com mais rótulos (28/11/2026)

Pergunta: com mais rótulos, a CNN do recorte do visor ([../legibilidade_cnn/](../legibilidade_cnn/)) deixa negar mais fotos ilegíveis sem passar de 5% de salváveis entre as negadas, e assim levar a cobertura do `lote_demo6` aos 50%? Script: [legibilidade_v2.py](legibilidade_v2.py).

## Como

- Mesma CNN de 20/11 (MobileNetV3-small, recorte do visor 96 x 224), 3 sementes.
- **A:** treino com a base de 20/11 (522 fotos) mais 486 recortes da transcrição (362 legíveis). "Outra tela" e "não é o visor" ficam de fora, assim como qualquer recorte do `lote_demo6`.
- **B:** igual ao A, mais 4 das 5 partes da revisão cega do `lote_demo6` (validação cruzada estratificada). Cada parte é prevista por uma CNN que não a viu.
- Regra: nega se v1 < 0,40 e nota < t. Toda foto do `lote_demo6` com v1 < 0,40 está na revisão cega, então as contagens valem para o lote inteiro.
- Cobertura = 67 Confere (com código de barras) + 47 sem medidor + negadas, sobre 500.

## Resultado (225 fotos da revisão cega, 74 legíveis)

AUC: v1 0,843; CNN A 0,872; CNN B 0,884; média v1 + A 0,885; média v1 + B 0,890.

Maior número de negadas com a fração de salváveis abaixo do teto. O corte é escolhido na própria amostra, então os números são otimistas:

| Nota | Teto 5% | Teto 7,5% | Teto 10% |
|---|---|---|---|
| v1 sozinho | 48 negadas (2 salváveis), 32,4% | 72 (5), 37,2% | 77 (7), 38,2% |
| CNN A | 49 (2), 32,6% | 96 (7), 42,0% | 131 (13), 49,0% |
| CNN B | 83 (4), 39,4% | 112 (8), 45,2% | 130 (13), 48,8% |
| média v1 + A | 76 (3), 38,0% | 107 (8), 44,2% | 122 (12), 47,2% |
| média v1 + B | 69 (3), 36,6% | 86 (6), 40,0% | 136 (13), 50,0% |

Referência: o app hoje (v1 a 0,02) nega 40 com 1 salvável, cobertura de 30,8%.

## Conclusão

Com mais rótulos, o v2 sobe a cobertura de cerca de 31% para cerca de 38% a 39%, mantendo no máximo 5% de salváveis entre as negadas. Os 50% só aparecem tolerando cerca de 10% de salváveis (13 em 136). Com 5%, os dados atuais não chegam a 50%. Antes de qualquer número entrar no app, ele precisa de uma revisão cega nova, porque os cortes acima foram escolhidos na própria amostra. O app não foi alterado.

Rodar (venv_app, raiz do repositório): `python experiments/legibilidade_v2/legibilidade_v2.py <export da revisão cega> <export da transcrição>`. As previsões ficam em `gridvision_dados/passes_extras/legibilidade_v2_prova.json`, fora do Git.
