#!/usr/bin/env python3
"""Visão para humanos de um código escrito para IA (Estudo 2).

O código do projeto é a fonte da verdade. Este script mantém, ao lado dele, uma visão
derivada para leitura humana, em um de dois formatos (ou nos dois):

  mapa   índice símbolo por símbolo (mapa.json + MAPA.md), com linhas, hash e explicação
  gemeo  cópia executável com nomes descritivos, docstrings e comentários (gemeo/ + GEMEO.md)

A parte que pode ser exata é feita por script (extração com ast, hashes, renomeação com
libcst, prova de equivalência). O LLM só escreve explicações e propõe nomes, e só para o
que mudou desde a última atualização.

Uso:
    python3 visao.py atualizar --codigo projetos/C2 --visao visoes/C2 [--formato mapa|gemeo|ambos]
                               [--backend claude|arquivo] [--modelo haiku]
    python3 visao.py checar    --codigo projetos/C2 --visao visoes/C2 [--testes] [--json]
    python3 visao.py extrair   --codigo projetos/C2            # só a parte determinística, em JSON

Configuração opcional em visao.toml (na pasta da visão ou indicada por --config):
    [visao]
    formato = "mapa"        # "mapa" | "gemeo" | "ambos" | "nenhum"
    local = "fora"          # "fora" | "dentro" (usado pelo runner do estudo)
    modelo = "haiku"
    backend = "claude"
    preservar = ["app"]     # nomes que o gêmeo nunca renomeia
"""
from __future__ import annotations

import argparse
import ast
import builtins
import hashlib
import json
import keyword
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import tomllib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

try:
    import libcst as cst
    from libcst.metadata import MetadataWrapper, PositionProvider
except ImportError:  # o mapa funciona sem libcst; só o gêmeo precisa dela
    cst = None

VERSAO = 1
VERSAO_PROMPT = 2  # 2: contexto das alterações, divergência só contra regra definida, detalhes que mudam resultado
IGNORAR_PASTAS = {"tests", ".git", ".venv", "venv", "__pycache__", ".pytest_cache", "gemeo", "visao", "node_modules"}
METODOS_HTTP = {"get", "post", "put", "patch", "delete", "head", "options"}
BUILTINS = set(dir(builtins))
CONFIG_PADRAO = {"formato": "mapa", "local": "fora", "modelo": "haiku", "backend": "claude",
                 "preservar": ["app"], "config_dir_claude": "~/.claude-estudo"}
TIPOS_GEMEO = {"funcao", "rota", "metodo", "modelo", "classe", "global"}
ARQ_MAPA, ARQ_GEMEO, ARQ_GLOSSARIO, ARQ_LOG = "mapa.json", "gemeo.json", "glossario.json", "atualizacoes.jsonl"


# --------------------------------------------------------------------------- extração

@dataclass
class Simbolo:
    id: str
    arquivo: str
    nome: str
    tipo: str              # rota | funcao | metodo | modelo | classe | global | tabela
    linhas: list[int]      # [primeira, última], contando decoradores
    linha_def: int         # linha do def/class/atribuição (base das linhas relativas)
    hash: str
    rota: str | None = None
    usa: list[str] = field(default_factory=list)
    codigo: str = ""


def _hash(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def _canonico(no) -> str:
    """Serialização da árvore que não depende da versão do Python (ast.dump muda entre 3.12 e 3.13)."""
    if isinstance(no, ast.AST):
        campos = ",".join(f"{c}={_canonico(getattr(no, c, None))}" for c in no._fields if c != "type_comment")
        return f"{type(no).__name__}({campos})"
    if isinstance(no, list):
        return "[" + ",".join(_canonico(x) for x in no) + "]"
    return repr(no)


def _hash_no(no: ast.AST) -> str:
    # Ignora posição, formatação e comentários: só mudanças de comportamento ou de nomes alteram o hash.
    return _hash(_canonico(no))


def arquivos_codigo(codigo: Path) -> list[Path]:
    out = []
    for p in sorted(codigo.rglob("*.py")):
        rel = p.relative_to(codigo)
        if any(parte in IGNORAR_PASTAS or parte.startswith(".") for parte in rel.parts[:-1]):
            continue
        out.append(p)
    return out


def _rota(dec: ast.expr, prefixos: dict[str, str]) -> str | None:
    if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
            and dec.func.attr in METODOS_HTTP and dec.args
            and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str)):
        dono = dec.func.value.id if isinstance(dec.func.value, ast.Name) else ""
        return f"{dec.func.attr.upper()} {prefixos.get(dono, '')}{dec.args[0].value}" .rstrip() or None
    return None


def rota_de(no: ast.AST, prefixos: dict[str, str] | None = None) -> str | None:
    if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for dec in no.decorator_list:
            r = _rota(dec, prefixos or {})
            if r:
                return r
    return None


def prefixos_router(arvore: ast.Module) -> dict[str, str]:
    """router = APIRouter(prefix="/tutores") -> {"router": "/tutores"}"""
    out = {}
    for no in arvore.body:
        if isinstance(no, ast.Assign) and isinstance(no.value, ast.Call):
            for kw in no.value.keywords:
                if kw.arg == "prefix" and isinstance(kw.value, ast.Constant):
                    for t in no.targets:
                        if isinstance(t, ast.Name):
                            out[t.id] = kw.value.value
    return out


def _nomes_base(no: ast.ClassDef) -> set[str]:
    out = set()
    for b in no.bases:
        if isinstance(b, ast.Name):
            out.add(b.id)
        elif isinstance(b, ast.Attribute):
            out.add(b.attr)
    return out


def classes_modelo(arvores: dict[str, ast.Module]) -> set[str]:
    """Classes que herdam de BaseModel (direta ou indiretamente dentro do projeto)."""
    modelos = {"BaseModel"}
    classes = [n for a in arvores.values() for n in ast.walk(a) if isinstance(n, ast.ClassDef)]
    mudou = True
    while mudou:
        mudou = False
        for c in classes:
            if c.name not in modelos and _nomes_base(c) & modelos:
                modelos.add(c.name)
                mudou = True
    modelos.discard("BaseModel")
    return modelos


def _inicio(no: ast.AST) -> int:
    decs = getattr(no, "decorator_list", None) or []
    return min([no.lineno] + [d.lineno for d in decs])


def _alvos(no: ast.stmt) -> list[str]:
    alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
    return [n.id for t in alvos for n in ast.walk(t) if isinstance(n, ast.Name)]


