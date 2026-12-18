"""Testes do visao.py sobre o projeto C2 do Estudo 1, com um LLM falso (sem conta, sem rede).

Rodar da raiz do repositório:  python3 -m pytest -q visao/test_visao.py
"""
import ast
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import visao  # noqa: E402

RAIZ = AQUI.parent
C2 = RAIZ / "projetos" / "C2"
CFG = {**visao.CONFIG_PADRAO, "backend": "falso"}


class LLMFalso:
    """Responde ao prompt do visao.py de forma determinística e conta o que lhe foi pedido."""

    def __init__(self):
        self.chamadas = []

    def __call__(self, prompt, cfg, pasta):
        secoes = re.split(r"^### ", prompt, flags=re.M)
        pedido = {"mapa": [], "glossario": [], "gemeo": []}
        for s in secoes:
            if s.startswith("Mapa"):
                pedido["mapa"] = re.findall(r"^- id: (\S+)", s, re.M)
            elif s.startswith("Gêmeo: nomes"):
                bloco = s.split("Identificadores sem nome", 1)[1]
                pedido["glossario"] = re.findall(r"^- (\w+): ", bloco, re.M)
            elif s.startswith("Gêmeo: docstrings"):
                pedido["gemeo"] = re.findall(r"^- id: (\S+)", s, re.M)
        self.chamadas.append(pedido)
        resposta = {
            "mapa": {i: {"explicacao": f"Explica {i}.", "regras": ["Agendamentos 5"] if "agend" in i else []}
                     for i in pedido["mapa"]},
            "glossario": {n: (n.upper() if n.isupper() else n) + "_legivel" for n in pedido["glossario"]},
            "gemeo": {i: {"docstring": f"Documenta {i}.", "comentarios": [{"linha": 2, "texto": f"passo de {i}"}]}
                      for i in pedido["gemeo"]},
        }
        return resposta, {"backend": "falso", "custo_ref_usd": 0.001 * (len(pedido["mapa"]) + len(pedido["gemeo"]))}


@pytest.fixture
def llm(monkeypatch):
    f = LLMFalso()
    monkeypatch.setattr(visao, "chamar_llm", f)
    return f


@pytest.fixture
def projeto(tmp_path):
    destino = tmp_path / "C2"
    shutil.copytree(C2, destino, ignore=shutil.ignore_patterns("__pycache__", "*.db", ".server.log"))
    return destino


def injetar_bug_t4(projeto: Path):
    arq, antigo, novo = json.loads((RAIZ / "tarefas" / "T4" / "bug.json").read_text())["C2"]
    f = projeto / arq
    f.write_text(f.read_text().replace(antigo, novo))


# ----------------------------------------------------------------------------- extração

def test_extracao_deterministica_e_completa():
    a, b = visao.extrair(C2), visao.extrair(C2)
    assert {i: s.hash for i, s in a.items()} == {i: s.hash for i, s in b.items()}
    tipos = {}
    for s in a.values():
        tipos[s.tipo] = tipos.get(s.tipo, 0) + 1
    assert tipos["rota"] == 27  # as 27 rotas do SPEC
    assert tipos["tabela"] == 7
    assert a["main.py::create_agend"].rota == "POST /agendamentos"
    assert "tabela::agendamentos" in a["main.py::create_agend"].usa
    assert "main.py::item" not in a["main.py::fatura"].usa  # variável local com o mesmo nome não conta


def test_hash_ignora_formatacao_mas_nao_comportamento(projeto):
    antes = visao.extrair(projeto)
    f = projeto / "main.py"
    f.write_text(f.read_text().replace("def hours(day):", "def hours(day):  # comentário novo\n"))
    assert visao.extrair(projeto)["main.py::hours"].hash == antes["main.py::hours"].hash
    injetar_bug_t4(projeto)
    depois = visao.extrair(projeto)
    mudaram = {i for i in antes if antes[i].hash != depois[i].hash}
    assert mudaram == {"main.py::create_agend"}


# ----------------------------------------------------------------------------- mapa

