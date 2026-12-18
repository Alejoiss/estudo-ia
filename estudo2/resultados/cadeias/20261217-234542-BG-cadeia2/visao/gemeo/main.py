import json, os, sqlite3
from datetime import datetime, timedelta
from typing import Annotated, Literal, Optional
from fastapi import FastAPI, HTTPException, Response
from pydantic import AfterValidator, BaseModel, StrictInt

# Conexão SQLite compartilhada por todo o módulo, aberta na importação com o caminho de
# DB_PATH (padrão vetclinic.db). Usa check_same_thread=False para permitir acesso a partir de
# diferentes threads do servidor.
conexao = sqlite3.connect(os.environ.get("DB_PATH", "vetclinic.db"), check_same_thread=False)
conexao.row_factory = sqlite3.Row
conexao.executescript("""
create table if not exists tutores(id integer primary key autoincrement, nome, email, telefone);
create table if not exists pets(id integer primary key autoincrement, nome, especie, tutor_id, data_nascimento);
create table if not exists veterinarios(id integer primary key autoincrement, nome, crmv unique);
create table if not exists produtos(id integer primary key autoincrement, nome, preco_centavos, estoque, estoque_minimo);
create table if not exists agendamentos(id integer primary key autoincrement, pet_id, veterinario_id, inicio, fim, duracao_minutos, status);
create table if not exists atendimentos(id integer primary key autoincrement, agendamento_id, anotacoes, produtos, fatura_id);
create table if not exists faturas(id integer primary key autoincrement, tutor_id, atendimento_id, status, itens);
create table if not exists planos(tutor_id integer primary key, plano);
create table if not exists vacinas(id integer primary key autoincrement, pet_id, veterinario_id, nome_vacina, data_aplicacao, intervalo_reforco_dias, data_reforco);
""")
if "desconto_centavos" not in [nome_coluna["name"] for nome_coluna in conexao.execute("pragma table_info(faturas)")]:
    conexao.execute("alter table faturas add column desconto_centavos integer not null default 0")
# Aplicação FastAPI que reúne todas as rotas. É o objeto carregado pelo uvicorn como main:app.
app = FastAPI()
# Formato de data e hora do sistema (AAAA-MM-DDTHH:MM, sem segundos e sem fuso), usado em
# início de agendamento e momento de cancelamento.
FORMATO_DATA_HORA = "%Y-%m-%dT%H:%M"
# Valor fixo da consulta em centavos (15000 equivalem a R$ 150,00). Vira o primeiro item de
# toda fatura de atendimento.
VALOR_CONSULTA = 15000
# Percentual de desconto por plano do tutor: nenhum 0%, prata 10% e ouro 20%. Usado por
# criar_atendimento para descontar a consulta. Esta tabela de descontos não existe na
# especificação, que não prevê desconto, e por isso diverge dela.
DESCONTO_PERCENTUAL = {"nenhum": 0, "prata": 10, "ouro": 20}


def lancar_erro(codigo_http, mensagem):
    """
    Lança erro HTTP com o código e a mensagem informados. O FastAPI devolve a mensagem no campo
    detail.
    """
    raise HTTPException(codigo_http, mensagem)


def buscar_registro(tabela, id):
    """
    Busca em tabela o registro com o id informado e o devolve como dicionário. Lança 404 com a
    mensagem '<tabela> <id> nao existe' se o registro não existir.
    """
    registro = conexao.execute(f"select * from {tabela} where id=?", (id,)).fetchone()
    return dict(registro) if registro else lancar_erro(404, f"{tabela} {id} nao existe")


def inserir_registro(tabela, dados):
    """
    Insere em tabela uma linha com os campos de dados, confirma no banco e devolve o registro
    criado com o id gerado.
    """
    cursor = conexao.execute(f"insert into {tabela}({','.join(dados)}) values({','.join('?' * len(dados))})", list(dados.values()))
    conexao.commit()
    return buscar_registro(tabela, cursor.lastrowid)


def atualizar_registro(tabela, id, dados):
    """
    Confere se o registro existe (404 caso contrário), atualiza os campos de dados, confirma no
    banco e devolve o registro atualizado.
    """
    buscar_registro(tabela, id)
    conexao.execute(f"update {tabela} set {','.join(chave + '=?' for chave in dados)} where id=?", [*dados.values(), id])
    conexao.commit()
    return buscar_registro(tabela, id)