def extrair(codigo: Path) -> dict[str, Simbolo]:
    """Lista os símbolos do projeto. Determinístico: mesma entrada, mesma saída."""
    fontes = {str(p.relative_to(codigo)): p.read_text() for p in arquivos_codigo(codigo)}
    arvores = {arq: ast.parse(src) for arq, src in fontes.items()}
    modelos = classes_modelo(arvores)
    simbolos: dict[str, Simbolo] = {}

    def add(arq, nome, tipo, no, ini, fim, h, rota=None, id_=None):
        linhas_src = fontes[arq].splitlines()
        s = Simbolo(id=id_ or f"{arq}::{nome}", arquivo=arq, nome=nome, tipo=tipo, linhas=[ini, fim],
                    linha_def=getattr(no, "lineno", ini), hash=h, rota=rota,
                    codigo="\n".join(linhas_src[ini - 1:fim]))
        s._no = no  # usado só para calcular dependências
        simbolos[s.id] = s

    for arq, arvore in arvores.items():
        prefixos = prefixos_router(arvore)
        for no in arvore.body:
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
                r = rota_de(no, prefixos)
                add(arq, no.name, "rota" if r else "funcao", no, _inicio(no), no.end_lineno, _hash_no(no), r)
            elif isinstance(no, ast.ClassDef):
                tipo = "modelo" if no.name in modelos else "classe"
                add(arq, no.name, tipo, no, _inicio(no), no.end_lineno, _hash_no(no))
                if tipo == "classe":
                    for m in no.body:
                        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            add(arq, f"{no.name}.{m.name}", "metodo", m, _inicio(m), m.end_lineno,
                                _hash_no(m), rota_de(m, prefixos))
            elif isinstance(no, (ast.Assign, ast.AnnAssign)) and _alvos(no):
                nomes = _alvos(no)
                if not any(isinstance(t, ast.Name) for t in (no.targets if isinstance(no, ast.Assign) else [no.target])):
                    continue  # ex.: db.row_factory = ... (atributo, não é um símbolo)
                add(arq, nomes[0], "global", no, no.lineno, no.end_lineno, _hash_no(no))
            # tabelas: CREATE TABLE em qualquer string literal do módulo
            for s in ast.walk(no):
                if isinstance(s, ast.Constant) and isinstance(s.value, str) and "create table" in s.value.lower():
                    for i, linha in enumerate(s.value.splitlines()):
                        m = re.search(r"create\s+table\s+(?:if\s+not\s+exists\s+)?(\w+)", linha, re.I)
                        if m:
                            n = s.lineno + i
                            add(arq, m.group(1), "tabela", s, n, n, _hash(" ".join(linha.split())),
                                id_=f"tabela::{m.group(1)}")

    # dependências: quais outros símbolos do projeto cada um referencia
    por_nome: dict[str, list[str]] = {}
    for s in simbolos.values():
        if s.tipo != "tabela":
            por_nome.setdefault(s.nome.split(".")[-1], []).append(s.id)
    tabelas = {s.nome for s in simbolos.values() if s.tipo == "tabela"}
    for s in simbolos.values():
        if s.tipo == "tabela":
            continue
        usados = set()
        locais = set()
        for n in ast.walk(s._no):
            locais.update(_alvos_de(n))
            if isinstance(n, ast.arg):
                locais.add(n.arg)
        for n in ast.walk(s._no):
            if isinstance(n, ast.Name) and n.id in por_nome and n.id not in locais:
                usados.update(i for i in por_nome[n.id] if i != s.id)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                for t in re.findall(r"\b(?:from|into|update|join)\s+(\w+)", n.value, re.I):
                    if t in tabelas:
                        usados.add(f"tabela::{t}")
                if n.value in tabelas:  # get("tutores", id)
                    usados.add(f"tabela::{n.value}")
        s.usa = sorted(usados)
    for s in simbolos.values():
        s.__dict__.pop("_no", None)
    return dict(sorted(simbolos.items(), key=lambda kv: (kv[1].arquivo, kv[1].linhas[0], kv[0])))


# --------------------------------------------------------------------------- nomes do gêmeo

@dataclass
class Escopo:
    """O que o gêmeo pode e não pode renomear num arquivo."""
    candidatos: set[str]           # nomes que podem ganhar nome descritivo neste arquivo
    protegidos_rota: dict[int, set[str]]   # linha do def da rota -> parâmetros (fazem parte da API)
    campos_modelo: dict[str, set[str]]     # classe-modelo -> campos (viram JSON)
    todos_identificadores: set[str]        # tudo que aparece no arquivo, para detectar colisões
    modulo: str = ""                       # nome do módulo (ex.: vetclinic.config)
    globais: set[str] = field(default_factory=set)        # nomes de nível de módulo renomeáveis
    alias_modulos: dict[str, str] = field(default_factory=dict)  # nome local -> módulo do projeto


def preservados(codigo: Path, extra: list[str]) -> set[str]:
    nomes = set(extra)
    for sh in codigo.glob("*.sh"):
        nomes.update(m.group(2) for m in re.finditer(r"\b([\w.]+):(\w+)\b", sh.read_text()))
    return nomes


def modulos_projeto(codigo: Path) -> set[str]:
    out = set()
    for p in arquivos_codigo(codigo):
        partes = p.relative_to(codigo).with_suffix("").parts
        out.add(".".join(partes[:-1]) if partes[-1] == "__init__" else ".".join(partes))
    return out


def _modulo_de(arq: str) -> str:
    partes = Path(arq).with_suffix("").parts
    return ".".join(partes[:-1]) if partes[-1] == "__init__" else ".".join(partes)


def _origem_import(n: ast.ImportFrom, modulo_atual: str, projeto: set[str]) -> str | None:
    """Módulo do projeto de onde um `from X import y` importa, ou None se for externo."""
    if n.level:
        base = modulo_atual.split(".")[:-n.level] if n.level <= modulo_atual.count(".") + 1 else []
        alvo = ".".join(base + ([n.module] if n.module else []))
        return alvo if alvo in projeto or not n.module else alvo
    return n.module if n.module in projeto else None


def analisar_nomes(codigo: Path, extra_preservar: list[str]) -> dict[str, Escopo]:
    fontes = {str(p.relative_to(codigo)): p.read_text() for p in arquivos_codigo(codigo)}
    arvores = {arq: ast.parse(src) for arq, src in fontes.items()}
    modelos = classes_modelo(arvores)
    preserv = preservados(codigo, extra_preservar) | BUILTINS | {"self", "cls"}
    projeto = modulos_projeto(codigo)
    out: dict[str, Escopo] = {}
    importados_proj: dict[str, list[tuple[str, str]]] = {}   # arq -> [(módulo, nome)]
    acessos_dinamicos: dict[str, set[str]] = {}              # arq -> attrs com base desconhecida
    star: set[str] = set()                                    # módulos importados com *
    chamadas_kw: list[tuple[str | None, set[str]]] = []       # (função chamada, keywords usadas)
    parametros: set[str] = set()
    funcoes_proj: set[str] = set()

    # 1ª passada: o que cada arquivo define, protege e importa
    for arq, arvore in arvores.items():
        modulo = _modulo_de(arq)
        cand, protegidos, campos, todos = set(), {}, {}, set()
        externos, de_classe, alias_mod = set(), set(), {}
        importados_proj[arq] = []
        for n in ast.walk(arvore):
            if isinstance(n, ast.Name):
                todos.add(n.id)
            elif isinstance(n, ast.Attribute):
                todos.add(n.attr)
            elif isinstance(n, ast.keyword) and n.arg:
                todos.add(n.arg)
            elif isinstance(n, ast.arg):
                todos.add(n.arg)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                todos.add(n.name)
                cand.add(n.name)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    local = a.asname or a.name.split(".")[0]
                    todos.add(local)
                    if a.name in projeto:
                        alias_mod[local] = a.name if a.asname else a.name.split(".")[0]
                    else:
                        externos.add(local)
            elif isinstance(n, ast.ImportFrom):
                origem = _origem_import(n, modulo, projeto)
                for a in n.names:
                    local = a.asname or a.name
                    todos.add(local)
                    sub = f"{origem}.{a.name}" if origem else None
                    if a.name == "*":
                        if origem:
                            star.add(origem)
                    elif origem is None:
                        externos.add(local)
                    elif sub in projeto:
                        alias_mod[local] = sub          # from pacote import modulo
                    elif not a.asname:
                        importados_proj[arq].append((origem, a.name))
            if isinstance(n, ast.ClassDef):
                for corpo in n.body:  # métodos e atributos de classe: acessados como obj.nome
                    if isinstance(corpo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        de_classe.add(corpo.name)
                    elif isinstance(corpo, (ast.Assign, ast.AnnAssign)):
                        de_classe.update(_alvos_de(corpo))
                if n.name in modelos:
                    campos[n.name] = {t.target.id for t in n.body
                                      if isinstance(t, ast.AnnAssign) and isinstance(t.target, ast.Name)}
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                args = n.args
                params = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
                params += [a.arg for a in (args.vararg, args.kwarg) if a]
                if not isinstance(n, ast.Lambda) and rota_de(n):
                    protegidos[n.lineno] = set(params)
                else:
                    cand.update(params)
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For, ast.AsyncFor,
                                ast.comprehension, ast.NamedExpr, ast.withitem, ast.ExceptHandler)):
                cand.update(_alvos_de(n))
        for n in ast.walk(arvore):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id not in alias_mod and n.value.id not in externos):
                acessos_dinamicos.setdefault(arq, set()).add(n.attr)
            if isinstance(n, ast.Call) and n.keywords:
                f = n.func
                if isinstance(f, ast.Name):
                    alvo = f.id
                elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in alias_mod:
                    alvo = f.attr
                else:
                    alvo = None  # obj.metodo(...), funções externas, chamadas indiretas
                chamadas_kw.append((alvo, {k.arg for k in n.keywords if k.arg}))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                a = n.args
                parametros.update(x.arg for x in a.posonlyargs + a.args + a.kwonlyargs)
        globais = set()
        for n in arvore.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcoes_proj.add(n.name)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                globais.add(n.name)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                globais.update(_alvos_de(n))
        for c in campos.values():
            cand -= c  # um campo de modelo e uma variável com o mesmo nome: na dúvida, não renomeia
        cand -= externos | preserv | de_classe
        cand = {c for c in cand if not (c.startswith("__") and c.endswith("__"))}
        out[arq] = Escopo(cand, protegidos, campos, todos, modulo, globais & cand, alias_mod)

    # 2ª passada: nomes de módulo acessados de outro arquivo sem como resolver (ex.: modulo.router num
    # laço) ou importados com * ficam como estão em todo o projeto
    por_modulo = {e.modulo: e for e in out.values()}
    travados = set()
    for arq, attrs in acessos_dinamicos.items():
        for e in out.values():
            if e.modulo != out[arq].modulo:
                travados |= attrs & e.globais
    for m in star:
        if m in por_modulo:
            travados |= por_modulo[m].globais
    # parâmetro passado por nome a algo que o script não consegue resolver (método, callback, função
    # externa): renomear o parâmetro quebraria a chamada, então ele fica como está
    for alvo, kws in chamadas_kw:
        if alvo not in funcoes_proj:
            travados |= kws & parametros
    for e in out.values():
        e.candidatos -= travados
        e.globais -= travados
    # nomes importados de outro módulo do projeto acompanham a tradução de lá
    for arq, lista in importados_proj.items():
        for origem, nome in lista:
            e = por_modulo.get(origem)
            if e and nome in e.globais:
                out[arq].candidatos.add(nome)
    return out