def test_mapa_do_zero_e_checagem(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    r = visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    assert r["mapa_novos"] == 65 and r["sem_explicacao"] == 0
    c = visao.checar(projeto, v, CFG)
    assert c["ok"] and c["mapa"]["cobertura"] == 1
    md = (v / "MAPA.md").read_text()
    assert "`POST /agendamentos`" in md and "Agendamentos 5" in md


def test_mapa_incremental_so_pede_o_que_mudou(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    injetar_bug_t4(projeto)
    c = visao.checar(projeto, v, CFG)
    assert not c["ok"] and c["mapa"]["desatualizados"] == ["main.py::create_agend"]
    r = visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    assert llm.chamadas[-1]["mapa"] == ["main.py::create_agend"]
    assert r["mapa_alterados"] == 1 and r["mapa_novos"] == 0
    assert visao.checar(projeto, v, CFG)["ok"]


def test_mapa_sem_mudanca_nao_chama_llm(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    n = len(llm.chamadas)
    r = visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    assert len(llm.chamadas) == n and r["chamadas"] == 0


def test_funcao_nova_e_removida(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    f = projeto / "main.py"
    src = f.read_text().replace("def hours(day):", "def horas(day):").replace("open_close = hours(", "open_close = horas(")
    f.write_text(src + "\n\ndef dobro(x):\n    return 2 * x\n")
    r = visao.atualizar(projeto, v, {**CFG, "formato": "mapa"})
    assert sorted(llm.chamadas[-1]["mapa"]) == ["main.py::create_agend", "main.py::dobro", "main.py::horas"]
    assert r["mapa_removidos"] == 1  # hours
    assert visao.checar(projeto, v, CFG)["ok"]


# ----------------------------------------------------------------------------- gêmeo

def test_gemeo_equivalente_e_passa_nos_testes(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    gem = (v / "gemeo" / "main.py").read_text()
    assert "def err_legivel(" in gem and '"""Documenta main.py::err."""' in gem
    assert "app = FastAPI()" in gem                      # preservado: run.sh usa main:app
    assert "async def list_agend_legivel(veterinario_id: Optional[int] = None, data: Optional[Day_legivel]" in gem
    assert "def insert_legivel(table_legivel, data_legivel):" in gem  # mesmo nome, fora de rota: renomeia
    assert "nome: Str_legivel" in gem                     # campo de modelo (JSON) não muda
    assert "body.pet_id" in gem                           # atributo não muda
    c = visao.checar(projeto, v, CFG, rodar_testes=True)
    assert c["gemeo"]["equivalencia"]["equivalente"], c["gemeo"]["equivalencia"]
    assert c["gemeo"]["testes"]["ok"] and c["gemeo"]["testes"]["passou"] == 37, c["gemeo"]["testes"]["saida"]
    assert c["ok"]


def test_gemeo_incremental_depois_do_bug(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    injetar_bug_t4(projeto)
    assert not visao.checar(projeto, v, CFG)["ok"]
    visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    assert llm.chamadas[-1]["gemeo"] == ["main.py::create_agend"]
    assert llm.chamadas[-1]["glossario"] == []
    c = visao.checar(projeto, v, CFG)
    assert c["ok"] and c["gemeo"]["equivalencia"]["equivalente"]
    assert "inicio<=? and fim>=?" in (v / "gemeo" / "main.py").read_text()


def test_equivalencia_detecta_gemeo_adulterado(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    g = v / "gemeo" / "main.py"
    g.write_text(g.read_text().replace("hours=24", "hours=12"))
    c = visao.checar(projeto, v, CFG)
    assert not c["gemeo"]["equivalencia"]["equivalente"] and not c["ok"]


def test_glossario_rejeita_nomes_perigosos():
    escopos = visao.analisar_nomes(C2, ["app"])
    ok, problemas = visao.validar_glossario({
        "err": "get",               # colide com outro nome do projeto que não muda
        "row": "list",              # builtin
        "val": "class",             # palavra reservada
        "fat": "fatura_criada", "atend": "fatura_criada",  # dois nomes para o mesmo destino
        "mins": "duracao_minutos",  # campo de modelo que continua existindo: colide
        "app": "aplicacao",         # preservado: nem é candidato
        "need": "quantidade_necessaria_por_produto",
    }, escopos)
    assert ok == {"atend": "fatura_criada", "need": "quantidade_necessaria_por_produto"}
    assert len(problemas) == 5


def test_ambos_os_formatos_juntos(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    r = visao.atualizar(projeto, v, {**CFG, "formato": "ambos"})
    assert r["chamadas"] == 1  # mapa, nomes e docstrings no mesmo pedido
    c = visao.checar(projeto, v, CFG)
    assert c["ok"] and c["mapa"]["cobertura"] == 1 and c["gemeo"]["cobertura"] == 1


# ----------------------------------------------------------------------------- vários módulos e CLI

@pytest.mark.parametrize("estilo", ["C1", "C3"])
def test_gemeo_em_projetos_com_varios_modulos(estilo, tmp_path, llm):
    codigo = RAIZ / "projetos" / estilo
    v = tmp_path / "visao"
    visao.atualizar(codigo, v, {**CFG, "formato": "gemeo"})
    c = visao.checar(codigo, v, CFG, rodar_testes=True)
    assert c["gemeo"]["equivalencia"]["equivalente"], c["gemeo"]["equivalencia"]
    assert c["gemeo"]["testes"]["passou"] == 37, c["gemeo"]["testes"]["saida"]


def test_ligacao_quebrada_entre_modulos_e_detectada(tmp_path, llm):
    codigo = RAIZ / "projetos" / "C3"
    v = tmp_path / "visao"
    visao.atualizar(codigo, v, {**CFG, "formato": "gemeo"})
    comum = v / "gemeo" / "comum.py"
    glossario = json.loads((v / "glossario.json").read_text())
    longo = glossario["erro"]
    comum.write_text(comum.read_text().replace(f"def {longo}(", "def outro_nome("))
    e = visao.provar_equivalencia(codigo, v / "gemeo", glossario)
    assert not e["equivalente"] and any(longo in q for q in e["ligacoes_quebradas"])


def test_cli_backend_arquivo(projeto, tmp_path):
    v = tmp_path / "visao"
    args = ["atualizar", "--codigo", str(projeto), "--visao", str(v), "--formato", "mapa", "--backend", "arquivo"]
    with pytest.raises(SystemExit) as e:
        visao.main(args)
    assert e.value.code == 3 and (v / "_pendente" / "prompt.txt").exists()
    ids = re.findall(r"^- id: (\S+)", (v / "_pendente" / "prompt.txt").read_text(), re.M)
    assert len(ids) == 65
    (v / "_pendente" / "resposta.json").write_text(json.dumps(
        {"mapa": {i: {"explicacao": "x", "regras": []} for i in ids}}))
    assert visao.main(args) == 0
    assert visao.main(["checar", "--codigo", str(projeto), "--visao", str(v)]) == 0


def test_comentario_no_meio_de_um_comando_vai_para_o_comando(projeto, tmp_path, llm):
    v = tmp_path / "visao"
    visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    g = json.loads((v / "gemeo.json").read_text())
    s = visao.extrair(projeto)["main.py::create_agend"]
    linhas = s.codigo.splitlines()
    i = next(n for n, l in enumerate(linhas) if "select 1 from agendamentos" in l)  # 2ª linha do if
    rel = s.linhas[0] + i - s.linha_def + 1
    g["simbolos"]["main.py::create_agend"]["comentarios"] = [{"linha": rel, "texto": "MARCA semiaberto"}]
    (v / "gemeo.json").write_text(json.dumps(g))
    r = visao.atualizar(projeto, v, {**CFG, "formato": "gemeo"})
    assert r["chamadas"] == 0 and r["gemeo"]["comentarios_descartados"] == 0
    gem = (v / "gemeo" / "main.py").read_text().splitlines()
    k = next(n for n, l in enumerate(gem) if "MARCA semiaberto" in l)
    assert gem[k + 1].strip().startswith("if ")


def test_hash_nao_depende_da_versao_do_python():
    # ast.dump omite campos vazios a partir do 3.13; o hash usa uma serialização própria
    no = ast.parse("def f(a, b=1):\n    return a + b\n").body[0]
    assert visao._canonico(no).startswith("FunctionDef(name='f',args=arguments(posonlyargs=[],")


def test_prompt_com_contexto_das_alteracoes(projeto, tmp_path):
    simbolos = visao.extrair(projeto)
    s = simbolos["main.py::create_agend"]
    prompt, _ = visao.montar_prompt("SPEC ORIGINAL", [s], {}, [], {}, {}, {}, contexto="### T3\nPlano de fidelidade")
    assert "## Alterações pedidas depois da especificação" in prompt and "Plano de fidelidade" in prompt
    assert "Não comente o que a especificação" in prompt
    sem, _ = visao.montar_prompt("SPEC ORIGINAL", [s], {}, [], {}, {}, {})
    assert "## Alterações pedidas" not in sem
