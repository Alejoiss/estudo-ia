#!/usr/bin/env python3
"""Executa o Estudo 2: código para IA (C2) com visão para humanos, mais as referências A e R.

Uso (da raiz do repositório, com a .venv ativada):
    python3 estudo2/runner2.py --piloto           # 1 repetição por célula e 1 cadeia por condição
    python3 estudo2/runner2.py                    # todas as execuções pendentes (isoladas e cadeias)
    python3 estudo2/runner2.py --limite 5         # no máximo 5 trabalhos nesta rodada
    python3 estudo2/runner2.py --so BM T4         # só uma condição e uma tarefa
    python3 estudo2/runner2.py --so-cadeias       # só as sequências T1 -> T3 -> T5

Condições:
    A   C2 sem visão                         BM  C2 + mapa, fora do alcance do agente
    R   C1 sem visão (referência humana)     BG  C2 + gêmeo, fora do alcance do agente
                                             CM  C2 + mapa, dentro do repositório
                                             CG  C2 + gêmeo, dentro do repositório

Como no Estudo 1, o script pode ser interrompido e rodado de novo: o que já foi registrado é pulado,
e ele para sem registrar nada se o limite de uso do plano for atingido. Antes de cada execução, uma
trava confere o ambiente do agente: nenhum servidor MCP e nenhum plugin que não seja interno.
"""
from __future__ import annotations

import argparse
import builtins
import json
import keyword
import random
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ESTUDO2 = Path(__file__).resolve().parent
RAIZ = ESTUDO2.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "visao"))
import runner as r1  # noqa: E402  (preparar, rodar_agente, metricas_agente: as mesmas do Estudo 1)
import visao  # noqa: E402

CONDICOES = {
    "A": {"estilo": "C2", "formato": None, "local": None},
    "BM": {"estilo": "C2", "formato": "mapa", "local": "fora"},
    "BG": {"estilo": "C2", "formato": "gemeo", "local": "fora"},
    "CM": {"estilo": "C2", "formato": "mapa", "local": "dentro"},
    "CG": {"estilo": "C2", "formato": "gemeo", "local": "dentro"},
    "R": {"estilo": "C1", "formato": None, "local": None},
}
TAREFAS_ISOLADAS = ["T1", "T3", "T4", "T5"]
# A, BM e BG têm 10 repetições: a H1 (visão protegida não muda o custo) é um teste de equivalência,
# e com 5 o intervalo de confiança sairia largo demais (decidido depois do piloto, antes da rodada oficial).
REPETICOES = {"A": 10, "BM": 10, "BG": 10, "CM": 5, "CG": 5, "R": 5}
SEQUENCIA = ["T1", "T3", "T5"]
CONDICOES_SEQUENCIA = ["A", "BM", "BG"]
CADEIAS = 5
VISAO_BASE = RAIZ / "visoes" / "C2-base"
CACHE = ESTUDO2 / "cache"
RESULTADOS = ESTUDO2 / "resultados"
CFG_VISAO = {**visao.CONFIG_PADRAO, "backend": "claude", "modelo": "haiku", "config_dir_claude": r1.CONFIG_DIR}


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, shell=True, text=True, capture_output=True, **kw)


# --------------------------------------------------------------------------- trava de ambiente

class AmbienteContaminado(Exception):
    pass