def _alvos_de(n: ast.AST) -> list[str]:
    if isinstance(n, ast.Assign):
        alvos = n.targets
    elif isinstance(n, (ast.AnnAssign, ast.AugAssign, ast.For, ast.AsyncFor, ast.comprehension, ast.NamedExpr)):
        alvos = [n.target]
    elif isinstance(n, ast.withitem):
        alvos = [n.optional_vars] if n.optional_vars else []
    elif isinstance(n, ast.ExceptHandler):
        return [n.name] if n.name else []
    else:
        return []
    return [x.id for a in alvos for x in ast.walk(a) if isinstance(x, ast.Name)]


def validar_glossario(glossario: dict[str, str], escopos: dict[str, Escopo]) -> tuple[dict[str, str], list[str]]:
    """Mantém só traduções seguras; devolve (glossário válido, problemas encontrados)."""
    candidatos = set().union(*(e.candidatos for e in escopos.values())) if escopos else set()
    todos = set().union(*(e.todos_identificadores for e in escopos.values())) if escopos else set()
    fixos = todos - candidatos  # identificadores que continuam com o mesmo nome no gêmeo
    ok, problemas, usados = {}, [], {}
    for curto, longo in sorted(glossario.items()):
        if curto not in candidatos:
            continue  # nome que deixou de existir ou que não pode ser renomeado
        if longo == curto:
            ok[curto] = longo
            continue
        if not longo.isidentifier() or keyword.iskeyword(longo) or longo in BUILTINS:
            problemas.append(f"{curto} -> {longo}: nome inválido")
        elif longo in fixos or (longo in candidatos and glossario.get(longo, longo) == longo):
            problemas.append(f"{curto} -> {longo}: colide com um nome que já existe no código")
        elif longo in usados:
            problemas.append(f"{curto} -> {longo}: mesmo nome já usado para {usados[longo]}")
        else:
            ok[curto] = longo
            usados[longo] = curto
    return ok, problemas


# --------------------------------------------------------------------------- gêmeo (libcst)

def _texto_docstring(texto: str, indent: str) -> str:
    texto = texto.replace("\\", "\\\\").replace('"""', '\\"\\"\\"').strip()
    linhas = []
    for par in texto.split("\n"):
        linhas.extend(textwrap.wrap(par, width=max(40, 96 - len(indent))) or [""])
    if len(linhas) == 1 and len(linhas[0]) + len(indent) + 6 <= 100:
        return f'"""{linhas[0]}"""'
    corpo = "\n".join((indent + l) if l else "" for l in linhas)
    return f'"""\n{corpo}\n{indent}"""'


def _linhas_comentario(texto: str, largura: int = 92) -> list[str]:
    out = []
    for par in texto.strip().split("\n"):
        out.extend(textwrap.wrap(par, width=largura) or [""])
    return out


