# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:423 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:126 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:142 |
| `body` | `corpo_requisicao` | variável local ou parâmetro |
| `cancel_agend` | `cancelar_agendamento` | main.py:355 |
| `CancelIn` | `CancelamentoIn` | main.py:133 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:21 |
| `create_agend` | `criar_agendamento` | main.py:313 |
| `create_atend` | `criar_atendimento` | main.py:375 |
| `create_pet` | `criar_pet` | main.py:195 |
| `create_produto` | `criar_produto` | main.py:289 |
| `create_tutor` | `criar_tutor` | main.py:153 |
| `create_vacina` | `criar_vacina` | main.py:252 |
| `create_vet` | `criar_veterinario` | main.py:225 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:75 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:213 |
| `delete_tutor` | `excluir_tutor` | main.py:173 |
| `delete_vacina` | `excluir_vacina` | main.py:274 |
| `DT` | `FORMATO_DATA_HORA` | main.py:20 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:122 |
| `err` | `lancar_erro` | main.py:24 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:365 |
| `filled` | `exigir_texto_preenchido` | main.py:56 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:28 |
| `has_at` | `validar_email` | main.py:62 |
| `hours` | `expediente_do_dia` | main.py:309 |
| `insert` | `inserir_registro` | main.py:33 |
| `item` | `item_fatura` | main.py:371 |
| `ItemIn` | `ItemFaturaIn` | main.py:147 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:346 |
| `list_produtos` | `listar_produtos` | main.py:294 |
| `list_tutores` | `listar_tutores` | main.py:158 |
| `list_vets` | `listar_veterinarios` | main.py:232 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:85 |
| `nat` | `validar_nao_negativo` | main.py:78 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:68 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:46 |
| `pay_fatura` | `pagar_fatura` | main.py:432 |
| `pet_vacinas` | `vacinas_do_pet` | main.py:282 |
| `Pos` | `InteiroPositivo` | main.py:84 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:206 |
| `put_tutor` | `atualizar_tutor` | main.py:168 |
| `put_vacina` | `atualizar_vacina` | main.py:268 |
| `Qty` | `QuantidadePositiva` | main.py:86 |
| `read_agend` | `ler_agendamento` | main.py:341 |
| `read_atend` | `ler_atendimento` | main.py:413 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:407 |
| `read_fatura` | `ler_fatura` | main.py:418 |
| `read_pet` | `ler_pet` | main.py:201 |
| `read_produto` | `ler_produto` | main.py:299 |
| `read_tutor` | `ler_tutor` | main.py:163 |
| `read_vacina` | `ler_vacina` | main.py:263 |
| `read_vet` | `ler_veterinario` | main.py:237 |
| `reforco` | `data_reforco` | variável local ou parâmetro |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:74 |
| `table` | `tabela` | variável local ou parâmetro |
| `tutor_faturas` | `faturas_do_tutor` | main.py:189 |
| `tutor_pets` | `pets_do_tutor` | main.py:183 |
| `update` | `atualizar_registro` | main.py:39 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:137 |
| `vacina_data` | `preparar_vacina` | main.py:242 |
| `vacinas_pendentes` | `listar_reforcos_pendentes` | main.py:257 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:110 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `VacinaIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