def criar_validador_formato(formato):
    """
    Cria o validador que aceita o texto somente se ele seguir o formato informado. Se não
    seguir, lança erro de formato inválido, que vira 422.
    """
    def validar_formato(valor_validado):
        try:
            datetime.strptime(valor_validado, formato)
        except ValueError:
            raise ValueError("formato invalido")
        return valor_validado
    return AfterValidator(validar_formato)


def exigir_texto_preenchido(valor_validado):
    """Recusa texto vazio ou formado só por espaços."""
    if not valor_validado.strip():
        raise ValueError("vazio")
    return valor_validado


def validar_email(valor_validado):
    """Exige que o texto contenha @ e que não seja vazio."""
    if "@" not in exigir_texto_preenchido(valor_validado):
        raise ValueError("email invalido")
    return valor_validado


def validar_data_nao_futura(valor_validado):
    """Recusa datas posteriores à data atual. Aceita None, que representa ausência de data."""
    if valor_validado is not None and datetime.strptime(valor_validado, "%Y-%m-%d") > datetime.now():
        raise ValueError("data futura")
    return valor_validado


# Tipo de texto obrigatório: não pode ser vazio nem conter só espaços.
TextoObrigatorio = Annotated[str, AfterValidator(exigir_texto_preenchido)]
# Data no formato AAAA-MM-DD, validada pelo criar_validador_formato.
DataIso = Annotated[str, criar_validador_formato("%Y-%m-%d")]


def validar_nao_negativo(valor_validado):
    """Recusa valores negativos."""
    if valor_validado < 0:
        raise ValueError("negativo")
    return valor_validado


# Inteiro sem sinal para preços e estoques. Não aceita decimais nem booleanos.
InteiroNaoNegativo = Annotated[StrictInt, AfterValidator(validar_nao_negativo)]
# Inteiro estritamente maior que zero, usado para quantidades. Zero e valores negativos são
# recusados.
QuantidadePositiva = Annotated[StrictInt, AfterValidator(lambda valor_validado: validar_nao_negativo(valor_validado - 1) + 1)]


class TutorIn(BaseModel):
    """
    Dados de entrada para criar ou atualizar tutor: nome obrigatório, email com @ e telefone
    opcional.
    """
    nome: TextoObrigatorio
    email: Annotated[str, AfterValidator(validar_email)]
    telefone: Optional[str] = None


class PetIn(BaseModel):
    """
    Dados de entrada de pet: nome, espécie restrita a cao, gato ou outro, tutor_id e data de
    nascimento opcional que não pode ser futura.
    """
    nome: TextoObrigatorio
    especie: Literal["cao", "gato", "outro"]
    tutor_id: StrictInt
    data_nascimento: Optional[Annotated[DataIso, AfterValidator(validar_data_nao_futura)]] = None


class VeterinarioIn(BaseModel):
    """Dados de entrada de veterinário: nome e crmv obrigatórios."""
    nome: TextoObrigatorio
    crmv: TextoObrigatorio


class ProdutoIn(BaseModel):
    """
    Dados de entrada de produto: nome obrigatório e preço, estoque e estoque mínimo como
    inteiros não negativos.
    """
    nome: TextoObrigatorio
    preco_centavos: InteiroNaoNegativo
    estoque: InteiroNaoNegativo
    estoque_minimo: InteiroNaoNegativo


class PlanoIn(BaseModel):
    """
    Corpo do PUT /tutores/{id}/plano. O campo plano aceita apenas 'nenhum', 'prata' ou 'ouro';
    outro valor gera 422 pela validação automática do FastAPI. Esta rota não existe na
    especificação.
    """
    plano: Literal["nenhum", "prata", "ouro"]


class EntradaEstoqueIn(BaseModel):
    """Corpo da entrada de estoque: quantidade positiva a somar ao estoque."""
    quantidade: QuantidadePositiva


