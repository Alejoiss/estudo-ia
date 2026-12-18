# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:458 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:134 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:150 |
| `body` | `corpo_requisicao` | variável local ou parâmetro |
| `cancel_agend` | `cancelar_agendamento` | main.py:383 |
| `CancelIn` | `CancelamentoIn` | main.py:141 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `col` | `nome_coluna` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:24 |
| `create_agend` | `criar_agendamento` | main.py:341 |
| `create_atend` | `criar_atendimento` | main.py:410 |
| `create_pet` | `criar_pet` | main.py:223 |
| `create_produto` | `criar_produto` | main.py:317 |
| `create_tutor` | `criar_tutor` | main.py:161 |
| `create_vacina` | `criar_vacina` | main.py:263 |
| `create_vet` | `criar_veterinario` | main.py:300 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:80 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:241 |
| `delete_tutor` | `excluir_tutor` | main.py:181 |
| `delete_vacina` | `excluir_vacina` | main.py:285 |
| `DESCONTOS` | `DESCONTOS_POR_PLANO` | main.py:26 |
| `DT` | `FORMATO_DATA_HORA` | main.py:23 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:122 |
| `err` | `lancar_erro` | main.py:29 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:399 |
| `filled` | `exigir_texto_preenchido` | main.py:61 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:33 |
| `has_at` | `validar_email` | main.py:67 |
| `hours` | `expediente_do_dia` | main.py:337 |
| `insert` | `inserir_registro` | main.py:38 |
| `item` | `item_fatura` | main.py:406 |
| `ItemIn` | `ItemFaturaIn` | main.py:155 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:374 |
| `list_produtos` | `listar_produtos` | main.py:322 |
| `list_tutores` | `listar_tutores` | main.py:166 |
| `list_vets` | `listar_veterinarios` | main.py:307 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:89 |
| `nat` | `validar_nao_negativo` | main.py:83 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:73 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:51 |
| `pay_fatura` | `pagar_fatura` | main.py:467 |
| `pet_vacinas` | `vacinas_do_pet` | main.py:293 |
| `plano_of` | `plano_do_tutor` | main.py:192 |
| `PlanoIn` | `PlanoTutorIn` | main.py:93 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:234 |
| `put_plano` | `atualizar_plano_tutor` | main.py:203 |
| `put_tutor` | `atualizar_tutor` | main.py:176 |
| `put_vacina` | `atualizar_vacina` | main.py:279 |
| `Qty` | `QuantidadePositiva` | main.py:90 |
| `read_agend` | `ler_agendamento` | main.py:369 |
| `read_atend` | `ler_atendimento` | main.py:448 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:442 |
| `read_fatura` | `ler_fatura` | main.py:453 |
| `read_pet` | `ler_pet` | main.py:229 |
| `read_plano` | `ler_plano_tutor` | main.py:197 |
| `read_produto` | `ler_produto` | main.py:327 |
| `read_tutor` | `ler_tutor` | main.py:171 |
| `read_vacina` | `ler_vacina` | main.py:274 |
| `read_vet` | `ler_veterinario` | main.py:312 |
| `reforco` | `data_reforco` | variável local ou parâmetro |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:79 |
| `table` | `tabela` | variável local ou parâmetro |
| `TAXA_CANCELAMENTO` | `TAXA_CANCELAMENTO_TARDIO` | main.py:25 |
| `tutor_faturas` | `faturas_do_tutor` | main.py:217 |
| `tutor_pets` | `pets_do_tutor` | main.py:211 |
| `update` | `atualizar_registro` | main.py:44 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:145 |
| `vacina_data` | `montar_dados_vacina` | main.py:253 |
| `vacinas_pendentes` | `listar_reforcos_pendentes` | main.py:268 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:110 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `VacinaIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
