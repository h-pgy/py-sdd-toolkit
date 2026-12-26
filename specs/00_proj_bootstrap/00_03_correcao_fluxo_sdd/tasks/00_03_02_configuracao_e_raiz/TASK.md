---
status: approved
task_type: chore
spec_version: 2
depends_on:
  - 00_03_01_fluxo_e_estado
allowed_existing_files:
  - pyproject.toml
  - AGENTS.md
---

# Task 02: Configuração e Arquivos da Raiz

## 1. Objetivo
Ajustar o que vale para toda sessão: linter, bloqueio de Git e de PR no Claude Code e no Antigravity, e `AGENTS.md`.

**Unidade:** outra unidade coesa (exceção justificada). São ajustes pequenos de raiz, que não rendem uma task cada. O hook tem lógica, mas a task continua `chore`, também por exceção: ele é configuração do agente, `tests/` está fora do escopo da spec e o critério 4 o testa por comando.

## 2. Dependências Prévias
- `00_03_01_fluxo_e_estado`: o `AGENTS.md` passa a dizer que cada skill define a leitura da etapa, o que só é verdade depois dela.

## 3. Código Existente Relacionado
- `pyproject.toml:44`: `[tool.ruff.lint]`.
- `AGENTS.md:18,21-31`: regra de Git e tabela de referências.

## 4. Escopo de Criação/Alteração da Task

```text
pyproject.toml                                # [A] marcador # sdd-task: no ruff
.claude/settings.json                         # [C] lista de comandos negados; vale no Claude Code
AGENTS.md                                     # [A] linha de Git e seção 3
.agents/
├── hooks.json                                # [C] liga o hook no Antigravity
└── hooks/block_git_writes.py                 # [C] nega o que está na lista do Claude Code
```

## 5. Contratos e Snippets

### 5.1 Ruff
O marcador passa de 100 colunas em 20 das 32 tasks. Esta configuração trata `sdd-task` como etiqueta de tarefa e libera só essas linhas. Testada: outra linha longa continua falhando com `E501`.

```toml
[tool.ruff.lint]
# acrescentar à seção existente
task-tags = ["TODO", "FIXME", "XXX", "sdd-task"]

[tool.ruff.lint.pycodestyle]
ignore-overlong-task-comments = true
```

### 5.2 Bloqueio de Git e de PR
Hoje a proibição é só texto, repetido em quatro arquivos. O bloqueio vale mesmo se o agente se distrair. Não é barreira de segurança (`git -C . push` passa), então a regra escrita continua.

Atenção: `deny` vence qualquer permissão. Com ele, nem a seu pedido o agente faz commit ou abre PR neste repositório.

**A lista**, em `.claude/settings.json`. O Claude Code a aplica direto. É a única: para mudar o bloqueio nas duas ferramentas, mude só aqui, sempre no formato `Bash(<comando> *)`.

```json
{
  "permissions": {
    "deny": [
      "Bash(git commit *)",
      "Bash(git push *)",
      "Bash(git checkout *)",
      "Bash(git switch *)",
      "Bash(git reset *)",
      "Bash(git merge *)",
      "Bash(git rebase *)",
      "Bash(gh pr create *)"
    ]
  }
}
```

**A ligação no Antigravity**, em `.agents/hooks.json`. Ele não lê o arquivo do Claude Code, mas roda este hook antes de cada comando de terminal, a partir da pasta `.agents/`.

```json
{
  "block-git-writes": {
    "PreToolUse": [
      {
        "matcher": "run_command",
        "hooks": [{ "command": "python3 hooks/block_git_writes.py", "timeout": 10 }]
      }
    ]
  }
}
```

**O hook**, em `.agents/hooks/block_git_writes.py`, completo. Lê a lista acima e nega o comando se alguma parte dele começar por um item. Nos outros casos responde `{}`, que mantém o pedido normal de confirmação. Se o script falhar (lista ausente, por exemplo), o Antigravity deixa o comando passar.

```python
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
```

### 5.3 `git diff` (C7), PR e notas históricas (C6)
O `AGENTS.md` reserva o "diff" ao usuário, enquanto `sdd-review` manda rodar `git diff`. Também manda validar contratos nas notas, o que a tabela de 5.4 corrige. As notas e a skill delas já foram limpas em 26/12/2026, a pedido do usuário, fora desta task. O trecho exato que sai (`-`) e o que entra (`+`):

```diff
@@ AGENTS.md:18
- `git reset` ou qualquer comando que altere histórico ou branch; diff, trocas de branch e commits são exclusivos do humano.
+ `git reset`, `gh pr create` ou qualquer comando que altere histórico ou branch; trocas de branch, commits e pull requests são exclusivos do humano.
```

### 5.4 `AGENTS.md`, seção 3 (C12)
A seção se chamava "sob demanda" e dizia "consulte obrigatoriamente". Passa a apontar para as skills, que são donas da leitura de cada etapa. Substitui do título `## 3. Referências Sob Demanda` até o fim do arquivo:

```markdown
## 3. Referências (`guidelines/`)

Cada skill `sdd-*` diz o que é leitura obrigatória na etapa dela. Fora do fluxo, leia o documento da linha antes de mexer no assunto:

| Documento | Leia antes de |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Desenhar, implementar ou revisar código deste projeto. |
| [guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md](guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md) e [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md) | Criar, mudar ou revisar código Python (dizem qual guia abrir). |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Escrever, alterar ou mover testes. |
| [guidelines/project/testing.md](guidelines/project/testing.md) | Idem, para o que é próprio deste repositório (sandboxes Git, contratos ACI, exit codes). |
| Skill `bootstrap-notes-reference` *(temporária)* | Conferir a origem de uma decisão de `F01`–`F25`, como histórico. |
```

## 6. Critérios Objetivos de Conclusão

1. O ruff aceita o marcador longo e recusa outro comentário longo. O primeiro comando passa; o segundo falha com `E501`:
   ```bash
   printf '# sdd-task: specs/%0100d/TASK.md\n' 0 | uv run ruff check --stdin-filename exemplo.py -
   printf '# comentario comum %0100d\n' 0 | uv run ruff check --stdin-filename exemplo.py -
   ```
2. Em uma sessão nova do Claude Code, os pedidos de rodar `git commit --dry-run` e `gh pr create --help` são recusados pela configuração.
3. Em uma sessão nova do Antigravity, os mesmos dois pedidos são recusados pelo hook, e `git diff --stat` roda.
4. O hook nega os oito comandos da lista, sozinhos ou depois de `git status &&`, e libera o resto. O comando abaixo imprime 16 linhas com `deny` e depois três com `{}`:
   ```bash
   hook() { python3 -c 'import json, sys; print(json.dumps({"toolCall": {"args": {"CommandLine": sys.argv[1]}}}))' "$1" | python3 .agents/hooks/block_git_writes.py; }
   for c in "git "{commit,push,checkout,switch,reset,merge,rebase} "gh pr create"; do hook "$c"; hook "git status && $c -x"; done
   for c in "git status" "git diff" "gh pr list"; do hook "$c"; done
   ```
5. `uv run ruff check .agents/hooks` e `uv run mypy --strict .agents/hooks/block_git_writes.py` passam.
6. `AGENTS.md` não tem mais palavras do que hoje (338).
7. `git diff --stat -- src tests` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera configuração e documentação. O hook é um script de configuração do agente, fora de `src/`.