class VacinaIn(BaseModel):
    """
    Modelo de entrada para criar ou atualizar uma vacina: pet_id e veterinario_id são inteiros,
    nome_vacina é texto obrigatório, data_aplicacao é uma data que não pode estar no futuro e
    intervalo_reforco_dias usa o tipo QuantidadePositiva. Falhas de validação viram 422
    automaticamente. Este recurso não está previsto em SPEC.md.
    """
    # StrictInt rejeita valores que não sejam inteiros em JSON, como strings numéricas.
    pet_id: StrictInt
    veterinario_id: StrictInt
    nome_vacina: TextoObrigatorio
    # validar_data_nao_futura rejeita data_aplicacao posterior à data atual, com 422.
    data_aplicacao: Annotated[DataIso, AfterValidator(validar_data_nao_futura)]
    intervalo_reforco_dias: QuantidadePositiva


class AgendamentoIn(BaseModel):
    """
    Dados para criar agendamento: pet_id, veterinario_id, início no formato data-hora e duração
    em minutos (padrão 30).
    """
    pet_id: StrictInt
    veterinario_id: StrictInt
    inicio: Annotated[str, criar_validador_formato(FORMATO_DATA_HORA)]
    duracao_minutos: StrictInt = 30


class CancelamentoIn(BaseModel):
    """
    Corpo opcional do cancelamento. O momento informado substitui a hora atual na decisão de
    cancelamento tardio.
    """
    momento: Optional[Annotated[str, criar_validador_formato(FORMATO_DATA_HORA)]] = None


class UsoProdutoIn(BaseModel):
    """Produto usado no atendimento, com id e quantidade positiva."""
    produto_id: StrictInt
    quantidade: QuantidadePositiva


class AtendimentoIn(BaseModel):
    """Dados do atendimento: anotações, que podem ser vazias, e lista de produtos usados."""
    anotacoes: str
    produtos: list[UsoProdutoIn]


class ItemFaturaIn(BaseModel):
    """
    Item avulso para acrescentar a uma fatura: descrição, quantidade positiva e valor unitário
    não negativo.
    """
    descricao: TextoObrigatorio
    quantidade: QuantidadePositiva
    valor_unitario_centavos: InteiroNaoNegativo


@app.post("/tutores", status_code=201)
async def criar_tutor(body: TutorIn):
    """Cria um tutor e responde 201 com o registro criado."""
    return inserir_registro("tutores", body.model_dump())


@app.get("/tutores")
async def listar_tutores():
    """Lista todos os tutores em ordem crescente de id."""
    return [dict(registro) for registro in conexao.execute("select * from tutores order by id")]


@app.get("/tutores/{id}")
async def ler_tutor(id: int):
    """Devolve o tutor pelo id, ou 404 se não existir."""
    return buscar_registro("tutores", id)


@app.put("/tutores/{id}")
async def atualizar_tutor(id: int, body: TutorIn):
    """Substitui os dados do tutor pelo corpo recebido. Responde 404 se o tutor não existir."""
    return atualizar_registro("tutores", id, body.model_dump())


@app.delete("/tutores/{id}", status_code=204)
async def excluir_tutor(id: int):
    """
    Remove o tutor se ele não tiver pets. Responde 404 se não existir, 409 (tutor possui pets)
    se houver pets e 204 quando remove.
    """
    buscar_registro("tutores", id)
    if conexao.execute("select 1 from pets where tutor_id=?", (id,)).fetchone():
        lancar_erro(409, "tutor possui pets")
    conexao.execute("delete from tutores where id=?", (id,))
    conexao.commit()
    return Response(status_code=204)


@app.get("/tutores/{id}/pets")
async def pets_do_tutor(id: int):
    """Lista os pets do tutor. Responde 404 se o tutor não existir."""
    buscar_registro("tutores", id)
    return [dict(registro) for registro in conexao.execute("select * from pets where tutor_id=? order by id", (id,))]


@app.get("/tutores/{id}/faturas")
async def faturas_do_tutor(id: int):
    """
    Lista as faturas do tutor, cada uma formatada por formatar_fatura. Responde 404 se o tutor
    não existir.
    """
    buscar_registro("tutores", id)
    return [formatar_fatura(dict(registro)) for registro in conexao.execute("select * from faturas where tutor_id=? order by id", (id,))]


