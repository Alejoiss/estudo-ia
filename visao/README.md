# visao.py: visão para humanos de código escrito para IA

Ferramenta do Estudo 2. O código do projeto é a fonte da verdade; a visão é derivada dele e nunca é
editada à mão. Dois formatos, escolhidos em `visao.toml` ou por `--formato`:

- **mapa**: `mapa.json` + `MAPA.md`, um índice símbolo por símbolo (rotas, funções, modelos, constantes,
  tabelas) com linhas, hash, explicação, regras do `SPEC.md` e dependências.
- **gemeo**: `gemeo/`, uma cópia executável com nomes descritivos, docstrings e comentários, mais
  `glossario.json` e `GEMEO.md`.

O que é exato é feito por script: extração com `ast`, hashes, dependências, renomeação com `libcst` e prova de
equivalência. O LLM só escreve explicações e propõe nomes, e só para o que mudou.

## Comandos

```bash
pip install -r requirements.txt   # inclui o libcst, que só o gêmeo usa

# gerar ou atualizar (a primeira vez gera tudo; depois, só o que mudou)
python3 visao/visao.py atualizar --codigo projetos/C2 --visao visoes/C2 --formato mapa

# conferir se a visão está em dia (não chama o LLM; sai com código 1 se não estiver)
python3 visao/visao.py checar --codigo projetos/C2 --visao visoes/C2 --testes

# só a parte determinística, em JSON
python3 visao/visao.py extrair --codigo projetos/C2

# migra os hashes de uma visão que já está em dia (ex.: depois de atualizar o visao.py)
python3 visao/visao.py recalcular-hashes --codigo projetos/C2 --visao visoes/C2
```

Com `--contexto arquivo1 arquivo2...`, o modelo recebe também os pedidos de alteração aplicados desde o
`SPEC.md`. Sem isso, ele tende a marcar toda funcionalidade nova como divergência da especificação.

`atualizar` grava uma linha por execução em `atualizacoes.jsonl`, com o que foi regenerado e o custo da
chamada (custo de referência e tokens, do JSON do Claude Code). A chamada roda sem ferramentas, numa pasta
vazia, com a configuração limpa do estudo (`~/.claude-estudo`) e um system prompt curto.

Para gerar à mão ou com outro modelo, use `--backend arquivo`: o prompt é gravado em `_pendente/prompt.txt`;
grave a resposta em `_pendente/resposta.json` e rode o mesmo comando de novo.

## O que o gêmeo nunca renomeia

- strings, SQL, rotas e chaves de JSON;
- parâmetros de funções de rota (viram parâmetros de URL e de query);
- campos de modelos Pydantic (viram JSON);
- atributos (`obj.attr`), argumentos nomeados de funções externas, importações externas e builtins;
- o ponto de entrada do `run.sh` (`main:app`) e o que estiver em `preservar`.

`checar` prova a equivalência: o gêmeo, sem docstrings e com o glossário aplicado ao contrário, tem de
ter a mesma árvore sintática do código. Com `--testes`, a suíte do projeto também roda no gêmeo.

## Testes

```bash
python3 -m pytest -q visao/test_visao.py
```

Os testes usam o C2 do Estudo 1 e um LLM falso, então rodam sem conta e sem rede.
