---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_14_conferencia_da_secao_sdd
allowed_existing_files:
  - src/py_sdd_toolkit/domain/project_setup/check_setup/service.py
  - tests/domain/project_setup/check_setup/conftest.py
---

# Task 15: Conferência de `AGENTS.md` e `CLAUDE.md`

## 1. Objetivo
Decidir o que fazer com os dois arquivos juntos, nas situações da tabela 4.4 da [SPEC.md](../../SPEC.md), reconhecer o import e identificar se o projeto já usa o Claude Code (4.1).

Unidade: `check_setup`, parte 3 de 4.

## 2. Código relacionado
- `src/py_sdd_toolkit/domain/project_setup/check_setup/sdd_section.py` e `sdd_block.py` (task 14): conferem um arquivo.
- `src/py_sdd_toolkit/domain/project_setup/check_setup/path_check.py` (task 13).

## 3. Arquivos
```text
src/py_sdd_toolkit/domain/project_setup/check_setup/
├── agents_docs.py          # [C] os dois arquivos juntos e o import
└── service.py              # [A] chama a regra nova e identifica o Claude Code
tests/domain/project_setup/check_setup/
├── conftest.py             # [A] symlink entre arquivos no projeto falso, se faltar
├── test_agents_docs.py     # [C]
└── test_claude_usage.py    # [C]
```

## 4. Snippets

**Roteiro.** Cada `return` é uma ou mais linhas da tabela 4.4, na ordem em que precisam ser testadas. Arquivo ilegível ou caminho inesperado vem antes, porque sem ler os dois não dá para saber qual é a situação. Se um é symlink para o outro, o acréscimo entra uma vez só, e a escrita segue o symlink até o arquivo real.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/agents_docs.py
class AgentsDocsCheck:
    def __call__(self, root: Path, *, uses_claude: bool) -> DocsReading:
        agents = self._read(root, AGENTS)
        claude = self._read(root, CLAUDE) if uses_claude else None
        conflicts = tuple(found for found in (agents, claude) if isinstance(found, SetupItem))
        if isinstance(agents, SetupItem) or isinstance(claude, SetupItem):
            return DocsReading(items=conflicts)
        if claude is None:
            return self._check_agents_only(agents, uses_claude=uses_claude)
        if self._files.same_place(root / AGENTS, root / CLAUDE):
            block = self._check_block(AGENTS, claude, inherited={})
            return DocsReading(items=(block, SetupItem.ok(CLAUDE)))
        if _imports_agents_md(claude.text):
            return self._check_imported(agents, claude)
        return self._check_separate(agents, claude)

    def _check_agents_only(self, agents: DecodedText | None, *, uses_claude: bool) -> DocsReading:
        block = self._check_block(AGENTS, agents or _EMPTY, inherited={}, exists=agents is not None)
        if not uses_claude:
            return DocsReading(items=(block,))
        link = SetupItem.missing(CLAUDE, "O symlink não existe.", CreateLink(target=AGENTS))
        return DocsReading(items=(block, link))
```

**Com e sem o import.** Com ele, a seção fica só no `AGENTS.md`. A que já estiver no `CLAUDE.md` é conferida, mas nada é acrescentado lá. Sem ele, os dois recebem o que falta, cada um com os comandos que o outro já declara. Se só existe o `CLAUDE.md`, o `AGENTS.md` nasce do conteúdo dele.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/agents_docs.py
class AgentsDocsCheck:
    def _check_imported(self, agents: DecodedText | None, claude: DecodedText) -> DocsReading:
        """A seção fica só no AGENTS.md; a que já estiver no CLAUDE.md é só conferida."""
        in_claude = self._read_section(CLAUDE, claude.text)
        block = self._check_block(
            AGENTS, agents or _EMPTY, inherited=in_claude.commands, exists=agents is not None
        )
        return DocsReading(
            items=(block, in_claude.conflict or SetupItem.ok(CLAUDE)),
            info=(SetupInfo(code="CLAUDE_MD_IMPORTS_AGENTS_MD", message=_IMPORTED),),
        )

    def _check_separate(self, agents: DecodedText | None, claude: DecodedText) -> DocsReading:
        """Dois arquivos sem ligação: cada um recebe o que lhe falta, com o valor do outro."""
        in_claude = self._read_section(CLAUDE, claude.text).commands
        in_agents = self._read_section(AGENTS, agents.text).commands if agents else {}
        claude_item = self._check_block(CLAUDE, claude, inherited=in_agents)
        if agents is None and claude_item.status is SetupStatus.CONFLICT:
            return DocsReading(items=(claude_item,))  # a cópia repetiria o conflito
        agents_item = self._check_block(
            AGENTS, agents or claude, inherited=in_claude, exists=agents is not None
        )
        warning = SetupWarning(code="CLAUDE_MD_NOT_LINKED", message=_NOT_LINKED)
        warned = {"warnings": (*claude_item.warnings, warning)}
        return DocsReading(items=(agents_item, claude_item.model_copy(update=warned)))
```

