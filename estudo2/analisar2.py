#!/usr/bin/env python3
"""Analisa a rodada oficial do Estudo 2 e gera as tabelas do relatório.

Uso (da raiz do repositório):  python3 estudo2/analisar2.py [--piloto]
Saídas: estudo2/resultados/analise.md e estudo2/resultados/resumo.csv. Só biblioteca padrão.

Hipóteses (do plano, com a mudança decidida depois do piloto):
  H1  protegida, a visão não muda o custo do agente: custo de BM e de BG somado nas 4 tarefas
      fica a até 10% do de A, com o IC 95% inteiro entre 0,9 e 1,1
  H2  exposta, a visão vaza: CM e CG custam mais que BM e BG; em CG o diff fica mais verboso
  H3  a manutenção cabe na economia: custo total (agente + visão) de BM e BG abaixo do de R
  H4  a visão recupera a legibilidade: C2 + mapa ou gêmeo acerta no máximo 1 pergunta a menos que C1
  H5  a visão não se degrada: depois de T1 -> T3 -> T5, nada desatualizado e gêmeo equivalente
"""
import argparse
import csv
import json
import math
import random
import statistics as st
from pathlib import Path

RES = Path(__file__).resolve().parent / "resultados"
TAREFAS = ["T1", "T3", "T4", "T5"]
CONDS = ["A", "BM", "BG", "CM", "CG", "R"]
NOMES = {"A": "A (C2)", "BM": "BM (mapa protegido)", "BG": "BG (gêmeo protegido)",
         "CM": "CM (mapa exposto)", "CG": "CG (gêmeo exposto)", "R": "R (C1)"}
B = 10000
rnd = random.Random(42)


def ler(nome):
    p = RES / nome
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def fmt(x, casas=3):
    return "–" if x is None else f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, casas=0):
    return "–" if x is None else f"{x * 100:+.{casas}f}%".replace(".", ",")


def quantis(xs, qs=(0.025, 0.975)):
    xs = sorted(xs)
    return [xs[min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))] for q in qs]


# --------------------------------------------------------------------------- estatística

def razao_soma(celulas_num, celulas_den):
    """Razão entre os custos somados nas tarefas (soma das médias por tarefa), com IC por bootstrap
    reamostrando dentro de cada tarefa."""
    def soma(cel):
        return sum(st.mean(v) for v in cel.values())
    obs = soma(celulas_num) / soma(celulas_den)
    amostras = []
    for _ in range(B):
        n = sum(st.mean(rnd.choices(v, k=len(v))) for v in celulas_num.values())
        d = sum(st.mean(rnd.choices(v, k=len(v))) for v in celulas_den.values())
        amostras.append(n / d)
    return obs, *quantis(amostras)


def razao_medianas(a, b):
    obs = st.median(a) / st.median(b)
    amostras = [st.median(rnd.choices(a, k=len(a))) / st.median(rnd.choices(b, k=len(b))) for _ in range(B)]
    return obs, *quantis(amostras)


def cliff(a, b):
    """P(a > b) - P(a < b): +1 = todo a maior que todo b."""
    m = sum((x > y) - (x < y) for x in a for y in b)
    return m / (len(a) * len(b))


def wilson(k, n, z=1.96):
    if n == 0:
        return None, None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def _gammainc_q(s, x):
    """Q(s, x) regularizada superior, para o p-valor da qui-quadrado."""
    if x <= 0:
        return 1.0
    if x < s + 1:
        termo = soma = 1 / s
        k = s
        for _ in range(500):
            k += 1
            termo *= x / k
            soma += termo
        return 1 - soma * math.exp(-x + s * math.log(x) - math.lgamma(s))
    b, c, d = x + 1 - s, 1e300, 1 / (x + 1 - s)
    h = d
    for i in range(1, 500):
        an = -i * (i - s)
        b += 2
        d = an * d + b
        d = 1 / d if d else 1e300
        c = b + an / c if c else 1e300
        h *= d * c
    return math.exp(-x + s * math.log(x) - math.lgamma(s)) * h


