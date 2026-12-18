# Mapa do código: estudo2-cadeia-9_pl2ve4

Gerado por `visao.py` a partir do código. Não edite à mão: o código é a fonte da verdade.

81 símbolos em 1 arquivo(s).

## Rotas

| Rota | Função | Onde | O que faz |
| --- | --- | --- | --- |
| `GET /agendamentos` | [`list_agend`](#main-py-list-agend) | main.py:373 | Lista agendamentos em ordem de início, com filtros opcionais por veterinário e por dia (comparando a data do início) |
| `POST /agendamentos` | [`create_agend`](#main-py-create-agend) | main.py:340 | Cria um agendamento com status agendado |
| `GET /agendamentos/{id}` | [`read_agend`](#main-py-read-agend) | main.py:368 | Devolve um agendamento pelo id |
| `POST /agendamentos/{id}/atendimento` | [`create_atend`](#main-py-create-atend) | main.py:408 | Registra o atendimento de um agendamento |
| `POST /agendamentos/{id}/cancelar` | [`cancel_agend`](#main-py-cancel-agend) | main.py:382 | Cancela um agendamento com status 'agendado' e responde 404 se ele não existir ou 409 se o status for outro |
| `GET /atendimentos/{id}` | [`read_atend`](#main-py-read-atend) | main.py:447 | Devolve um atendimento pelo id |
| `GET /faturas/{id}` | [`read_fatura`](#main-py-read-fatura) | main.py:452 | Devolve uma fatura pelo id, com itens e total calculados |
| `POST /faturas/{id}/itens` | [`add_item`](#main-py-add-item) | main.py:457 | Acrescenta um item avulso à fatura e recalcula o total |
| `POST /faturas/{id}/pagar` | [`pay_fatura`](#main-py-pay-fatura) | main.py:466 | Marca a fatura como paga |
| `POST /pets` | [`create_pet`](#main-py-create-pet) | main.py:223 | Cria um pet depois de confirmar que o tutor informado existe |
| `DELETE /pets/{id}` | [`delete_pet`](#main-py-delete-pet) | main.py:241 | Rota DELETE /pets/{id}: responde 404 se o pet não existir e 409 se ele tiver agendamentos, sem remover nada nesse caso |
| `GET /pets/{id}` | [`read_pet`](#main-py-read-pet) | main.py:229 | Devolve um pet pelo id |
| `PUT /pets/{id}` | [`put_pet`](#main-py-put-pet) | main.py:234 | Atualiza um pet |
| `GET /pets/{id}/vacinas` | [`pet_vacinas`](#main-py-pet-vacinas) | main.py:293 | Rota GET /pets/{id}/vacinas: confirma que o pet existe e devolve as vacinas dele, ordenadas pela data de aplicação em ordem decrescente e depois por id |
| `GET /produtos` | [`list_produtos`](#main-py-list-produtos) | main.py:321 | Lista todos os produtos em ordem crescente de id |
| `POST /produtos` | [`create_produto`](#main-py-create-produto) | main.py:316 | Cria um produto e responde 201 com o registro criado |
| `GET /produtos/{id}` | [`read_produto`](#main-py-read-produto) | main.py:326 | Devolve um produto pelo id |
| `POST /produtos/{id}/entrada` | [`entrada_produto`](#main-py-entrada-produto) | main.py:331 | Soma a quantidade informada ao estoque do produto e devolve o produto atualizado |
| `GET /tutores` | [`list_tutores`](#main-py-list-tutores) | main.py:167 | Lista todos os tutores em ordem crescente de id |
| `POST /tutores` | [`create_tutor`](#main-py-create-tutor) | main.py:162 | Cria um tutor e responde 201 com o registro criado |
| `DELETE /tutores/{id}` | [`delete_tutor`](#main-py-delete-tutor) | main.py:182 | Remove o tutor, mas só se ele não tiver pets |
| `GET /tutores/{id}` | [`read_tutor`](#main-py-read-tutor) | main.py:172 | Devolve um tutor pelo id |
| `PUT /tutores/{id}` | [`put_tutor`](#main-py-put-tutor) | main.py:177 | Substitui os dados de um tutor pelo corpo recebido |
| `GET /tutores/{id}/faturas` | [`tutor_faturas`](#main-py-tutor-faturas) | main.py:198 | Lista as faturas do tutor com itens e total calculados |
| `GET /tutores/{id}/pets` | [`tutor_pets`](#main-py-tutor-pets) | main.py:192 | Lista os pets do tutor |
| `GET /tutores/{id}/plano` | [`read_plano`](#main-py-read-plano) | main.py:209 | Rota GET /tutores/{id}/plano: responde 404 se o tutor não existir e, caso contrário, devolve o tutor_id e o plano (nenhum, se nunca foi definido) |
| `PUT /tutores/{id}/plano` | [`put_plano`](#main-py-put-plano) | main.py:215 | Rota PUT /tutores/{id}/plano: responde 404 se o tutor não existir; caso contrário, grava ou substitui o plano do tutor e devolve o tutor_id com o plano |
| `POST /vacinas` | [`create_vacina`](#main-py-create-vacina) | main.py:263 | Rota POST /vacinas: valida e calcula a data de reforço com vacina_data e grava o registro, respondendo 201 com a vacina criada |
| `GET /vacinas/reforcos-pendentes` | [`reforcos_pendentes`](#main-py-reforcos-pendentes) | main.py:268 | Rota GET /vacinas/reforcos-pendentes: recebe a data limite ate e devolve as vacinas cuja data_reforco é menor ou igual a ela, ordenadas por data_reforco e depois por id |
| `DELETE /vacinas/{id}` | [`delete_vacina`](#main-py-delete-vacina) | main.py:285 | Rota DELETE /vacinas/{id}: confirma que a vacina existe, remove o registro e responde 204 sem corpo |
| `GET /vacinas/{id}` | [`read_vacina`](#main-py-read-vacina) | main.py:274 | Rota GET /vacinas/{id}: devolve a vacina pelo id usando a função get |
| `PUT /vacinas/{id}` | [`put_vacina`](#main-py-put-vacina) | main.py:279 | Rota PUT /vacinas/{id}: confirma que a vacina existe, valida o corpo com vacina_data e atualiza o registro, devolvendo a vacina atualizada |
| `GET /veterinarios` | [`list_vets`](#main-py-list-vets) | main.py:306 | Lista todos os veterinários em ordem crescente de id |
| `POST /veterinarios` | [`create_vet`](#main-py-create-vet) | main.py:299 | Cria um veterinário, recusando com 409 um CRMV já cadastrado |
| `GET /veterinarios/{id}` | [`read_vet`](#main-py-read-vet) | main.py:311 | Devolve um veterinário pelo id |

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
| Convenções gerais | [`DT`](#main-py-dt), [`err`](#main-py-err), [`get`](#main-py-get), [`insert`](#main-py-insert), [`update`](#main-py-update), [`parse`](#main-py-parse), [`filled`](#main-py-filled), [`Str`](#main-py-str), [`Day`](#main-py-day), [`Nat`](#main-py-nat), [`PlanoIn`](#main-py-planoin), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`vacina_data`](#main-py-vacina-data), [`GET /vacinas/{id}`](#main-py-read-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`DELETE /vacinas/{id}`](#main-py-delete-vacina) |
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

*main.py, linhas 162–164*

Cria um tutor e responde 201 com o registro criado.

Regras: Tutores

Usa: [`TutorIn`](#main-py-tutorin), [`app`](#main-py-app), [`insert`](#main-py-insert), [`tutores`](#tabela-tutores)

<a id="main-py-list-tutores"></a>
#### `GET /tutores` → `list_tutores`

*main.py, linhas 167–169*

Lista todos os tutores em ordem crescente de id.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`tutores`](#tabela-tutores)

<a id="main-py-read-tutor"></a>
#### `GET /tutores/{id}` → `read_tutor`

*main.py, linhas 172–174*

Devolve um tutor pelo id. Responde 404 se não existir.

Regras: Tutores

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`tutores`](#tabela-tutores)

<a id="main-py-put-tutor"></a>
#### `PUT /tutores/{id}` → `put_tutor`

*main.py, linhas 177–179*

Substitui os dados de um tutor pelo corpo recebido. Responde 404 se o tutor não existir.

Regras: Tutores

Usa: [`TutorIn`](#main-py-tutorin), [`app`](#main-py-app), [`update`](#main-py-update), [`tutores`](#tabela-tutores)

<a id="main-py-delete-tutor"></a>
#### `DELETE /tutores/{id}` → `delete_tutor`

*main.py, linhas 182–189*

Remove o tutor, mas só se ele não tiver pets. Responde 404 se não existir, 409 se tiver pets e 204 quando remove.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-tutor-pets"></a>
#### `GET /tutores/{id}/pets` → `tutor_pets`

*main.py, linhas 192–195*

Lista os pets do tutor. Responde 404 se o tutor não existir.

Regras: Tutores

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-tutor-faturas"></a>
#### `GET /tutores/{id}/faturas` → `tutor_faturas`

*main.py, linhas 198–201*

Lista as faturas do tutor com itens e total calculados. Responde 404 se o tutor não existir.

Regras: Tutores, Faturas

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`faturas`](#tabela-faturas), [`tutores`](#tabela-tutores)

<a id="main-py-read-plano"></a>
#### `GET /tutores/{id}/plano` → `read_plano`

*main.py, linhas 209–212*

Rota GET /tutores/{id}/plano: responde 404 se o tutor não existir e, caso contrário, devolve o tutor_id e o plano (nenhum, se nunca foi definido). Esta rota não consta na SPEC.md.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`plano_do_tutor`](#main-py-plano-do-tutor), [`tutores`](#tabela-tutores)

<a id="main-py-put-plano"></a>
#### `PUT /tutores/{id}/plano` → `put_plano`

*main.py, linhas 215–220*

Rota PUT /tutores/{id}/plano: responde 404 se o tutor não existir; caso contrário, grava ou substitui o plano do tutor e devolve o tutor_id com o plano. Esta rota não consta na SPEC.md.

Regras: Convenções gerais

Usa: [`PlanoIn`](#main-py-planoin), [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`planos`](#tabela-planos), [`tutores`](#tabela-tutores)

<a id="main-py-create-pet"></a>
#### `POST /pets` → `create_pet`

*main.py, linhas 223–226*

Cria um pet depois de confirmar que o tutor informado existe. Responde 404 se o tutor não existir e 201 em caso de sucesso.

Regras: Pets

Usa: [`PetIn`](#main-py-petin), [`app`](#main-py-app), [`get`](#main-py-get), [`insert`](#main-py-insert), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-read-pet"></a>
#### `GET /pets/{id}` → `read_pet`

*main.py, linhas 229–231*

Devolve um pet pelo id. Responde 404 se não existir.

Regras: Pets

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`pets`](#tabela-pets)

<a id="main-py-put-pet"></a>
#### `PUT /pets/{id}` → `put_pet`

*main.py, linhas 234–238*

Atualiza um pet. Confere se o pet existe e se o novo tutor_id existe, respondendo 404 em qualquer um dos casos.

Regras: Pets

Usa: [`PetIn`](#main-py-petin), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`pets`](#tabela-pets), [`tutores`](#tabela-tutores)

<a id="main-py-delete-pet"></a>
#### `DELETE /pets/{id}` → `delete_pet`

*main.py, linhas 241–250*

Rota DELETE /pets/{id}: responde 404 se o pet não existir e 409 se ele tiver agendamentos, sem remover nada nesse caso. Se não houver agendamentos, responde 409 também quando o pet tiver vacinas, o que a especificação não prevê, e remove o pet com 204 apenas quando não há nenhum dos dois. Diverge da especificação, que proíbe a remoção só por agendamentos e não menciona vacinas.

Regras: Pets

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`agendamentos`](#tabela-agendamentos), [`pets`](#tabela-pets), [`vacinas`](#tabela-vacinas)

<a id="main-py-create-vacina"></a>
#### `POST /vacinas` → `create_vacina`

*main.py, linhas 263–265*

Rota POST /vacinas: valida e calcula a data de reforço com vacina_data e grava o registro, respondendo 201 com a vacina criada. Não consta na especificação.

Usa: [`VacinaIn`](#main-py-vacinain), [`app`](#main-py-app), [`insert`](#main-py-insert), [`vacina_data`](#main-py-vacina-data), [`vacinas`](#tabela-vacinas)

<a id="main-py-reforcos-pendentes"></a>
#### `GET /vacinas/reforcos-pendentes` → `reforcos_pendentes`

*main.py, linhas 268–271*

Rota GET /vacinas/reforcos-pendentes: recebe a data limite ate e devolve as vacinas cuja data_reforco é menor ou igual a ela, ordenadas por data_reforco e depois por id. Não consta na especificação.

Usa: [`Day`](#main-py-day), [`app`](#main-py-app), [`db`](#main-py-db), [`vacinas`](#tabela-vacinas)

<a id="main-py-read-vacina"></a>
#### `GET /vacinas/{id}` → `read_vacina`

*main.py, linhas 274–276*

Rota GET /vacinas/{id}: devolve a vacina pelo id usando a função get. Pelo uso, responde 404 quando o registro não existe. Não consta na especificação.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`vacinas`](#tabela-vacinas)

<a id="main-py-put-vacina"></a>
#### `PUT /vacinas/{id}` → `put_vacina`

*main.py, linhas 279–282*

Rota PUT /vacinas/{id}: confirma que a vacina existe, valida o corpo com vacina_data e atualiza o registro, devolvendo a vacina atualizada. Pelo uso de get, responde 404 se o id não existir. Não consta na especificação.

Regras: Convenções gerais

Usa: [`VacinaIn`](#main-py-vacinain), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`vacina_data`](#main-py-vacina-data), [`vacinas`](#tabela-vacinas)

<a id="main-py-delete-vacina"></a>
#### `DELETE /vacinas/{id}` → `delete_vacina`

*main.py, linhas 285–290*

Rota DELETE /vacinas/{id}: confirma que a vacina existe, remove o registro e responde 204 sem corpo. Pelo uso de get, responde 404 se o id não existir. Não consta na especificação.

Regras: Convenções gerais

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`vacinas`](#tabela-vacinas)

<a id="main-py-pet-vacinas"></a>
#### `GET /pets/{id}/vacinas` → `pet_vacinas`

*main.py, linhas 293–296*

Rota GET /pets/{id}/vacinas: confirma que o pet existe e devolve as vacinas dele, ordenadas pela data de aplicação em ordem decrescente e depois por id. Responde 404 se o pet não existir. A especificação não lista esta rota.

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`get`](#main-py-get), [`pets`](#tabela-pets), [`vacinas`](#tabela-vacinas)

<a id="main-py-create-vet"></a>
#### `POST /veterinarios` → `create_vet`

*main.py, linhas 299–303*

Cria um veterinário, recusando com 409 um CRMV já cadastrado. Responde 201 em caso de sucesso.

Regras: Veterinários

Usa: [`VetIn`](#main-py-vetin), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`insert`](#main-py-insert), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-list-vets"></a>
#### `GET /veterinarios` → `list_vets`

*main.py, linhas 306–308*

Lista todos os veterinários em ordem crescente de id.

Regras: Veterinários

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-read-vet"></a>
#### `GET /veterinarios/{id}` → `read_vet`

*main.py, linhas 311–313*

Devolve um veterinário pelo id. Responde 404 se não existir.

Regras: Veterinários

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-create-produto"></a>
#### `POST /produtos` → `create_produto`

*main.py, linhas 316–318*

Cria um produto e responde 201 com o registro criado.

Regras: Produtos

Usa: [`ProdutoIn`](#main-py-produtoin), [`app`](#main-py-app), [`insert`](#main-py-insert), [`produtos`](#tabela-produtos)

<a id="main-py-list-produtos"></a>
#### `GET /produtos` → `list_produtos`

*main.py, linhas 321–323*

Lista todos os produtos em ordem crescente de id.

Regras: Produtos

Usa: [`app`](#main-py-app), [`db`](#main-py-db), [`produtos`](#tabela-produtos)

<a id="main-py-read-produto"></a>
#### `GET /produtos/{id}` → `read_produto`

*main.py, linhas 326–328*

Devolve um produto pelo id. Responde 404 se não existir.

Regras: Produtos

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`produtos`](#tabela-produtos)

<a id="main-py-entrada-produto"></a>
#### `POST /produtos/{id}/entrada` → `entrada_produto`

*main.py, linhas 331–333*

Soma a quantidade informada ao estoque do produto e devolve o produto atualizado. Responde 404 se não existir.

Regras: Produtos

Usa: [`EntradaIn`](#main-py-entradain), [`app`](#main-py-app), [`get`](#main-py-get), [`update`](#main-py-update), [`produtos`](#tabela-produtos)

<a id="main-py-create-agend"></a>
#### `POST /agendamentos` → `create_agend`

*main.py, linhas 340–365*

Cria um agendamento com status agendado. Verifica, nesta ordem: se pet e veterinário existem (404), se a duração é múltiplo de 15 entre 15 e 120 (422), se o início é futuro (422), se o intervalo cabe no expediente do mesmo dia (422) e se há conflito com agendamentos agendado ou concluído do mesmo veterinário (409). Os intervalos são semiabertos: uma consulta que termina às 10:30 não conflita com outra que começa às 10:30, e agendamentos cancelados liberam o horário. O fim é o início mais a duração.

Regras: Agendamentos 1, Agendamentos 2, Agendamentos 3, Agendamentos 4, Agendamentos 5

Usa: [`AgendIn`](#main-py-agendin), [`DT`](#main-py-dt), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`hours`](#main-py-hours), [`insert`](#main-py-insert), [`agendamentos`](#tabela-agendamentos), [`pets`](#tabela-pets), [`veterinarios`](#tabela-veterinarios)

<a id="main-py-read-agend"></a>
#### `GET /agendamentos/{id}` → `read_agend`

*main.py, linhas 368–370*

Devolve um agendamento pelo id. Responde 404 se não existir.

Regras: Agendamentos

Usa: [`app`](#main-py-app), [`get`](#main-py-get), [`agendamentos`](#tabela-agendamentos)

<a id="main-py-list-agend"></a>
#### `GET /agendamentos` → `list_agend`

*main.py, linhas 373–379*

Lista agendamentos em ordem de início, com filtros opcionais por veterinário e por dia (comparando a data do início).

Regras: Agendamentos

Usa: [`Day`](#main-py-day), [`app`](#main-py-app), [`db`](#main-py-db), [`agendamentos`](#tabela-agendamentos)

<a id="main-py-cancel-agend"></a>
#### `POST /agendamentos/{id}/cancelar` → `cancel_agend`

*main.py, linhas 382–395*

Cancela um agendamento com status 'agendado' e responde 404 se ele não existir ou 409 se o status for outro. O instante considerado é o `momento` do corpo ou o horário atual; se faltarem menos de 12 horas até o início, o status vira 'cancelado_tardio' e é criada uma fatura aberta para o tutor do pet com um item de taxa. Caso contrário, o status vira 'cancelado'. Divergência da especificação: o limite previsto é de 24 horas, não 12, e a especificação não prevê a criação de fatura no cancelamento tardio.

Regras: Agendamentos

Usa: [`CancelIn`](#main-py-cancelin), [`DT`](#main-py-dt), [`TAXA_CANCELAMENTO`](#main-py-taxa-cancelamento), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`item`](#main-py-item), [`update`](#main-py-update), [`agendamentos`](#tabela-agendamentos), [`faturas`](#tabela-faturas), [`pets`](#tabela-pets)

<a id="main-py-create-atend"></a>
#### `POST /agendamentos/{id}/atendimento` → `create_atend`

*main.py, linhas 408–438*

Registra o atendimento de um agendamento. Responde 404 se o agendamento ou algum produto não existir e 409 se o agendamento não estiver agendado ou se o estoque de algum produto for insuficiente, caso em que nada é alterado. No sucesso, marca o agendamento como concluido, baixa o estoque, cria uma fatura aberta com o item de consulta e um item por entrada da lista de produtos (repetidos geram itens separados, mas o estoque é checado pela soma), e grava também desconto_centavos conforme o plano do tutor, o que diverge da SPEC.md.

Regras: Atendimentos 1, Atendimentos 2, Atendimentos 3, Atendimentos 4, Faturas

Usa: [`AtendIn`](#main-py-atendin), [`CONSULTA`](#main-py-consulta), [`DESCONTO_PERCENT`](#main-py-desconto-percent), [`app`](#main-py-app), [`db`](#main-py-db), [`err`](#main-py-err), [`get`](#main-py-get), [`item`](#main-py-item), [`plano_do_tutor`](#main-py-plano-do-tutor), [`read_atend_row`](#main-py-read-atend-row), [`agendamentos`](#tabela-agendamentos), [`atendimentos`](#tabela-atendimentos), [`faturas`](#tabela-faturas), [`pets`](#tabela-pets), [`produtos`](#tabela-produtos)

<a id="main-py-read-atend"></a>
#### `GET /atendimentos/{id}` → `read_atend`

*main.py, linhas 447–449*

Devolve um atendimento pelo id. Responde 404 se não existir.

Regras: Atendimentos

Usa: [`app`](#main-py-app), [`read_atend_row`](#main-py-read-atend-row)

<a id="main-py-read-fatura"></a>
#### `GET /faturas/{id}` → `read_fatura`

*main.py, linhas 452–454*

Devolve uma fatura pelo id, com itens e total calculados. Responde 404 se não existir.

Regras: Faturas

Usa: [`app`](#main-py-app), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`faturas`](#tabela-faturas)

<a id="main-py-add-item"></a>
#### `POST /faturas/{id}/itens` → `add_item`

*main.py, linhas 457–463*

Acrescenta um item avulso à fatura e recalcula o total. Responde 404 se a fatura não existir e 409 se ela já estiver paga.

Regras: Faturas

Usa: [`ItemIn`](#main-py-itemin), [`app`](#main-py-app), [`err`](#main-py-err), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`item`](#main-py-item), [`update`](#main-py-update), [`faturas`](#tabela-faturas)

<a id="main-py-pay-fatura"></a>
#### `POST /faturas/{id}/pagar` → `pay_fatura`

*main.py, linhas 466–470*

Marca a fatura como paga. Responde 404 se não existir e 409 se já estiver paga.

Regras: Faturas

Usa: [`app`](#main-py-app), [`err`](#main-py-err), [`fatura`](#main-py-fatura), [`get`](#main-py-get), [`update`](#main-py-update), [`faturas`](#tabela-faturas)

### Funções auxiliares

<a id="main-py-err"></a>
#### `err`

*main.py, linhas 30–31*

Interrompe a rota lançando um erro HTTP com o código e a mensagem dados, que o FastAPI devolve como {"detail": "<mensagem>"}. Os 422 da validação automática dos modelos não passam por aqui e têm o formato próprio do FastAPI.

Regras: Convenções gerais

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`get`](#main-py-get), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`vacina_data`](#main-py-vacina-data)

<a id="main-py-get"></a>
#### `get`

*main.py, linhas 34–36*

Busca um registro de uma tabela pelo id e o devolve como dicionário. Se não existir, responde 404.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`err`](#main-py-err)

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`insert`](#main-py-insert), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /pets/{id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /agendamentos/{id}`](#main-py-read-agend), [`read_atend_row`](#main-py-read-atend-row), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`GET /produtos/{id}`](#main-py-read-produto), [`GET /tutores/{id}`](#main-py-read-tutor), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /veterinarios/{id}`](#main-py-read-vet), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`update`](#main-py-update), [`vacina_data`](#main-py-vacina-data)

<a id="main-py-insert"></a>
#### `insert`

*main.py, linhas 39–42*

Grava uma nova linha na tabela com os campos recebidos e devolve o registro criado, já com o id gerado.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`get`](#main-py-get)

Usado por: [`POST /agendamentos`](#main-py-create-agend), [`POST /pets`](#main-py-create-pet), [`POST /produtos`](#main-py-create-produto), [`POST /tutores`](#main-py-create-tutor), [`POST /vacinas`](#main-py-create-vacina), [`POST /veterinarios`](#main-py-create-vet)

<a id="main-py-update"></a>
#### `update`

*main.py, linhas 45–49*

Atualiza os campos informados de um registro existente e devolve o registro atualizado. Se o registro não existir, responde 404.

Regras: Convenções gerais

Usa: [`db`](#main-py-db), [`get`](#main-py-get)

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}`](#main-py-put-tutor), [`PUT /vacinas/{id}`](#main-py-put-vacina)

<a id="main-py-parse"></a>
#### `parse`

*main.py, linhas 52–59*

Cria um validador que aceita um texto somente se ele seguir o formato de data ou hora indicado. Caso contrário, a validação falha com 422.

Regras: Convenções gerais

Usado por: [`AgendIn`](#main-py-agendin), [`CancelIn`](#main-py-cancelin), [`Day`](#main-py-day)

<a id="main-py-filled"></a>
#### `filled`

*main.py, linhas 62–65*

Recusa textos vazios ou formados apenas por espaços.

Regras: Convenções gerais

Usado por: [`Str`](#main-py-str), [`has_at`](#main-py-has-at)

<a id="main-py-has-at"></a>
#### `has_at`

*main.py, linhas 68–71*

Valida o email do tutor: o texto precisa conter @ e não pode ser vazio.

Regras: Tutores

Usa: [`filled`](#main-py-filled)

Usado por: [`TutorIn`](#main-py-tutorin)

<a id="main-py-not-future"></a>
#### `not_future`

*main.py, linhas 74–77*

Recusa a data de nascimento do pet quando ela é posterior a hoje. Aceita ausência de data.

Regras: Pets

Usado por: [`PetIn`](#main-py-petin), [`VacinaIn`](#main-py-vacinain)

<a id="main-py-nat"></a>
#### `nat`

*main.py, linhas 84–87*

Recusa números negativos.

Regras: Produtos

Usado por: [`Nat`](#main-py-nat), [`Qty`](#main-py-qty)

<a id="main-py-plano-do-tutor"></a>
#### `plano_do_tutor`

*main.py, linhas 204–206*

Devolve o plano salvo para o tutor informado e, se não houver registro, devolve 'nenhum'. A SPEC.md não define planos.

Usa: [`db`](#main-py-db), [`planos`](#tabela-planos)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`GET /tutores/{id}/plano`](#main-py-read-plano)

<a id="main-py-vacina-data"></a>
#### `vacina_data`

*main.py, linhas 253–260*

Confere se o pet e o veterinário informados existem, calcula a data de reforço somando intervalo_reforco_dias à data de aplicação e devolve os dados com data_reforco no formato YYYY-MM-DD. Se a soma estourar o intervalo de datas, responde 422. A especificação não trata vacinas, mas o comportamento segue as convenções gerais de 404 e 422.

Regras: Convenções gerais

Usa: [`err`](#main-py-err), [`get`](#main-py-get), [`pets`](#tabela-pets), [`veterinarios`](#tabela-veterinarios)

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina)

<a id="main-py-hours"></a>
#### `hours`

*main.py, linhas 336–337*

Informa o horário de funcionamento do dia da semana: segunda a sexta das 8 às 18, sábado das 8 às 12 e domingo fechado (sem horário).

Regras: Agendamentos 4

Usado por: [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-fatura"></a>
#### `fatura`

*main.py, linhas 398–401*

Prepara a fatura para resposta: converte os itens de texto JSON em lista e calcula total_centavos como a soma dos totais dos itens menos desconto_centavos. A SPEC.md define o total apenas como a soma dos itens, então a subtração do desconto diverge da especificação.

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas)

<a id="main-py-item"></a>
#### `item`

*main.py, linhas 404–405*

Monta um item de fatura com descrição, quantidade, valor unitário e total (quantidade vezes valor unitário).

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-read-atend-row"></a>
#### `read_atend_row`

*main.py, linhas 441–444*

Busca um atendimento e converte a lista de produtos de texto JSON para lista. Responde 404 se não existir.

Regras: Atendimentos

Usa: [`get`](#main-py-get), [`atendimentos`](#tabela-atendimentos), [`produtos`](#tabela-produtos)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`GET /atendimentos/{id}`](#main-py-read-atend)

### Modelos de entrada

<a id="main-py-tutorin"></a>
#### `TutorIn`

*main.py, linhas 94–97*

Corpo aceito para criar e atualizar tutores: nome obrigatório, email com @ e telefone opcional.

Regras: Tutores

Usa: [`Str`](#main-py-str), [`has_at`](#main-py-has-at)

Usado por: [`POST /tutores`](#main-py-create-tutor), [`PUT /tutores/{id}`](#main-py-put-tutor)

<a id="main-py-petin"></a>
#### `PetIn`

*main.py, linhas 100–104*

Corpo aceito para criar e atualizar pets: nome, espécie entre cao, gato ou outro, tutor_id inteiro e data de nascimento opcional que não pode ser futura.

Regras: Pets

Usa: [`Day`](#main-py-day), [`Str`](#main-py-str), [`not_future`](#main-py-not-future)

Usado por: [`POST /pets`](#main-py-create-pet), [`PUT /pets/{id}`](#main-py-put-pet)

<a id="main-py-vetin"></a>
#### `VetIn`

*main.py, linhas 107–109*

Corpo aceito para criar veterinários: nome e crmv obrigatórios.

Regras: Veterinários

Usa: [`Str`](#main-py-str)

Usado por: [`POST /veterinarios`](#main-py-create-vet)

<a id="main-py-produtoin"></a>
#### `ProdutoIn`

*main.py, linhas 112–116*

Corpo aceito para criar produtos: nome obrigatório e preço, estoque e estoque mínimo como inteiros não negativos.

Regras: Produtos

Usa: [`Nat`](#main-py-nat), [`Str`](#main-py-str)

Usado por: [`POST /produtos`](#main-py-create-produto)

<a id="main-py-entradain"></a>
#### `EntradaIn`

*main.py, linhas 119–120*

Corpo da entrada de estoque: quantidade positiva a somar ao estoque do produto.

Regras: Produtos

Usa: [`Qty`](#main-py-qty)

Usado por: [`POST /produtos/{id}/entrada`](#main-py-entrada-produto)

<a id="main-py-vacinain"></a>
#### `VacinaIn`

*main.py, linhas 123–128*

Modelo de entrada do cadastro de vacina, com pet_id e veterinario_id inteiros estritos, nome_vacina, data_aplicacao validada por not_future (não pode ser futura) e intervalo_reforco_dias. A especificação não define vacinas, então estas regras de validação são extras em relação ao contrato.

Usa: [`Day`](#main-py-day), [`Qty`](#main-py-qty), [`Str`](#main-py-str), [`not_future`](#main-py-not-future)

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`PUT /vacinas/{id}`](#main-py-put-vacina)

<a id="main-py-planoin"></a>
#### `PlanoIn`

*main.py, linhas 131–132*

Corpo aceito pelo PUT de plano do tutor. O campo plano só aceita os valores nenhum, prata ou ouro; outros valores são recusados com 422 pela validação do FastAPI. A SPEC.md não define planos.

Regras: Convenções gerais

Usado por: [`PUT /tutores/{id}/plano`](#main-py-put-plano)

<a id="main-py-agendin"></a>
#### `AgendIn`

*main.py, linhas 135–139*

Corpo para criar agendamento: pet_id, veterinario_id, início no formato data-hora e duração em minutos, com padrão 30.

Regras: Agendamentos

Usa: [`DT`](#main-py-dt), [`parse`](#main-py-parse)

Usado por: [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-cancelin"></a>
#### `CancelIn`

*main.py, linhas 142–143*

Corpo opcional do cancelamento. Se trouxer momento, ele é usado no lugar da hora atual para decidir se o cancelamento é tardio.

Regras: Agendamentos

Usa: [`DT`](#main-py-dt), [`parse`](#main-py-parse)

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend)

<a id="main-py-usoin"></a>
#### `UsoIn`

*main.py, linhas 146–148*

Um produto usado no atendimento, com produto_id e quantidade positiva.

Regras: Atendimentos

Usa: [`Qty`](#main-py-qty)

Usado por: [`AtendIn`](#main-py-atendin)

<a id="main-py-atendin"></a>
#### `AtendIn`

*main.py, linhas 151–153*

Corpo do atendimento: anotações, que podem ser vazias, e a lista de produtos usados, que também pode ser vazia.

Regras: Atendimentos

Usa: [`UsoIn`](#main-py-usoin)

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-itemin"></a>
#### `ItemIn`

*main.py, linhas 156–159*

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

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`get`](#main-py-get), [`insert`](#main-py-insert), [`GET /agendamentos`](#main-py-list-agend), [`GET /produtos`](#main-py-list-produtos), [`GET /tutores`](#main-py-list-tutores), [`GET /veterinarios`](#main-py-list-vets), [`GET /pets/{id}/vacinas`](#main-py-pet-vacinas), [`plano_do_tutor`](#main-py-plano-do-tutor), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`update`](#main-py-update)

<a id="main-py-app"></a>
#### `app`

*main.py, linha 23*

Aplicação FastAPI que registra todas as rotas. É o objeto que o uvicorn carrega como main:app.

Regras: Restrições técnicas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`POST /produtos`](#main-py-create-produto), [`POST /tutores`](#main-py-create-tutor), [`POST /vacinas`](#main-py-create-vacina), [`POST /veterinarios`](#main-py-create-vet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`POST /produtos/{id}/entrada`](#main-py-entrada-produto), [`GET /agendamentos`](#main-py-list-agend), [`GET /produtos`](#main-py-list-produtos), [`GET /tutores`](#main-py-list-tutores), [`GET /veterinarios`](#main-py-list-vets), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /pets/{id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`PUT /tutores/{id}/plano`](#main-py-put-plano), [`PUT /tutores/{id}`](#main-py-put-tutor), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /agendamentos/{id}`](#main-py-read-agend), [`GET /atendimentos/{id}`](#main-py-read-atend), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/plano`](#main-py-read-plano), [`GET /produtos/{id}`](#main-py-read-produto), [`GET /tutores/{id}`](#main-py-read-tutor), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /veterinarios/{id}`](#main-py-read-vet), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas), [`GET /tutores/{id}/pets`](#main-py-tutor-pets)

<a id="main-py-dt"></a>
#### `DT`

*main.py, linha 24*

Formato de data e hora do sistema (AAAA-MM-DDTHH:MM), sem segundos e sem fuso. Usado em início de agendamento e momento de cancelamento.

Regras: Convenções gerais

Usado por: [`AgendIn`](#main-py-agendin), [`CancelIn`](#main-py-cancelin), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend)

<a id="main-py-consulta"></a>
#### `CONSULTA`

*main.py, linha 25*

Valor fixo da consulta, 15000 centavos (R$ 150,00). É sempre o primeiro item da fatura de um atendimento.

Regras: Faturas

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-taxa-cancelamento"></a>
#### `TAXA_CANCELAMENTO`

*main.py, linha 26*

Constante com o valor fixo, em centavos (5000, ou R$ 50,00), da taxa cobrada em cancelamentos tardios. Ela é usada como valor unitário do item de taxa na fatura que `cancel_agend` cria nesses casos. A especificação não menciona esse valor nem essa cobrança.

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend)

<a id="main-py-desconto-percent"></a>
#### `DESCONTO_PERCENT`

*main.py, linha 27*

Tabela de percentuais de desconto por plano: nenhum 0%, prata 10% e ouro 20%. A SPEC.md não prevê descontos.

Usado por: [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend)

<a id="main-py-str"></a>
#### `Str`

*main.py, linha 80*

Tipo de texto obrigatório. Campos como nome e crmv usam este tipo, que recusa vazio ou só espaços.

Regras: Convenções gerais

Usa: [`filled`](#main-py-filled)

Usado por: [`ItemIn`](#main-py-itemin), [`PetIn`](#main-py-petin), [`ProdutoIn`](#main-py-produtoin), [`TutorIn`](#main-py-tutorin), [`VacinaIn`](#main-py-vacinain), [`VetIn`](#main-py-vetin)

<a id="main-py-day"></a>
#### `Day`

*main.py, linha 81*

Tipo de data no formato AAAA-MM-DD, validado pelo formato. Usado na data de nascimento e no filtro de agenda por dia.

Regras: Convenções gerais

Usa: [`parse`](#main-py-parse)

Usado por: [`PetIn`](#main-py-petin), [`VacinaIn`](#main-py-vacinain), [`GET /agendamentos`](#main-py-list-agend), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes)

<a id="main-py-nat"></a>
#### `Nat`

*main.py, linha 90*

Inteiro não negativo, sem aceitar decimais ou booleanos. Usado em preço e estoques dos produtos.

Regras: Produtos, Convenções gerais

Usa: [`nat`](#main-py-nat)

Usado por: [`ItemIn`](#main-py-itemin), [`ProdutoIn`](#main-py-produtoin)

<a id="main-py-qty"></a>
#### `Qty`

*main.py, linha 91*

Inteiro estritamente positivo, usado em quantidades de entrada de estoque, de uso em atendimento e de item de fatura. Zero ou valor negativo geram 422.

Regras: Produtos, Atendimentos, Faturas

Usa: [`nat`](#main-py-nat)

Usado por: [`EntradaIn`](#main-py-entradain), [`ItemIn`](#main-py-itemin), [`UsoIn`](#main-py-usoin), [`VacinaIn`](#main-py-vacinain)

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

Usado por: [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos`](#main-py-create-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /pets`](#main-py-create-pet), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /tutores/{id}`](#main-py-delete-tutor), [`GET /pets/{id}/vacinas`](#main-py-pet-vacinas), [`PUT /pets/{id}`](#main-py-put-pet), [`GET /pets/{id}`](#main-py-read-pet), [`GET /tutores/{id}/pets`](#main-py-tutor-pets), [`vacina_data`](#main-py-vacina-data)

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

Tabela das faturas, com tutor, atendimento de origem opcional, status e itens (guardados como texto JSON). Inclui também desconto_centavos, campo que a SPEC.md não prevê, pois nela a fatura não tem desconto.

Regras: Faturas

Usado por: [`POST /faturas/{id}/itens`](#main-py-add-item), [`POST /agendamentos/{id}/cancelar`](#main-py-cancel-agend), [`POST /agendamentos/{id}/atendimento`](#main-py-create-atend), [`POST /faturas/{id}/pagar`](#main-py-pay-fatura), [`GET /faturas/{id}`](#main-py-read-fatura), [`GET /tutores/{id}/faturas`](#main-py-tutor-faturas)

<a id="tabela-planos"></a>
#### `planos`

*main.py, linha 17*

Guarda o plano de cada tutor (nenhum, prata ou ouro), com uma linha por tutor. A SPEC.md não define planos nem descontos, então esta tabela não tem correspondência na especificação.

Usado por: [`plano_do_tutor`](#main-py-plano-do-tutor), [`PUT /tutores/{id}/plano`](#main-py-put-plano)

<a id="tabela-vacinas"></a>
#### `vacinas`

*main.py, linha 18*

Tabela SQLite que guarda as aplicações de vacina: pet, veterinário, nome da vacina, data de aplicação, intervalo de reforço em dias e data de reforço calculada. Não há chaves estrangeiras no SQL, então a integridade com pets e veterinários depende da validação feita nas rotas. A especificação não menciona vacinas.

Usado por: [`POST /vacinas`](#main-py-create-vacina), [`DELETE /pets/{id}`](#main-py-delete-pet), [`DELETE /vacinas/{id}`](#main-py-delete-vacina), [`GET /pets/{id}/vacinas`](#main-py-pet-vacinas), [`PUT /vacinas/{id}`](#main-py-put-vacina), [`GET /vacinas/{id}`](#main-py-read-vacina), [`GET /vacinas/reforcos-pendentes`](#main-py-reforcos-pendentes)
