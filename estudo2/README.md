# Estudo 2: código para IA com visão para humanos

Mede se dá para manter a economia do código escrito para IA (C2) e, ao mesmo tempo, dar a humanos uma
visão legível dele, mantida fora do caminho do agente. O plano completo está no doc do estudo; a ferramenta
que gera e mantém a visão está em [`visao/`](../visao/README.md).

| Pasta ou arquivo | O que é |
| --- | --- |
| `runner2.py` | Executa as condições A, BM, BG, CM, CG e R nas tarefas isoladas e as cadeias T1 → T3 → T5 |
| `compreensao/perguntas.json` | 15 perguntas sobre o C2 e 6 sobre o sistema depois das cadeias, com gabarito |
| `compreensao/compreensao.py` | Confere o gabarito contra a API e roda o teste de compreensão por variante |
| `testes/` | Testes ponta a ponta com um `claude` falso (sem conta, sem rede) |
| `resultados/` | Saída das execuções (criada pelo runner) |
| `cache/visao-T4/` | Visão inicial da T4, que parte do código com o bug injetado (gerada uma vez) |

## Antes de rodar

```bash
source .venv/bin/activate
pip install -r requirements.txt

# a configuração do estudo não pode ter MCP de usuário nem plugins que não sejam internos
CLAUDE_CONFIG_DIR=~/.claude-estudo claude mcp remove chrome-devtools -s user
CLAUDE_CONFIG_DIR=~/.claude-estudo claude      # /plugin: desative o easel e o claude-platform

# as tags base do Estudo 1 precisam existir em projetos/C1 e projetos/C2
git -C projetos/C2 tag -l base && git -C projetos/C1 tag -l base

# o gabarito das 15 perguntas confere com a API do C2 (e com C1, C3 e o gêmeo)
python3 estudo2/compreensao/compreensao.py verificar
```

O runner tem uma trava: se o agente enxergar algum servidor MCP ou plugin que não seja interno do Claude
Code, ele para na primeira execução e diz o que apareceu.

## Piloto

```bash
python3 estudo2/runner2.py --piloto          # 24 isoladas + 3 cadeias de 3 passos = 33 execuções do agente
```

Os resultados vão para `resultados/isoladas-piloto.jsonl` e `resultados/cadeias-piloto.jsonl`, com uma pasta
por execução em `resultados/execucoes/` e `resultados/cadeias/` (log do agente, diff, junit e a visão
atualizada). Como no Estudo 1, o runner pode ser interrompido e rodado de novo.

Cada linha traz, além das métricas do Estudo 1:

- `custo_ref_usd` (agente), `visao_custo_ref_usd` (atualização da visão) e `custo_total_usd`;
- `visao_ok`, `visao_desatualizados`, `visao_simbolos_regenerados` e, no gêmeo, `gemeo_equivalente` e
  `gemeo_testes_iguais_ao_codigo`;
- `vazamento_chamadas` e `vazamento_tokens_estimados` (quanto o agente tocou em `visao/`);
- `diff_tamanho_medio_identificador`, `diff_linhas_comentario` e `diff_docstrings` (contágio de estilo).

## Rodada oficial

```bash
python3 estudo2/runner2.py      # 180 isoladas (10 repetições em A, BM e BG; 5 em CM, CG e R) + 5 cadeias por condição
```

São 225 execuções do agente. As do piloto ficam em arquivos separados e não entram na análise.

## Teste de compreensão

```bash
# visões base: 5 variantes x 3 repetições
python3 estudo2/compreensao/compreensao.py rodar --reps 3

# depois de cada cadeia: primeiro confere se o gabarito pós-sequência vale para o código final dela
C=estudo2/resultados/cadeias/<id-da-cadeia>
python3 estudo2/compreensao/compreensao.py verificar --conjunto pos_sequencia --codigo $C/codigo_final
python3 estudo2/compreensao/compreensao.py rodar --conjunto pos_sequencia --reps 3 --rotulo <id-da-cadeia> \
    --material mapa=$C/passo3-T5/visao/MAPA.md      # ou gemeo=$C/passo3-T5/visao/gemeo
```

As alternativas são sorteadas a cada repetição, para não premiar viés de posição. O modelo que responde
(Sonnet, por padrão) é diferente do que escreve a visão (Haiku).

## Visão refeita com o prompt versão 2

O prompt original de atualização recebia só o `SPEC.md`, que não tem as funcionalidades das tarefas, e
marcava cada uma delas como "diverge da especificação". A versão 2 (`visao.py`, `VERSAO_PROMPT = 2`) recebe
também os pedidos de alteração e pede os detalhes que mudam um resultado. Para comparar nas cadeias já feitas,
sem rodar o agente de novo:

```bash
python3 estudo2/reatualizar_cadeias.py --compreensao --reps 3
```

O resultado vai para `resultados/reatualizacao.jsonl` e entra no `analisar2.py`.

## Testes

```bash
python3 -m pytest -q visao/test_visao.py estudo2/testes
```
