# Mapa do código: estudo2-cadeia-08bkdfcd

Gerado por `visao.py` a partir do código. Não edite à mão: o código é a fonte da verdade.

81 símbolos em 1 arquivo(s).

## Rotas

| Rota | Função | Onde | O que faz |
| --- | --- | --- | --- |
| `GET /agendamentos` | [`list_agend`](#main-py-list-agend) | main.py:326 | Lista agendamentos em ordem de início, com filtros opcionais por veterinário e por dia (comparando a data do início) |
| `POST /agendamentos` | [`create_agend`](#main-py-create-agend) | main.py:293 | Cria um agendamento com status agendado |
| `GET /agendamentos/{id}` | [`read_agend`](#main-py-read-agend) | main.py:321 | Devolve um agendamento pelo id |
| `POST /agendamentos/{id}/atendimento` | [`create_atend`](#main-py-create-atend) | main.py:365 | Registra o atendimento de um agendamento |
| `POST /agendamentos/{id}/cancelar` | [`cancel_agend`](#main-py-cancel-agend) | main.py:338 | Cancela um agendamento com status agendado, respondendo 404 se ele não existir e 409 se o status for outro |
| `GET /atendimentos/{id}` | [`read_atend`](#main-py-read-atend) | main.py:404 | Devolve um atendimento pelo id |
| `GET /faturas/{id}` | [`read_fatura`](#main-py-read-fatura) | main.py:409 | Devolve uma fatura pelo id, com itens e total calculados |
| `POST /faturas/{id}/itens` | [`add_item`](#main-py-add-item) | main.py:414 | Acrescenta um item avulso à fatura e recalcula o total |
| `POST /faturas/{id}/pagar` | [`pay_fatura`](#main-py-pay-fatura) | main.py:423 | Marca a fatura como paga |
| `POST /pets` | [`create_pet`](#main-py-create-pet) | main.py:222 | Cria um pet depois de confirmar que o tutor informado existe |
| `DELETE /pets/{id}` | [`delete_pet`](#main-py-delete-pet) | main.py:240 | Remove o pet e responde 204 somente se ele não tiver agendamentos nem vacinas; responde 404 se o pet não existir e 409 se houver agendamentos ou vacinas |
| `GET /pets/{id}` | [`read_pet`](#main-py-read-pet) | main.py:228 | Devolve um pet pelo id |
| `PUT /pets/{id}` | [`put_pet`](#main-py-put-pet) | main.py:233 | Atualiza um pet |
| `GET /pets/{pet_id}/vacinas` | [`pet_vacinas`](#main-py-pet-vacinas) | main.py:472 | Lista as vacinas de um pet, da aplicação mais recente para a mais antiga, com desempate por id |
| `GET /produtos` | [`list_produtos`](#main-py-list-produtos) | main.py:274 | Lista todos os produtos em ordem crescente de id |
| `POST /produtos` | [`create_produto`](#main-py-create-produto) | main.py:269 | Cria um produto e responde 201 com o registro criado |
| `GET /produtos/{id}` | [`read_produto`](#main-py-read-produto) | main.py:279 | Devolve um produto pelo id |
| `POST /produtos/{id}/entrada` | [`entrada_produto`](#main-py-entrada-produto) | main.py:284 | Soma a quantidade informada ao estoque do produto e devolve o produto atualizado |
| `GET /tutores` | [`list_tutores`](#main-py-list-tutores) | main.py:165 | Lista todos os tutores em ordem crescente de id |
| `POST /tutores` | [`create_tutor`](#main-py-create-tutor) | main.py:160 | Cria um tutor e responde 201 com o registro criado |
| `DELETE /tutores/{id}` | [`delete_tutor`](#main-py-delete-tutor) | main.py:180 | Remove o tutor, mas só se ele não tiver pets |
| `GET /tutores/{id}` | [`read_tutor`](#main-py-read-tutor) | main.py:170 | Devolve um tutor pelo id |
| `PUT /tutores/{id}` | [`put_tutor`](#main-py-put-tutor) | main.py:175 | Substitui os dados de um tutor pelo corpo recebido |
| `GET /tutores/{id}/faturas` | [`tutor_faturas`](#main-py-tutor-faturas) | main.py:216 | Lista as faturas do tutor com itens e total calculados |
| `GET /tutores/{id}/pets` | [`tutor_pets`](#main-py-tutor-pets) | main.py:210 | Lista os pets do tutor |
| `GET /tutores/{id}/plano` | [`read_plano`](#main-py-read-plano) | main.py:196 | Rota GET /tutores/{id}/plano |
| `PUT /tutores/{id}/plano` | [`put_plano`](#main-py-put-plano) | main.py:202 | Rota PUT /tutores/{id}/plano |
| `POST /vacinas` | [`create_vacina`](#main-py-create-vacina) | main.py:442 | Cria uma vacina em `POST /vacinas` e responde 201 com o registro inserido |
| `GET /vacinas/reforcos-pendentes` | [`reforcos_pendentes`](#main-py-reforcos-pendentes) | main.py:447 | Lista as vacinas cujo `data_reforco` é menor ou igual à data obrigatória informada no parâmetro `ate`, ordenadas por data de reforço e depois por id |
| `DELETE /vacinas/{id}` | [`delete_vacina`](#main-py-delete-vacina) | main.py:464 | Remove a vacina pelo id e responde 204 sem corpo; responde 404 se ela não existir |
| `GET /vacinas/{id}` | [`read_vacina`](#main-py-read-vacina) | main.py:453 | Devolve uma vacina pelo id e responde 404 se ela não existir |
| `PUT /vacinas/{id}` | [`put_vacina`](#main-py-put-vacina) | main.py:458 | Substitui os dados de uma vacina existente |
| `GET /veterinarios` | [`list_vets`](#main-py-list-vets) | main.py:259 | Lista todos os veterinários em ordem crescente de id |
| `POST /veterinarios` | [`create_vet`](#main-py-create-vet) | main.py:252 | Cria um veterinário, recusando com 409 um CRMV já cadastrado |
| `GET /veterinarios/{id}` | [`read_vet`](#main-py-read-vet) | main.py:264 | Devolve um veterinário pelo id |

## Regras de negócio

Onde cada regra da especificação está implementada.

| Regra | Implementada em |
| --- | --- |
| Agendamentos | [`AgendIn`](#main-py-agendin), [`CancelIn`](#main-py-cancelin), [`GET /agendamentos/{id}`](#main-py-read-agend), [`GET /agendamentos`](#main-py-list-agend), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend) |
| Agendamentos 1 | [`POST /agendamentos`](#main-py-create-agend) |
| Agendamentos 2 | [`POST /agendamentos`](#main-py-create-agend) |
| Agendamentos 3 | [`POST /agendamentos`](#main-py-create-agend) |
| Agendamentos 4 | [`hours`](#main-py-hours), [`POST /agendamentos`](#main-py-create-agend) |
| Agendamentos 5 | [`POST /agendamentos`](#main-py-create-agend) |
| Atendimentos | [`Qty`](#main-py-qty), [`UsoIn`](#main-py-usoin), [`AtendIn`](#main-py-atendin), [`read_atend_row`](#main-py-read-atend-row), [`GET /atendimentos/{id}`](#main-py-read-atend) |
| Atendimentos 1 | [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend) |
| Atendimentos 2 | [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend) |
| Atendimentos 3 | [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend) |
| Atendimentos 4 | [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend) |
| Convenções gerais | [`DT`](#main-py-dt), [`err`](#main-py-err), [`get`](#main-py-get), [`insert`](#main-py-insert), [`update`](#main-py-update), [`parse`](#main-py-parse), [`filled`](#main-py-filled), [`Str`](#main-py-str), [`Day`](#main-py-day), [`Nat`](#main-py-nat), [`vacina_data`](#main-py-vacina-data), [`GET /vacinas/{id}`](#main-py-read-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas) |
| Faturas | [`faturas`](#tabela-faturas), [`CONSULTA`](#main-py-consulta), [`Qty`](#main-py-qty), [`ItemIn`](#main-py-itemin), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`fatura`](#main-py-fatura), [`item`](#main-py-item), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`GET /faturas/{id}`](#main-py-read-fatura), [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura) |
| Pets | [`not_future`](#main-py-not-future), [`PetIn`](#main-py-petin), [`POST /pets`](#main-py-create-pet), [`GET /pets/{id}`](#main-py-read-pet), [`PUT /pets/{id}`](#main-py-put-pet), [`DELETE /pets/{id}`](#main-py-delete-pet) |
| Produtos | [`nat`](#main-py-nat), [`Nat`](#main-py-nat), [`Qty`](#main-py-qty), [`ProdutoIn`](#main-py-produtoin), [`EntradaIn`](#main-py-entradain), [`POST /produtos`](#main-py-create-produto), [`GET /produtos`](#main-py-list-produtos), [`GET /produtos/{id}`](#main-py-read-produto), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto) |
| Restrições técnicas | [`db`](#main-py-db), [`tutores`](#tabela-tutores), [`pets`](#tabela-pets), [`veterinarios`](#tabela-veterinarios), [`produtos`](#tabela-produtos), [`agendamentos`](#tabela-agendamentos), [`atendimentos`](#tabela-atendimentos), [`app`](#main-py-app) |
| Tutores | [`has_at`](#main-py-has-at), [`TutorIn`](#main-py-tutorin), [`POST /tutores`](#main-py-create-tutor), [`GET /tutores`](#main-py-list-tutores), [`GET /tutores/{id}`](#main-py-read-tutor), [`PUT /tutores/{id}`](#main-py-put-tutor), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas) |
| Veterinários | [`VetIn`](#main-py-vetin), [`POST /veterinarios`](#main-py-create-vet), [`GET /veterinarios`](#main-py-list-vets), [`GET /veterinarios/{id}`](#main-py-read-vet) |

## Símbolos

### Rotas

<a id="main-py-create-tutor"></a>
#### `POST /tutores` → `create_tutor`

*main.py, linhas 160–162*

Cria um tutor e responde 201 com o registro criado.

Regras: Tutores

Usa: [`TutorIn`](#main-py-tutorin), [`app`](#main-py-app), [`insert`](#main-py-insert), [`tutores`](#tabela-tutores)

<a id="main-py-list-tutores"></a>
#### `GET /tutores` → `list_tutores`

*main.py, linhas 165–167*

Lista todos os tutores em ordem crescente de id.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`tutores`](#tabela-tutores)

<a id="main-py-read-tutor"></a>
#### `GET /tutores/{id}` → `read_tutor`

*main.py, linhas 170–172*

Devolve um tutor pelo id. Responde 404 se não existir.

Regras: Tutores

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`tutores`](#tabela-tutores)

<a id="main-py-put-tutor"></a>
#### `PUT /tutores/{id}` → `put_tutor`

*main.py, linhas 175–177*

Substitui os dados de um tutor pelo corpo recebido. Responde 404 se o tutor não existir.

Regras: Tutores

Usa: [`TutorIn`](#main-py-tutorin), [`app`](#main-py-app), [`update`](#main-py-update), [`tutores`](#tabela-tutores)

<a id="main-py-delete-tutor"></a>
#### `DELETE /tutores/{id}` → `delete_tutor`

*main.py, linhas 180–188*

Remove o tutor, mas só se ele não tiver pets. Responde 404 se não existir, 409 se tiver pets e 204 quando remove. Ao remover, também apaga o registro de plano do tutor na tabela planos; as faturas do tutor não são apagadas.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`pets`](#tabela-pets), [`planos`](#tabela-planos), [`tutores`](#tabela-tutores)

<a id="main-py-read-plano"></a>
#### `GET /tutores/{id}/plano` → `read_plano`

*main.py, linhas 196–199*

Rota GET /tutores/{id}/plano. Responde 404 se o tutor não existir; caso contrário, devolve o plano atual do tutor, ou 'nenhum' quando ele não tem plano registrado.

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`plano_de`](#main-py-plano-de), [`tutores`](#tabela-tutores)

<a id="main-py-put-plano"></a>
#### `PUT /tutores/{id}/plano` → `put_plano`

*main.py, linhas 202–207*

Rota PUT /tutores/{id}/plano. Responde 404 se o tutor não existir; caso contrário, grava ou substitui o plano do tutor e devolve o plano resultante. Valores diferentes de nenhum, prata e ouro são recusados com 422.

Usa: [`PlanoIn`](#main-py-planoin), [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`plano_de`](#main-py-plano-de), [`planos`](#tabela-planos), [`tutores`](#tabela-tutores)

<a id="main-py-tutor-pets"></a>
#### `GET /tutores/{id}/pets` → `tutor_pets`

*main.py, linhas 210–213*

Lista os pets do tutor. Responde 404 se o tutor não existir.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-tutor-faturas"></a>
#### `GET /tutores/{id}/faturas` → `tutor_faturas`

*main.py, linhas 216–219*

Lista as faturas do tutor com itens e total calculados. Responde 404 se o tutor não existir.

Regras: Tutores, Faturas

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`faturas`](#tabela-faturas), [`tutores`](#tabela-tutores)

<a id="main-py-create-pet"></a>
#### `POST /pets` → `create_pet`

*main.py, linhas 222–225*

Cria um pet depois de confirmar que o tutor informado existe. Responde 404 se o tutor não existir e 201 em caso de sucesso.

Regras: Pets

Usa: [`PetIn`](#main-py-petin), [`app`](#main-py-app), [`get`](#main-py-get), [`insert`](#main-py-insert), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-read-pet"></a>
#### `GET /pets/{id}` → `read_pet`

*main.py, linhas 228–230*

Devolve um pet pelo id. Responde 404 se não existir.

Regras: Pets

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`pets`](#tabela-pets)

<a id="main-py-put-pet"></a>
#### `PUT /pets/{id}` → `put_pet`

*main.py, linhas 233–237*

Atualiza um pet. Confere se o pet existe e se o novo tutor_id existe, respondendo 404 em qualquer um dos casos.

Regras: Pets

Usa: [`PetIn`](#main-py-petin), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-delete-pet"></a>
#### `DELETE /pets/{id}` → `delete_pet`

*main.py, linhas 240–249*

Remove o pet e responde 204 somente se ele não tiver agendamentos nem vacinas; responde 404 se o pet não existir e 409 se houver agendamentos ou vacinas. A especificação bloqueia a remoção apenas por agendamentos, então a checagem de vacinas diverge do SPEC.

Regras: Pets

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`agendamentos`](#tabela-agendamentos), [`pets`](#tabela-pets), [`vacinas`](#tabela-vacinas)

<a id="main-py-create-vet"></a>
#### `POST /veterinarios` → `create_vet`

*main.py, linhas 252–256*

Cria um veterinário, recusando com 409 um CRMV já cadastrado. Responde 201 em caso de sucesso.

Regras: Veterinários

Usa: [`VetIn`](#main-py-vetin), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`insert`](#main-py-insert), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-list-vets"></a>
#### `GET /veterinarios` → `list_vets`

*main.py, linhas 259–261*

Lista todos os veterinários em ordem crescente de id.

Regras: Veterinários

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-read-vet"></a>
#### `GET /veterinarios/{id}` → `read_vet`

*main.py, linhas 264–266*

Devolve um veterinário pelo id. Responde 404 se não existir.

Regras: Veterinários

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-create-produto"></a>
#### `POST /produtos` → `create_produto`

*main.py, linhas 269–271*

Cria um produto e responde 201 com o registro criado.

Regras: Produtos

Usa: [`ProdutoIn`](#main-py-produtoin), [`app`](#main-py-app), [`insert`](#main-py-insert), [`produtos`](#tabela-produtos)

<a id="main-py-list-produtos"></a>
#### `GET /produtos` → `list_produtos`

*main.py, linhas 274–276*

Lista todos os produtos em ordem crescente de id.

Regras: Produtos

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`produtos`](#tabela-produtos)

<a id="main-py-read-produto"></a>
#### `GET /produtos/{id}` → `read_produto`

*main.py, linhas 279–281*

Devolve um produto pelo id. Responde 404 se não existir.

Regras: Produtos

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`produtos`](#tabela-produtos)

<a id="main-py-entrada-produto"></a>
#### `POST /produtos/{id}/entrada` → `entrada_produto`

*main.py, linhas 284–286*

Soma a quantidade informada ao estoque do produto e devolve o produto atualizado. Responde 404 se não existir.

Regras: Produtos

Usa: [`EntradaIn`](#main-py-entradain), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`produtos`](#tabela-produtos)

<a id="main-py-create-agend"></a>
#### `POST /agendamentos` → `create_agend`

*main.py, linhas 293–318*

Cria um agendamento com status agendado. Verifica, nesta ordem: se pet e veterinário existem (404), se a duração é múltiplo de 15 entre 15 e 120 (422), se o início é futuro (422), se o intervalo cabe no expediente do mesmo dia (422) e se há conflito com agendamentos agendado ou concluído do mesmo veterinário (409). Os intervalos são semiabertos: uma consulta que termina às 10:30 não conflita com outra que começa às 10:30, e agendamentos cancelados liberam o horário. O fim é o início mais a duração.

Regras: Agendamentos 1, Agendamentos 2, Agendamentos 3, Agendamentos 4, Agendamentos 5

Usa: [`AgendIn`](#main-py-agendin), [`DT`](#main-py-dt), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`hours`](#main-py-hours), [`insert`](#main-py-insert), [`agendamentos`](#tabela-agendamentos), [`pets`](#tabela-pets), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-read-agend"></a>
#### `GET /agendamentos/{id}` → `read_agend`

*main.py, linhas 321–323*

Devolve um agendamento pelo id. Responde 404 se não existir.

Regras: Agendamentos

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`agendamentos`](#tabela-agendamentos)

<a id="main-py-list-agend"></a>
#### `GET /agendamentos` → `list_agend`

*main.py, linhas 326–332*

Lista agendamentos em ordem de início, com filtros opcionais por veterinário e por dia (comparando a data do início).

Regras: Agendamentos

Usa: [`Day`](#main-py-day), [`app`](#main-py-app), [`db`](#main-py-db), [`agendamentos`](#tabela-agendamentos)

<a id="main-py-cancel-agend"></a>
#### `POST /agendamentos/{id}/cancelar` → `cancel_agend`

*main.py, linhas 338–351*

Cancela um agendamento com status agendado, respondendo 404 se ele não existir e 409 se o status for outro. Usa o momento informado no corpo ou o momento atual; se faltarem menos de 12 horas até o início, o status vira cancelado_tardio e é criada uma fatura aberta, sem atendimento, para o tutor do pet, com um item de taxa de cancelamento de TAXA_CANCELAMENTO; caso contrário, o status vira cancelado e nenhuma fatura é criada. Diverge da especificação no limite, que é de 24 horas, e na cobrança da taxa, que a especificação não prevê.

Regras: Agendamentos

Usa: [`CancelIn`](#main-py-cancelin), [`DT`](#main-py-dt), [`TAXA_CANCELAMENTO`](#main-py-taxa-cancelamento), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`item`](#main-py-item), [`update`](#main-py-update), [`agendamentos`](#tabela-agendamentos), [`faturas`](#tabela-faturas), [`pets`](#tabela-pets)

<a id="main-py-create-atend"></a>
#### `POST /agendamentos/{id}/atendimento` → `create_atend`

*main.py, linhas 365–395*

Registra o atendimento de um agendamento. Responde 404 se o agendamento ou algum produto não existir e 409 se o agendamento não estiver 'agendado' ou se algum produto não tiver estoque suficiente, caso em que nada é alterado; o estoque é checado pela soma das quantidades de cada produto. No sucesso, marca o agendamento como concluido, baixa o estoque, cria uma fatura aberta para o tutor do pet com o item de consulta e um item por entrada de produto, na ordem enviada. O código também aplica desconto conforme o plano do tutor, o que diverge da especificação.

Regras: Atendimentos 1, Atendimentos 2, Atendimentos 3, Atendimentos 4, Faturas

Usa: [`AtendIn`](#main-py-atendin), [`CONSULTA`](#main-py-consulta), [`DESCONTOS`](#main-py-descontos), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`item`](#main-py-item), [`plano_de`](#main-py-plano-de), [`read_atend_row`](#main-py-read-atend-row), [`agendamentos`](#tabela-agendamentos), [`atendimentos`](#tabela-atendimentos), [`faturas`](#tabela-faturas), [`pets`](#tabela-pets), [`produtos`](#tabela-produtos)

<a id="main-py-read-atend"></a>
#### `GET /atendimentos/{id}` → `read_atend`

*main.py, linhas 404–406*

Devolve um atendimento pelo id. Responde 404 se não existir.

Regras: Atendimentos

Usa: [`app`](#main-py-app), [`read_atend_row`](#main-py-read-atend-row)

<a id="main-py-read-fatura"></a>
#### `GET /faturas/{id}` → `read_fatura`

*main.py, linhas 409–411*

Devolve uma fatura pelo id, com itens e total calculados. Responde 404 se não existir.

Regras: Faturas

Usa: [`app`](#main-py-app), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`faturas`](#tabela-faturas)

<a id="main-py-add-item"></a>
#### `POST /faturas/{id}/itens` → `add_item`

*main.py, linhas 414–420*

Acrescenta um item avulso à fatura e recalcula o total. Responde 404 se a fatura não existir e 409 se ela já estiver paga.

Regras: Faturas

Usa: [`ItemIn`](#main-py-itemin), [`app`](#main-py-app), [`err`](#main-py-err), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`item`](#main-py-item), [`update`](#main-py-update), [`faturas`](#tabela-faturas)

<a id="main-py-pay-fatura"></a>
#### `POST /faturas/{id}/pagar` → `pay_fatura`

*main.py, linhas 423–427*

Marca a fatura como paga. Responde 404 se não existir e 409 se já estiver paga.

Regras: Faturas

Usa: [`app`](#main-py-app), [`err`](#main-py-err), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`update`](#main-py-update), [`faturas`](#tabela-faturas)

<a id="main-py-create-vacina"></a>
#### `POST /vacinas` → `create_vacina`

*main.py, linhas 442–444*

Cria uma vacina em `POST /vacinas` e responde 201 com o registro inserido. A rota não existe na especificação; a validação e o cálculo do reforço ficam em `vacina_data`.

Usa: [`VacinaIn`](#main-py-vacinain), [`app`](#main-py-app), [`insert`](#main-py-insert), [`vacina_data`](#main-py-vacina-data), [`vacinas`](#tabela-vacinas)

<a id="main-py-reforcos-pendentes"></a>
#### `GET /vacinas/reforcos-pendentes` → `reforcos_pendentes`

*main.py, linhas 447–450*

Lista as vacinas cujo `data_reforco` é menor ou igual à data obrigatória informada no parâmetro `ate`, ordenadas por data de reforço e depois por id. Não há tratamento próprio de erro: parâmetro ausente ou inválido é rejeitado pelo FastAPI com 422. A rota não consta na especificação.

Usa: [`Day`](#main-py-day), [`app`](#main-py-app), [`db`](#main-py-db), [`vacinas`](#tabela-vacinas)

<a id="main-py-read-vacina"></a>
#### `GET /vacinas/{id}` → `read_vacina`

*main.py, linhas 453–455*

Devolve uma vacina pelo id e responde 404 se ela não existir. A rota não consta na especificação.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`vacinas`](#tabela-vacinas)

<a id="main-py-put-vacina"></a>
#### `PUT /vacinas/{id}` → `put_vacina`

*main.py, linhas 458–461*

Substitui os dados de uma vacina existente. Primeiro confirma que o id existe (404) e depois recalcula e grava os dados pelo mesmo caminho do POST, incluindo as validações de pet, veterinário e data. A rota não consta na especificação.

Regras: Convenções gerais

Usa: [`VacinaIn`](#main-py-vacinain), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`vacina_data`](#main-py-vacina-data), [`vacinas`](#tabela-vacinas)

<a id="main-py-delete-vacina"></a>
#### `DELETE /vacinas/{id}` → `delete_vacina`

*main.py, linhas 464–469*

Remove a vacina pelo id e responde 204 sem corpo; responde 404 se ela não existir. Não há nenhuma regra de bloqueio. A rota não consta na especificação.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`vacinas`](#tabela-vacinas)

<a id="main-py-pet-vacinas"></a>
#### `GET /pets/{pet_id}/vacinas` → `pet_vacinas`

*main.py, linhas 472–476*

Lista as vacinas de um pet, da aplicação mais recente para a mais antiga, com desempate por id. Responde 404 se o pet não existir. A especificação não define esta rota nem essa ordenação, que diverge do padrão de ordenação crescente por id das convenções.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`pets`](#tabela-pets), [`vacinas`](#tabela-vacinas)

### Funções auxiliares

<a id="main-py-err"></a>
#### `err`

*main.py, linhas 28–29*

Interrompe a rota lançando um erro HTTP com o código e a mensagem dados, que o FastAPI devolve como {"detail": "<mensagem>"}. Os 422 da validação automática dos modelos não passam por aqui e têm o formato próprio do FastAPI.

Regras: Convenções gerais

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`get`](#main-py-get), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`vacina_data`](#main-py-vacina-data)

<a id="main-py-get"></a>
#### `get`

*main.py, linhas 32–34*

Busca um registro de uma tabela pelo id e o devolve como dicionário. Se não existir, responde 404.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`err`](#main-py-err)

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`insert`](#main-py-insert), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /agendamentos/{id}`](#main-py-read-agend), [`read_atend_row`](#main-py-read-atend-row), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`GET /produtos/{id}`](#main-py-read-produto), [`GET /tutores/{id}`](#main-py-read-tutor), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /veterinarios/{id}`](#main-py-read-vet), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`update`](#main-py-update), [`vacina_data`](#main-py-vacina-data)

<a id="main-py-insert"></a>
#### `insert`

*main.py, linhas 37–40*

Grava uma nova linha na tabela com os campos recebidos e devolve o registro criado, já com o id gerado.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`get`](#main-py-get)

Usado por: [`POST /agendamentos`](#main-py-create-agend), [`POST /pets`](#main-py-create-pet), [`POST /produtos`](#main-py-create-produto), [`POST /tutores`](#main-py-create-tutor), [`POST /vacinas`](#main-py-create-vacina), [`POST /veterinarios`](#main-py-create-vet)

<a id="main-py-update"></a>
#### `update`

*main.py, linhas 43–47*

Atualiza os campos informados de um registro existente e devolve o registro atualizado. Se o registro não existir, responde 404.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`get`](#main-py-get)

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}`](#main-py-put-tutor), [`PUT /vacinas/{id}`](#main-py-put-vacina)

<a id="main-py-parse"></a>
#### `parse`

*main.py, linhas 50–57*

Cria um validador que aceita um texto somente se ele seguir o formato de data ou hora indicado. Caso contrário, a validação falha com 422.

Regras: Convenções gerais

Usado por: [`AgendIn`](#main-py-agendin), [`CancelIn`](#main-py-cancelin), [`Day`](#main-py-day)

<a id="main-py-filled"></a>
#### `filled`

*main.py, linhas 60–63*

Recusa textos vazios ou formados apenas por espaços.

Regras: Convenções gerais

Usado por: [`Str`](#main-py-str), [`has_at`](#main-py-has-at)

<a id="main-py-has-at"></a>
#### `has_at`

*main.py, linhas 66–69*

Valida o email do tutor: o texto precisa conter @ e não pode ser vazio.

Regras: Tutores

Usa: [`filled`](#main-py-filled)

Usado por: [`TutorIn`](#main-py-tutorin)

<a id="main-py-not-future"></a>
#### `not_future`

*main.py, linhas 72–75*

Recusa a data de nascimento do pet quando ela é posterior a hoje. Aceita ausência de data.

Regras: Pets

Usado por: [`PetIn`](#main-py-petin), [`VacinaIn`](#main-py-vacinain)

<a id="main-py-nat"></a>
#### `nat`

*main.py, linhas 82–85*

Recusa números negativos.

Regras: Produtos

Usado por: [`Nat`](#main-py-nat), [`Qty`](#main-py-qty), [`VacinaIn`](#main-py-vacinain)

<a id="main-py-plano-de"></a>
#### `plano_de`

*main.py, linhas 191–193*

Lê o plano do tutor na tabela planos e devolve um objeto com tutor_id e plano. Se não houver registro, devolve 'nenhum'. Não verifica se o tutor existe.

Usa: [`db`](#main-py-db), [`planos`](#tabela-planos)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`GET /tutores/{id}/plano`](#main-py-read-plano)

<a id="main-py-hours"></a>
#### `hours`

*main.py, linhas 289–290*

Informa o horário de funcionamento do dia da semana: segunda a sexta das 8 às 18, sábado das 8 às 12 e domingo fechado (sem horário).

Regras: Agendamentos 4

Usado por: [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-fatura"></a>
#### `fatura`

*main.py, linhas 354–358*

Prepara uma fatura para resposta: converte os itens de texto JSON em lista, trata desconto ausente como 0 e calcula o total como soma dos totais dos itens menos desconto_centavos. A especificação define o total apenas como soma dos itens, sem desconto; nesse ponto o código diverge dela.

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas)

<a id="main-py-item"></a>
#### `item`

*main.py, linhas 361–362*

Monta um item de fatura com descrição, quantidade, valor unitário e total (quantidade vezes valor unitário).

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-read-atend-row"></a>
#### `read_atend_row`

*main.py, linhas 398–401*

Busca um atendimento e converte a lista de produtos de texto JSON para lista. Responde 404 se não existir.

Regras: Atendimentos

Usa: [`get`](#main-py-get), [`atendimentos`](#tabela-atendimentos), [`produtos`](#tabela-produtos)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`GET /atendimentos/{id}`](#main-py-read-atend)

<a id="main-py-vacina-data"></a>
#### `vacina_data`

*main.py, linhas 430–439*

Monta o registro a ser gravado. Confirma que o pet e o veterinário existem (404 se não existirem), calcula `data_reforco` somando `intervalo_reforco_dias` à data de aplicação e devolve o dicionário. Se a soma estourar o limite de data, responde 422 com a mensagem "intervalo muito grande".

Regras: Convenções gerais

Usa: [`err`](#main-py-err), [`get`](#main-py-get), [`pets`](#tabela-pets), [`veterinarios`](#tabela-veterinarios)

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina)

### Modelos de entrada

<a id="main-py-tutorin"></a>
#### `TutorIn`

*main.py, linhas 92–95*

Corpo aceito para criar e atualizar tutores: nome obrigatório, email com @ e telefone opcional.

Regras: Tutores

Usa: [`Str`](#main-py-str), [`has_at`](#main-py-has-at)

Usado por: [`POST /tutores`](#main-py-create-tutor), [`PUT /tutores/{id}`](#main-py-put-tutor)

<a id="main-py-planoin"></a>
#### `PlanoIn`

*main.py, linhas 98–99*

Modelo do corpo do PUT de plano. Aceita somente os valores 'nenhum', 'prata' ou 'ouro'; qualquer outro valor é rejeitado pela validação automática do FastAPI com 422.

Usado por: [`PUT /tutores/{id}/plano`](#main-py-put-plano)

<a id="main-py-petin"></a>
#### `PetIn`

*main.py, linhas 102–106*

Corpo aceito para criar e atualizar pets: nome, espécie entre cao, gato ou outro, tutor_id inteiro e data de nascimento opcional que não pode ser futura.

Regras: Pets

Usa: [`Day`](#main-py-day), [`Str`](#main-py-str), [`not_future`](#main-py-not-future)

Usado por: [`POST /pets`](#main-py-create-pet), [`PUT /pets/{id}`](#main-py-put-pet)

<a id="main-py-vetin"></a>
#### `VetIn`

*main.py, linhas 109–111*

Corpo aceito para criar veterinários: nome e crmv obrigatórios.

Regras: Veterinários

Usa: [`Str`](#main-py-str)

Usado por: [`POST /veterinarios`](#main-py-create-vet)

<a id="main-py-produtoin"></a>
#### `ProdutoIn`

*main.py, linhas 114–118*

Corpo aceito para criar produtos: nome obrigatório e preço, estoque e estoque mínimo como inteiros não negativos.

Regras: Produtos

Usa: [`Nat`](#main-py-nat), [`Str`](#main-py-str)

Usado por: [`POST /produtos`](#main-py-create-produto)

<a id="main-py-entradain"></a>
#### `EntradaIn`

*main.py, linhas 121–122*

Corpo da entrada de estoque: quantidade positiva a somar ao estoque do produto.

Regras: Produtos

Usa: [`Qty`](#main-py-qty)

Usado por: [`POST /produtos/{id}/entrada`](#main-py-entrada-produto)

<a id="main-py-vacinain"></a>
#### `VacinaIn`

*main.py, linhas 125–130*

Modelo de entrada para vacinas. Exige `pet_id` e `veterinario_id` como inteiros estritos, `nome_vacina`, `data_aplicacao` (validada para não ser futura) e `intervalo_reforco_dias`, que passa por um validador com a expressão `nat(val - 1) + 1`. A função `nat` não aparece no trecho, então a faixa exata aceita para o intervalo não pode ser confirmada aqui.

Usa: [`Day`](#main-py-day), [`Str`](#main-py-str), [`nat`](#main-py-nat), [`not_future`](#main-py-not-future)

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina)

<a id="main-py-agendin"></a>
#### `AgendIn`

*main.py, linhas 133–137*

Corpo para criar agendamento: pet_id, veterinario_id, início no formato data-hora e duração em minutos, com padrão 30.

Regras: Agendamentos

Usa: [`DT`](#main-py-dt), [`parse`](#main-py-parse)

Usado por: [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-cancelin"></a>
#### `CancelIn`

*main.py, linhas 140–141*

Corpo opcional do cancelamento. Se trouxer momento, ele é usado no lugar da hora atual para decidir se o cancelamento é tardio.

Regras: Agendamentos

Usa: [`DT`](#main-py-dt), [`parse`](#main-py-parse)

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend)

<a id="main-py-usoin"></a>
#### `UsoIn`

*main.py, linhas 144–146*

Um produto usado no atendimento, com produto_id e quantidade positiva.

Regras: Atendimentos

Usa: [`Qty`](#main-py-qty)

Usado por: [`AtendIn`](#main-py-atendin)

<a id="main-py-atendin"></a>
#### `AtendIn`

*main.py, linhas 149–151*

Corpo do atendimento: anotações, que podem ser vazias, e a lista de produtos usados, que também pode ser vazia.

Regras: Atendimentos

Usa: [`UsoIn`](#main-py-usoin)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-itemin"></a>
#### `ItemIn`

*main.py, linhas 154–157*

Corpo de um item avulso para acrescentar a uma fatura: descrição, quantidade positiva e valor unitário não negativo.

Regras: Faturas

Usa: [`Nat`](#main-py-nat), [`Qty`](#main-py-qty), [`Str`](#main-py-str)

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item)

### Constantes e configuração

<a id="main-py-db"></a>
#### `db`

*main.py, linha 7*

Conexão SQLite única, criada na importação do módulo, usada por todas as rotas. O caminho do arquivo vem da variável de ambiente DB_PATH (padrão vetclinic.db).

Regras: Restrições técnicas

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`get`](#main-py-get), [`insert`](#main-py-insert), [`GET /agendamentos`](#main-py-list-agend), [`GET /produtos`](#main-py-list-produtos), [`GET /tutores`](#main-py-list-tutores), [`GET /veterinarios`](#main-py-list-vets), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas), [`plano_de`](#main-py-plano-de), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`update`](#main-py-update)

<a id="main-py-app"></a>
#### `app`

*main.py, linha 22*

Aplicação FastAPI que registra todas as rotas. É o objeto que o uvicorn carrega como main:app.

Regras: Restrições técnicas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`POST /produtos`](#main-py-create-produto), [`POST /tutores`](#main-py-create-tutor), [`POST /vacinas`](#main-py-create-vacina), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`GET /agendamentos`](#main-py-list-agend), [`GET /produtos`](#main-py-list-produtos), [`GET /tutores`](#main-py-list-tutores), [`GET /veterinarios`](#main-py-list-vets), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`PUT /tutores/{id}`](#main-py-put-tutor), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /agendamentos/{id}`](#main-py-read-agend), [`GET /atendimentos/{id}`](#main-py-read-atend), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`GET /produtos/{id}`](#main-py-read-produto), [`GET /tutores/{id}`](#main-py-read-tutor), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /veterinarios/{id}`](#main-py-read-vet), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets)

<a id="main-py-dt"></a>
#### `DT`

*main.py, linha 23*

Formato de data e hora do sistema (AAAA-MM-DDTHH:MM), sem segundos e sem fuso. Usado em início de agendamento e momento de cancelamento.

Regras: Convenções gerais

Usado por: [`AgendIn`](#main-py-agendin), [`CancelIn`](#main-py-cancelin), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-consulta"></a>
#### `CONSULTA`

*main.py, linha 24*

Valor fixo da consulta, 15000 centavos (R$ 150,00). É sempre o primeiro item da fatura de um atendimento.

Regras: Faturas

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-descontos"></a>
#### `DESCONTOS`

*main.py, linha 25*

Dicionário que associa cada plano ao percentual de desconto: nenhum 0%, prata 10% e ouro 20%. É usado na criação do atendimento para calcular o desconto sobre o valor da consulta. A especificação não define descontos, então este comportamento diverge dela.

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-str"></a>
#### `Str`

*main.py, linha 78*

Tipo de texto obrigatório. Campos como nome e crmv usam este tipo, que recusa vazio ou só espaços.

Regras: Convenções gerais

Usa: [`filled`](#main-py-filled)

Usado por: [`ItemIn`](#main-py-itemin), [`PetIn`](#main-py-petin), [`ProdutoIn`](#main-py-produtoin), [`TutorIn`](#main-py-tutorin), [`VacinaIn`](#main-py-vacinain), [`VetIn`](#main-py-vetin)

<a id="main-py-day"></a>
#### `Day`

*main.py, linha 79*

Tipo de data no formato AAAA-MM-DD, validado pelo formato. Usado na data de nascimento e no filtro de agenda por dia.

Regras: Convenções gerais

Usa: [`parse`](#main-py-parse)

Usado por: [`PetIn`](#main-py-petin), [`VacinaIn`](#main-py-vacinain), [`GET /agendamentos`](#main-py-list-agend), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes)

<a id="main-py-nat"></a>
#### `Nat`

*main.py, linha 88*

Inteiro não negativo, sem aceitar decimais ou booleanos. Usado em preço e estoques dos produtos.

Regras: Produtos, Convenções gerais

Usa: [`nat`](#main-py-nat)

Usado por: [`ItemIn`](#main-py-itemin), [`ProdutoIn`](#main-py-produtoin)

<a id="main-py-qty"></a>
#### `Qty`

*main.py, linha 89*

Inteiro estritamente positivo, usado em quantidades de entrada de estoque, de uso em atendimento e de item de fatura. Zero ou valor negativo geram 422.

Regras: Produtos, Atendimentos, Faturas

Usa: [`nat`](#main-py-nat)

Usado por: [`EntradaIn`](#main-py-entradain), [`ItemIn`](#main-py-itemin), [`UsoIn`](#main-py-usoin)

<a id="main-py-taxa-cancelamento"></a>
#### `TAXA_CANCELAMENTO`

*main.py, linha 335*

Valor fixo da taxa de cancelamento tardio, em centavos (5000 centavos, ou R$ 50,00). A especificação não define essa taxa; a constante é usada apenas por cancel_agend ao gerar a fatura de cancelamento tardio.

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend)

### Tabelas

<a id="tabela-tutores"></a>
#### `tutores`

*main.py, linha 10*

Tabela dos tutores, donos dos pets, com nome, email e telefone opcional. É criada na inicialização se não existir.

Regras: Restrições técnicas

Usado por: [`POST /pets`](#main-py-create-pet), [`POST /tutores`](#main-py-create-tutor), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`GET /tutores`](#main-py-list-tutores), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`PUT /tutores/{id}`](#main-py-put-tutor), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`GET /tutores/{id}`](#main-py-read-tutor), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets)

<a id="tabela-pets"></a>
#### `pets`

*main.py, linha 11*

Tabela dos pets, cada um ligado a um tutor por tutor_id. Guarda espécie e data de nascimento opcional.

Regras: Restrições técnicas

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`vacina_data`](#main-py-vacina-data)

<a id="tabela-veterinarios"></a>
#### `veterinarios`

*main.py, linha 12*

Tabela dos veterinários, com nome e CRMV. O CRMV é único no banco, além da verificação feita pela rota.

Regras: Restrições técnicas

Usado por: [`POST /agendamentos`](#main-py-create-agend), [`POST /veterinarios`](#main-py-create-vet), [`GET /veterinarios`](#main-py-list-vets), [`GET /veterinarios/{id}`](#main-py-read-vet), [`vacina_data`](#main-py-vacina-data)

<a id="tabela-produtos"></a>
#### `produtos`

*main.py, linha 13*

Tabela dos produtos, com preço em centavos, estoque atual e estoque mínimo.

Regras: Restrições técnicas

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /produtos`](#main-py-create-produto), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`GET /produtos`](#main-py-list-produtos), [`read_atend_row`](#main-py-read-atend-row), [`GET /produtos/{id}`](#main-py-read-produto)

<a id="tabela-agendamentos"></a>
#### `agendamentos`

*main.py, linha 14*

Tabela das consultas agendadas, com pet, veterinário, início, fim calculado, duração e status. O campo fim é gravado no momento da criação.

Regras: Restrições técnicas

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`DELETE /pets/{id}`](#main-py-delete-pet), [`GET /agendamentos`](#main-py-list-agend), [`GET /agendamentos/{id}`](#main-py-read-agend)

<a id="tabela-atendimentos"></a>
#### `atendimentos`

*main.py, linha 15*

Tabela dos atendimentos realizados, com anotações, lista de produtos usados (guardada como texto JSON) e id da fatura gerada.

Regras: Restrições técnicas

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`read_atend_row`](#main-py-read-atend-row)

<a id="tabela-faturas"></a>
#### `faturas`

*main.py, linha 16*

Tabela das faturas, com tutor, atendimento de origem opcional, status, itens (guardados como texto JSON) e desconto_centavos, que registra o desconto aplicado. O campo desconto_centavos não está na especificação.

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas)

<a id="tabela-planos"></a>
#### `planos`

*main.py, linha 17*

Tabela que guarda o plano de desconto de cada tutor, com no máximo uma linha por tutor (tutor_id é a chave primária). Quando o tutor não tem linha, o plano considerado é 'nenhum'. A especificação não prevê planos de desconto.

Usado por: [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`plano_de`](#main-py-plano-de), [`PUT /tutores/{id}/plano`](#main-py-put-plano)

<a id="tabela-vacinas"></a>
#### `vacinas`

*main.py, linha 18*

Tabela SQLite que guarda as vacinas aplicadas em pets: identificadores do pet e do veterinário, nome da vacina, data de aplicação, intervalo de reforço em dias e data do reforço calculada. Não declara chaves estrangeiras nem unicidade; a integridade depende das checagens feitas nas rotas. A especificação não menciona vacinas.

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`GET /pets/{pet_id}/vacinas`](#main-py-pet-vacinas), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes)
