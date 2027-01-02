---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files:
  - .agents/hooks/block_git_writes.py
---

# Task 02: Bloqueio de Git sem `.claude/`

## 1. Objetivo
O hook do Antigravity lê as regras de `.claude/settings.json` e quebra em projeto que não usa o Claude Code. A lista passa a ficar em `.agents/hooks/git_deny_rules.json`, ao lado dele (seção 4.5 da [SPEC.md](../../SPEC.md)).

Unidade do tipo 6: é um script de `.agents/`, fora de `src/`, e não cabe em nenhuma camada.

## 2. Código relacionado
- `.agents/hooks/block_git_writes.py:9`: `SETTINGS`, o caminho que sai.
- `.agents/hooks/block_git_writes.py:1`: o marcador `# sdd-task:`, que iria para o projeto da pessoa.
- `.claude/settings.json:3`: as 8 regras de hoje.

## 3. Arquivos
```text
.agents/hooks/
├── git_deny_rules.json      # [C] lista JSON de textos, no formato de permissions.deny
└── block_git_writes.py      # [A] lê a lista ao lado dele; sai o marcador
tests/resources/
└── test_git_deny_rules.py   # [C] roda o script como processo, em tmp_path
```
`.claude/settings.json` não muda: a lista repete as regras dele, e um teste confere isso.

## 4. Snippets

**A lista.** Só textos, sem `permissions` em volta, porque a ação vai acrescentá-los a um `settings.json` que já pode ter outras regras.

```json
[
  "Bash(git commit *)",
  "Bash(git push *)",
  "Bash(git checkout *)",
  "Bash(git switch *)",
  "Bash(git reset *)",
  "Bash(git merge *)",
  "Bash(git rebase *)",
  "Bash(gh pr create *)"
]
```

**Leitura das regras.** É o único trecho do script que muda. `utf-8-sig` aceita o arquivo com BOM, que a ação considera igual ao original e não regrava. Se a lista faltar, o script falha com traceback, como hoje.

```python
# .agents/hooks/block_git_writes.py
RULES = Path(__file__).with_name("git_deny_rules.json")


def denied_prefixes() -> list[list[str]]:
    """Converte "Bash(git push *)" em ["git", "push"]."""
    rules = json.loads(RULES.read_text(encoding="utf-8-sig"))
    return [rule.removeprefix("Bash(").removesuffix(" *)").split() for rule in rules]
```

Este trecho ainda não foi executado.

Para detalhar: como o teste chama o script (copia os dois arquivos para `tmp_path/.agents/hooks/` e passa o JSON do Antigravity em `stdin`).

## 5. Critérios de conclusão
- [ ] Em pasta sem `.claude/`, o script nega um comando de cada regra da lista, sozinho e dentro de um comando composto.
- [ ] Ele libera comando fora da lista, como `git status` e `ls`.
- [ ] Ele funciona com a lista em UTF-8 com BOM.
- [ ] Toda regra da lista está em `permissions.deny` do `.claude/settings.json` deste repositório, que pode ter outras.
- [ ] `block_git_writes.py` não cita `.claude/settings.json` nem tem `# sdd-task:`.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
