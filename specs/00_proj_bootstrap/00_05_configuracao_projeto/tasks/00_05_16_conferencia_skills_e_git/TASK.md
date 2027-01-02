---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_08_insercao_em_json
  - 00_05_15_conferencia_agents_e_claude
allowed_existing_files:
  - src/py_sdd_toolkit/domain/project_setup/check_setup/service.py
  - tests/domain/project_setup/check_setup/conftest.py
---

# Task 16: Conferência de `.claude/skills` e das regras de Git

## 1. Objetivo
Completar a conferência com `.claude/skills`, `.claude/settings.json` e `.agents/hooks.json` (seções 4.1 e 4.2 da [SPEC.md](../../SPEC.md)). Os dois primeiros são da parte do Claude; o `hooks.json` entra sempre.

Unidade: `check_setup`, parte 4 de 4.

## 2. Código relacionado
- `src/py_sdd_toolkit/domain/project_setup/check_setup/bundle_file.py` (task 13): regra de texto, usada para skill de mesmo nome.
- `src/py_sdd_toolkit/utils/json_text.py` (task 08): `add_member` e `extend_array`.
- `.agents/hooks.json:2` e `.agents/hooks/git_deny_rules.json` (task 02): os originais.

## 3. Arquivos
```text
src/py_sdd_toolkit/domain/project_setup/check_setup/
├── claude_skills.py        # [C]
├── git_rules.py            # [C] settings.json e hooks.json
└── service.py              # [A] chama as duas regras; roteiro final
tests/domain/project_setup/check_setup/
├── conftest.py             # [A] hooks.json e git_deny_rules.json no bundle falso, se faltarem
├── test_claude_skills.py   # [C]
└── test_git_rules.py       # [C]
```

## 4. Snippets

**`.claude/skills`.** A primeira pergunta é se ele já leva à mesma pasta que `.agents/skills`, em qualquer direção. Se não leva, há quatro casos: caminho errado, falta, symlink para outro lugar e pasta real. Na pasta real, cada skill do bundle ganha um symlink, e as da pessoa nem são olhadas.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/claude_skills.py
class ClaudeSkillsCheck:
    def __call__(
        self, root: Path, skills: Mapping[str, Mapping[str, bytes]]
    ) -> tuple[SetupItem, ...]:
        if self._files.same_place(root / CLAUDE_SKILLS, root / AGENTS_SKILLS):
            return (SetupItem.ok(CLAUDE_SKILLS),)
        conflict = self._check_path(root, CLAUDE_SKILLS, expected="directory")
        if conflict is not None:
            return (conflict,)
        if self._files.inspect(root / CLAUDE_SKILLS) == "missing":
            return (self._link(root, CLAUDE_SKILLS, AGENTS_SKILLS),)
        if self._files.is_symlink(root / CLAUDE_SKILLS):
            detail = "É um symlink para outra pasta."
            return (SetupItem.conflict(CLAUDE_SKILLS, SetupRule.UNEXPECTED_PATH, detail),)
        return tuple(
            item for name, files in skills.items() for item in self._check_skill(root, name, files)
        )

    def _check_skill(
        self, root: Path, name: str, files: Mapping[str, bytes]
    ) -> tuple[SetupItem, ...]:
        """Pasta real: um symlink por skill. A de mesmo nome segue a regra de texto."""
        here, original = f"{CLAUDE_SKILLS}/{name}", f"{AGENTS_SKILLS}/{name}"
        if self._files.same_place(root / here, root / original):
            return (SetupItem.ok(here),)
        conflict = self._check_path(root, here, expected="directory")
        if conflict is not None:
            return (conflict,)
        if self._files.inspect(root / here) == "missing":
            return (self._link(root, here, original),)
        return tuple(
            self._check_file(root, f"{here}/{path}", content) for path, content in files.items()
        )

    def _link(self, root: Path, path: str, destination: str) -> SetupItem:
        """Relativo à pasta real: `.claude` pode ser um symlink."""
        folder = self._files.resolve((root / path).parent)
        target = os.path.relpath(self._files.resolve(root) / destination, folder)
        return SetupItem.missing(path, "O symlink não existe.", CreateLink(target=target))
