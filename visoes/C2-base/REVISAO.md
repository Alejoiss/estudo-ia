# Revisão da visão base do C2

Visão gerada pelo Claude Haiku com `visao.py atualizar --formato ambos` em 2026-12-17 e revisada contra o
código antes de ser congelada. Foram conferidas as 65 explicações do mapa e as 58 docstrings do gêmeo.
As correções foram feitas à mão em `mapa.json` e `gemeo.json`, sem nova chamada ao modelo, e a visão foi
renderizada de novo. `checar --testes` passa: equivalência ok e 37 testes de aceitação no gêmeo.

## Correções de texto

| Símbolo | Formato | Problema | Correção |
| --- | --- | --- | --- |
| `create_agend` | mapa | Não dizia que os intervalos são semiabertos (o detalhe do bug da T4) | Acrescentado: terminar às 10:30 não conflita com começar às 10:30; cancelados liberam o horário |
| `create_agend` | mapa | Apontava como divergência da especificação o 422 para `inicio` malformado; a especificação aceita a validação automática do FastAPI para 422 | Trecho removido |
| `create_atend` | mapa | Chamava de divergência o produto repetido gerar itens separados; a especificação é ambígua nesse ponto | Comportamento descrito sem chamar de divergência, mencionando que o estoque usa a soma das quantidades |
| `err` | mapa | Dizia que todas as respostas de erro usam `detail` com mensagem | Esclarecido que os 422 da validação automática têm o formato próprio do FastAPI |
| `get` | gêmeo | Citava a mensagem de erro como "nao existe" | Corrigido para "<tabela> <id> nao existe" |

## Correções do script que afetaram esta visão

- **Hash independente da versão do Python.** O hash usava `ast.dump`, cuja saída muda entre o Python 3.12 e
  o 3.13. Os hashes desta visão foram recalculados com `visao.py recalcular-hashes`, sem mudar o conteúdo.
- **Comentários no meio de um comando.** 3 dos 17 comentários do Haiku apontavam para a 2ª linha de um comando
  de várias linhas e eram descartados, entre eles o dos intervalos semiabertos. Agora vão para o comando que
  contém a linha.
- **Custo da geração inicial não registrado.** A primeira execução parou antes de gravar o
  `atualizacoes.jsonl`. O custo de gerar a visão do zero precisa ser medido de novo numa pasta temporária.

## O que não mudou

Glossário: nenhuma correção. Dos 87 nomes, 79 receberam nome descritivo e 8 ficaram como estavam
(`entrada_produto`, `fim`, `itens`, `pid`, `qty`, `PetIn`, `ProdutoIn`, `TutorIn`); `pid` e `qty` ficaram
porque os nomes óbvios (`produto_id`, `quantidade`) já são campos da API.