def buscar_plano_tutor(id):
    """
    Retorna um dicionário com tutor_id e plano, lidos da tabela planos. Se o tutor não tiver
    registro nessa tabela, o plano é 'nenhum'. A função não verifica se o tutor existe; quem
    chama precisa fazer essa checagem.
    """
    registro = conexao.execute("select plano from planos where tutor_id=?", (id,)).fetchone()
    # Sem registro na tabela planos, o plano padrão é 'nenhum'.
    return {"tutor_id": id, "plano": registro["plano"] if registro else "nenhum"}


@app.get("/tutores/{id}/plano")
async def ler_plano_tutor(id: int):
    """
    GET /tutores/{id}/plano: responde 404 se o tutor não existir, verificado por
    buscar_registro, e 200 com o plano devolvido por buscar_plano_tutor. Esta rota não existe na
    especificação.
    """
    buscar_registro("tutores", id)
    return buscar_plano_tutor(id)


@app.put("/tutores/{id}/plano")
async def atualizar_plano_tutor(id: int, body: PlanoIn):
    """
    PUT /tutores/{id}/plano: responde 404 se o tutor não existir. Caso contrário, grava o plano
    do tutor na tabela planos, substituindo o anterior, e responde 200 com o plano atualizado.
    Esta rota não existe na especificação.
    """
    buscar_registro("tutores", id)
    conexao.execute("insert or replace into planos(tutor_id, plano) values(?,?)", (id, body.plano))
    conexao.commit()
    return buscar_plano_tutor(id)


@app.post("/pets", status_code=201)
async def criar_pet(body: PetIn):
    """Confirma que o tutor informado existe (404) e cria o pet, respondendo 201."""
    buscar_registro("tutores", body.tutor_id)
    return inserir_registro("pets", body.model_dump())


@app.get("/pets/{id}")
async def ler_pet(id: int):
    """Devolve o pet pelo id, ou 404 se não existir."""
    return buscar_registro("pets", id)


@app.put("/pets/{id}")
async def atualizar_pet(id: int, body: PetIn):
    """Confere se o pet e o tutor informado existem (404 em qualquer caso) e atualiza o pet."""
    buscar_registro("pets", id)
    buscar_registro("tutores", body.tutor_id)
    return atualizar_registro("pets", id, body.model_dump())


@app.delete("/pets/{id}", status_code=204)
async def excluir_pet(id: int):
    """
    Remove o pet se ele não tiver agendamentos nem vacinas e responde 204 quando remove.
    Responde 404 se o pet não existir, 409 com 'pet possui agendamentos' se houver agendamentos
    e 409 com 'pet possui vacinas' se houver vacinas, nessa ordem. A checagem de vacinas diverge
    de SPEC.md, que prevê 409 só para agendamentos.
    """
    buscar_registro("pets", id)
    if conexao.execute("select 1 from agendamentos where pet_id=?", (id,)).fetchone():
        lancar_erro(409, "pet possui agendamentos")
    # Checagem de vacinas: não prevista em SPEC.md.
    if conexao.execute("select 1 from vacinas where pet_id=?", (id,)).fetchone():
        lancar_erro(409, "pet possui vacinas")
    conexao.execute("delete from pets where id=?", (id,))
    conexao.commit()
    return Response(status_code=204)


@app.post("/veterinarios", status_code=201)
async def criar_veterinario(body: VeterinarioIn):
    """
    Cria o veterinário, recusando com 409 um CRMV já cadastrado. Responde 201 em caso de
    sucesso.
    """
    if conexao.execute("select 1 from veterinarios where crmv=?", (body.crmv,)).fetchone():
        lancar_erro(409, "crmv ja existe")
    return inserir_registro("veterinarios", body.model_dump())


@app.get("/veterinarios")
async def listar_veterinarios():
    """Lista todos os veterinários em ordem crescente de id."""
    return [dict(registro) for registro in conexao.execute("select * from veterinarios order by id")]


@app.get("/veterinarios/{id}")
async def ler_veterinario(id: int):
    """Devolve o veterinário pelo id, ou 404 se não existir."""
    return buscar_registro("veterinarios", id)


