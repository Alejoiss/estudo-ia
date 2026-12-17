# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:371 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:116 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:132 |
| `cancel_agend` | `cancelar_agendamento` | main.py:296 |
| `CancelIn` | `CancelamentoIn` | main.py:123 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:20 |
| `create_agend` | `criar_agendamento` | main.py:254 |
| `create_atend` | `criar_atendimento` | main.py:323 |
| `create_pet` | `criar_pet` | main.py:185 |
| `create_produto` | `criar_produto` | main.py:230 |
| `create_tutor` | `criar_tutor` | main.py:143 |
| `create_vet` | `criar_veterinario` | main.py:213 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:74 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:203 |
| `delete_tutor` | `excluir_tutor` | main.py:163 |
| `DT` | `FORMATO_DATA_HORA` | main.py:19 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:112 |
| `err` | `lancar_erro` | main.py:23 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:313 |
| `filled` | `exigir_texto_preenchido` | main.py:55 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:27 |
| `has_at` | `validar_email` | main.py:61 |
| `hours` | `expediente_do_dia` | main.py:250 |
| `insert` | `inserir_registro` | main.py:32 |
| `item` | `item_fatura` | main.py:319 |
| `ItemIn` | `ItemFaturaIn` | main.py:137 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:287 |
| `list_produtos` | `listar_produtos` | main.py:235 |
| `list_tutores` | `listar_tutores` | main.py:148 |
| `list_vets` | `listar_veterinarios` | main.py:220 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:83 |
| `nat` | `validar_nao_negativo` | main.py:77 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:67 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:45 |
| `pay_fatura` | `pagar_fatura` | main.py:380 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:196 |
| `put_tutor` | `atualizar_tutor` | main.py:158 |
| `Qty` | `QuantidadePositiva` | main.py:84 |
| `read_agend` | `ler_agendamento` | main.py:282 |
| `read_atend` | `ler_atendimento` | main.py:361 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:355 |
| `read_fatura` | `ler_fatura` | main.py:366 |
| `read_pet` | `ler_pet` | main.py:191 |
| `read_produto` | `ler_produto` | main.py:240 |
| `read_tutor` | `ler_tutor` | main.py:153 |
| `read_vet` | `ler_veterinario` | main.py:225 |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:73 |
| `table` | `tabela` | variável local ou parâmetro |
| `taxa` | `taxa_cancelamento_tardio` | variável local ou parâmetro |
| `tutor` | `tutor_existente` | variável local ou parâmetro |
| `tutor_faturas` | `faturas_do_tutor` | main.py:179 |
| `tutor_pets` | `pets_do_tutor` | main.py:173 |
| `update` | `atualizar_registro` | main.py:38 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:127 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:100 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