def kruskal(grupos):
    todos = sorted((v, g) for g, xs in enumerate(grupos) for v in xs)
    ranks = [0.0] * len(todos)
    i = 0
    while i < len(todos):
        j = i
        while j + 1 < len(todos) and todos[j + 1][0] == todos[i][0]:
            j += 1
        for k in range(i, j + 1):
            ranks[k] = (i + j) / 2 + 1
        i = j + 1
    n = len(todos)
    somas = [0.0] * len(grupos)
    for (v, g), r in zip(todos, ranks):
        somas[g] += r
    h = 12 / (n * (n + 1)) * sum(s * s / len(xs) for s, xs in zip(somas, grupos)) - 3 * (n + 1)
    return h, _gammainc_q((len(grupos) - 1) / 2, h / 2)


# --------------------------------------------------------------------------- análise

def celulas(linhas, campo):
    out = {}
    for l in linhas:
        if l.get(campo) is not None:
            out.setdefault(l["condicao"], {}).setdefault(l["tarefa"], []).append(l[campo])
    return out


def analisar(iso, cad, comp):
    md = ["# Análise do Estudo 2", "",
          f"{len(iso)} execuções isoladas e {len(cad)} passos de cadeia; "
          f"sucesso em {sum(l['sucesso'] for l in iso + cad)} de {len(iso + cad)}.",
          f"Claude Code {sorted({l.get('claude_code_versao') for l in iso + cad})}, "
          f"ambiente conferido em {sum(bool(l.get('ambiente_conferido')) for l in iso + cad)} execuções.", ""]
    ag = celulas(iso, "custo_ref_usd")
    tot = celulas(iso, "custo_total_usd")
    vis = celulas(iso, "visao_custo_ref_usd")
    csv_linhas = []

    # tabela geral
    md += ["## Custo por execução (mediana, US$)", "",
           "| Tarefa | " + " | ".join(NOMES[c] for c in CONDS) + " |", "|---" * (len(CONDS) + 1) + "|"]
    for t in TAREFAS:
        cel = []
        for c in CONDS:
            xs = tot.get(c, {}).get(t, [])
            cel.append(f"{fmt(st.median(xs))} (n={len(xs)})" if xs else "–")
            for campo, d in (("custo_agente", ag), ("custo_visao", vis), ("custo_total", tot)):
                v = d.get(c, {}).get(t, [])
                if v:
                    csv_linhas.append({"condicao": c, "tarefa": t, "metrica": campo, "n": len(v),
                                       "mediana": st.median(v), "media": st.mean(v)})
        md.append(f"| {t} | " + " | ".join(cel) + " |")
    md += ["", "Custo total = agente + atualização da visão. Em A e R não há visão.", ""]

    # manutenção
    md += ["## Custo de manter a visão", "", "| Formato | Tarefa | Mediana US$ | % do custo do agente (mediana) | "
           "Símbolos regenerados (mediana) |", "|---|---|---|---|---|"]
    for fmt_, conds in (("mapa", ["BM", "CM"]), ("gemeo", ["BG", "CG"])):
        for t in TAREFAS:
            ls = [l for l in iso if l["condicao"] in conds and l["tarefa"] == t]
            md.append(f"| {fmt_} | {t} | {fmt(st.median(l['visao_custo_ref_usd'] for l in ls), 4)} | "
                      f"{pct(st.median(l['visao_custo_ref_usd'] / l['custo_ref_usd'] for l in ls), 1)} | "
                      f"{st.median(l['visao_simbolos_regenerados'] for l in ls):g} |")
    md.append("")

    # H1
    md += ["## H1: visão protegida não muda o custo do agente", "",
           "Critério: razão do custo do agente somado nas 4 tarefas, com IC 95% inteiro entre 0,9 e 1,1.", "",
           "| Comparação | Razão (soma) | IC 95% | Resultado |", "|---|---|---|---|"]
    h1 = {}
    for c in ("BM", "BG"):
        r, lo, hi = razao_soma(ag[c], ag["A"])
        h1[c] = (r, lo, hi)
        res = "confirmada" if 0.9 <= lo and hi <= 1.1 else ("refutada" if hi < 0.9 or lo > 1.1 else "inconclusiva")
        md.append(f"| {c} ÷ A | {fmt(r, 3)} | [{fmt(lo, 3)}; {fmt(hi, 3)}] | {res} |")
    md += ["", "Por tarefa (secundário): razão das medianas do custo do agente, IC 95%.", "",
           "| Tarefa | BM ÷ A | BG ÷ A | Kruskal-Wallis A, BM, BG (p) |", "|---|---|---|---|"]
    for t in TAREFAS:
        cel = []
        for c in ("BM", "BG"):
            r, lo, hi = razao_medianas(ag[c][t], ag["A"][t])
            cel.append(f"{fmt(r, 2)} [{fmt(lo, 2)}; {fmt(hi, 2)}]")
        _, p = kruskal([ag["A"][t], ag["BM"][t], ag["BG"][t]])
        md.append(f"| {t} | {cel[0]} | {cel[1]} | {fmt(p, 3)} |")
    md.append("")

    # H2
    md += ["## H2: visão exposta vaza para o contexto", "",
           "| Comparação | Razão do custo do agente (soma) | IC 95% | Cliff's delta por tarefa (T1, T3, T4, T5) |",
           "|---|---|---|---|"]
    for exp, prot in (("CM", "BM"), ("CG", "BG")):
        r, lo, hi = razao_soma(ag[exp], ag[prot])
        deltas = ", ".join(fmt(cliff(ag[exp][t], ag[prot][t]), 2) for t in TAREFAS)
        md.append(f"| {exp} ÷ {prot} | {fmt(r, 3)} | [{fmt(lo, 3)}; {fmt(hi, 3)}] | {deltas} |")
    md += ["", "| Condição | Execuções que tocaram em visao/ | Tokens vindos de visao/ (mediana; máx.) | "
           "Execuções que editaram a visão |", "|---|---|---|---|"]
    for c in ("BM", "BG", "CM", "CG"):
        ls = [l for l in iso if l["condicao"] == c]
        toc = sum(1 for l in ls if l["vazamento_chars"] or l["vazamento_chamadas"])
        tk = [l["vazamento_tokens_estimados"] for l in ls]
        md.append(f"| {c} | {toc} de {len(ls)} | {st.median(tk):g}; {max(tk)} | "
                  f"{sum(1 for l in ls if l.get('editou_visao'))} |")
    md += ["", "Contágio de estilo no código que o agente escreveu (T1, T3 e T5; a T4 muda um caractere):", "",
           "| Condição | Tamanho médio dos identificadores novos (mediana) | Linhas de comentário (média) | "
           "Docstrings (média) |", "|---|---|---|---|"]
    for c in CONDS:
        ls = [l for l in iso if l["condicao"] == c and l["tarefa"] != "T4"]
        tam = [l["diff_tamanho_medio_identificador"] for l in ls if l.get("diff_tamanho_medio_identificador")]
        md.append(f"| {NOMES[c]} | {fmt(st.median(tam), 1) if tam else '–'} | "
                  f"{fmt(st.mean(l['diff_linhas_comentario'] for l in ls), 2)} | "
                  f"{fmt(st.mean(l['diff_docstrings'] for l in ls), 2)} |")
    md.append("")

    # H3
    md += ["## H3: a manutenção cabe na economia", "",
           "Custo total (agente + visão) somado nas 4 tarefas, dividido pelo custo de R (C1).", "",
           "| Comparação | Razão | IC 95% | Economia sobre o C1 |", "|---|---|---|---|"]
    for c in ("A", "BM", "BG", "CM", "CG"):
        r, lo, hi = razao_soma(tot[c], tot["R"])
        md.append(f"| {c} ÷ R | {fmt(r, 3)} | [{fmt(lo, 3)}; {fmt(hi, 3)}] | {pct(1 - r)} |")
    md += ["", "| Tarefa | BM ÷ R (medianas) | BG ÷ R (medianas) |", "|---|---|---|"]
    for t in TAREFAS:
        cel = [razao_medianas(tot[c][t], tot["R"][t]) for c in ("BM", "BG")]
        md.append(f"| {t} | " + " | ".join(f"{fmt(r, 2)} [{fmt(lo, 2)}; {fmt(hi, 2)}]" for r, lo, hi in cel) + " |")
    md.append("")

    # H4
    md += ["## H4: compreensão por variante", "",
           "15 perguntas de múltipla escolha, 3 repetições por variante, alternativas sorteadas.", "",
           "| Variante | Acertos por execução | Taxa de acerto | IC 95% (Wilson) | Perguntas erradas | "
           "Custo médio da leitura (US$) |", "|---|---|---|---|---|---|"]
    base = [l for l in comp if l["conjunto"] == "base" and not l.get("rotulo")]
    variantes = []
    for l in base:
        if l["variante"] not in variantes:
            variantes.append(l["variante"])
    acerto_medio = {}
    for v in variantes:
        ls = [l for l in base if l["variante"] == v]
        k, n = sum(l["acertos"] for l in ls), sum(l["total"] for l in ls)
        lo, hi = wilson(k, n)
        erros = {}
        for l in ls:
            for q in l["erradas"]:
                erros[q] = erros.get(q, 0) + 1
        acerto_medio[v] = k / len(ls)
        md.append(f"| {v} | {', '.join(str(l['acertos']) for l in ls)} | {fmt(k / n, 3)} | "
                  f"[{fmt(lo, 2)}; {fmt(hi, 2)}] | {', '.join(f'{q} ({n_}x)' for q, n_ in sorted(erros.items())) or '–'} | "
                  f"{fmt(st.mean(l['custo_ref_usd'] for l in ls), 3)} |")
    if "C1" in acerto_medio:
        md += ["", "Critério da H4: C2 + mapa ou gêmeo com no máximo 1 acerto médio a menos que o C1 "
               f"({fmt(acerto_medio['C1'], 1)}).", ""]
        for v in ("C2+mapa", "gemeo"):
            if v in acerto_medio:
                md.append(f"- {v}: {fmt(acerto_medio[v], 1)} → "
                          f"{'atende' if acerto_medio[v] >= acerto_medio['C1'] - 1 else 'não atende'}")
    reat = [l for l in comp if l["conjunto"] == "pos_sequencia" and str(l.get("rotulo") or "").startswith("reatualizacao:")]
    ctrl = [l for l in comp if l["conjunto"] == "pos_sequencia" and str(l.get("rotulo") or "").startswith("controle:")]
    pos = [l for l in comp if l["conjunto"] == "pos_sequencia" and l not in reat and l not in ctrl
           and not str(l.get("rotulo") or "").startswith("raciocinio-")]
    md += ["", "Perguntas pós-sequência (6), na visão final de cada cadeia (A: código final; BM: só o MAPA.md; "
           "BG: só o gêmeo), 3 repetições por cadeia:", "",
           "| Material | Execuções | Taxa de acerto | IC 95% (Wilson) | Perguntas erradas | Cadeias com erro |",
           "|---|---|---|---|---|---|"]
    for v in sorted({l["variante"] for l in pos}):
        ls = [l for l in pos if l["variante"] == v]
        k, n = sum(l["acertos"] for l in ls), sum(l["total"] for l in ls)
        lo, hi = wilson(k, n)
        erros = {}
        for l in ls:
            for q in l["erradas"]:
                erros[q] = erros.get(q, 0) + 1
        cadeias = sorted({l["rotulo"] for l in ls if l["erradas"]})
        md.append(f"| {v} | {len(ls)} | {fmt(k / n, 3)} | [{fmt(lo, 2)}; {fmt(hi, 2)}] | "
                  f"{', '.join(f'{q} ({n_}x)' for q, n_ in sorted(erros.items())) or '–'} | {', '.join(cadeias) or '–'} |")
    md.append("")
    reatual = ler("reatualizacao.jsonl")
    if reatual:
        md += ["## Visão final refeita com o prompt versão 2", "",
               "A visão final de cada cadeia, refeita a partir da base com os pedidos de alteração no prompt.", "",
               "| Cadeia | Formato | Menções ao SPEC antes | Depois | Visão em dia | Custo (US$) |",
               "|---|---|---|---|---|---|"]
        for r in reatual:
            md.append(f"| {r['cadeia']} | {r['formato']} | {r['antes']['mencoes_spec']} de {r['antes']['simbolos']} | "
                      f"{r['depois']['mencoes_spec']} de {r['depois']['simbolos']} | {r['visao_ok']} | "
                      f"{fmt(r['custo_ref_usd'], 4)} |")
        cadeias_reat = {r["cadeia"] for r in reatual}
        rac = [l for l in comp if l["conjunto"] == "pos_sequencia" and str(l.get("rotulo") or "").startswith("raciocinio-")]
        grupos = [("visão original (prompt 1), 1ª medição", [l for l in pos if l.get("rotulo") in cadeias_reat]),
                  ("visão original (prompt 1), controle", ctrl),
                  ("visão refeita (prompt 2)", reat),
                  ("visão original, leitor com raciocínio",
                   [l for l in rac if l["rotulo"].startswith("raciocinio-original:")]),
                  ("visão refeita, leitor com raciocínio",
                   [l for l in rac if l["rotulo"].startswith("raciocinio-refeita:")])]
        md += ["", "Mesmas cadeias, mesmas perguntas e o mesmo leitor; o controle repete a leitura das visões "
               "originais no mesmo momento da leitura das refeitas.", "",
               "| Leitura | Material | Execuções | Taxa de acerto | IC 95% | Perguntas erradas | "
               "Tokens de saída do leitor (mediana) |", "|---|---|---|---|---|---|---|"]
        for nome, grupo in grupos:
            for v in sorted({l["variante"] for l in grupo}):
                ls = [l for l in grupo if l["variante"] == v]
                k, n = sum(l["acertos"] for l in ls), sum(l["total"] for l in ls)
                lo, hi = wilson(k, n)
                erros = {}
                for l in ls:
                    for q in l["erradas"]:
                        erros[q] = erros.get(q, 0) + 1
                md.append(f"| {nome} | {v} | {len(ls)} | {fmt(k / n, 3)} | [{fmt(lo, 2)}; {fmt(hi, 2)}] | "
                          f"{', '.join(f'{q} ({n_}x)' for q, n_ in sorted(erros.items())) or '–'} | "
                          f"{st.median(l.get('tokens_saida') or 0 for l in ls):g} |")
        md.append("")

    # H5
    md += ["## H5: a visão ao longo das cadeias", "",
           "| Condição | Passo | Visão em dia | Gêmeo equivalente | Gêmeo com os mesmos testes do código | "
           "Custo da visão (mediana US$) | Símbolos regenerados (mediana) |", "|---|---|---|---|---|---|---|"]
    for c in ("BM", "BG"):
        for p in (1, 2, 3):
            ls = [l for l in cad if l["condicao"] == c and l["passo"] == p]
            if not ls:
                continue
            eq = [l.get("gemeo_equivalente") for l in ls if l.get("gemeo_equivalente") is not None]
            ig = [l.get("gemeo_testes_iguais_ao_codigo") for l in ls if l.get("gemeo_testes_iguais_ao_codigo") is not None]
            md.append(f"| {c} | {p} ({ls[0]['tarefa']}) | {sum(l['visao_ok'] for l in ls)} de {len(ls)} | "
                      f"{f'{sum(eq)} de {len(eq)}' if eq else '–'} | {f'{sum(ig)} de {len(ig)}' if ig else '–'} | "
                      f"{fmt(st.median(l['visao_custo_ref_usd'] for l in ls), 4)} | "
                      f"{st.median(l['visao_simbolos_regenerados'] for l in ls):g} |")
    md += ["", "Custo das cadeias (soma dos 3 passos por cadeia, mediana US$):", "",
           "| Condição | Agente | Visão | Total |", "|---|---|---|---|"]
    for c in ("A", "BM", "BG"):
        por = {}
        for l in cad:
            if l["condicao"] == c:
                x = por.setdefault(l["cadeia"], [0, 0, 0])
                x[0] += l["custo_ref_usd"] or 0
                x[1] += l.get("visao_custo_ref_usd") or 0
                x[2] += l["custo_total_usd"] or 0
        if por:
            md.append(f"| {c} | " + " | ".join(fmt(st.median(v[i] for v in por.values())) for i in range(3)) + " |")
    md.append("")
    return "\n".join(md), csv_linhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--piloto", action="store_true")
    a = ap.parse_args()
    suf = "piloto" if a.piloto else "oficial"
    iso, cad = ler(f"isoladas-{suf}.jsonl"), ler(f"cadeias-{suf}.jsonl")
    md, linhas = analisar(iso, cad, ler("compreensao.jsonl"))
    (RES / "analise.md").write_text(md + "\n")
    with open(RES / "resumo.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["condicao", "tarefa", "metrica", "n", "mediana", "media"])
        w.writeheader()
        w.writerows(linhas)
    print(md)


if __name__ == "__main__":
    main()