if cst is not None:
    class Renomeador(cst.CSTTransformer):
        METADATA_DEPENDENCIES = (PositionProvider,)

        def __init__(self, glossario, escopo: Escopo, funcoes_projeto, modulos, docstrings, comentarios,
                     g_global=None, globais_por_modulo=None):
            self.g = glossario
            self.g_global = g_global or {}
            self.globais_por_modulo = globais_por_modulo or {}
            self.escopo = escopo
            self.funcoes = funcoes_projeto          # nomes de funções do projeto (renomeiam keywords)
            self.modulos = modulos
            self.docstrings = docstrings            # linha do def/class -> texto
            self.comentarios = comentarios          # linha absoluta -> [textos]
            self.protegidos: list[set[str]] = []
            self.profundidade = 0
            self.usados_doc: set[int] = set()
            self.usados_com: set[int] = set()

        # escopos -----------------------------------------------------------
        def _linha(self, no):
            return self.get_metadata(PositionProvider, no).start.line

        def visit_FunctionDef(self, no):
            linha = self._linha(no.name)
            self.protegidos.append(self.escopo.protegidos_rota.get(linha, set()))
            self.profundidade += 1

        def visit_ClassDef(self, no):
            self.protegidos.append(self.escopo.campos_modelo.get(no.name.value, set()))
            self.profundidade += 1

        def _protegido(self, nome):
            return any(nome in p for p in self.protegidos)

        def _docstring(self, original, atualizado):
            linha = self._linha(original.name)
            texto = self.docstrings.get(linha)
            if not texto or not isinstance(atualizado.body, cst.IndentedBlock):
                return atualizado
            self.usados_doc.add(linha)
            indent = "    " * self.profundidade
            doc = cst.SimpleStatementLine([cst.Expr(cst.SimpleString(_texto_docstring(texto, indent)))])
            corpo = list(atualizado.body.body)
            if (corpo and isinstance(corpo[0], cst.SimpleStatementLine) and corpo[0].body
                    and isinstance(corpo[0].body[0], cst.Expr)
                    and isinstance(corpo[0].body[0].value, (cst.SimpleString, cst.ConcatenatedString))):
                corpo = corpo[1:]  # substitui a docstring que já existia
            return atualizado.with_changes(body=atualizado.body.with_changes(body=[doc] + corpo))

        def leave_FunctionDef(self, original, atualizado):
            self.protegidos.pop()
            atualizado = self._docstring(original, atualizado)
            self.profundidade -= 1
            return atualizado

        def leave_ClassDef(self, original, atualizado):
            self.protegidos.pop()
            atualizado = self._docstring(original, atualizado)
            self.profundidade -= 1
            return atualizado

        # nomes -------------------------------------------------------------
        def leave_Name(self, original, atualizado):
            v = original.value
            if v in self.g and not self._protegido(v):
                return atualizado.with_changes(value=self.g[v])
            return atualizado

        def leave_Attribute(self, original, atualizado):
            # obj.atributo não muda, exceto modulo_do_projeto.nome, que segue a tradução do módulo
            if isinstance(original.value, cst.Name) and original.value.value in self.escopo.alias_modulos:
                mod = self.escopo.alias_modulos[original.value.value]
                nome = original.attr.value
                if nome in self.globais_por_modulo.get(mod, set()) and nome in self.g_global:
                    return atualizado.with_changes(attr=cst.Name(self.g_global[nome]))
            return atualizado.with_changes(attr=original.attr)

        def leave_Call(self, original, atualizado):
            func = original.func
            renomeia_kw = (isinstance(func, cst.Name) and func.value in self.funcoes) or (
                isinstance(func, cst.Attribute) and isinstance(func.value, cst.Name)
                and func.value.value in self.escopo.alias_modulos and func.attr.value in self.funcoes)
            args = []
            for a_orig, a_novo in zip(original.args, atualizado.args):
                if a_orig.keyword is not None and not renomeia_kw:
                    a_novo = a_novo.with_changes(keyword=a_orig.keyword)
                args.append(a_novo)
            return atualizado.with_changes(args=args)

        def leave_Import(self, original, atualizado):
            return original

        def leave_ImportFrom(self, original, atualizado):
            modulo = cst.helpers.get_full_name_for_node(original.module) if original.module else ""
            if original.relative or modulo in self.modulos:
                return atualizado.with_changes(module=original.module)
            return original

        # comentários -------------------------------------------------------
        def on_leave(self, original, atualizado):
            atualizado = super().on_leave(original, atualizado)
            if (isinstance(atualizado, (cst.SimpleStatementLine, cst.BaseCompoundStatement))
                    and hasattr(atualizado, "leading_lines")):
                linha = self._linha(original)
                if isinstance(original, (cst.FunctionDef, cst.ClassDef)):
                    linha = min([self._linha(original.name)] + [self._linha(d) for d in original.decorators])
                    linha_def = self._linha(original.name)
                    textos = self.comentarios.get(linha_def) or self.comentarios.get(linha)
                    if self.comentarios.get(linha_def):
                        linha = linha_def
                else:
                    textos = self.comentarios.get(linha)
                if textos and linha not in self.usados_com:
                    self.usados_com.add(linha)
                    novas = [cst.EmptyLine(comment=cst.Comment("# " + l if l else "#"))
                             for t in textos for l in _linhas_comentario(t)]
                    atualizado = atualizado.with_changes(leading_lines=list(atualizado.leading_lines) + novas)
            return atualizado


def gerar_gemeo(codigo: Path, destino: Path, glossario: dict[str, str], gemeo: dict, simbolos: dict[str, Simbolo],
                extra_preservar: list[str]) -> dict:
    """Escreve o gêmeo legível em destino/ e devolve estatísticas."""
    if cst is None:
        sys.exit("O gêmeo precisa de libcst: pip install libcst")
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(codigo, destino, ignore=shutil.ignore_patterns(
        ".git", ".venv", "venv", "__pycache__", ".pytest_cache", "*.db", ".server.log", "gemeo", "visao"))
    escopos = analisar_nomes(codigo, extra_preservar)
    funcoes = {s.nome for s in simbolos.values() if s.tipo in ("funcao", "rota")}
    modulos = modulos_projeto(codigo)
    g_global = {k: v for k, v in glossario.items() if k != v}
    globais_por_modulo = {e.modulo: e.globais for e in escopos.values()}
    stats = {"docstrings": 0, "comentarios": 0, "comentarios_descartados": 0, "nomes_renomeados": 0}
    for arq, escopo in escopos.items():
        g = {k: v for k, v in glossario.items() if k in escopo.candidatos and k != v}
        docstrings, comentarios = {}, {}
        # um comentário pedido para uma linha no meio de um comando (ex.: a 2ª linha de uma consulta SQL)
        # vai para o comando que contém essa linha
        comandos = [(n.lineno, n.end_lineno) for n in ast.walk(ast.parse((codigo / arq).read_text()))
                    if isinstance(n, ast.stmt)]

        def inicio_do_comando(linha):
            contendo = [ini for ini, fim in comandos if ini <= linha <= fim]
            return max(contendo) if contendo else linha

        for s in simbolos.values():
            if s.arquivo != arq or s.id not in gemeo or s.tipo not in TIPOS_GEMEO:
                continue
            e = gemeo[s.id]
            if s.tipo == "global":
                if e.get("docstring"):
                    comentarios.setdefault(s.linha_def, []).append(e["docstring"])
            elif e.get("docstring"):
                docstrings[s.linha_def] = e["docstring"]
            for c in e.get("comentarios") or []:
                try:
                    linha = inicio_do_comando(s.linha_def + int(c["linha"]) - 1)
                except (KeyError, TypeError, ValueError):
                    continue
                if s.linhas[0] <= linha <= s.linhas[1] and linha != s.linha_def:
                    comentarios.setdefault(linha, []).append(c["texto"])
        modulo = cst.parse_module((codigo / arq).read_text())
        t = Renomeador(g, escopo, funcoes, modulos, docstrings, comentarios, g_global, globais_por_modulo)
        novo = MetadataWrapper(modulo).visit(t)
        (destino / arq).write_text(novo.code)
        stats["docstrings"] += len(t.usados_doc)
        stats["comentarios"] += len(t.usados_com)
        stats["comentarios_descartados"] += len(set(comentarios) - t.usados_com)
    stats["nomes_renomeados"] = len(g_global)
    return stats


# --------------------------------------------------------------------------- prova de equivalência

class _Reverso(ast.NodeTransformer):
    def __init__(self, reverso):
        self.r = reverso

    def _n(self, nome):
        return self.r.get(nome, nome)

    def visit_Name(self, no):
        no.id = self._n(no.id)
        return no

    def visit_arg(self, no):
        no.arg = self._n(no.arg)
        self.generic_visit(no)
        return no

    def visit_keyword(self, no):
        if no.arg:
            no.arg = self._n(no.arg)
        self.generic_visit(no)
        return no

    def _def(self, no):
        no.name = self._n(no.name)
        self.generic_visit(no)
        return no

    visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _def

    def visit_Attribute(self, no):
        no.attr = self._n(no.attr)  # nomes longos são únicos no projeto: reverter é seguro
        self.generic_visit(no)
        return no

    def visit_alias(self, no):
        no.name = self._n(no.name)
        if no.asname:
            no.asname = self._n(no.asname)
        return no


def _sem_docstrings(arvore: ast.AST) -> ast.AST:
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and no.body:
            p = no.body[0]
            if isinstance(p, ast.Expr) and isinstance(p.value, ast.Constant) and isinstance(p.value.value, str):
                no.body = no.body[1:] or [ast.Pass()]
    return arvore