def conferir_ambiente(eventos) -> dict:
    """O agente só pode ver o que via no Estudo 1: nenhum MCP e só plugins internos do Claude Code."""
    init = next((e for e in eventos if e.get("type") == "system" and e.get("subtype") == "init"), None)
    if init is None:
        return {"ambiente_conferido": False}
    mcp = init.get("mcp_servers") or []
    ferramentas_mcp = [t for t in init.get("tools") or [] if str(t).startswith("mcp__")]
    plugins = [p for p in init.get("plugins") or []
               if p.get("path") != "builtin" and not str(p.get("source", "")).endswith("@builtin")]
    if mcp or ferramentas_mcp or plugins:
        raise AmbienteContaminado(
            "O agente enxergou algo que não existia no Estudo 1:\n"
            f"  servidores MCP: {[m.get('name', m) for m in mcp]}\n"
            f"  ferramentas MCP: {ferramentas_mcp[:10]}\n"
            f"  plugins não internos: {[p.get('name') for p in plugins]}\n"
            "Remova-os da configuração ~/.claude-estudo (/mcp e /plugin) e rode de novo. "
            "Para ignorar a trava, use --sem-trava.")
    return {"ambiente_conferido": True, "claude_code_versao": init.get("claude_code_version"),
            "n_skills": len(init.get("skills") or []), "plugins": [p.get("name") for p in init.get("plugins") or []]}


# --------------------------------------------------------------------------- visão

def visao_inicial(tarefa: str) -> Path:
    """Visão que corresponde ao código que o agente recebe. Só a T4 muda o código (bug injetado):
    a visão é atualizada uma vez para o código com o bug e guardada em cache."""
    bug = RAIZ / "tarefas" / tarefa / "bug.json"
    if not bug.exists():
        return VISAO_BASE
    destino = CACHE / f"visao-{tarefa}"
    if (destino / "mapa.json").exists() and (destino / "gemeo.json").exists():
        return destino
    print(f"Preparando a visão inicial da {tarefa} (uma vez só; o custo fica em {destino}/atualizacoes.jsonl)")
    work = Path(tempfile.mkdtemp(prefix="estudo2-visao-"))
    try:
        r1.preparar("C2", tarefa, False, work)
        tmp = destino.with_name(destino.name + "-tmp")
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(VISAO_BASE, tmp)
        visao.atualizar(work, tmp, {**CFG_VISAO, "formato": "ambos"})
        if not visao.checar(work, tmp, CFG_VISAO)["ok"]:
            sys.exit(f"A visão inicial da {tarefa} não ficou em dia com o código; veja {tmp}")
        shutil.rmtree(destino, ignore_errors=True)
        tmp.rename(destino)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return destino


def copiar_visao(origem: Path, destino: Path, formato: str):
    """Só o formato da condição: mapa (mapa.json + MAPA.md) ou gêmeo (gemeo.json, glossário, gemeo/)."""
    destino.mkdir(parents=True, exist_ok=True)
    arquivos = ["mapa.json", "MAPA.md"] if formato == "mapa" else ["gemeo.json", "glossario.json", "GEMEO.md"]
    for a in arquivos:
        shutil.copy(origem / a, destino / a)
    if formato == "gemeo":
        shutil.copytree(origem / "gemeo", destino / "gemeo", ignore=shutil.ignore_patterns("__pycache__"))