@app.post("/produtos", status_code=201)
async def criar_produto(body: ProdutoIn):
    """Cria o produto e responde 201 com o registro criado."""
    return inserir_registro("produtos", body.model_dump())


@app.get("/produtos")
async def listar_produtos():
    """Lista todos os produtos em ordem crescente de id."""
    return [dict(registro) for registro in conexao.execute("select * from produtos order by id")]


@app.get("/produtos/{id}")
async def ler_produto(id: int):
    """Devolve o produto pelo id, ou 404 se não existir."""
    return buscar_registro("produtos", id)


@app.post("/produtos/{id}/entrada")
async def entrada_produto(id: int, body: EntradaEstoqueIn):
    """
    Soma a quantidade ao estoque do produto e devolve o produto atualizado. Responde 404 se não
    existir.
    """
    return atualizar_registro("produtos", id, {"estoque": buscar_registro("produtos", id)["estoque"] + body.quantidade})


def preparar_dados_vacina(corpo):
    """
    Valida se o pet e o veterinário informados existem (404 caso contrário) e calcula
    `data_reforco` somando `intervalo_reforco_dias` à `data_aplicacao`. Devolve os campos do
    corpo acrescidos de `data_reforco` no formato YYYY-MM-DD. Responde 422 se a soma estourar o
    limite de data. O recurso de vacinas não é descrito em SPEC.md, então esta lógica não tem
    correspondente na especificação.
    """
    buscar_registro("pets", corpo.pet_id)
    buscar_registro("veterinarios", corpo.veterinario_id)
    # Único erro tratado aqui: estouro ao somar o intervalo, devolvido como 422.
    try:
        # Data de reforço = data da aplicação + intervalo em dias.
        reforco_dt = datetime.strptime(corpo.data_aplicacao, "%Y-%m-%d") + timedelta(days=corpo.intervalo_reforco_dias)
    except OverflowError:
        lancar_erro(422, "intervalo_reforco_dias muito grande")
    return {**corpo.model_dump(), "data_reforco": reforco_dt.strftime("%Y-%m-%d")}


@app.post("/vacinas", status_code=201)
async def criar_vacina(body: VacinaIn):
    """
    Cria uma vacina a partir do corpo, já validado e completado por `vacina_data`, e responde
    201 com o registro criado. Responde 404 se o pet ou o veterinário não existir e 422 nos
    mesmos casos de `vacina_data`. O recurso de vacinas não consta em SPEC.md.
    """
    return inserir_registro("vacinas", preparar_dados_vacina(body))


@app.get("/vacinas/reforcos-pendentes")
async def listar_reforcos_pendentes(ate: DataIso):
    """
    Lista as vacinas com `data_reforco` até a data do parâmetro de consulta `ate` (YYYY-MM-DD,
    obrigatório), inclusive, ordenadas por data de reforço e depois por id. Sem resultados,
    devolve lista vazia. Parâmetro ausente ou inválido gera 422 pela validação automática do
    FastAPI. O recurso não consta em SPEC.md.
    """
    # Comparação inclusiva: reforços na própria data `ate` entram na lista.
    registros = conexao.execute("select * from vacinas where data_reforco<=? order by data_reforco, id", (ate,))
    return [dict(registro) for registro in registros]


@app.get("/vacinas/{id}")
async def ler_vacina(id: int):
    """
    Devolve a vacina com o `id` informado. Responde 404 se ela não existir. O recurso não consta
    em SPEC.md.
    """
    return buscar_registro("vacinas", id)


@app.put("/vacinas/{id}")
async def atualizar_vacina(id: int, body: VacinaIn):
    """
    Atualiza a vacina `id` com o corpo enviado, recalculando `data_reforco` com as mesmas regras
    de `vacina_data`. Responde 404 se a vacina não existir, 404 se o pet ou o veterinário
    informado não existir e 422 nas validações de `vacina_data`. Devolve o resultado de
    `update`. O recurso não consta em SPEC.md.
    """
    buscar_registro("vacinas", id)
    return atualizar_registro("vacinas", id, preparar_dados_vacina(body))


