# Análise do Estudo 2

180 execuções isoladas e 45 passos de cadeia; sucesso em 225 de 225.
Claude Code ['2.1.351'], ambiente conferido em 225 execuções.

## Custo por execução (mediana, US$)

| Tarefa | A (C2) | BM (mapa protegido) | BG (gêmeo protegido) | CM (mapa exposto) | CG (gêmeo exposto) | R (C1) |
|---|---|---|---|---|---|---|
| T1 | 0,115 (n=10) | 0,117 (n=10) | 0,123 (n=10) | 0,117 (n=5) | 0,136 (n=5) | 0,216 (n=5) |
| T3 | 0,118 (n=10) | 0,117 (n=10) | 0,134 (n=10) | 0,141 (n=5) | 0,140 (n=5) | 0,198 (n=5) |
| T4 | 0,061 (n=10) | 0,061 (n=10) | 0,066 (n=10) | 0,059 (n=5) | 0,065 (n=5) | 0,065 (n=5) |
| T5 | 0,081 (n=10) | 0,082 (n=10) | 0,082 (n=10) | 0,096 (n=5) | 0,107 (n=5) | 0,122 (n=5) |

Custo total = agente + atualização da visão. Em A e R não há visão.

## Custo de manter a visão

| Formato | Tarefa | Mediana US$ | % do custo do agente (mediana) | Símbolos regenerados (mediana) |
|---|---|---|---|---|
| mapa | T1 | 0,0033 | +2,7% | 10 |
| mapa | T3 | 0,0038 | +2,7% | 9 |
| mapa | T4 | 0,0011 | +2,0% | 1 |
| mapa | T5 | 0,0017 | +2,0% | 1 |
| gemeo | T1 | 0,0080 | +6,9% | 9 |
| gemeo | T3 | 0,0054 | +4,2% | 8 |
| gemeo | T4 | 0,0015 | +2,6% | 1 |
| gemeo | T5 | 0,0020 | +2,7% | 2 |

## H1: visão protegida não muda o custo do agente

Critério: razão do custo do agente somado nas 4 tarefas, com IC 95% inteiro entre 0,9 e 1,1.

| Comparação | Razão (soma) | IC 95% | Resultado |
|---|---|---|---|
| BM ÷ A | 1,012 | [0,973; 1,053] | confirmada |
| BG ÷ A | 1,035 | [0,995; 1,077] | confirmada |

Por tarefa (secundário): razão das medianas do custo do agente, IC 95%.

| Tarefa | BM ÷ A | BG ÷ A | Kruskal-Wallis A, BM, BG (p) |
|---|---|---|---|
| T1 | 0,99 [0,94; 1,19] | 1,00 [0,95; 1,17] | 0,750 |
| T3 | 0,97 [0,88; 1,11] | 1,08 [0,96; 1,21] | 0,164 |
| T4 | 0,99 [0,88; 1,10] | 1,06 [1,01; 1,15] | 0,058 |
| T5 | 0,99 [0,88; 1,11] | 0,98 [0,85; 1,11] | 0,754 |

## H2: visão exposta vaza para o contexto

| Comparação | Razão do custo do agente (soma) | IC 95% | Cliff's delta por tarefa (T1, T3, T4, T5) |
|---|---|---|---|
| CM ÷ BM | 1,062 | [1,023; 1,102] | -0,08, 0,88, -0,24, 0,68 |
| CG ÷ BG | 1,064 | [1,006; 1,122] | 0,52, 0,32, -0,44, 0,52 |

| Condição | Execuções que tocaram em visao/ | Tokens vindos de visao/ (mediana; máx.) | Execuções que editaram a visão |
|---|---|---|---|
| BM | 0 de 40 | 0; 0 | 0 |
| BG | 0 de 40 | 0; 0 | 0 |
| CM | 19 de 20 | 608; 2292 | 0 |
| CG | 20 de 20 | 3574.5; 5058 | 1 |

Contágio de estilo no código que o agente escreveu (T1, T3 e T5; a T4 muda um caractere):

| Condição | Tamanho médio dos identificadores novos (mediana) | Linhas de comentário (média) | Docstrings (média) |
|---|---|---|---|
| A (C2) | 10,5 | 0,00 | 0,00 |
| BM (mapa protegido) | 9,1 | 0,00 | 0,00 |
| BG (gêmeo protegido) | 10,9 | 0,00 | 0,00 |
| CM (mapa exposto) | 10,5 | 0,00 | 0,00 |
| CG (gêmeo exposto) | 10,9 | 0,00 | 0,00 |
| R (C1) | 14,2 | 1,33 | 13,00 |

## H3: a manutenção cabe na economia

Custo total (agente + visão) somado nas 4 tarefas, dividido pelo custo de R (C1).

| Comparação | Razão | IC 95% | Economia sobre o C1 |
|---|---|---|---|
| A ÷ R | 0,625 | [0,605; 0,645] | +38% |
| BM ÷ R | 0,648 | [0,627; 0,669] | +35% |
| BG ÷ R | 0,675 | [0,653; 0,697] | +32% |
| CM ÷ R | 0,690 | [0,670; 0,709] | +31% |
| CG ÷ R | 0,719 | [0,683; 0,753] | +28% |

| Tarefa | BM ÷ R (medianas) | BG ÷ R (medianas) |
|---|---|---|
| T1 | 0,54 [0,49; 0,64] | 0,57 [0,52; 0,66] |
| T3 | 0,59 [0,57; 0,64] | 0,68 [0,62; 0,70] |
| T4 | 0,93 [0,84; 1,04] | 1,01 [0,98; 1,09] |
| T5 | 0,67 [0,65; 0,74] | 0,67 [0,63; 0,76] |

## H4: compreensão por variante

