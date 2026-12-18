# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:395 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:125 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:141 |
| `cancel_agend` | `cancelar_agendamento` | main.py:325 |
| `CancelIn` | `CancelamentoIn` | main.py:132 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `col` | `coluna` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:24 |
| `create_agend` | `criar_agendamento` | main.py:283 |
| `create_atend` | `criar_atendimento` | main.py:346 |
| `create_pet` | `criar_pet` | main.py:214 |
| `create_produto` | `criar_produto` | main.py:259 |
| `create_tutor` | `criar_tutor` | main.py:152 |
| `create_vet` | `criar_veterinario` | main.py:242 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:79 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:232 |
| `delete_tutor` | `excluir_tutor` | main.py:172 |
| `desconto` | `valor_desconto_centavos` | variável local ou parâmetro |
| `DESCONTO_PLANO` | `DESCONTO_PERCENTUAL_POR_PLANO` | main.py:25 |
| `DT` | `FORMATO_DATA_HORA` | main.py:23 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:121 |
| `err` | `lancar_erro` | main.py:28 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:335 |
| `filled` | `exigir_texto_preenchido` | main.py:60 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:32 |
| `has_at` | `validar_email` | main.py:66 |
| `hours` | `expediente_do_dia` | main.py:279 |
| `insert` | `inserir_registro` | main.py:37 |
| `item` | `item_fatura` | main.py:342 |
| `ItemIn` | `ItemFaturaIn` | main.py:146 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:316 |
| `list_produtos` | `listar_produtos` | main.py:264 |
| `list_tutores` | `listar_tutores` | main.py:157 |
| `list_vets` | `listar_veterinarios` | main.py:249 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:88 |
| `nat` | `validar_nao_negativo` | main.py:82 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:72 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:50 |
| `pay_fatura` | `pagar_fatura` | main.py:404 |
| `plano_row` | `ler_plano_tutor` | main.py:195 |
| `PlanoIn` | `PlanoTutorIn` | main.py:98 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:225 |
| `put_plano` | `atualizar_plano_tutor` | main.py:206 |
| `put_tutor` | `atualizar_tutor` | main.py:167 |
| `Qty` | `QuantidadePositiva` | main.py:89 |
| `read_agend` | `ler_agendamento` | main.py:311 |
| `read_atend` | `ler_atendimento` | main.py:385 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:379 |
| `read_fatura` | `ler_fatura` | main.py:390 |
| `read_pet` | `ler_pet` | main.py:220 |
| `read_plano` | `consultar_plano_tutor` | main.py:200 |
| `read_produto` | `ler_produto` | main.py:269 |
| `read_tutor` | `ler_tutor` | main.py:162 |
| `read_vet` | `ler_veterinario` | main.py:254 |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:78 |
| `table` | `tabela` | variável local ou parâmetro |
| `tutor_faturas` | `faturas_do_tutor` | main.py:189 |
| `tutor_pets` | `pets_do_tutor` | main.py:183 |
| `update` | `atualizar_registro` | main.py:43 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:136 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:109 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