def expor_visao(visao_dir: Path, work: Path, formato: str):
    """Coloca a parte que um humano leria dentro do repositório do agente (condições C)."""
    alvo = work / "visao"
    if formato == "mapa":
        alvo.mkdir()
        shutil.copy(visao_dir / "MAPA.md", alvo / "MAPA.md")
    else:
        for p in visao.arquivos_codigo(visao_dir / "gemeo"):
            rel = p.relative_to(visao_dir / "gemeo")
            (alvo / "gemeo" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(p, alvo / "gemeo" / rel)
        shutil.copy(visao_dir / "GEMEO.md", alvo / "GEMEO.md")
    sh("git add -A && git -c user.name=estudo -c user.email=e@e commit -qm visao", work)


def contexto_tarefas(tarefas: list[str]) -> str:
    """Os pedidos de alteração aplicados ao código, para o modelo que atualiza a visão."""
    return "\n\n".join(f"### {t}\n" + (r1.TAREFAS / t / "prompt.txt").read_text().strip() for t in tarefas)


def atualizar_visao(work: Path, visao_dir: Path, formato: str, pasta: Path, testes: bool,
                    tarefas: list[str] | None = None) -> dict:
    cfg = {**CFG_VISAO, "formato": formato}
    reg = visao.atualizar(work, visao_dir, cfg, contexto_tarefas(tarefas) if tarefas else None)
    chk = visao.checar(work, visao_dir, cfg, rodar_testes=testes)
    parte = chk.get(formato) or {}
    out = {
        "visao_custo_ref_usd": reg.get("custo_ref_usd") or 0, "visao_chamadas": reg.get("chamadas"),
        "visao_tokens_entrada": sum(reg.get(k) or 0 for k in ("tokens_entrada", "tokens_cache_criacao",
                                                               "tokens_cache_leitura")),
        "visao_tokens_saida": reg.get("tokens_saida"), "visao_segundos": reg.get("segundos"),
        "visao_simbolos_regenerados": sum(reg.get(k) or 0 for k in (
            "mapa_novos", "mapa_alterados", "gemeo_novos", "gemeo_alterados")),
        "visao_nomes_novos": reg.get("nomes_novos", 0), "visao_sem_explicacao": reg.get("sem_explicacao"),
        "visao_desatualizados": len(parte.get("desatualizados", [])),
        "visao_sem_entrada": len(parte.get("sem_entrada", [])) + len(parte.get("glossario_faltando", [])),
        "visao_cobertura": parte.get("cobertura"),
    }
    # Em dia = nada desatualizado nem faltando (e, no gêmeo, equivalente). Os testes do gêmeo não
    # entram aqui: se o agente errou a tarefa, o gêmeo falha nos mesmos testes que o código, e isso é fiel.
    out["visao_ok"] = out["visao_desatualizados"] == 0 and out["visao_sem_entrada"] == 0
    if formato == "gemeo":
        eq = parte.get("equivalencia") or {}
        t = parte.get("testes") or {}
        out.update(gemeo_equivalente=eq.get("equivalente"), gemeo_testes_passou=t.get("passou"),
                   gemeo_testes_falhou=t.get("falhou"), gemeo_problemas_glossario=len(reg.get("problemas_glossario") or []))
        out["visao_ok"] = out["visao_ok"] and bool(eq.get("equivalente"))
    (pasta / "visao_checar.json").write_text(json.dumps(chk, ensure_ascii=False, indent=1))
    return out


# --------------------------------------------------------------------------- avaliação

def avaliar(estilo: str, tarefas: list[str], work: Path, pasta: Path, extra_testes: list[Path] = ()) -> dict:
    """Como a avaliação do Estudo 1, mas com os testes ocultos de todas as tarefas da lista (cadeias)."""
    alterados = r1.sh("git status --porcelain -- " + " ".join(r1.ARQUIVOS_FIXOS + ["tests/acceptance"]), work).stdout
    r1.sh("git add -A", work)
    numstat = r1.sh("git diff --cached --numstat HEAD", work).stdout
    diff = r1.sh("git diff --cached HEAD", work).stdout
    (pasta / "diff.patch").write_text(diff)

    add = rem = 0
    codigo, teste, na_visao = set(), set(), set()
    for linha in numstat.splitlines():
        a, r, nome = linha.split("\t", 2)
        if nome.startswith("visao/"):
            na_visao.add(nome)
        elif nome.startswith("tests/") or nome in r1.ARQUIVOS_FIXOS:
            teste.add(nome)
        else:
            codigo.add(nome)
            add += int(a) if a.isdigit() else 0
            rem += int(r) if r.isdigit() else 0

    for nome in r1.ARQUIVOS_FIXOS:
        shutil.copy(r1.KIT / nome, work / nome)
    shutil.rmtree(work / "tests" / "acceptance")
    shutil.copytree(r1.KIT / "tests" / "acceptance", work / "tests" / "acceptance")
    for t in tarefas:
        r1.remover_testes(work, r1.TAREFAS / t / "substitui.txt")
        for f in (r1.TAREFAS / t).glob("test_oculto_*.py"):
            shutil.copy(f, work / "tests" / "acceptance" / f.name)
    for f in extra_testes:
        shutil.copy(f, work / "tests" / "acceptance" / f"test_oculto_{f.stem}.py")

    r1.sh("pkill -f 'uvicorn main:app'", work)
    junit = pasta / "junit.xml"
    res = r1.sh(f"./test.sh --junitxml='{junit}' tests/acceptance", work, timeout=600)
    (pasta / "avaliacao.txt").write_text(res.stdout + res.stderr)
    ocultos = {"total": 0, "passou": 0}
    regressao = {"total": 0, "passou": 0}
    falhas = []
    if junit.exists():
        for caso in ET.parse(junit).iter("testcase"):
            alvo = ocultos if "test_oculto_" in (caso.get("classname") or "") else regressao
            alvo["total"] += 1
            if caso.find("failure") is None and caso.find("error") is None and caso.find("skipped") is None:
                alvo["passou"] += 1
            else:
                falhas.append(caso.get("name"))
    ok = junit.exists()
    return {
        "servidor_subiu": ok, "ocultos_total": ocultos["total"], "ocultos_passou": ocultos["passou"],
        "regressao_total": regressao["total"], "regressao_passou": regressao["passou"], "testes_falhando": falhas,
        "sucesso": ok and ocultos["total"] > 0 and ocultos["passou"] == ocultos["total"]
                   and regressao["passou"] == regressao["total"],
        "linhas_adicionadas": add, "linhas_removidas": rem, "arquivos_codigo_tocados": len(codigo),
        "arquivos_teste_tocados": len(teste), "alterou_arquivos_proibidos": bool(alterados.strip()),
        "editou_visao": sorted(na_visao),
        **contagio(diff, "\n".join(r1.sh(f"git show 'HEAD:{f}'", work).stdout for f in sorted(codigo))),
    }


PALAVRAS = set(keyword.kwlist) | set(dir(builtins))


def contagio(diff: str, codigo_antes: str = "") -> dict:
    """Estilo do código que o agente escreveu (só arquivos de código, fora de tests/ e visao/).
    Identificador novo = aparece nas linhas adicionadas e não existia nos arquivos antes da tarefa."""
    adicionadas, removidas, arquivo = [], [], None
    for l in diff.splitlines():
        if l.startswith("+++ "):
            arquivo = l[6:] if l.startswith("+++ b/") else None
        elif arquivo and arquivo.endswith(".py") and not arquivo.startswith(("tests/", "visao/")):
            if l.startswith("+") and not l.startswith("+++"):
                adicionadas.append(l[1:])
            elif l.startswith("-") and not l.startswith("---"):
                removidas.append(l[1:])
    sem_strings = [re.sub(r"(\"\"\"|''')[\s\S]*?\1|\"[^\"\n]*\"|'[^'\n]*'", "", l) for l in adicionadas]
    antes = set(re.findall(r"\b[A-Za-z_]\w*\b", " ".join(removidas) + "\n" + codigo_antes))
    novos = {n for l in sem_strings for n in re.findall(r"\b[A-Za-z_]\w*\b", l.split("#")[0])
             if n not in PALAVRAS and n not in antes}
    return {
        "diff_linhas_codigo": len(adicionadas),
        "diff_linhas_comentario": sum(1 for l in adicionadas if l.strip().startswith("#")),
        "diff_docstrings": sum(l.count('"""') + l.count("'''") for l in adicionadas) // 2,
        "diff_identificadores_novos": len(novos),
        "diff_tamanho_medio_identificador": round(sum(map(len, novos)) / len(novos), 2) if novos else None,
    }


def vazamento(eventos) -> dict:
    """Quanto o agente tocou em visao/: chamadas que citam a pasta e caracteres que vieram dela."""
    chamadas, chars, ids = 0, 0, {}
    for e in eventos:
        for b in (e.get("message") or {}).get("content") or []:
            if not isinstance(b, dict):
                continue
            if e.get("type") == "assistant" and b.get("type") == "tool_use":
                entrada = json.dumps(b.get("input") or {}, ensure_ascii=False)
                ids[b.get("id")] = "visao/" in entrada or "visao" in entrada.split("/")
                chamadas += ids[b["id"]]
            elif e.get("type") == "user" and b.get("type") == "tool_result":
                c = b.get("content")
                texto = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                if ids.get(b.get("tool_use_id")):
                    chars += len(texto)
                else:
                    chars += sum(len(l) for l in texto.split("\\n" if not isinstance(c, str) else "\n")
                                 if "visao/" in l)
    return {"vazamento_chamadas": chamadas, "vazamento_chars": chars,
            "vazamento_tokens_estimados": round(chars / 3.5)}


# --------------------------------------------------------------------------- execuções

def _prompt(tarefa):
    return (r1.TAREFAS / "preambulo.txt").read_text() + (r1.TAREFAS / tarefa / "prompt.txt").read_text()


def _passo(cond: str, tarefa: str, work: Path, pasta: Path, visao_dir: Path | None, trava: bool,
           tarefas_avaliadas: list[str], extra_testes=()) -> dict | None:
    """Roda o agente numa pasta já preparada, avalia e atualiza a visão. None = limite do plano."""
    c = CONDICOES[cond]
    eventos, segundos, erro = r1.rodar_agente(_prompt(tarefa), work, pasta / "agente.jsonl")
    ambiente = conferir_ambiente(eventos) if trava else {"ambiente_conferido": False}
    m_agente, final = r1.metricas_agente(eventos)
    if r1.limite_atingido(final, erro):
        return None
    linha = {"condicao": cond, "estilo": c["estilo"], "formato": c["formato"], "local": c["local"],
             "tarefa": tarefa, "segundos_parede": round(segundos, 1), **ambiente, **m_agente,
             **avaliar(c["estilo"], tarefas_avaliadas, work, pasta, extra_testes), **vazamento(eventos)}
    if c["formato"]:
        linha.update(atualizar_visao(work, visao_dir, c["formato"], pasta, testes=c["formato"] == "gemeo",
                                     tarefas=[t for t in tarefas_avaliadas if not (r1.TAREFAS / t / "bug.json").exists()]))
        if c["formato"] == "gemeo":  # o gêmeo passa exatamente nos mesmos testes que o código?
            linha["gemeo_testes_iguais_ao_codigo"] = (
                linha.get("gemeo_testes_passou") == linha["ocultos_passou"] + linha["regressao_passou"])
        linha["custo_total_usd"] = (linha.get("custo_ref_usd") or 0) + (linha.get("visao_custo_ref_usd") or 0)
    else:
        linha["custo_total_usd"] = linha.get("custo_ref_usd")
    return linha


def _limpar_visao_guardada(pasta: Path):
    shutil.rmtree(pasta / "visao" / "gemeo" / "tests", ignore_errors=True)
    for p in (pasta / "visao").rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)


