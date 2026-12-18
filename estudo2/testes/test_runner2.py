"""Testes ponta a ponta do runner2 e do teste de compreensão, com um `claude` falso.

Cada teste roda numa cópia descartável do repositório, com as tags `base` criadas como no Estudo 1.
Rodar da raiz:  python3 -m pytest -q estudo2/testes
"""
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "estudo2"))
sys.path.insert(0, str(RAIZ / "estudo2" / "compreensao"))


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    destino = tmp_path_factory.mktemp("repo") / "estudo-ia"
    shutil.copytree(RAIZ, destino, ignore=shutil.ignore_patterns(
        ".git", ".venv", "__pycache__", ".pytest_cache", "resultados", "cache", "*.db", ".server.log"))
    (destino / "estudo2" / "resultados").mkdir()
    for e in ("C1", "C2", "C3"):
        p = destino / "projetos" / e
        subprocess.run("git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm base "
                       "&& git tag base", shell=True, cwd=p, check=True)
    bin_ = destino.parent / "bin"
    bin_.mkdir()
    falso = bin_ / "claude"
    falso.write_text(f"#!/bin/sh\nexec {sys.executable} {destino / 'estudo2' / 'testes' / 'claude_falso.py'} \"$@\"\n")
    falso.chmod(falso.stat().st_mode | stat.S_IEXEC)
    return destino


def rodar(repo, *args, env_extra=None):
    env = {**os.environ, "PATH": f"{repo.parent / 'bin'}:{os.environ['PATH']}", **(env_extra or {})}
    return subprocess.run([sys.executable, "estudo2/runner2.py", *args], cwd=repo, env=env, text=True,
                          capture_output=True, timeout=900)


def linhas(repo, nome):
    p = repo / "estudo2" / "resultados" / nome
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def test_trava_aborta_se_o_agente_ve_mcp(repo):
    r = rodar(repo, "--so", "A", "T4", "--piloto", env_extra={"CLAUDE_FALSO_MCP": "1"})
    assert r.returncode != 0 and "chrome-devtools" in (r.stderr + r.stdout)
    assert linhas(repo, "isoladas-piloto.jsonl") == []


def test_isolada_visao_exposta_mede_vazamento_e_atualiza(repo):
    r = rodar(repo, "--so", "CM", "T4", "--piloto")
    assert r.returncode == 0, r.stderr + r.stdout
    l = linhas(repo, "isoladas-piloto.jsonl")[-1]
    assert l["condicao"] == "CM" and l["sucesso"] is True and l["ambiente_conferido"] is True
    assert l["vazamento_chars"] > 0                       # o grep do agente achou visao/MAPA.md
    assert l["visao_ok"] and l["visao_chamadas"] == 1 and l["visao_simbolos_regenerados"] == 1
    assert l["custo_total_usd"] == pytest.approx(l["custo_ref_usd"] + l["visao_custo_ref_usd"])
    assert (repo / "estudo2" / "cache" / "visao-T4" / "mapa.json").exists()


def test_isolada_visao_protegida_nao_vaza(repo):
    r = rodar(repo, "--so", "BG", "T4", "--piloto")
    assert r.returncode == 0, r.stderr + r.stdout
    l = linhas(repo, "isoladas-piloto.jsonl")[-1]
    assert l["condicao"] == "BG" and l["vazamento_chars"] == 0 and l["vazamento_chamadas"] == 0
    assert l["visao_ok"] and l["gemeo_equivalente"] and l["gemeo_testes_iguais_ao_codigo"]


def test_referencia_c1_e_contagio(repo):
    r = rodar(repo, "--so", "R", "T1", "--piloto")
    assert r.returncode == 0, r.stderr + r.stdout
    l = linhas(repo, "isoladas-piloto.jsonl")[-1]
    assert l["estilo"] == "C1" and l["formato"] is None and l["sucesso"] is False  # o agente falso não faz a T1
    assert "visao_ok" not in l and l["diff_identificadores_novos"] == 2           # a função e o parâmetro