def _ligacoes_quebradas(gemeo_dir: Path) -> list[str]:
    """No gêmeo, cada `from modulo import nome` e `modulo.nome` do projeto aponta para algo que existe?"""
    projeto = modulos_projeto(gemeo_dir)
    arvores = {_modulo_de(str(p.relative_to(gemeo_dir))): (p, ast.parse(p.read_text()))
               for p in arquivos_codigo(gemeo_dir)}
    definidos = {}
    for mod, (_, arv) in arvores.items():
        nomes = set()
        for n in arv.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                nomes.add(n.name)
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                nomes.update(_alvos_de(n))
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                nomes.update((a.asname or a.name).split(".")[0] for a in n.names)
        definidos[mod] = nomes
    quebradas = []
    for mod, (p, arv) in arvores.items():
        alias = {}
        for n in ast.walk(arv):
            if isinstance(n, ast.ImportFrom):
                origem = _origem_import(n, mod, projeto)
                for a in n.names:
                    if origem is None or a.name == "*":
                        continue
                    if f"{origem}.{a.name}" in projeto:
                        alias[a.asname or a.name] = f"{origem}.{a.name}"
                    elif origem in definidos and a.name not in definidos[origem]:
                        quebradas.append(f"{p.name}:{n.lineno}: from {origem} import {a.name}")
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name in projeto:
                        alias[a.asname or a.name] = a.name
        for n in ast.walk(arv):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias
                    and alias[n.value.id] in definidos and n.attr not in definidos[alias[n.value.id]]):
                quebradas.append(f"{p.name}:{n.lineno}: {n.value.id}.{n.attr}")
    return quebradas


def provar_equivalencia(codigo: Path, gemeo_dir: Path, glossario: dict[str, str]) -> dict:
    """O gêmeo, sem docstrings e com o glossário aplicado ao contrário, tem a mesma árvore do código?
    E as referências entre módulos do gêmeo continuam apontando para nomes que existem?"""
    reverso = {v: k for k, v in glossario.items() if k != v}
    resultado = {"equivalente": True, "arquivos": {}, "ligacoes_quebradas": _ligacoes_quebradas(gemeo_dir)}
    if resultado["ligacoes_quebradas"]:
        resultado["equivalente"] = False
    for p in arquivos_codigo(codigo):
        arq = str(p.relative_to(codigo))
        g = gemeo_dir / arq
        if not g.exists():
            resultado["arquivos"][arq] = "ausente no gêmeo"
            resultado["equivalente"] = False
            continue
        a = ast.dump(_sem_docstrings(ast.parse(p.read_text())))
        b = ast.dump(_Reverso(reverso).visit(_sem_docstrings(ast.parse(g.read_text()))))
        if a != b:
            i = next(i for i, (x, y) in enumerate(zip(a + "\0", b + "\0")) if x != y)
            resultado["arquivos"][arq] = f"difere perto de: {a[max(0, i - 60):i + 60]!r}"
            resultado["equivalente"] = False
        else:
            resultado["arquivos"][arq] = "ok"
    return resultado


def testar_gemeo(gemeo_dir: Path, testes_extra: list[Path] | None = None, porta: int = 8799) -> dict:
    alvo = "tests"
    for t in testes_extra or []:
        shutil.copy(t, gemeo_dir / "tests" / "acceptance" / t.name)
    if not (gemeo_dir / "test.sh").exists():
        return {"executado": False}
    env = {**os.environ, "TEST_PORT": str(porta)}
    r = subprocess.run(["./test.sh", alvo], cwd=gemeo_dir, env=env, text=True, capture_output=True, timeout=900)
    saida = r.stdout + r.stderr
    passou = int((re.search(r"(\d+) passed", saida) or [0, 0])[1])
    falhou = int((re.search(r"(\d+) failed", saida) or [0, 0])[1]) + int((re.search(r"(\d+) error", saida) or [0, 0])[1])
    return {"executado": True, "passou": passou, "falhou": falhou, "ok": r.returncode == 0, "saida": saida[-2000:]}


# --------------------------------------------------------------------------- LLM

PROMPT = """Você mantém a documentação para humanos de um projeto cujo código foi escrito para ser lido por IA:
nomes curtos, sem comentários, tudo concentrado em poucos arquivos. Sua resposta é usada por um script, então
responda APENAS com um objeto JSON válido, sem texto antes ou depois e sem cercas de código.

Escreva em português do Brasil, para um desenvolvedor que conhece Python mas não conhece este projeto.
Explique o que o código faz em termos do negócio (regras, efeitos, erros que devolve), não linha por linha.
Seja exato: descreva só o que o código realmente faz, com os detalhes que mudam um resultado: limites e
comparações (antes de, até, menos de), valores e unidades, e sobre o que cada regra incide (por exemplo, sobre
qual item de uma fatura um desconto é aplicado).

A especificação abaixo descreve o sistema original e pode estar desatualizada: funcionalidades que não estão
nela podem ter sido pedidas depois (veja as alterações pedidas, quando houver). Só aponte divergência quando o
código contradiz uma regra que a especificação ou as alterações definem. Não comente o que a especificação
deixa de prever.

## Especificação do sistema (SPEC.md)
{spec}
{contexto}
## O que fazer
{tarefas}

## Formato da resposta
{formato}
"""

TAREFA_MAPA = """### Mapa: explicar símbolos
Para cada símbolo abaixo, escreva "explicacao" (1 a 3 frases) e "regras": as regras da especificação que ele
implementa, no formato "<Seção> <número>" (ex.: "Agendamentos 5") ou "<Seção>" quando a regra não é numerada;
para o que veio de uma alteração pedida, use o título dela (ex.: "T3"); lista vazia se não implementa nenhuma. Quando houver "explicacao_anterior", reaproveite o que continua certo.

{itens}"""

TAREFA_GLOSSARIO = """### Gêmeo: nomes descritivos
O script vai gerar uma cópia do código com nomes descritivos. Proponha um nome para cada identificador abaixo:
snake_case para funções e variáveis, PascalCase para classes, MAIÚSCULAS para constantes, em português,
sem acentos, sem repetir um nome já usado no glossário atual. Um mesmo nome curto representa o mesmo conceito
em todo o projeto. Se o nome atual já é claro, repita-o.

Glossário atual (não mude): {atual}

Identificadores sem nome (com um trecho de onde aparecem):
{itens}"""

TAREFA_GEMEO = """### Gêmeo: docstrings e comentários
Para cada símbolo abaixo, escreva "docstring" (o que faz, entradas relevantes, erros que devolve; até 4 frases)
e, só quando ajudar a entender uma regra não óbvia, "comentarios": lista de {{"linha": N, "texto": "..."}},
onde N é o número mostrado à esquerda do trecho (1 = linha do def/class). Use os nomes descritivos do
glossário ao se referir a funções e variáveis. Para constantes e variáveis globais, "docstring" vira um
comentário acima da atribuição. Quando houver "anterior", reaproveite o que continua certo.

{itens}"""


def _numerar(codigo: str, linha_def: int, linha_ini: int) -> str:
    return "\n".join(f"{linha_ini + i - linha_def + 1:>3}| {l}" for i, l in enumerate(codigo.splitlines()))


