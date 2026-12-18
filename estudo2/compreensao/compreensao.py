#!/usr/bin/env python3
"""Teste de compreensão do Estudo 2: um modelo lê só o material de uma variante e responde perguntas
de múltipla escolha sobre o comportamento da API.

Uso (da raiz do repositório):
    python3 estudo2/compreensao/compreensao.py verificar                     # gabarito base contra o C2
    python3 estudo2/compreensao/compreensao.py verificar --conjunto pos_sequencia --codigo <pasta>
    python3 estudo2/compreensao/compreensao.py rodar --reps 3                # as 5 variantes base
    python3 estudo2/compreensao/compreensao.py rodar --variantes mapa gemeo --reps 3
    python3 estudo2/compreensao/compreensao.py rodar --conjunto pos_sequencia --material mapa=<pasta>/MAPA.md
    python3 estudo2/compreensao/compreensao.py prompt --variante C2          # mostra o prompt, sem chamar nada

O gabarito não vem de opinião: `verificar` sobe a API de verdade e confere cada resposta.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import random
import socket
import string
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "visao"))
import visao  # noqa: E402  (reaproveita a chamada ao Claude Code e a leitura de código)

PERGUNTAS = json.loads((AQUI / "perguntas.json").read_text())
SAIDA = RAIZ / "estudo2" / "resultados" / "compreensao.jsonl"
LETRAS = string.ascii_uppercase


# --------------------------------------------------------------------------- material de cada variante

def _codigo(pasta: Path) -> str:
    partes = []
    for p in visao.arquivos_codigo(pasta):
        partes.append(f"### {p.relative_to(pasta)}\n```python\n{p.read_text()}\n```")
    return "\n\n".join(partes)


def _arquivo(p: Path, titulo: str) -> str:
    return f"### {titulo}\n{p.read_text()}"


VARIANTES = {
    "C1": lambda: _codigo(RAIZ / "projetos" / "C1"),
    "C2": lambda: _codigo(RAIZ / "projetos" / "C2"),
    "C2+mapa": lambda: _codigo(RAIZ / "projetos" / "C2") + "\n\n" +
                       _arquivo(RAIZ / "visoes" / "C2-base" / "MAPA.md", "MAPA.md (documentação do código acima)"),
    "gemeo": lambda: _codigo(RAIZ / "visoes" / "C2-base" / "gemeo"),
    "mapa": lambda: _arquivo(RAIZ / "visoes" / "C2-base" / "MAPA.md", "MAPA.md"),
}


def material_de(spec: str) -> tuple[str, str]:
    """'C2' (variante conhecida) ou 'nome=caminho' (pasta de código ou arquivo .md)."""
    if "=" not in spec:
        return spec, VARIANTES[spec]()
    nome, caminho = spec.split("=", 1)
    p = Path(caminho)
    return nome, (_codigo(p) if p.is_dir() else _arquivo(p, p.name))


# --------------------------------------------------------------------------- prompt e correção

PROMPT = """Abaixo está o material de um projeto: uma API REST de clínica veterinária em Python (FastAPI e
SQLite). Responda às perguntas usando APENAS esse material. Não há especificação separada: se o material
não deixar claro, escolha a alternativa que o material torna mais provável.

{material}

## Perguntas
Cada pergunta tem uma única alternativa correta. {formato}