@app.delete("/vacinas/{id}", status_code=204)
async def excluir_vacina(id: int):
    """
    Remove a vacina `id` e responde 204 sem corpo. Responde 404 se ela não existir. Não há
    nenhuma verificação de dependências antes da remoção. O recurso não consta em SPEC.md.
    """
    buscar_registro("vacinas", id)
    conexao.execute("delete from vacinas where id=?", (id,))
    conexao.commit()
    return Response(status_code=204)


@app.get("/pets/{id}/vacinas")
async def vacinas_do_pet(id: int):
    """
    Lista as vacinas do pet `id`, da aplicação mais recente para a mais antiga, com desempate
    por id. Responde 404 se o pet não existir. O recurso não consta em SPEC.md, e a ordenação
    difere do padrão de id crescente da especificação.
    """
    buscar_registro("pets", id)
    # Ordenação decrescente por data de aplicação, não por id crescente.
    registros = conexao.execute("select * from vacinas where pet_id=? order by data_aplicacao desc, id", (id,))
    return [dict(registro) for registro in registros]


def expediente_do_dia(dia):
    """
    Retorna abertura e fechamento do dia da semana em horas: segunda a sexta de 8 às 18, sábado
    de 8 às 12. Domingo retorna None, indicando que está fechado.
    """
    # Índices de dia do Python: 5 é sábado e 6 é domingo. Os demais dias usam o expediente padrão.
    return {5: (8, 12), 6: None}.get(dia.weekday(), (8, 18))


@app.post("/agendamentos", status_code=201)
async def criar_agendamento(body: AgendamentoIn):
    """
    Valida e cria um agendamento com status agendado. A ordem das checagens é: pet e veterinário
    existem (404), duração múltipla de 15 entre 15 e 120 (422), início posterior a agora (422),
    intervalo dentro do expediente no mesmo dia (422) e ausência de sobreposição com
    agendamentos agendado ou concluído do mesmo veterinário (409). O fim é o início mais a
    duração.
    """
    buscar_registro("pets", body.pet_id)
    buscar_registro("veterinarios", body.veterinario_id)
    minutos = body.duracao_minutos
    # Duração deve ser múltipla de 15 e estar entre 15 e 120 minutos.
    if minutos % 15 or not 15 <= minutos <= 120:
        lancar_erro(422, "duracao invalida")
    inicio_dt = datetime.strptime(body.inicio, FORMATO_DATA_HORA)
    termino = inicio_dt + timedelta(minutes=minutos)
    if inicio_dt <= datetime.now():
        lancar_erro(422, "inicio deve ser futuro")
    expediente = expediente_do_dia(inicio_dt)
    # O intervalo inteiro precisa caber no mesmo dia, entre a abertura e o fechamento do
    # expediente.
    if not expediente or inicio_dt.date() != termino.date() or not (
        inicio_dt.replace(hour=expediente[0], minute=0) <= inicio_dt and termino <= inicio_dt.replace(hour=expediente[1], minute=0)
    ):
        lancar_erro(422, "fora do expediente")
    fim = termino.strftime(FORMATO_DATA_HORA)
    # Intervalos são semiabertos: um agendamento que termina exatamente quando o novo começa não
    # conflita.
    if conexao.execute(
        "select 1 from agendamentos where veterinario_id=? and status in ('agendado','concluido') and inicio<? and fim>?",
        (body.veterinario_id, fim, body.inicio),
    ).fetchone():
        lancar_erro(409, "conflito de agenda")
    return inserir_registro("agendamentos", {
        "pet_id": body.pet_id, "veterinario_id": body.veterinario_id, "inicio": body.inicio,
        "fim": fim, "duracao_minutos": minutos, "status": "agendado",
    })


@app.get("/agendamentos/{id}")
async def ler_agendamento(id: int):
    """Devolve o agendamento pelo id, ou 404 se não existir."""
    return buscar_registro("agendamentos", id)


@app.get("/agendamentos")
async def listar_agendamentos(veterinario_id: Optional[int] = None, data: Optional[DataIso] = None):
    """
    Lista agendamentos em ordem de início, com filtros opcionais por veterinário e por dia do
    início. Parâmetros nulos desligam o filtro correspondente.
    """
    # A data é comparada com os dez primeiros caracteres do início, que são a parte AAAA-MM-DD.
    registros = conexao.execute(
        "select * from agendamentos where (?1 is null or veterinario_id=?1) and (?2 is null or substr(inicio,1,10)=?2) order by inicio, id",
        (veterinario_id, data),
    )
    return [dict(registro) for registro in registros]