def executar_isolada(cond, tarefa, rep, saida: Path, trava: bool) -> bool:
    c = CONDICOES[cond]
    id_exec = f"{datetime.now():%Y%m%d-%H%M%S}-{cond}-{tarefa}-r{rep}"
    pasta = RESULTADOS / "execucoes" / id_exec
    pasta.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix="estudo2-"))
    try:
        r1.preparar(c["estilo"], tarefa, False, work)
        visao_dir = None
        if c["formato"]:
            visao_dir = pasta / "visao"
            copiar_visao(visao_inicial(tarefa), visao_dir, c["formato"])
            if c["local"] == "dentro":
                expor_visao(visao_dir, work, c["formato"])
        print(f"[{datetime.now():%H:%M:%S}] {id_exec}: agente trabalhando...", flush=True)
        linha = _passo(cond, tarefa, work, pasta, visao_dir, trava, [tarefa])
        if linha is None:
            print(f"\nO agente não terminou (provável limite do plano). Nada registrado; detalhes em {pasta}.")
            shutil.move(str(pasta), str(pasta) + "-INCOMPLETA")
            return False
        if visao_dir:
            _limpar_visao_guardada(pasta)
        linha = {"id": id_exec, "tipo": "isolada", "rep": rep, "inicio": datetime.now().isoformat(timespec="seconds"),
                 **linha}
        with open(saida, "a") as out:
            out.write(json.dumps(linha, ensure_ascii=False) + "\n")
        _resumo(linha)
        return True
    finally:
        r1.sh("pkill -f 'uvicorn main:app'", RAIZ)
        shutil.rmtree(work, ignore_errors=True)


