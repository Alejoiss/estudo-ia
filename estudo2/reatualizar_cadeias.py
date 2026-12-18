#!/usr/bin/env python3
"""Refaz a visão final das cadeias com o prompt de atualização versão 2 e compara com a original.

O prompt original recebia só o SPEC.md, que não tem vacinas, planos nem taxa, e marcava toda funcionalidade
nova como "diverge da especificação". A versão 2 recebe também os pedidos de alteração (T1, T3, T5) e só
aponta divergência quando o código contradiz uma regra definida.

Para cada cadeia BM e BG da rodada oficial: parte da visão base, atualiza contra o código final da cadeia
(sem rodar o agente de novo) e conta as menções à especificação antes e depois. Com --compreensao, roda
também as perguntas pós-sequência na visão nova.

Uso (da raiz do repositório):
    python3 estudo2/reatualizar_cadeias.py
    python3 estudo2/reatualizar_cadeias.py --compreensao --reps 3
Saída: estudo2/resultados/reatualizacao/<cadeia>/ e estudo2/resultados/reatualizacao.jsonl
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ESTUDO2 = Path(__file__).resolve().parent
sys.path.insert(0, str(ESTUDO2))
sys.path.insert(0, str(ESTUDO2 / "compreensao"))
import runner2  # noqa: E402
from runner2 import RESULTADOS, SEQUENCIA, VISAO_BASE, visao  # noqa: E402

MENCAO = re.compile(r"SPEC|especifica", re.I)


def mencoes(pasta: Path, formato: str) -> dict:
    arq, campo = ("mapa.json", "explicacao") if formato == "mapa" else ("gemeo.json", "docstring")
    s = json.loads((pasta / arq).read_text())["simbolos"]
    textos = [e.get(campo) or "" for e in s.values()]
    return {"simbolos": len(textos), "mencoes_spec": sum(1 for t in textos if MENCAO.search(t))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arquivo", default="cadeias-oficial.jsonl")
    ap.add_argument("--compreensao", action="store_true")
    ap.add_argument("--reps", type=int, default=3)
    a = ap.parse_args()

    cadeias = {}
    for l in (RESULTADOS / a.arquivo).read_text().splitlines():
        x = json.loads(l)
        if x["formato"]:
            cadeias[x["cadeia"]] = x["formato"]
    saida = RESULTADOS / "reatualizacao.jsonl"
    feitas = {json.loads(l)["cadeia"] for l in saida.read_text().splitlines()} if saida.exists() else set()
    contexto = runner2.contexto_tarefas(SEQUENCIA)

    for cadeia, formato in sorted(cadeias.items()):
        if cadeia in feitas:
            continue
        origem = RESULTADOS / "cadeias" / cadeia
        destino = RESULTADOS / "reatualizacao" / cadeia
        shutil.rmtree(destino, ignore_errors=True)
        runner2.copiar_visao(VISAO_BASE, destino, formato)
        cfg = {**runner2.CFG_VISAO, "formato": formato}
        reg = visao.atualizar(origem / "codigo_final", destino, cfg, contexto)
        chk = visao.checar(origem / "codigo_final", destino, cfg)
        shutil.rmtree(destino / "gemeo" / "tests", ignore_errors=True)
        linha = {"cadeia": cadeia, "formato": formato,
                 "antes": mencoes(origem / "passo3-T5" / "visao", formato), "depois": mencoes(destino, formato),
                 "visao_ok": chk["ok"], "custo_ref_usd": reg.get("custo_ref_usd"),
                 "simbolos_regenerados": sum(reg.get(k) or 0 for k in (
                     "mapa_novos", "mapa_alterados", "gemeo_novos", "gemeo_alterados"))}
        with open(saida, "a") as f:
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        print(f"{cadeia}: menções ao SPEC {linha['antes']['mencoes_spec']} -> {linha['depois']['mencoes_spec']} "
              f"(de {linha['depois']['simbolos']} símbolos), visão em dia: {chk['ok']}")
        if a.compreensao:
            import compreensao
            material = f"mapa={destino / 'MAPA.md'}" if formato == "mapa" else f"gemeo={destino / 'gemeo'}"
            compreensao.rodar([material], "pos_sequencia", a.reps, "sonnet", runner2.r1.CONFIG_DIR,
                              compreensao.SAIDA, rotulo=f"reatualizacao:{cadeia}")


if __name__ == "__main__":
    main()