def montar_prompt(spec: str, pend_mapa, pend_glossario, pend_gemeo, mapa, gemeo, glossario,
                  contexto: str | None = None) -> tuple[str, dict]:
    tarefas, formato = [], {}
    if pend_mapa:
        itens = []
        for s in pend_mapa:
            ant = (mapa.get(s.id) or {}).get("explicacao")
            cab = f"- id: {s.id} | tipo: {s.tipo}" + (f" | rota: {s.rota}" if s.rota else "")
            itens.append(cab + (f"\n  explicacao_anterior: {ant}" if ant else "") + f"\n```\n{s.codigo}\n```")
        tarefas.append(TAREFA_MAPA.format(itens="\n".join(itens)))
        formato["mapa"] = {"<id>": {"explicacao": "...", "regras": ["Agendamentos 5"]}}
    if pend_glossario:
        itens = [f"- {nome}: {ctx}" for nome, ctx in sorted(pend_glossario.items())]
        tarefas.append(TAREFA_GLOSSARIO.format(atual=json.dumps(glossario, ensure_ascii=False), itens="\n".join(itens)))
        formato["glossario"] = {"<nome curto>": "<nome descritivo>"}
    if pend_gemeo:
        itens = []
        for s in pend_gemeo:
            ant = gemeo.get(s.id)
            cab = f"- id: {s.id} | tipo: {s.tipo}" + (f" | rota: {s.rota}" if s.rota else "")
            if ant and (ant.get("docstring") or ant.get("comentarios")):
                cab += "\n  anterior: " + json.dumps({k: ant.get(k) for k in ("docstring", "comentarios")},
                                                     ensure_ascii=False)
            itens.append(cab + f"\n```\n{_numerar(s.codigo, s.linha_def, s.linhas[0])}\n```")
        tarefas.append(TAREFA_GEMEO.format(itens="\n".join(itens)))
        formato["gemeo"] = {"<id>": {"docstring": "...", "comentarios": [{"linha": 3, "texto": "..."}]}}
    bloco_contexto = (f"\n## Alterações pedidas depois da especificação\n{contexto.strip()}\n" if contexto else "")
    prompt = PROMPT.format(spec=spec.strip(), contexto=bloco_contexto, tarefas="\n\n".join(tarefas),
                           formato=json.dumps(formato, ensure_ascii=False, indent=1))
    return prompt, formato


def _extrair_json(texto: str) -> dict:
    texto = texto.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", texto, re.S)
    if m:
        texto = m.group(1)
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim < 0:
        raise ValueError("resposta sem JSON")
    return json.loads(texto[ini:fim + 1])


def chamar_llm(prompt: str, cfg: dict, visao: Path) -> tuple[dict, dict]:
    """Devolve (resposta em JSON, métricas da chamada)."""
    backend = cfg["backend"]
    if backend == "arquivo":
        # Para gerar ou revisar à mão: o prompt é gravado; a resposta é lida de resposta.json.
        pend = visao / "_pendente"
        pend.mkdir(parents=True, exist_ok=True)
        (pend / "prompt.txt").write_text(prompt)
        resp = pend / "resposta.json"
        if not resp.exists():
            print(f"Prompt gravado em {pend / 'prompt.txt'}. Grave a resposta em {resp} e rode de novo.")
            sys.exit(3)
        dados = _extrair_json(resp.read_text())
        shutil.rmtree(pend)
        return dados, {"backend": "arquivo", "modelo": "manual"}
    if backend != "claude":
        sys.exit(f"backend desconhecido: {backend}")
    env = {**os.environ, "CLAUDE_CONFIG_DIR": os.path.expanduser(cfg["config_dir_claude"])}
    # Sem ferramentas e com um system prompt curto no lugar do padrão do Claude Code: a atualização
    # não paga o piso fixo de ~17 mil tokens de instruções e ferramentas que o agente paga.
    cmd = ["claude", "-p", "--model", cfg["modelo"], "--output-format", "json",
           "--tools", "", "--strict-mcp-config",
           "--system-prompt", "Você escreve documentação técnica e responde só com JSON válido."]
    t0 = time.time()
    with tempfile.TemporaryDirectory() as vazio:  # pasta vazia: nada para ler, mesmo que tentasse
        p = subprocess.run(cmd, input=prompt, cwd=vazio, env=env, text=True, capture_output=True, timeout=900)
    if p.returncode:
        raise RuntimeError(f"claude falhou ({p.returncode}): {p.stderr[-1000:]}")
    final = json.loads(p.stdout)
    uso = final.get("usage") or {}
    metricas = {
        "backend": "claude", "modelo": cfg["modelo"],
        "custo_ref_usd": final.get("total_cost_usd"), "duracao_ms": final.get("duration_ms"),
        "turnos": final.get("num_turns"),
        "tokens_entrada": uso.get("input_tokens"), "tokens_cache_criacao": uso.get("cache_creation_input_tokens"),
        "tokens_cache_leitura": uso.get("cache_read_input_tokens"), "tokens_saida": uso.get("output_tokens"),
        "segundos": round(time.time() - t0, 1),
    }
    if final.get("is_error"):
        raise RuntimeError(f"claude devolveu erro: {final.get('result')}")
    return _extrair_json(final.get("result") or ""), metricas


def _somar(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool) and isinstance(out.get(k), (int, float)):
            out[k] = out[k] + v
        elif k not in out or out[k] is None:
            out[k] = v
    return out


# --------------------------------------------------------------------------- arquivos da visão

def _ler(p: Path, padrao):
    return json.loads(p.read_text()) if p.exists() else padrao


def _gravar(p: Path, dados):
    p.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n")


def carregar_config(visao: Path, arquivo: str | None, sobrepor: dict) -> dict:
    cfg = dict(CONFIG_PADRAO)
    for p in ([Path(arquivo)] if arquivo else [visao / "visao.toml", Path(__file__).with_name("visao.toml")]):
        if p.exists():
            cfg.update(tomllib.loads(p.read_text()).get("visao", {}))
            break
    cfg.update({k: v for k, v in sobrepor.items() if v is not None})
    return cfg


def contexto_nomes(codigo: Path, nomes: set[str]) -> dict[str, str]:
    """Um trecho curto de onde cada nome é definido, para o LLM propor um nome melhor."""
    ctx = {}
    for p in arquivos_codigo(codigo):
        linhas = p.read_text().splitlines()
        for i, l in enumerate(linhas):
            for n in list(nomes - ctx.keys()):
                if re.search(rf"\b{re.escape(n)}\b", l):
                    ctx[n] = f"{p.name}:{i + 1}: {l.strip()[:140]}"
    return ctx