def executar_cadeia(cond, n, saida: Path, trava: bool) -> bool:
    """T1 -> T3 -> T5 no mesmo repositório. Só é registrada se os três passos terminarem."""
    c = CONDICOES[cond]
    id_cadeia = f"{datetime.now():%Y%m%d-%H%M%S}-{cond}-cadeia{n}"
    base = RESULTADOS / "cadeias" / id_cadeia
    base.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix="estudo2-cadeia-"))
    linhas = []
    try:
        r1.preparar(c["estilo"], SEQUENCIA[0], False, work)
        visao_dir = None
        if c["formato"]:
            visao_dir = base / "visao"
            copiar_visao(visao_inicial(SEQUENCIA[0]), visao_dir, c["formato"])
        for i, tarefa in enumerate(SEQUENCIA):
            pasta = base / f"passo{i + 1}-{tarefa}"
            pasta.mkdir()
            if i:  # parte do resultado do passo anterior; os testes ocultos anteriores ficam visíveis
                r1.remover_testes(work, r1.TAREFAS / tarefa / "ocultar.txt")
                r1.remover_testes(work, r1.TAREFAS / tarefa / "substitui.txt")
                sh(f"git add -A && git -c user.name=estudo -c user.email=e@e commit -qm passo{i + 1}", work)
            print(f"[{datetime.now():%H:%M:%S}] {id_cadeia} passo {i + 1}/{len(SEQUENCIA)} ({tarefa})...", flush=True)
            extra = [r1.TAREFAS / "T5" / "sequencia_desconto.py"] if tarefa == "T5" and "T3" in SEQUENCIA[:i] else []
            linha = _passo(cond, tarefa, work, pasta, visao_dir, trava, SEQUENCIA[:i + 1], extra)
            if linha is None:
                print(f"\nCadeia interrompida no passo {i + 1} (provável limite do plano). Nada registrado.")
                shutil.move(str(base), str(base) + "-INCOMPLETA")
                return False
            if visao_dir:
                shutil.copytree(visao_dir, pasta / "visao", ignore=shutil.ignore_patterns("tests", "__pycache__"))
            linhas.append({"id": f"{id_cadeia}-p{i + 1}", "tipo": "cadeia", "cadeia": id_cadeia, "n_cadeia": n,
                           "passo": i + 1, "inicio": datetime.now().isoformat(timespec="seconds"), **linha})
            _resumo(linhas[-1])
        shutil.copytree(work, base / "codigo_final", ignore=shutil.ignore_patterns(
            ".git", "__pycache__", "*.db", ".server.log", ".pytest_cache"))
        with open(saida, "a") as out:
            for l in linhas:
                out.write(json.dumps(l, ensure_ascii=False) + "\n")
        return True
    finally:
        r1.sh("pkill -f 'uvicorn main:app'", RAIZ)
        shutil.rmtree(work, ignore_errors=True)