@app.post("/agendamentos/{id}/cancelar")
async def cancelar_agendamento(id: int, body: Optional[CancelamentoIn] = None):
    """
    Cancela um agendamento com status agendado, respondendo 404 se ele não existir e 409 se o
    status for outro. O momento do cancelamento vem do corpo (campo momento) ou da hora atual, e
    a diferença até o início é comparada com 12 horas: se for menor, o status vira
    cancelado_tardio; caso contrário, cancelado. Em cancelamento tardio, também é inserida uma
    fatura aberta para o tutor do pet, com uma taxa fixa de 5000 centavos e sem atendimento
    associado. Atenção: o limite de 12 horas e a cobrança da taxa divergem da especificação, que
    define 24 horas e não prevê taxa.
    """
    agendamento = buscar_registro("agendamentos", id)
    if agendamento["status"] != "agendado":
        lancar_erro(409, "agendamento nao esta agendado")
    # Sem corpo com momento, o cancelamento usa a hora atual do servidor.
    momento_cancelamento = datetime.strptime(body.momento, FORMATO_DATA_HORA) if body and body.momento else datetime.now()
    # O limite do código é 12 horas, mas a especificação exige 24 horas para cancelado. Menos de
    # 12 horas resulta em tardio; exatamente 12 horas não é tardio.
    tardio = datetime.strptime(agendamento["inicio"], FORMATO_DATA_HORA) - momento_cancelamento < timedelta(hours=12)
    if tardio:
        tutor_id = buscar_registro("pets", agendamento["pet_id"])["tutor_id"]
        # Taxa fixa de 5000 centavos para cancelamento tardio. A especificação não prevê essa
        # cobrança.
        taxa_cancelamento_tardio = {"descricao": "Taxa de cancelamento tardio", "quantidade": 1, "valor_unitario_centavos": 5000, "total_centavos": 5000}
        # A fatura é aberta sem atendimento_id e é criada antes da atualização do status do
        # agendamento.
        inserir_registro("faturas", {"tutor_id": tutor_id, "atendimento_id": None, "status": "aberta", "itens": json.dumps([taxa_cancelamento_tardio])})
    return atualizar_registro("agendamentos", id, {"status": "cancelado_tardio" if tardio else "cancelado"})


def formatar_fatura(registro):
    """
    Prepara a fatura para resposta: converte o campo itens de texto JSON em lista, usa 0 quando
    desconto_centavos é nulo e calcula total_centavos como a soma dos totais dos itens menos o
    desconto. Diverge da especificação, que define total_centavos como a soma dos itens, sem
    desconto.
    """
    registro["itens"] = json.loads(registro["itens"])
    registro["desconto_centavos"] = registro["desconto_centavos"] or 0
    registro["total_centavos"] = sum(item_fatura["total_centavos"] for item_fatura in registro["itens"]) - registro["desconto_centavos"]
    return registro


def item_fatura(descricao, quantidade, valor_unitario):
    """Monta um item de fatura com total igual à quantidade multiplicada pelo valor unitário."""
    return {"descricao": descricao, "quantidade": quantidade, "valor_unitario_centavos": valor_unitario, "total_centavos": quantidade * valor_unitario}