def test_cadeia_atualiza_a_visao_a_cada_passo(repo):
    r = rodar(repo, "--so-cadeias", "--piloto", "--limite", "1", "--semente", "3")
    assert r.returncode == 0, r.stderr + r.stdout
    cad = linhas(repo, "cadeias-piloto.jsonl")
    assert [x["passo"] for x in cad] == [1, 2, 3] and [x["tarefa"] for x in cad] == ["T1", "T3", "T5"]
    if cad[0]["formato"]:
        assert all(x["visao_ok"] for x in cad)
        # o agente falso acrescenta a mesma função em todo passo: no 2º e 3º o símbolo já existe
        assert cad[0]["visao_simbolos_regenerados"] >= 1
    # nos passos 2 e 3 a função do agente falso já existia: não conta como identificador novo
    assert cad[0]["diff_identificadores_novos"] == 2 and cad[1]["diff_identificadores_novos"] == 0
    pasta = repo / "estudo2" / "resultados" / "cadeias" / cad[0]["cadeia"]
    assert (pasta / "codigo_final" / "main.py").exists()
    # no passo da T5 entram os testes ocultos de T1, T3 e T5, mais o teste extra da sequência
    junit = (pasta / "passo3-T5" / "junit.xml").read_text()
    for t in ("test_oculto_t1", "test_oculto_t3", "test_oculto_t5", "test_oculto_sequencia_desconto"):
        assert t in junit


# ----------------------------------------------------------------------------- unidades

def test_contagio_conta_so_o_que_o_agente_escreveu():
    import runner2
    diff = (
        "+++ b/main.py\n"
        "+def calcular_desconto_do_plano(fatura_atual):\n"
        "+    # desconto só na consulta\n"
        "+    return fatura_atual['total'] * 0\n"
        "-x = 1\n"
        "+++ b/visao/gemeo/main.py\n"
        "+def nao_conta(): pass\n"
    )
    c = runner2.contagio(diff)
    assert c["diff_linhas_codigo"] == 3 and c["diff_linhas_comentario"] == 1
    assert c["diff_identificadores_novos"] == 2  # calcular_desconto_do_plano, fatura_atual ('total' é string)


def test_compreensao_embaralha_e_corrige():
    import compreensao
    perguntas = compreensao.embaralhar(compreensao.PERGUNTAS["base"], "base:0")
    certas = {q["id"]: q["letra_certa"] for q in perguntas}
    assert compreensao.corrigir(certas, perguntas)["acertos"] == 15
    outra = compreensao.embaralhar(compreensao.PERGUNTAS["base"], "base:1")
    assert [q["letra_certa"] for q in perguntas] != [q["letra_certa"] for q in outra]
    prompt = compreensao.montar_prompt("MATERIAL", perguntas)
    assert "MATERIAL" in prompt and "SPEC" not in prompt.split("## Perguntas")[0].replace("especificação", "")


def test_compreensao_rodar_com_claude_falso(repo):
    env = {**os.environ, "PATH": f"{repo.parent / 'bin'}:{os.environ['PATH']}"}
    r = subprocess.run([sys.executable, "estudo2/compreensao/compreensao.py", "rodar", "--variantes", "mapa", "C2",
                        "--reps", "2"], cwd=repo, env=env, text=True, capture_output=True, timeout=300)
    assert r.returncode == 0, r.stderr
    res = linhas(repo, "compreensao.jsonl")
    assert len(res) == 4 and all(x["total"] == 15 for x in res)
    assert {x["variante"] for x in res} == {"mapa", "C2"}


def test_reatualizar_cadeias(repo):
    rodar(repo, "--so-cadeias", "--piloto", "--limite", "3", "--semente", "1")  # garante cadeias com visão
    env = {**os.environ, "PATH": f"{repo.parent / 'bin'}:{os.environ['PATH']}"}
    r = subprocess.run([sys.executable, "estudo2/reatualizar_cadeias.py", "--arquivo", "cadeias-piloto.jsonl"],
                       cwd=repo, env=env, text=True, capture_output=True, timeout=600)
    assert r.returncode == 0, r.stderr
    res = linhas(repo, "reatualizacao.jsonl")
    assert res and all(x["visao_ok"] for x in res)
    log = (repo / "estudo2" / "resultados" / "reatualizacao" / res[0]["cadeia"] / "atualizacoes.jsonl").read_text()
    assert '"com_contexto": true' in log and '"prompt_versao": 2' in log


def test_compreensao_com_raciocinio_corrige_pela_letra():
    import compreensao
    perguntas = compreensao.embaralhar(compreensao.PERGUNTAS["pos_sequencia"], "pos_sequencia:0")
    prompt = compreensao.montar_prompt("MATERIAL", perguntas, raciocinio=True)
    assert '"conta"' in prompt and '"resposta"' in prompt
    resp = {q["id"]: {"conta": "x", "resposta": q["letra_certa"]} for q in perguntas}
    assert compreensao.corrigir(resp, perguntas)["acertos"] == 6