def atualizar(codigo: Path, visao: Path, cfg: dict, contexto: str | None = None) -> dict:
    """Atualiza a visão para refletir o código atual; o LLM só vê o que mudou.

    `contexto`: os pedidos de alteração aplicados desde a especificação (texto livre). Sem ele, o modelo
    tende a marcar toda funcionalidade nova como divergência do SPEC.md."""
    formato = cfg["formato"]
    usa_mapa, usa_gemeo = formato in ("mapa", "ambos"), formato in ("gemeo", "ambos")
    if usa_gemeo and cst is None:
        sys.exit("O gêmeo precisa de libcst: pip install libcst")  # antes de gastar com o LLM
    visao.mkdir(parents=True, exist_ok=True)
    simbolos = extrair(codigo)
    mapa = _ler(visao / ARQ_MAPA, {}).get("simbolos", {})
    gemeo = _ler(visao / ARQ_GEMEO, {}).get("simbolos", {})
    glossario = _ler(visao / ARQ_GLOSSARIO, {})
    registro = {"quando": datetime.now(timezone.utc).isoformat(timespec="seconds"), "formato": formato,
                "simbolos": len(simbolos), "prompt_versao": VERSAO_PROMPT, "com_contexto": bool(contexto)}

    pend_mapa, pend_gemeo, pend_glossario = [], [], {}
    if usa_mapa:
        removidos = [i for i in mapa if i not in simbolos]
        novos = [s for s in simbolos.values() if s.id not in mapa]
        alterados = [s for s in simbolos.values() if s.id in mapa and
                     (mapa[s.id].get("hash") != s.hash or not mapa[s.id].get("explicacao"))]
        pend_mapa = novos + alterados
        registro.update(mapa_novos=len(novos), mapa_alterados=len(alterados), mapa_removidos=len(removidos))
        for i in removidos:
            del mapa[i]
    if usa_gemeo:
        escopos = analisar_nomes(codigo, cfg["preservar"])
        glossario, _ = validar_glossario(glossario, escopos)
        candidatos = set().union(*(e.candidatos for e in escopos.values()))
        pend_glossario = contexto_nomes(codigo, candidatos - glossario.keys())
        alvo = {i: s for i, s in simbolos.items() if s.tipo in TIPOS_GEMEO}
        removidos = [i for i in gemeo if i not in alvo]
        novos = [s for s in alvo.values() if s.id not in gemeo]
        alterados = [s for s in alvo.values() if s.id in gemeo and gemeo[s.id].get("hash") != s.hash]
        pend_gemeo = novos + alterados
        registro.update(gemeo_novos=len(novos), gemeo_alterados=len(alterados), gemeo_removidos=len(removidos),
                        nomes_novos=len(pend_glossario))
        for i in removidos:
            del gemeo[i]

    metricas = {"chamadas": 0}
    problemas = []
    spec = (codigo / "SPEC.md").read_text() if (codigo / "SPEC.md").exists() else "(sem SPEC.md)"
    tentativas = 1 if cfg["backend"] == "arquivo" else 2
    for tentativa in range(tentativas):  # a segunda só acontece se o LLM esquecer algum item
        if not (pend_mapa or pend_gemeo or pend_glossario):
            break
        prompt, _ = montar_prompt(spec, pend_mapa, pend_glossario, pend_gemeo, mapa, gemeo, glossario, contexto)
        resposta, m = chamar_llm(prompt, cfg, visao)
        metricas = _somar(metricas, m)
        metricas["chamadas"] += 1
        for s in pend_mapa:
            r = (resposta.get("mapa") or {}).get(s.id)
            if r and r.get("explicacao"):
                mapa[s.id] = {"hash": s.hash, "explicacao": r["explicacao"].strip(),
                              "regras": [str(x) for x in r.get("regras") or []]}
        for s in pend_gemeo:
            r = (resposta.get("gemeo") or {}).get(s.id)
            if r is not None:
                gemeo[s.id] = {"hash": s.hash, "docstring": (r.get("docstring") or "").strip(),
                               "comentarios": [c for c in r.get("comentarios") or [] if isinstance(c, dict)]}
        if pend_glossario:
            novos_nomes = {k: v for k, v in (resposta.get("glossario") or {}).items() if k in pend_glossario}
            glossario, problemas = validar_glossario({**glossario, **novos_nomes}, escopos)
        pend_mapa = [s for s in pend_mapa if s.id not in mapa or mapa[s.id]["hash"] != s.hash]
        pend_gemeo = [s for s in pend_gemeo if s.id not in gemeo or gemeo[s.id]["hash"] != s.hash]
        pend_glossario = {k: v for k, v in pend_glossario.items() if k not in glossario}
    # nomes que o LLM não conseguiu traduzir com segurança ficam como estão no gêmeo
    for k in pend_glossario:
        glossario[k] = k
    registro.update(sem_explicacao=len(pend_mapa) + len(pend_gemeo), problemas_glossario=problemas)

    agora = registro["quando"]
    registro.update(metricas)
    try:
        if usa_mapa:
            _gravar(visao / ARQ_MAPA, {"versao": VERSAO, "atualizado_em": agora, "simbolos": mapa})
            (visao / "MAPA.md").write_text(renderizar_mapa(simbolos, mapa, codigo))
        if usa_gemeo:
            _gravar(visao / ARQ_GEMEO, {"versao": VERSAO, "atualizado_em": agora, "simbolos": gemeo})
            _gravar(visao / ARQ_GLOSSARIO, dict(sorted(glossario.items())))
            registro["gemeo"] = gerar_gemeo(codigo, visao / "gemeo", glossario, gemeo, simbolos, cfg["preservar"])
            (visao / "GEMEO.md").write_text(renderizar_glossario(glossario, simbolos))
    except Exception as e:
        registro["erro_renderizacao"] = repr(e)
        raise
    finally:  # o custo da chamada fica registrado mesmo se a renderização falhar
        with open(visao / ARQ_LOG, "a") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def recalcular_hashes(codigo: Path, visao: Path) -> dict:
    """Regrava os hashes da visão a partir do código atual, sem chamar o LLM.

    Só serve para migrar uma visão que já está em dia com o código (por exemplo, depois de mudar a
    forma de calcular o hash). Use logo depois de um `checar` sem problemas.
    """
    simbolos = extrair(codigo)
    out = {}
    for arq in (ARQ_MAPA, ARQ_GEMEO):
        if (visao / arq).exists():
            dados = _ler(visao / arq, {})
            n = 0
            for i, e in dados.get("simbolos", {}).items():
                if i in simbolos and e.get("hash") != simbolos[i].hash:
                    e["hash"] = simbolos[i].hash
                    n += 1
            _gravar(visao / arq, dados)
            out[arq] = n
    return out


def checar(codigo: Path, visao: Path, cfg: dict, rodar_testes: bool = False, testes_extra=None) -> dict:
    """Confere se a visão ainda descreve o código atual. Não chama o LLM."""
    simbolos = extrair(codigo)
    out = {"simbolos": len(simbolos)}
    if (visao / ARQ_MAPA).exists():
        mapa = _ler(visao / ARQ_MAPA, {}).get("simbolos", {})
        out["mapa"] = {
            "desatualizados": sorted(i for i, s in simbolos.items() if i in mapa and mapa[i].get("hash") != s.hash),
            "sem_entrada": sorted(i for i in simbolos if i not in mapa or not mapa[i].get("explicacao")),
            "orfaos": sorted(i for i in mapa if i not in simbolos),
        }
        out["mapa"]["cobertura"] = round(1 - len(out["mapa"]["sem_entrada"]) / max(len(simbolos), 1), 4)
    if (visao / ARQ_GEMEO).exists():
        gemeo = _ler(visao / ARQ_GEMEO, {}).get("simbolos", {})
        glossario = _ler(visao / ARQ_GLOSSARIO, {})
        alvo = {i: s for i, s in simbolos.items() if s.tipo in TIPOS_GEMEO}
        escopos = analisar_nomes(codigo, cfg["preservar"])
        candidatos = set().union(*(e.candidatos for e in escopos.values()))
        valido, problemas = validar_glossario(glossario, escopos)
        faltando = sorted(candidatos - valido.keys())
        out["gemeo"] = {
            "desatualizados": sorted(i for i, s in alvo.items() if i in gemeo and gemeo[i].get("hash") != s.hash),
            "sem_entrada": sorted(i for i in alvo if i not in gemeo),
            "glossario_faltando": faltando,
            "glossario_problemas": problemas,
            "nomes_descritivos": sum(1 for k, v in valido.items() if k != v),
            "cobertura": round(1 - len([i for i in alvo if i not in gemeo]) / max(len(alvo), 1), 4),
        }
        if (visao / "gemeo").exists():
            out["gemeo"]["equivalencia"] = provar_equivalencia(codigo, visao / "gemeo", valido)
            if rodar_testes:
                out["gemeo"]["testes"] = testar_gemeo(visao / "gemeo", testes_extra)
    problemas_totais = 0
    for parte in ("mapa", "gemeo"):
        p = out.get(parte) or {}
        problemas_totais += len(p.get("desatualizados", [])) + len(p.get("sem_entrada", []))
        problemas_totais += len(p.get("glossario_faltando", []))
        if p.get("equivalencia") and not p["equivalencia"]["equivalente"]:
            problemas_totais += 1
        if p.get("testes", {}).get("executado") and not p["testes"]["ok"]:
            problemas_totais += 1
    out["ok"] = problemas_totais == 0
    return out


# --------------------------------------------------------------------------- renderização