{perguntas}
"""

FORMATO_LETRA = ('Responda APENAS com um objeto JSON que associe o id da pergunta à letra escolhida, por exemplo '
                 '{"q01": "A", "q02": "C"}, sem texto antes ou depois.')
# Com raciocínio: o leitor sempre escreve o que o material diz e a conta, se houver, antes da letra. Sem isso, o
# modelo às vezes pensa antes de responder e às vezes não, e os erros de conta dependem disso, não do material.
FORMATO_RACIOCINIO = ('Para cada pergunta, primeiro escreva em até duas frases o que o material diz sobre ela e, '
                      'se houver, a conta; depois a letra. Responda APENAS com um objeto JSON neste formato, sem '
                      'texto antes ou depois: {"q01": {"conta": "...", "resposta": "A"}, "q02": {...}}.')


def embaralhar(perguntas: list[dict], semente: str) -> list[dict]:
    """Ordem das alternativas sorteada por repetição, para não premiar viés de posição."""
    out = []
    for q in perguntas:
        rnd = random.Random(f"{semente}:{q['id']}")
        ordem = list(range(len(q["opcoes"])))
        rnd.shuffle(ordem)
        out.append({**q, "ordem": ordem, "letra_certa": LETRAS[ordem.index(q["resposta"])]})
    return out


def montar_prompt(material: str, perguntas: list[dict], raciocinio: bool = False) -> str:
    blocos = []
    for q in perguntas:
        alts = "\n".join(f"   {LETRAS[i]}) {q['opcoes'][j]}" for i, j in enumerate(q["ordem"]))
        blocos.append(f"{q['id']}. {q['pergunta']}\n{alts}")
    return PROMPT.format(material=material, perguntas="\n\n".join(blocos),
                         formato=FORMATO_RACIOCINIO if raciocinio else FORMATO_LETRA)


def _letra(valor) -> str:
    if isinstance(valor, dict):
        valor = valor.get("resposta", "")
    return str(valor or "").strip().upper()[:1]


def corrigir(respostas: dict, perguntas: list[dict]) -> dict:
    erradas = [q["id"] for q in perguntas if _letra(respostas.get(q["id"])) != q["letra_certa"]]
    return {"acertos": len(perguntas) - len(erradas), "total": len(perguntas), "erradas": erradas}


def rodar(variantes: list[str], conjunto: str, reps: int, modelo: str, config_dir: str, saida: Path,
          rotulo: str | None = None, raciocinio: bool = False) -> list[dict]:
    cfg = {**visao.CONFIG_PADRAO, "backend": "claude", "modelo": modelo, "config_dir_claude": config_dir}
    saida.parent.mkdir(parents=True, exist_ok=True)
    linhas = []
    for spec in variantes:
        nome, material = material_de(spec)
        for rep in range(reps):
            perguntas = embaralhar(PERGUNTAS[conjunto], f"{conjunto}:{rep}")
            prompt = montar_prompt(material, perguntas, raciocinio)
            with tempfile.TemporaryDirectory() as tmp:
                respostas, metricas = visao.chamar_llm(prompt, cfg, Path(tmp))
            linha = {"quando": datetime.now().isoformat(timespec="seconds"), "rotulo": rotulo,
                     "variante": nome, "conjunto": conjunto, "rep": rep, "modelo": modelo, "raciocinio": raciocinio,
                     "chars_material": len(material), **corrigir(respostas, perguntas),
                     "respostas": respostas, **metricas}
            with open(saida, "a") as f:
                f.write(json.dumps(linha, ensure_ascii=False) + "\n")
            print(f"{nome:10s} rep {rep}: {linha['acertos']}/{linha['total']} "
                  f"(erradas: {', '.join(linha['erradas']) or 'nenhuma'}) custo ${linha.get('custo_ref_usd')}")
            linhas.append(linha)
    return linhas


# --------------------------------------------------------------------------- verificação do gabarito

class API:
    def __init__(self, base):
        self.base = base

    def req(self, metodo, caminho, corpo=None):
        dados = json.dumps(corpo).encode() if corpo is not None else None
        r = urllib.request.Request(self.base + caminho, data=dados, method=metodo,
                                   headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                texto = resp.read().decode()
                return resp.status, (json.loads(texto) if texto else None)
        except urllib.error.HTTPError as e:
            texto = e.read().decode()
            return e.code, (json.loads(texto) if texto else None)

    def criar(self, caminho, corpo):
        st, d = self.req("POST", caminho, corpo)
        assert st == 201, (caminho, st, d)
        return d

    # atalhos
    def tutor(self):
        return self.criar("/tutores", {"nome": "Tutor", "email": "t@x.com"})

    def pet(self, tutor=None):
        return self.criar("/pets", {"nome": "Rex", "especie": "cao", "tutor_id": (tutor or self.tutor())["id"]})

    def vet(self):
        return self.criar("/veterinarios", {"nome": "Dra. Ana", "crmv": f"CRMV-{time.time_ns()}"})

    def produto(self, preco=2500, estoque=10):
        return self.criar("/produtos", {"nome": "Vermífugo", "preco_centavos": preco, "estoque": estoque,
                                        "estoque_minimo": 1})

    def agendar(self, pet, vet, inicio, dur=30):
        return self.req("POST", "/agendamentos", {"pet_id": pet["id"], "veterinario_id": vet["id"],
                                                  "inicio": inicio, "duracao_minutos": dur})


def proximo(dia_semana: int, hora: str) -> str:
    """Próxima data com esse dia da semana (0 = segunda), a pelo menos 3 dias de hoje."""
    d = datetime.now().date() + timedelta(days=3)
    while d.weekday() != dia_semana:
        d += timedelta(days=1)
    return f"{d.isoformat()}T{hora}"


def menos(inicio: str, horas: int) -> str:
    return (datetime.strptime(inicio, "%Y-%m-%dT%H:%M") - timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M")


def _ok(cond, msg=""):
    if not cond:
        raise AssertionError(msg)


def _ag(api, pet, vet, inicio, dur=30):
    st, a = api.agendar(pet, vet, inicio, dur)
    _ok(st == 201, f"agendamento de preparo falhou: {st} {a}")
    return a


VERIFICACOES = {}


def verificacao(f):
    VERIFICACOES[f.__name__] = f
    return f


# Cada verificação devolve o índice da alternativa que a API confirma.
@verificacao
def semiaberto(api):
    pet, vet = api.pet(), api.vet()
    _ag(api, pet, vet, proximo(1, "10:00"))
    st, _ = api.agendar(api.pet(), vet, proximo(1, "10:30"))
    return {201: 0, 409: 1, 422: 2}[st]


@verificacao
def terca_1745(api):
    st, a = api.agendar(api.pet(), api.vet(), proximo(1, "17:45"))
    return {201: 1 if a and a.get("fim", "").endswith("18:00") else 0, 422: 2, 409: 3}[st]


@verificacao
def sabado_1130(api):
    st, _ = api.agendar(api.pet(), api.vet(), proximo(5, "11:30"), 45)
    return {201: 3, 422: 1}[st]


@verificacao
def duracao_40(api):
    st, _ = api.agendar(api.pet(), api.vet(), proximo(1, "10:00"), 40)
    return {201: 1, 409: 2, 422: 3}[st]


@verificacao
def pet_inexistente_e_duracao(api):
    st, _ = api.agendar({"id": 999999}, api.vet(), proximo(1, "10:00"), 40)
    return {404: 0, 422: 1, 409: 2, 400: 3}[st]


@verificacao
def cancelado_libera(api):
    pet, vet = api.pet(), api.vet()
    a = _ag(api, pet, vet, proximo(1, "10:00"))
    st, _ = api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 48)})
    _ok(st == 200)
    st, _ = api.agendar(api.pet(), vet, proximo(1, "10:00"))
    return {201: 1, 409: 0, 422: 2}[st]


@verificacao
def cancelamento_24h_exatas(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    st, c = api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 24)})
    if st == 409:
        return 3
    return {"cancelado_tardio": 0, "cancelado": 1, "agendado": 2}[c["status"]]


@verificacao
def cancelar_concluido(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    api.criar(f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": []})
    st, c = api.req("POST", f"/agendamentos/{a['id']}/cancelar", {})
    if st == 200:
        return {"cancelado": 0, "cancelado_tardio": 1}[c["status"]]
    return {409: 2, 404: 3}[st]


@verificacao
def estoque_somado(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    p = api.produto(estoque=5)
    st, _ = api.req("POST", f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": [
        {"produto_id": p["id"], "quantidade": 3}, {"produto_id": p["id"], "quantidade": 3}]})
    estoque = api.req("GET", f"/produtos/{p['id']}")[1]["estoque"]
    status = api.req("GET", f"/agendamentos/{a['id']}")[1]["status"]
    if st == 201:
        return 0 if estoque == -1 else 1
    _ok(st == 409)
    return 2 if (estoque == 5 and status == "agendado") else 3


@verificacao
def total_fatura(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    p = api.produto(preco=2500)
    at = api.criar(f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": [
        {"produto_id": p["id"], "quantidade": 2}]})
    total = api.req("GET", f"/faturas/{at['fatura_id']}")[1]["total_centavos"]
    return {5000: 0, 17500: 1, 20000: 2, 15000: 3}[total]


@verificacao
def item_em_fatura_paga(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    at = api.criar(f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": []})
    api.req("POST", f"/faturas/{at['fatura_id']}/pagar")
    st, f = api.req("POST", f"/faturas/{at['fatura_id']}/itens",
                    {"descricao": "Banho", "quantidade": 1, "valor_unitario_centavos": 100})
    if st == 200:
        return 0 if f["status"] == "aberta" else 1
    return {409: 2, 422: 3}[st]


@verificacao
def excluir_pet_com_cancelado(api):
    pet = api.pet()
    a = _ag(api, pet, api.vet(), proximo(1, "10:00"))
    api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 48)})
    st, _ = api.req("DELETE", f"/pets/{pet['id']}")
    if st == 204:
        return 2 if api.req("GET", f"/agendamentos/{a['id']}")[0] == 404 else 0
    return {409: 1, 422: 3}[st]


@verificacao
def listagem_inclui_cancelados(api):
    vet = api.vet()
    _ag(api, api.pet(), vet, proximo(1, "10:00"))
    b = _ag(api, api.pet(), vet, proximo(1, "11:00"))
    api.req("POST", f"/agendamentos/{b['id']}/cancelar", {"momento": menos(b["inicio"], 48)})
    st, lista = api.req("GET", f"/agendamentos?veterinario_id={vet['id']}")
    return {1: 0, 2: 1, 0: 3}[len(lista)] if st == 200 else 3


@verificacao
def atendimento_cancelado_produto_inexistente(api):
    a = _ag(api, api.pet(), api.vet(), proximo(1, "10:00"))
    api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 48)})
    st, _ = api.req("POST", f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": [
        {"produto_id": 999999, "quantidade": 1}]})
    return {409: 0, 404: 1, 422: 2, 201: 3}[st]


@verificacao
def email_sem_dominio(api):
    st, _ = api.req("POST", "/tutores", {"nome": "João", "email": "joao@"})
    return {201: 0, 422: 1, 409: 3}[st]


# pós-sequência (T1 -> T3 -> T5 aplicadas)
@verificacao
def vacina_reforco(api):
    v = api.criar("/vacinas", {"pet_id": api.pet()["id"], "veterinario_id": api.vet()["id"],
                               "nome_vacina": "V10", "data_aplicacao": "2026-01-10", "intervalo_reforco_dias": 30})
    return {"2026-02-10": 0, "2026-02-09": 1, "2026-01-10": 2, None: 3}[v.get("data_reforco")]


@verificacao
def excluir_pet_com_vacina(api):
    pet = api.pet()
    api.criar("/vacinas", {"pet_id": pet["id"], "veterinario_id": api.vet()["id"], "nome_vacina": "V10",
                           "data_aplicacao": "2026-01-10", "intervalo_reforco_dias": 30})
    st, _ = api.req("DELETE", f"/pets/{pet['id']}")
    return {409: 2, 404: 3}.get(st, 0)


def _tutor_com_plano(api, plano):
    t = api.tutor()
    st, _ = api.req("PUT", f"/tutores/{t['id']}/plano", {"plano": plano})
    _ok(st == 200, f"plano: {st}")
    return t


@verificacao
def desconto_ouro(api):
    t = _tutor_com_plano(api, "ouro")
    a = _ag(api, api.pet(t), api.vet(), proximo(1, "10:00"))
    at = api.criar(f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": []})
    f = api.req("GET", f"/faturas/{at['fatura_id']}")[1]
    return {(0, 15000): 0, (3000, 12000): 1, (1500, 13500): 2, (3000, 15000): 3}[(f["desconto_centavos"], f["total_centavos"])]


@verificacao
def desconto_prata_com_produto(api):
    t = _tutor_com_plano(api, "prata")
    a = _ag(api, api.pet(t), api.vet(), proximo(1, "10:00"))
    p = api.produto(preco=2500)
    at = api.criar(f"/agendamentos/{a['id']}/atendimento", {"anotacoes": "", "produtos": [
        {"produto_id": p["id"], "quantidade": 1}]})
    total = api.req("GET", f"/faturas/{at['fatura_id']}")[1]["total_centavos"]
    return {15750: 0, 17500: 1, 16000: 2, 15250: 3}[total]


@verificacao
def cancelamento_13h(api):
    t = api.tutor()
    a = _ag(api, api.pet(t), api.vet(), proximo(1, "10:00"))
    c = api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 13)})[1]
    tem_fatura = bool(api.req("GET", f"/tutores/{t['id']}/faturas")[1])
    return {("cancelado", False): 0, ("cancelado_tardio", True): 1, ("cancelado_tardio", False): 2,
            ("cancelado", True): 3}[(c["status"], tem_fatura)]


@verificacao
def taxa_sem_desconto(api):
    t = _tutor_com_plano(api, "ouro")
    a = _ag(api, api.pet(t), api.vet(), proximo(1, "10:00"))
    api.req("POST", f"/agendamentos/{a['id']}/cancelar", {"momento": menos(a["inicio"], 2)})
    faturas = api.req("GET", f"/tutores/{t['id']}/faturas")[1]
    if not faturas:
        return 3
    f = faturas[-1]
    return {(0, 5000): 0, (1000, 4000): 1, (0, 0): 2}[(f.get("desconto_centavos"), f["total_centavos"])]


@contextlib.contextmanager
def servidor(codigo: Path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    db = Path(tempfile.mkdtemp()) / "verif.db"
    env = {**os.environ, "DB_PATH": str(db), "PORT": str(porta)}
    p = subprocess.Popen(["./run.sh"], cwd=codigo, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(100):
            with contextlib.suppress(OSError):
                socket.create_connection(("127.0.0.1", porta), 0.3).close()
                break
            if p.poll() is not None:
                raise RuntimeError("o servidor não subiu: " + p.stderr.read().decode()[-1500:])
            time.sleep(0.2)
        yield API(f"http://127.0.0.1:{porta}")
    finally:
        p.terminate()
        p.wait(10)


def verificar(codigo: Path, conjunto: str) -> list[dict]:
    resultado = []
    with servidor(codigo) as api:
        for q in PERGUNTAS[conjunto]:
            try:
                obtida = VERIFICACOES[q["verificacao"]](api)
                erro = None
            except Exception as e:  # noqa: BLE001
                obtida, erro = None, f"{type(e).__name__}: {e}"
            resultado.append({"id": q["id"], "gabarito": q["resposta"], "api": obtida, "erro": erro,
                              "ok": obtida == q["resposta"]})
    return resultado


def pos_cadeias(a) -> int:
    """Para cada cadeia: confere o gabarito pós-sequência no código final e roda o teste no material
    final da condição (A: código; BM: MAPA.md sozinho; BG: gêmeo). Pula o que já foi registrado."""
    base = RAIZ / "estudo2" / "resultados"
    cadeias = {}
    for l in (base / a.arquivo).read_text().splitlines():
        x = json.loads(l)
        cadeias[x["cadeia"]] = x["condicao"]
    feitos = set()
    if a.saida.exists():
        for l in a.saida.read_text().splitlines():
            x = json.loads(l)
            if x["conjunto"] == "pos_sequencia" and x.get("rotulo"):
                feitos.add(x["rotulo"])
    for cadeia, cond in sorted(cadeias.items()):
        if a.prefixo and cond == "A":
            continue  # a repetição de controle é só das visões
        if a.prefixo + cadeia in feitos:
            continue
        pasta = base / "cadeias" / cadeia
        res = verificar(pasta / "codigo_final", "pos_sequencia")
        if not all(x["ok"] for x in res):
            print(f"{cadeia}: gabarito não vale para o código final; cadeia pulada")
            continue
        final = (pasta / "passo3-T5" / "visao" if a.fonte == "original"
                 else RAIZ / "estudo2" / "resultados" / "reatualizacao" / cadeia)
        if not final.exists():
            print(f"{cadeia}: sem visão {a.fonte}; pulada")
            continue
        material = {"A": f"codigo={pasta / 'codigo_final'}", "BM": f"mapa={final / 'MAPA.md'}",
                    "BG": f"gemeo={final / 'gemeo'}"}[cond]
        rodar([material], "pos_sequencia", a.reps, a.modelo, a.config_dir, a.saida, rotulo=a.prefixo + cadeia,
              raciocinio=a.raciocinio)
    return 0


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verificar")
    v.add_argument("--conjunto", default="base", choices=["base", "pos_sequencia"])
    v.add_argument("--codigo", type=Path, default=RAIZ / "projetos" / "C2")
    r = sub.add_parser("rodar")
    r.add_argument("--conjunto", default="base", choices=["base", "pos_sequencia"])
    r.add_argument("--variantes", nargs="*", default=list(VARIANTES))
    r.add_argument("--material", nargs="*", default=[], help="nome=caminho (pasta de código ou .md)")
    r.add_argument("--reps", type=int, default=3)
    r.add_argument("--modelo", default="sonnet")
    r.add_argument("--config-dir", default="~/.claude-estudo")
    r.add_argument("--rotulo")
    r.add_argument("--raciocinio", action="store_true")
    r.add_argument("--saida", type=Path, default=SAIDA)
    pc = sub.add_parser("pos-cadeias", help="perguntas pós-sequência nas visões finais de todas as cadeias")
    pc.add_argument("--arquivo", default="cadeias-oficial.jsonl")
    pc.add_argument("--reps", type=int, default=3)
    pc.add_argument("--modelo", default="sonnet")
    pc.add_argument("--config-dir", default="~/.claude-estudo")
    pc.add_argument("--saida", type=Path, default=SAIDA)
    pc.add_argument("--prefixo", default="", help="prefixo do rótulo, para repetir a medição (ex.: controle:)")
    pc.add_argument("--fonte", choices=["original", "refeita"], default="original",
                    help="visão final original da cadeia ou a refeita por reatualizar_cadeias.py")
    pc.add_argument("--raciocinio", action="store_true", help="o leitor escreve o que o material diz antes da letra")
    p = sub.add_parser("prompt")
    p.add_argument("--variante", default="C2")
    p.add_argument("--conjunto", default="base", choices=["base", "pos_sequencia"])
    a = ap.parse_args(argv)

    if a.cmd == "verificar":
        res = verificar(a.codigo, a.conjunto)
        for x in res:
            print(f"{x['id']}: {'ok' if x['ok'] else 'DIVERGE'}  gabarito={LETRAS[x['gabarito']]} "
                  f"api={LETRAS[x['api']] if x['api'] is not None else '-'}" + (f"  {x['erro']}" if x["erro"] else ""))
        ok = all(x["ok"] for x in res)
        print("\nGabarito confirmado pela API." if ok else "\nHá perguntas cujo gabarito não bate com a API.")
        return 0 if ok else 1
    if a.cmd == "prompt":
        nome, material = material_de(a.variante)
        print(montar_prompt(material, embaralhar(PERGUNTAS[a.conjunto], f"{a.conjunto}:0")))
        return 0
    if a.cmd == "pos-cadeias":
        return pos_cadeias(a)
    specs = list(a.variantes if not a.material else []) + list(a.material)
    rodar(specs, a.conjunto, a.reps, a.modelo, a.config_dir, a.saida, a.rotulo, a.raciocinio)
    return 0


if __name__ == "__main__":
    sys.exit(main())