15 perguntas de múltipla escolha, 3 repetições por variante, alternativas sorteadas.

| Variante | Acertos por execução | Taxa de acerto | IC 95% (Wilson) | Perguntas erradas | Custo médio da leitura (US$) |
|---|---|---|---|---|---|
| C1 | 13, 12, 15 | 0,889 | [0,77; 0,95] | q02 (2x), q07 (2x), q10 (1x) | 0,119 |
| C2 | 15, 15, 15 | 1,000 | [0,92; 1,00] | – | 0,035 |
| C2+mapa | 14, 15, 15 | 0,978 | [0,88; 1,00] | q02 (1x) | 0,102 |
| gemeo | 15, 15, 13 | 0,956 | [0,85; 0,99] | q02 (1x), q10 (1x) | 0,051 |
| mapa | 13, 12, 12 | 0,822 | [0,69; 0,91] | q02 (3x), q03 (1x), q07 (2x), q10 (2x) | 0,080 |

Critério da H4: C2 + mapa ou gêmeo com no máximo 1 acerto médio a menos que o C1 (13,3).

- C2+mapa: 14,7 → atende
- gemeo: 14,3 → atende

Perguntas pós-sequência (6), na visão final de cada cadeia (A: código final; BM: só o MAPA.md; BG: só o gêmeo), 3 repetições por cadeia:

| Material | Execuções | Taxa de acerto | IC 95% (Wilson) | Perguntas erradas | Cadeias com erro |
|---|---|---|---|---|---|
| codigo | 15 | 1,000 | [0,96; 1,00] | – | – |
| gemeo | 15 | 0,989 | [0,94; 1,00] | p04 (1x) | 20261218-001728-BG-cadeia0 |
| mapa | 15 | 0,967 | [0,91; 0,99] | p04 (3x) | 20261217-235914-BM-cadeia2 |

## Visão final refeita com o prompt versão 2

A visão final de cada cadeia, refeita a partir da base com os pedidos de alteração no prompt.

| Cadeia | Formato | Menções ao SPEC antes | Depois | Visão em dia | Custo (US$) |
|---|---|---|---|---|---|
| 20261217-184726-BM-cadeia3 | mapa | 9 de 80 | 0 de 80 | True | 0,0071 |
| 20261217-190205-BG-cadeia3 | gemeo | 16 de 72 | 0 de 72 | True | 0,0153 |
| 20261217-234542-BG-cadeia2 | gemeo | 16 de 71 | 0 de 71 | True | 0,0098 |
| 20261217-235914-BM-cadeia2 | mapa | 21 de 81 | 0 de 81 | True | 0,0071 |
| 20261218-000236-BG-cadeia4 | gemeo | 16 de 72 | 0 de 72 | True | 0,0092 |
| 20261218-001728-BG-cadeia0 | gemeo | 14 de 72 | 0 de 72 | True | 0,0097 |
| 20261218-083839-BM-cadeia0 | mapa | 15 de 81 | 0 de 81 | True | 0,0068 |
| 20261218-091340-BM-cadeia1 | mapa | 12 de 80 | 0 de 80 | True | 0,0068 |
| 20261218-091558-BG-cadeia1 | gemeo | 15 de 71 | 0 de 71 | True | 0,0097 |
| 20261218-091910-BM-cadeia4 | mapa | 19 de 80 | 0 de 80 | True | 0,0073 |

Mesmas cadeias, mesmas perguntas e o mesmo leitor; o controle repete a leitura das visões originais no mesmo momento da leitura das refeitas.

| Leitura | Material | Execuções | Taxa de acerto | IC 95% | Perguntas erradas | Tokens de saída do leitor (mediana) |
|---|---|---|---|---|---|---|
| visão original (prompt 1), 1ª medição | gemeo | 15 | 0,989 | [0,94; 1,00] | p04 (1x) | 220 |
| visão original (prompt 1), 1ª medição | mapa | 15 | 0,967 | [0,91; 0,99] | p04 (3x) | 298 |
| visão original (prompt 1), controle | gemeo | 15 | 0,956 | [0,89; 0,98] | p01 (1x), p04 (2x), p05 (1x) | 219 |
| visão original (prompt 1), controle | mapa | 15 | 0,967 | [0,91; 0,99] | p04 (3x) | 284 |
| visão refeita (prompt 2) | gemeo | 14 | 0,893 | [0,81; 0,94] | p01 (3x), p04 (6x) | 194 |
| visão refeita (prompt 2) | mapa | 15 | 0,822 | [0,73; 0,89] | p01 (8x), p04 (8x) | 46 |

## H5: a visão ao longo das cadeias

| Condição | Passo | Visão em dia | Gêmeo equivalente | Gêmeo com os mesmos testes do código | Custo da visão (mediana US$) | Símbolos regenerados (mediana) |
|---|---|---|---|---|---|---|
| BM | 1 (T1) | 5 de 5 | – | – | 0,0030 | 10 |
| BM | 2 (T3) | 5 de 5 | – | – | 0,0038 | 10 |
| BM | 3 (T5) | 5 de 5 | – | – | 0,0017 | 1 |
| BG | 1 (T1) | 5 de 5 | 5 de 5 | 5 de 5 | 0,0089 | 9 |
| BG | 2 (T3) | 5 de 5 | 5 de 5 | 5 de 5 | 0,0048 | 8 |
| BG | 3 (T5) | 5 de 5 | 5 de 5 | 5 de 5 | 0,0027 | 1 |

Custo das cadeias (soma dos 3 passos por cadeia, mediana US$):

| Condição | Agente | Visão | Total |
|---|---|---|---|
| A | 0,305 | 0,000 | 0,305 |
| BM | 0,305 | 0,009 | 0,315 |
| BG | 0,297 | 0,016 | 0,313 |