**Reconhecer o import.** Primeiro apaga comentário HTML e código, e depois procura `@AGENTS.md`. O import só conta entre espaços, quebras de linha ou as pontas do texto. É de propósito: se a ação achasse um import que o Claude Code não lê, a seção ficaria só no `AGENTS.md` e ele trabalharia sem as regras. No erro contrário, a seção só fica repetida, com aviso.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/agents_docs.py
_IMPORT = re.compile(r"(?:^|\s)@(?:\./)?AGENTS\.md(?=\s|$)")
_IGNORED = re.compile(
    r"<!--.*?(?:-->|\Z)"  # comentário HTML
    r"|^ {0,3}(?P<fence>`{3,}|~{3,}).*?(?:^ {0,3}(?P=fence)[`~]*[ \t]*$|\Z)"  # bloco de código
    r"|(?<!`)(?P<ticks>`+)(?!`).+?(?<!`)(?P=ticks)(?!`)",  # código na linha
    re.DOTALL | re.MULTILINE,
)


def _imports_agents_md(text: str) -> bool:
    """Só vale seguido de espaço ou fim: na dúvida, a seção entra também no CLAUDE.md."""
    visible = _IGNORED.sub("x", text.replace("\r\n", "\n"))
    return _IMPORT.search(visible) is not None
```

**O projeto já usa o Claude Code?** Basta existir um dos dois, mesmo que seja um symlink quebrado. A flag não entra aqui: a parte do Claude vale com `input_dto.claude or bool(found)`.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/service.py
class CheckSetup:
    def _find_claude(self, root: Path) -> tuple[str, ...]:
        names = {"CLAUDE.md": "CLAUDE.md", ".claude": ".claude/"}
        return tuple(
            shown for name, shown in names.items() if self._files.inspect(root / name) != "missing"
        )
```

Para detalhar: `_read()`, que confere o caminho e lê o texto, e as mensagens de `CLAUDE_DETECTED`, `CLAUDE_MD_IMPORTS_AGENTS_MD` e `CLAUDE_MD_NOT_LINKED`.

## 5. Critérios de conclusão
- [ ] Cada linha da tabela 4.4 dá os itens e as mudanças descritos, nas duas direções do symlink.
- [ ] Sem a flag e sem sinal do Claude Code, só o `AGENTS.md` aparece, sem `info`.
- [ ] Só `CLAUDE.md` ou só `.claude/` ativa a parte do Claude e informa `CLAUDE_DETECTED`, dizendo o que foi achado. Com a flag em projeto sem nenhum dos dois, a info não sai.
- [ ] `@AGENTS.md` e `@./AGENTS.md` contam como import, no começo, no meio e no fim do texto, com `LF` e `CRLF`.
- [ ] Link comum, nome solto, `@docs/AGENTS.md`, código na linha, bloco de código (inclusive sem fim) e comentário HTML não contam.
- [ ] Com import, `CLAUDE_MD_NOT_LINKED` não sai, e seção alterada no `CLAUDE.md` é conflito.
- [ ] Com os arquivos separados, `CLAUDE_MD_NOT_LINKED` sai em toda execução, mesmo sem nada a mudar.
- [ ] Conflito nos dois arquivos aparece nos dois.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
Por essa regra, `@AGENTS.md.` e `(@AGENTS.md)` não contam como import, e a ação avisa que os arquivos estão separados. A `SPEC.md` diz "em qualquer ponto do texto". Entendo que isso fala da posição, e não da pontuação colada, mas confirme na revisão.