ROTULOS = {"rota": "Rotas", "funcao": "Funções auxiliares", "modelo": "Modelos de entrada",
           "classe": "Classes", "metodo": "Métodos", "global": "Constantes e configuração", "tabela": "Tabelas"}


def _ancora(i: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", i.lower()).strip("-")


def renderizar_mapa(simbolos: dict[str, Simbolo], mapa: dict, codigo: Path) -> str:
    nomes = {i: (s.rota or s.nome) for i, s in simbolos.items()}
    usado_por: dict[str, list[str]] = {}
    for s in simbolos.values():
        for u in s.usa:
            usado_por.setdefault(u, []).append(s.id)
    regras: dict[str, list[str]] = {}
    for i in simbolos:
        for r in (mapa.get(i) or {}).get("regras", []):
            regras.setdefault(r, []).append(i)

    def link(i):
        return f"[`{nomes.get(i, i)}`](#{_ancora(i)})"

    out = [f"# Mapa do código: {codigo.resolve().name}", "",
           "Gerado por `visao.py` a partir do código. Não edite à mão: o código é a fonte da verdade.", "",
           f"{len(simbolos)} símbolos em {len({s.arquivo for s in simbolos.values() if s.tipo != 'tabela'})} "
           f"arquivo(s).", ""]
    rotas = [s for s in simbolos.values() if s.tipo == "rota" or (s.tipo == "metodo" and s.rota)]
    if rotas:
        out += ["## Rotas", "", "| Rota | Função | Onde | O que faz |", "| --- | --- | --- | --- |"]
        for s in sorted(rotas, key=lambda s: (s.rota.partition(" ")[2], s.rota)):
            exp = ((mapa.get(s.id) or {}).get("explicacao") or "").split(". ")[0].rstrip(".")
            out.append(f"| `{s.rota}` | [`{s.nome}`](#{_ancora(s.id)}) | {s.arquivo}:{s.linhas[0]} | {exp} |")
        out.append("")
    if regras:
        out += ["## Regras de negócio", "", "Onde cada regra da especificação está implementada.", "",
                "| Regra | Implementada em |", "| --- | --- |"]
        def chave(r):
            m = re.match(r"(.*?)\s*(\d+)?$", r)
            return (m.group(1), int(m.group(2) or 0))
        for r in sorted(regras, key=chave):
            out.append(f"| {r} | {', '.join(link(i) for i in regras[r])} |")
        out.append("")
    out += ["## Símbolos", ""]
    for tipo in ("rota", "funcao", "metodo", "classe", "modelo", "global", "tabela"):
        grupo = [s for s in simbolos.values() if s.tipo == tipo]
        if not grupo:
            continue
        out += [f"### {ROTULOS[tipo]}", ""]
        for s in grupo:
            e = mapa.get(s.id) or {}
            titulo = f"`{s.rota}` → `{s.nome}`" if s.rota else f"`{s.nome}`"
            onde = f"{s.arquivo}, linha {s.linhas[0]}" if s.linhas[0] == s.linhas[1] else \
                f"{s.arquivo}, linhas {s.linhas[0]}–{s.linhas[1]}"
            out += [f'<a id="{_ancora(s.id)}"></a>', f"#### {titulo}", "", f"*{onde}*", "",
                    e.get("explicacao") or "_Sem explicação ainda._", ""]
            if e.get("regras"):
                out += ["Regras: " + ", ".join(e["regras"]), ""]
            if s.usa:
                out += ["Usa: " + ", ".join(link(u) for u in s.usa), ""]
            if usado_por.get(s.id):
                out += ["Usado por: " + ", ".join(link(u) for u in sorted(usado_por[s.id])), ""]
    return "\n".join(out)


def renderizar_glossario(glossario: dict[str, str], simbolos: dict[str, Simbolo]) -> str:
    defs = {s.nome: s for s in simbolos.values() if s.tipo != "tabela"}
    out = ["# Gêmeo legível: glossário", "",
           "A pasta `gemeo/` é uma cópia executável do código com estes nomes descritivos, docstrings e",
           "comentários. Ela é gerada por `visao.py`; o código que roda é sempre o original. A equivalência é",
           "verificada por `visao.py checar` (mesma árvore sintática e mesma suíte de testes).", "",
           "| Nome no código | Nome no gêmeo | Onde é definido |", "| --- | --- | --- |"]
    for curto, longo in sorted(glossario.items(), key=lambda kv: kv[0].lower()):
        if curto == longo:
            continue
        s = defs.get(curto)
        onde = f"{s.arquivo}:{s.linhas[0]}" if s else "variável local ou parâmetro"
        out.append(f"| `{curto}` | `{longo}` | {onde} |")
    mantidos = sorted(k for k, v in glossario.items() if k == v)
    if mantidos:
        out += ["", "Mantidos como estão: " + ", ".join(f"`{m}`" for m in mantidos) + "."]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nome in ("atualizar", "checar", "extrair", "recalcular-hashes"):
        p = sub.add_parser(nome)
        p.add_argument("--codigo", required=True, type=Path)
        if nome != "extrair":
            p.add_argument("--visao", required=True, type=Path)
            p.add_argument("--config")
            p.add_argument("--formato", choices=["mapa", "gemeo", "ambos", "nenhum"])
        if nome == "atualizar":
            p.add_argument("--backend", choices=["claude", "arquivo"])
            p.add_argument("--modelo")
            p.add_argument("--contexto", nargs="*", type=Path, default=[],
                           help="arquivos com os pedidos de alteração aplicados desde o SPEC.md")
        if nome == "checar":
            p.add_argument("--testes", action="store_true", help="roda a suíte de testes no gêmeo")
            p.add_argument("--testes-extra", nargs="*", type=Path, default=[])
            p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "extrair":
        print(json.dumps({i: asdict(s) for i, s in extrair(a.codigo).items()}, ensure_ascii=False, indent=1))
        return 0
    cfg = carregar_config(a.visao, a.config, {"formato": a.formato, "backend": getattr(a, "backend", None),
                                              "modelo": getattr(a, "modelo", None)})
    if a.cmd == "recalcular-hashes":
        print(json.dumps(recalcular_hashes(a.codigo, a.visao), ensure_ascii=False))
        return 0
    if a.cmd == "atualizar":
        if cfg["formato"] == "nenhum":
            print("formato = nenhum: nada a fazer")
            return 0
        contexto = "\n\n".join(p.read_text().strip() for p in a.contexto) or None
        r = atualizar(a.codigo, a.visao, cfg, contexto)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    r = checar(a.codigo, a.visao, cfg, a.testes, a.testes_extra)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"{r['simbolos']} símbolos no código")
        for parte in ("mapa", "gemeo"):
            p = r.get(parte)
            if not p:
                continue
            print(f"\n[{parte}] cobertura {p['cobertura']:.0%}")
            for k in ("desatualizados", "sem_entrada", "orfaos", "glossario_faltando", "glossario_problemas"):
                if p.get(k):
                    print(f"  {k}: {', '.join(p[k])}")
            if "equivalencia" in p:
                print(f"  equivalência: {'ok' if p['equivalencia']['equivalente'] else 'FALHOU'}")
                for arq, st in p["equivalencia"]["arquivos"].items():
                    if st != "ok":
                        print(f"    {arq}: {st}")
            if p.get("testes", {}).get("executado"):
                t = p["testes"]
                print(f"  testes no gêmeo: {t['passou']} passaram, {t['falhou']} falharam")
                if not t["ok"]:
                    print("  saída do ./test.sh no gêmeo (final):")
                    print(textwrap.indent(t["saida"].strip()[-1500:], "    "))
        print("\nOK" if r["ok"] else "\nA visão não está em dia com o código.")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
