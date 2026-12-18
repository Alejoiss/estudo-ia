# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:393 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:124 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:140 |
| `cancel_agend` | `cancelar_agendamento` | main.py:324 |
| `CancelIn` | `CancelamentoIn` | main.py:131 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `col` | `coluna` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:23 |
| `create_agend` | `criar_agendamento` | main.py:282 |
| `create_atend` | `criar_atendimento` | main.py:344 |
| `create_pet` | `criar_pet` | main.py:213 |
| `create_produto` | `criar_produto` | main.py:258 |
| `create_tutor` | `criar_tutor` | main.py:151 |
| `create_vet` | `criar_veterinario` | main.py:241 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:78 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:231 |
| `delete_tutor` | `excluir_tutor` | main.py:171 |
| `desconto` | `valor_desconto_centavos` | variável local ou parâmetro |
| `DESCONTOS` | `DESCONTOS_POR_PLANO` | main.py:24 |
| `DT` | `FORMATO_DATA_HORA` | main.py:22 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:120 |
| `err` | `lancar_erro` | main.py:27 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:334 |
| `filled` | `exigir_texto_preenchido` | main.py:59 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:31 |
| `has_at` | `validar_email` | main.py:65 |
| `hours` | `expediente_do_dia` | main.py:278 |
| `insert` | `inserir_registro` | main.py:36 |
| `item` | `item_fatura` | main.py:340 |
| `ItemIn` | `ItemFaturaIn` | main.py:145 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:315 |
| `list_produtos` | `listar_produtos` | main.py:263 |
| `list_tutores` | `listar_tutores` | main.py:156 |
| `list_vets` | `listar_veterinarios` | main.py:248 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:87 |
| `nat` | `validar_nao_negativo` | main.py:81 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:71 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:49 |
| `pay_fatura` | `pagar_fatura` | main.py:402 |
| `plano_row` | `ler_plano_tutor` | main.py:194 |
| `PlanoIn` | `PlanoTutorIn` | main.py:116 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:224 |
| `put_plano` | `atualizar_plano_tutor` | main.py:205 |
| `put_tutor` | `atualizar_tutor` | main.py:166 |
| `Qty` | `QuantidadePositiva` | main.py:88 |
| `read_agend` | `ler_agendamento` | main.py:310 |
| `read_atend` | `ler_atendimento` | main.py:383 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:377 |
| `read_fatura` | `ler_fatura` | main.py:388 |
| `read_pet` | `ler_pet` | main.py:219 |
| `read_plano` | `consultar_plano_tutor` | main.py:199 |
| `read_produto` | `ler_produto` | main.py:268 |
| `read_tutor` | `ler_tutor` | main.py:161 |
| `read_vet` | `ler_veterinario` | main.py:253 |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:77 |
| `table` | `tabela` | variável local ou parâmetro |
| `tutor_faturas` | `faturas_do_tutor` | main.py:188 |
| `tutor_pets` | `pets_do_tutor` | main.py:182 |
| `update` | `atualizar_registro` | main.py:42 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:135 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:104 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