```

`_link` calcula o destino a partir da pasta real do symlink. No caso comum, dá `../.agents/skills`. Se `.claude` for ele mesmo um symlink para outra pasta do projeto, um destino fixo apontaria para o lugar errado.

**`settings.json`.** Regra nossa que a pessoa liberou é conflito: no Claude Code, `deny` venceria, e a ação desfaria em silêncio uma escolha dela. Senão, entram só as regras que faltam, no fim de `permissions.deny`.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/git_rules.py
class GitRulesCheck:
    def _check_settings(self, root: Path) -> SetupItem:
        new = json.dumps({"permissions": {"deny": self._deny}}, ensure_ascii=False, indent=2)
        source = self._read(root, SETTINGS, missing=f"{new}\n".encode())
        if isinstance(source, SetupItem):
            return source
        try:
            lists = _read_permission_lists(source.text)
        except ValueError as exc:
            return SetupItem.conflict(SETTINGS, SetupRule.INVALID_JSON, str(exc))
        allowed = [rule for rule in self._deny if rule in (*lists["allow"], *lists["ask"])]
        if allowed:
            detail = f"Em allow ou ask: {', '.join(allowed)}."
            return SetupItem.conflict(SETTINGS, SetupRule.SETTINGS_JSON_GIT_RULE_ALLOWED, detail)
        missing = [rule for rule in self._deny if rule not in lists["deny"]]
        if not missing:
            return SetupItem.ok(SETTINGS)
        text = extend_array(source.text, ("permissions", "deny"), missing)
        reason = f"Regras de bloqueio de Git acrescentadas: {', '.join(missing)}."
        return _update(SETTINGS, source, text, reason, "SETTINGS_JSON_UPDATED")


def _read_permission_lists(text: str) -> dict[str, list[Any]]:
    permissions = _parse_object(text).get("permissions", {})
    if not isinstance(permissions, dict):
        raise ValueError("`permissions` não é um objeto.")
    lists = {name: permissions.get(name, []) for name in ("deny", "allow", "ask")}
    for name, rules in lists.items():
        if not isinstance(rules, list):
            raise ValueError(f"`permissions.{name}` não é uma lista.")
    return lists
```

**`hooks.json`.** A comparação é pelo conteúdo do JSON, então formatação diferente não é conflito.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/git_rules.py
class GitRulesCheck:
    def _check_hooks(self, root: Path) -> SetupItem:
        source = self._read(root, HOOKS, missing=self._hooks_original)
        if isinstance(source, SetupItem):
            return source
        ours = json.loads(self._hooks_original)[HOOK_KEY]
        try:
            data = _parse_object(source.text)
        except ValueError as exc:
            return SetupItem.conflict(HOOKS, SetupRule.INVALID_JSON, str(exc))
        if data.get(HOOK_KEY) == ours:
            return SetupItem.ok(HOOKS)
        if HOOK_KEY in data:
            return SetupItem.conflict(HOOKS, SetupRule.AGY_BLOCK_GIT_WRITES_DIFFERS, _HOOK_DIFFERS)
        text = add_member(source.text, HOOK_KEY, ours)
        return _update(HOOKS, source, text, f"Chave {HOOK_KEY} acrescentada.", "HOOKS_JSON_UPDATED")
```

**Roteiro final.** As skills de `.agents/` vêm antes dos symlinks que levam a elas, e o caso de uso escreve nessa ordem.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/service.py
class CheckSetup:
    def __call__(self, input_dto: CheckSetupInput) -> CheckSetupOutput:
        root = input_dto.project_root
        bundle_files = self._bundle.read_files()
        found = self._find_claude(root)
        uses_claude = input_dto.claude or bool(found)
        docs = self._check_agents_docs(root, uses_claude=uses_claude)
        skills = self._check_claude_skills(root, _group_skills(bundle_files)) if uses_claude else ()
        return CheckSetupOutput(
            items=(
                *self._check_bundle_files(root, bundle_files),
                self._check_architecture_doc(root),
                self._check_specs_folder(root),
                *self._check_git_rules(root, uses_claude=uses_claude),
                *docs.items,
                *skills,
            ),
            info=(*_describe_claude(found), *docs.info),
        )
```

Para detalhar: `_read()`, que confere o caminho e lê o texto; `_update()`, que monta a mudança com o aviso; e `_group_skills()`, que agrupa os arquivos do bundle por skill.

## 5. Critérios de conclusão
- [ ] `.claude/skills`: falta, symlink nas duas direções, pasta real, symlink para outro lugar e symlink quebrado dão o resultado de 4.2.
- [ ] Em pasta real, skill de mesmo nome igual é `ok`, diferente é conflito, incompleta recebe o que falta; skill só da pessoa não aparece.
- [ ] `settings.json`: falta, vazio (`{}`), sem `permissions`, sem `deny`, com parte das regras e com todas dão o resultado de 4.2. O aviso diz quais regras entraram.
- [ ] Regra nossa em `allow` ou `ask` dá `settings_json_git_rule_allowed`, com a lista delas.
- [ ] `hooks.json`: falta, sem a chave, igual e com a chave diferente, inclusive `null`, dão o resultado de 4.2.
- [ ] JSON inválido, arquivo vazio, raiz que não é objeto e campo com tipo inesperado dão `invalid_json`, com o motivo.
- [ ] O acréscimo nos dois JSON não muda nenhum outro byte, inclusive em UTF-16 e com `CRLF`.
- [ ] Sem a parte do Claude, só o `hooks.json` aparece.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
