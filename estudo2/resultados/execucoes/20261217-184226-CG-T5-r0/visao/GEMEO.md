# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:370 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:117 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:133 |
| `cancel_agend` | `cancelar_agendamento` | main.py:297 |
| `CancelIn` | `CancelamentoIn` | main.py:124 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:20 |
| `create_agend` | `criar_agendamento` | main.py:255 |
| `create_atend` | `criar_atendimento` | main.py:322 |
| `create_pet` | `criar_pet` | main.py:186 |
| `create_produto` | `criar_produto` | main.py:231 |
| `create_tutor` | `criar_tutor` | main.py:144 |
| `create_vet` | `criar_veterinario` | main.py:214 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:75 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:204 |
| `delete_tutor` | `excluir_tutor` | main.py:164 |
| `DT` | `FORMATO_DATA_HORA` | main.py:19 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:113 |
| `err` | `lancar_erro` | main.py:24 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:312 |
| `filled` | `exigir_texto_preenchido` | main.py:56 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:28 |
| `has_at` | `validar_email` | main.py:62 |
| `hours` | `expediente_do_dia` | main.py:251 |
| `insert` | `inserir_registro` | main.py:33 |
| `item` | `item_fatura` | main.py:318 |
| `ItemIn` | `ItemFaturaIn` | main.py:138 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:288 |
| `list_produtos` | `listar_produtos` | main.py:236 |
| `list_tutores` | `listar_tutores` | main.py:149 |
| `list_vets` | `listar_veterinarios` | main.py:221 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:84 |
| `nat` | `validar_nao_negativo` | main.py:78 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:68 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:46 |
| `pay_fatura` | `pagar_fatura` | main.py:379 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:197 |
| `put_tutor` | `atualizar_tutor` | main.py:159 |
| `Qty` | `QuantidadePositiva` | main.py:85 |
| `read_agend` | `ler_agendamento` | main.py:283 |
| `read_atend` | `ler_atendimento` | main.py:360 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:354 |
| `read_fatura` | `ler_fatura` | main.py:365 |
| `read_pet` | `ler_pet` | main.py:192 |
| `read_produto` | `ler_produto` | main.py:241 |
| `read_tutor` | `ler_tutor` | main.py:154 |
| `read_vet` | `ler_veterinario` | main.py:226 |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:74 |
| `table` | `tabela` | variável local ou parâmetro |
| `TAXA_CANCELAMENTO` | `TAXA_CANCELAMENTO_TARDIO` | main.py:21 |
| `tutor_faturas` | `faturas_do_tutor` | main.py:180 |
| `tutor_pets` | `pets_do_tutor` | main.py:174 |
| `update` | `atualizar_registro` | main.py:39 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:128 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:101 |

Mantidos como estão: `PetIn`, `ProdutoIn`, `TutorIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
