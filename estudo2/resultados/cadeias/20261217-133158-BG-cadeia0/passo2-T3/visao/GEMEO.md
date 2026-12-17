# Gêmeo legível: glossário

A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e
comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é
verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).

| Nome no código | Nome no gêmeo | Onde é definido |
| --- | --- | --- |
| `add_item` | `adicionar_item_fatura` | main.py:452 |
| `agend` | `agendamento` | variável local ou parâmetro |
| `AgendIn` | `AgendamentoIn` | main.py:133 |
| `atend` | `atendimento_id` | variável local ou parâmetro |
| `AtendIn` | `AtendimentoIn` | main.py:149 |
| `body` | `corpo` | variável local ou parâmetro |
| `cancel_agend` | `cancelar_agendamento` | main.py:382 |
| `CancelIn` | `CancelamentoIn` | main.py:140 |
| `check` | `validar_formato` | variável local ou parâmetro |
| `code` | `codigo_http` | variável local ou parâmetro |
| `col` | `coluna` | variável local ou parâmetro |
| `CONSULTA` | `VALOR_CONSULTA` | main.py:24 |
| `create_agend` | `criar_agendamento` | main.py:340 |
| `create_atend` | `criar_atendimento` | main.py:403 |
| `create_pet` | `criar_pet` | main.py:222 |
| `create_produto` | `criar_produto` | main.py:316 |
| `create_tutor` | `criar_tutor` | main.py:160 |
| `create_vacina` | `criar_vacina` | main.py:262 |
| `create_vet` | `criar_veterinario` | main.py:299 |
| `cur` | `cursor` | variável local ou parâmetro |
| `data` | `dados` | variável local ou parâmetro |
| `Day` | `DataIso` | main.py:79 |
| `day` | `dia` | variável local ou parâmetro |
| `db` | `conexao` | main.py:7 |
| `delete_pet` | `excluir_pet` | main.py:240 |
| `delete_tutor` | `excluir_tutor` | main.py:180 |
| `delete_vacina` | `excluir_vacina` | main.py:284 |
| `desconto` | `valor_desconto_centavos` | variável local ou parâmetro |
| `DESCONTO_PLANO` | `DESCONTOS_POR_PLANO` | main.py:25 |
| `DT` | `FORMATO_DATA_HORA` | main.py:23 |
| `end` | `termino` | variável local ou parâmetro |
| `EntradaIn` | `EntradaEstoqueIn` | main.py:121 |
| `err` | `lancar_erro` | main.py:28 |
| `fat` | `fatura_id` | variável local ou parâmetro |
| `fatura` | `formatar_fatura` | main.py:392 |
| `filled` | `exigir_texto_preenchido` | main.py:60 |
| `fmt` | `formato` | variável local ou parâmetro |
| `get` | `buscar_registro` | main.py:32 |
| `has_at` | `validar_email` | main.py:66 |
| `hours` | `expediente_do_dia` | main.py:336 |
| `insert` | `inserir_registro` | main.py:37 |
| `item` | `item_fatura` | main.py:399 |
| `ItemIn` | `ItemFaturaIn` | main.py:154 |
| `k` | `chave` | variável local ou parâmetro |
| `late` | `tardio` | variável local ou parâmetro |
| `list_agend` | `listar_agendamentos` | main.py:373 |
| `list_produtos` | `listar_produtos` | main.py:321 |
| `list_tutores` | `listar_tutores` | main.py:165 |
| `list_vets` | `listar_veterinarios` | main.py:306 |
| `mins` | `minutos` | variável local ou parâmetro |
| `msg` | `mensagem` | variável local ou parâmetro |
| `Nat` | `InteiroNaoNegativo` | main.py:88 |
| `nat` | `validar_nao_negativo` | main.py:82 |
| `need` | `quantidade_por_produto` | variável local ou parâmetro |
| `not_future` | `validar_data_nao_futura` | main.py:72 |
| `now` | `momento_cancelamento` | variável local ou parâmetro |
| `open_close` | `expediente` | variável local ou parâmetro |
| `parse` | `criar_validador_formato` | main.py:50 |
| `pay_fatura` | `pagar_fatura` | main.py:461 |
| `pet_vacinas` | `vacinas_do_pet` | main.py:292 |
| `plano_de` | `buscar_plano_tutor` | main.py:203 |
| `prod` | `produto` | variável local ou parâmetro |
| `prods` | `produtos_consultados` | variável local ou parâmetro |
| `put_pet` | `atualizar_pet` | main.py:233 |
| `put_plano` | `atualizar_plano_tutor` | main.py:214 |
| `put_tutor` | `atualizar_tutor` | main.py:175 |
| `put_vacina` | `atualizar_vacina` | main.py:278 |
| `Qty` | `QuantidadePositiva` | main.py:89 |
| `read_agend` | `ler_agendamento` | main.py:368 |
| `read_atend` | `ler_atendimento` | main.py:442 |
| `read_atend_row` | `ler_atendimento_completo` | main.py:436 |
| `read_fatura` | `ler_fatura` | main.py:447 |
| `read_pet` | `ler_pet` | main.py:228 |
| `read_plano` | `ler_plano_tutor` | main.py:208 |
| `read_produto` | `ler_produto` | main.py:326 |
| `read_tutor` | `ler_tutor` | main.py:170 |
| `read_vacina` | `ler_vacina` | main.py:273 |
| `read_vet` | `ler_veterinario` | main.py:311 |
| `reforco` | `data_reforco` | variável local ou parâmetro |
| `reforcos_pendentes` | `listar_reforcos_pendentes` | main.py:267 |
| `row` | `registro` | variável local ou parâmetro |
| `rows` | `registros` | variável local ou parâmetro |
| `start` | `inicio_dt` | variável local ou parâmetro |
| `Str` | `TextoObrigatorio` | main.py:78 |
| `table` | `tabela` | variável local ou parâmetro |
| `tutor_faturas` | `faturas_do_tutor` | main.py:197 |
| `tutor_pets` | `pets_do_tutor` | main.py:191 |
| `update` | `atualizar_registro` | main.py:43 |
| `uso` | `uso_produto` | variável local ou parâmetro |
| `UsoIn` | `UsoProdutoIn` | main.py:144 |
| `vacina_data` | `montar_dados_vacina` | main.py:252 |
| `val` | `valor_validado` | variável local ou parâmetro |
| `valor` | `valor_unitario` | variável local ou parâmetro |
| `VetIn` | `VeterinarioIn` | main.py:109 |

Mantidos como estão: `PetIn`, `PlanoIn`, `ProdutoIn`, `TutorIn`, `VacinaIn`, `entrada_produto`, `fim`, `itens`, `pid`, `qty`.
