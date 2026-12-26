# sdd-task: specs/00_proj_bootstrap/00_03_correcao_fluxo_sdd/tasks/00_03_02_configuracao_e_raiz/TASK.md
"""Nega no Antigravity os mesmos comandos que .claude/settings.json nega no Claude Code."""

import json
import re
import sys
from pathlib import Path

SETTINGS = Path(__file__).parents[2] / ".claude" / "settings.json"


def denied_prefixes() -> list[list[str]]:
    """Converte "Bash(git push *)" em ["git", "push"]."""
    rules = json.loads(SETTINGS.read_text(encoding="utf-8"))["permissions"]["deny"]
    return [rule.removeprefix("Bash(").removesuffix(" *)").split() for rule in rules]


def is_denied(command: str) -> bool:
    """Olha cada parte de um comando composto, como em "git status && git push"."""
    parts = [part.split() for part in re.split(r"[;&|()\n]+", command)]
    return any(part[: len(prefix)] == prefix for part in parts for prefix in denied_prefixes())


command_line = json.load(sys.stdin)["toolCall"]["args"].get("CommandLine", "")
if is_denied(command_line):
    print(json.dumps({"decision": "deny", "reason": "Commit, branch e PR são do usuário."}))
else:
    print("{}")