@app.post("/agendamentos/{id}/atendimento", status_code=201)
async def criar_atendimento(id: int, body: AtendimentoIn):
    """
    Registra o atendimento de um agendamento. Responde 404 se o agendamento ou algum produto não
    existir e 409 se o agendamento não estiver agendado ou se a soma das quantidades de algum
    produto superar o estoque, caso em que nada muda. No sucesso, na mesma transação, marca o
    agendamento como concluido, baixa o estoque, cria fatura aberta para o tutor do pet com o
    item de consulta e um item por produto usado, e responde 201. O desconto do plano do tutor
    diverge da especificação, que não prevê desconto.
    """
    agendamento = buscar_registro("agendamentos", id)
    produtos_consultados = [buscar_registro("produtos", uso_produto.produto_id) for uso_produto in body.produtos]
    if agendamento["status"] != "agendado":
        lancar_erro(409, "agendamento nao esta agendado")
    quantidade_por_produto = {}
    for uso_produto in body.produtos:
        # Quantidades de um mesmo produto são somadas antes de checar o estoque.
        quantidade_por_produto[uso_produto.produto_id] = quantidade_por_produto.get(uso_produto.produto_id, 0) + uso_produto.quantidade
    for pid, qty in quantidade_por_produto.items():
        if buscar_registro("produtos", pid)["estoque"] < qty:
            lancar_erro(409, "estoque insuficiente")
    tutor_id = buscar_registro("pets", agendamento["pet_id"])["tutor_id"]
    # Um item por entrada de produtos, na ordem enviada. Repetições geram itens separados.
    itens = [item_fatura("Consulta", 1, VALOR_CONSULTA)] + [
        item_fatura(produto["nome"], uso_produto.quantidade, produto["preco_centavos"]) for produto, uso_produto in zip(produtos_consultados, body.produtos)
    ]
    # O desconto do plano do tutor (prata 10%, ouro 20%) incide só sobre a consulta e é gravado em
    # valor_desconto_centavos da fatura.
    valor_desconto_centavos = itens[0]["total_centavos"] * DESCONTO_PERCENTUAL[buscar_plano_tutor(tutor_id)["plano"]] // 100
    for pid, qty in quantidade_por_produto.items():
        conexao.execute("update produtos set estoque=estoque-? where id=?", (qty, pid))
    conexao.execute("update agendamentos set status='concluido' where id=?", (id,))
    atendimento_id = conexao.execute(
        "insert into atendimentos(agendamento_id, anotacoes, produtos) values(?,?,?)",
        (id, body.anotacoes, json.dumps([uso_produto.model_dump() for uso_produto in body.produtos])),
    ).lastrowid
    fatura_id = conexao.execute(
        "insert into faturas(tutor_id, atendimento_id, status, itens, desconto_centavos) values(?,?,'aberta',?,?)",
        (tutor_id, atendimento_id, json.dumps(itens), valor_desconto_centavos),
    ).lastrowid
    conexao.execute("update atendimentos set fatura_id=? where id=?", (fatura_id, atendimento_id))
    # A fatura só é confirmada junto com as demais alterações, no commit final.
    conexao.commit()
    return ler_atendimento_completo(atendimento_id)


def ler_atendimento_completo(id):
    """
    Busca o atendimento e converte a lista de produtos de texto JSON para lista. Responde 404 se
    não existir.
    """
    registro = buscar_registro("atendimentos", id)
    registro["produtos"] = json.loads(registro["produtos"])
    return registro


@app.get("/atendimentos/{id}")
async def ler_atendimento(id: int):
    """Devolve o atendimento pelo id, ou 404 se não existir."""
    return ler_atendimento_completo(id)


@app.get("/faturas/{id}")
async def ler_fatura(id: int):
    """Devolve a fatura pelo id, com itens e total calculados. Responde 404 se não existir."""
    return formatar_fatura(buscar_registro("faturas", id))


@app.post("/faturas/{id}/itens")
async def adicionar_item_fatura(id: int, body: ItemFaturaIn):
    """
    Acrescenta um item avulso à fatura e recalcula o total. Responde 404 se a fatura não existir
    e 409 se ela já estiver paga.
    """
    fatura_id = formatar_fatura(buscar_registro("faturas", id))
    if fatura_id["status"] == "paga":
        lancar_erro(409, "fatura paga")
    itens = fatura_id["itens"] + [item_fatura(body.descricao, body.quantidade, body.valor_unitario_centavos)]
    return formatar_fatura(atualizar_registro("faturas", id, {"itens": json.dumps(itens)}))


@app.post("/faturas/{id}/pagar")
async def pagar_fatura(id: int):
    """Marca a fatura como paga. Responde 404 se não existir e 409 se já estiver paga."""
    if buscar_registro("faturas", id)["status"] == "paga":
        lancar_erro(409, "fatura ja paga")
    return formatar_fatura(atualizar_registro("faturas", id, {"status": "paga"}))