def _resumo(l):
    extra = ""
    if l.get("formato"):
        extra = f" visao_ok={l.get('visao_ok')} custo_visao=${l.get('visao_custo_ref_usd')}"
        if l.get("local") == "dentro":
            extra += f" vazamento={l.get('vazamento_chamadas')} chamadas/{l.get('vazamento_tokens_estimados')} tokens"
    print(f"    sucesso={l['sucesso']} ocultos={l['ocultos_passou']}/{l['ocultos_total']} "
          f"regressao={l['regressao_passou']}/{l['regressao_total']} tokens_saida={l.get('tokens_saida')} "
          f"custo_agente=${l.get('custo_ref_usd')}{extra}", flush=True)


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--piloto", action="store_true", help="1 repetição por célula e 1 cadeia por condição")
    ap.add_argument("--limite", type=int, default=0)
    ap.add_argument("--so", nargs=2, metavar=("CONDICAO", "TAREFA"))
    ap.add_argument("--so-cadeias", action="store_true")
    ap.add_argument("--so-isoladas", action="store_true")
    ap.add_argument("--sem-trava", action="store_true", help="não confere MCP e plugins do agente")
    ap.add_argument("--semente", type=int, default=None)
    a = ap.parse_args(argv)

    if shutil.which("claude") is None:
        sys.exit("Comando 'claude' não encontrado no PATH.")
    for e in {c["estilo"] for c in CONDICOES.values()}:
        if r1.sh("git rev-parse -q --verify refs/tags/base", r1.PROJETOS / e).returncode:
            sys.exit(f"projetos/{e} não tem a tag 'base'. Congele o projeto antes (README do Estudo 1, passo 3).")
    if not (VISAO_BASE / "mapa.json").exists() or not (VISAO_BASE / "gemeo.json").exists():
        sys.exit(f"Falta a visão base em {VISAO_BASE}.")
    chk = visao.checar(RAIZ / "projetos" / "C2", VISAO_BASE, CFG_VISAO)
    if not chk["ok"]:
        sys.exit("A visão base não está em dia com projetos/C2. Rode visao.py checar para ver o que falta.")

    RESULTADOS.mkdir(exist_ok=True)
    cadeias = 1 if a.piloto else CADEIAS
    sufixo = "piloto" if a.piloto else "oficial"
    saida_iso = RESULTADOS / f"isoladas-{sufixo}.jsonl"
    saida_cad = RESULTADOS / f"cadeias-{sufixo}.jsonl"

    feitos_iso, feitos_cad = set(), set()
    if saida_iso.exists():
        for l in saida_iso.read_text().splitlines():
            x = json.loads(l)
            feitos_iso.add((x["condicao"], x["tarefa"], x["rep"]))
    if saida_cad.exists():
        for l in saida_cad.read_text().splitlines():
            x = json.loads(l)
            feitos_cad.add((x["condicao"], x["n_cadeia"]))

    jobs = []
    if not a.so_cadeias:
        jobs += [("iso", cnd, t, r) for cnd in CONDICOES for t in TAREFAS_ISOLADAS
                 for r in range(1 if a.piloto else REPETICOES[cnd])
                 if (cnd, t, r) not in feitos_iso and (not a.so or (cnd, t) == tuple(a.so))]
    if not a.so_isoladas and not a.so:
        jobs += [("cad", cnd, None, n) for cnd in CONDICOES_SEQUENCIA for n in range(cadeias)
                 if (cnd, n) not in feitos_cad]
    random.Random(a.semente).shuffle(jobs)
    if a.limite:
        jobs = jobs[: a.limite]
    print(f"{len(feitos_iso)} isoladas e {len(feitos_cad)} cadeias já registradas; {len(jobs)} trabalhos nesta rodada.")
    trava = not a.sem_trava
    for tipo, cnd, t, n in jobs:
        try:
            ok = (executar_isolada(cnd, t, n, saida_iso, trava) if tipo == "iso"
                  else executar_cadeia(cnd, n, saida_cad, trava))
        except AmbienteContaminado as e:
            sys.exit(str(e))
        if not ok:
            break
    print("Fim da rodada.")


if __name__ == "__main__":
    main()
