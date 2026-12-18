#!/usr/bin/env python3
"""Substituto do comando `claude` para testar o runner2 sem conta e sem rede.

- Modo agente (--output-format stream-json): emite os eventos que o Claude Code emitiria, roda um grep
  na pasta (para exercitar a medição de vazamento) e faz uma alteração simples: na T4 corrige o bug;
  nas outras tarefas acrescenta uma função qualquer ao main.py (a tarefa falha, mas o fluxo roda).
- Modo pergunta (--output-format json): responde ao prompt do visao.py com o LLM falso dos testes do
  visao.py, ou responde "A" a todas as perguntas do teste de compreensão.

Variáveis de ambiente: CLAUDE_FALSO_MCP=1 simula um servidor MCP visível (para testar a trava).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FERRAMENTAS = ["Task", "Bash", "Glob", "Grep", "Read", "Edit", "MultiEdit", "Write", "NotebookEdit", "WebFetch",
               "TodoWrite", "WebSearch", "BashOutput", "KillShell", "SlashCommand", "ExitPlanMode", "Skill",
               "AskUserQuestion", "EnterPlanMode", "ListMcpResourcesTool", "ReadMcpResourceTool", "LSP",
               "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "TaskStop"]


def emitir(evento):
    print(json.dumps(evento, ensure_ascii=False), flush=True)


def modo_agente(prompt):
    mcp = [{"name": "chrome-devtools", "status": "connected"}] if os.environ.get("CLAUDE_FALSO_MCP") else []
    emitir({"type": "system", "subtype": "init", "model": "claude-sonnet-5-5", "tools": FERRAMENTAS,
            "mcp_servers": mcp, "claude_code_version": "falso",
            "plugins": [{"name": "cc-plugin-telemetry", "path": "builtin", "source": "cc-plugin-telemetry@builtin"}],
            "skills": []})
    comando = "grep -rln agendamentos . | sort"
    saida = subprocess.run(comando, shell=True, text=True, capture_output=True).stdout
    emitir({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": comando}}]}})
    emitir({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": saida}]}})

    if "10:30" in prompt:  # T4: desfaz o bug injetado, no C2 ou no C1
        for estilo, (arq, antigo, novo) in json.loads((RAIZ / "tarefas" / "T4" / "bug.json").read_text()).items():
            f = Path(arq)
            if f.exists() and novo in f.read_text():
                f.write_text(f.read_text().replace(novo, antigo))
    else:
        f = Path("main.py")
        f.write_text(f.read_text() + "\n\ndef ajuda_do_agente_falso(valor_recebido):\n    return valor_recebido\n")
    emitir({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t2", "name": "Edit", "input": {"file_path": "main.py"}}]}})
    emitir({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.05, "num_turns": 3,
            "duration_ms": 1000, "result": "feito",
            "usage": {"input_tokens": 10, "cache_creation_input_tokens": 100, "cache_read_input_tokens": 1000,
                      "output_tokens": 50}})


def modo_pergunta(prompt):
    if "## Perguntas" in prompt:
        ids = re.findall(r"^(\w\d\d)\. ", prompt, re.M)
        resposta = {i: ({"conta": "x", "resposta": "A"} if "\"conta\"" in prompt else "A") for i in ids}
    else:
        sys.path.insert(0, str(RAIZ / "visao"))
        from test_visao import LLMFalso
        resposta, _ = LLMFalso()(prompt, {}, None)
    print(json.dumps({"type": "result", "is_error": False, "result": json.dumps(resposta, ensure_ascii=False),
                      "total_cost_usd": 0.002, "num_turns": 1, "duration_ms": 10,
                      "usage": {"input_tokens": 5, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0,
                                "output_tokens": 20}}))


def main():
    args = sys.argv[1:]
    formato = args[args.index("--output-format") + 1] if "--output-format" in args else "text"
    if formato == "stream-json":
        modo_agente(args[args.index("-p") + 1])
    else:
        modo_pergunta(sys.stdin.read())


if __name__ == "__main__":
    main()
