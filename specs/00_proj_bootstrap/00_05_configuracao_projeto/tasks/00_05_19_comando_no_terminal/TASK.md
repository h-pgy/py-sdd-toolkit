---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_18_caso_de_uso
allowed_existing_files:
  - src/py_sdd_toolkit/cli/runner/factory.py
  - src/py_sdd_toolkit/cli/formatters/human.py
  - guidelines/project/architecture.md
  - tests/cli/formatters/test_formatters.py
---

# Task 19: Comando no terminal

## 1. Objetivo
Fazer o `sdd configure-project` ler `--path` e `--claude` e responder em texto legível, com os mesmos caminhos do `--json` (seção 4.1 da [SPEC.md](../../SPEC.md)). Hoje `data` sai como um JSON em uma linha, ilegível com dezenas de caminhos.

Unidade: uma borda em `cli/`.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/runner/factory.py:15`: `HUMAN_BINDINGS`, vazio.
- `src/py_sdd_toolkit/cli/parser/models.py:36`: `CliHumanCommandBinding`.
- `src/py_sdd_toolkit/cli/parser/defaults.py:11`: `reject_args`, modelo de erro de argumento.
- `src/py_sdd_toolkit/cli/formatters/human.py:36`: `_format_data`. Cabeçalho, avisos e próxima ação continuam os dele.

## 3. Arquivos
```text
src/py_sdd_toolkit/cli/
├── bindings/
│   ├── __init__.py             # [C] vazio
│   └── configure_project.py    # [C] leitura dos argumentos, texto de data e o binding
├── formatters/human.py         # [A] aceita quem formata data; o padrão continua o JSON em uma linha
└── runner/factory.py           # [A] registra o binding
guidelines/project/architecture.md   # [A] seção 3: a pasta bindings/; seção 5: onde fica o binding de uma ação
tests/cli/
├── bindings/test_configure_project.py   # [C]
└── formatters/test_formatters.py        # [A] teste novo: data com formatador próprio
```
`test_formatters.py` está travado na `00_04`: regrave o hash também lá.

## 4. Snippets

**Ler os argumentos.** Aceita `--path pasta` e `--path=pasta`. Argumento desconhecido ou repetido é recusado, com o uso do comando: `--pth loja` ignorado configuraria a pasta atual. `--json` não chega aqui, porque a CLI já o separou.

```python
# src/py_sdd_toolkit/cli/bindings/configure_project.py
def _parse_args(args: Sequence[str]) -> Mapping[str, Any]:
    payload: dict[str, Any] = {}
    tokens = iter(args)
    for token in tokens:
        flag, has_value, value = token.partition("=")
        if flag == "--path" and "path" not in payload:
            payload["path"] = value if has_value else _next_value(tokens)
        elif token == "--claude":
            payload["claude"] = True
        else:
            raise _invalid(f"Argumento inválido ou repetido: {token}.")
    return payload


def _next_value(tokens: Iterator[str]) -> str:
    value = next(tokens, None)
    if value is None or value.startswith("--"):
        raise _invalid("--path precisa do caminho da pasta.")
    return value
```

**Mostrar o resultado.** As decisões (`[INFO]`) vêm antes das listas, e grupo vazio não aparece.

```python
# src/py_sdd_toolkit/cli/bindings/configure_project.py
def _format_data(data: ConfigureProjectOutput) -> str:
    changed = [f"{file.path}: {file.reason}" for file in data.changed]
    return "\n".join(
        [
            f"Projeto: {data.project_root}",
            *(f"[INFO] {note.message}" for note in data.info),
            *_format_group("Criados", data.created),
            *_format_group("Alterados", changed),
            *_format_group("Já estavam certos", data.skipped),
        ]
    )


def _format_group(title: str, lines: Sequence[str]) -> list[str]:
    return [f"{title} ({len(lines)}):", *(f"  {line}" for line in lines)] if lines else []
```

**Ligação com o formatador.** `HumanResultFormatter` passa a receber, se a ação quiser, a função que mostra `data`. O resto do texto continua igual para todas as ações.

```python
# src/py_sdd_toolkit/cli/bindings/configure_project.py
CONFIGURE_PROJECT = CliHumanCommandBinding(
    action="configure-project",
    parse_args=_parse_args,
    render=HumanResultFormatter(data_formatter=_format_data),
)
```

```python
# src/py_sdd_toolkit/cli/formatters/human.py
class HumanResultFormatter:
    def __init__(
        self,
        *,
        next_action_formatter: NextActionFormatter | None = None,
        data_formatter: Callable[[Any], str] | None = None,   # None: JSON em uma linha
    ) -> None: ...
```

Exemplo de saída:

```text
[OK] configure-project
Projeto: /home/ana/loja
[INFO] Este projeto já usa o Claude Code (CLAUDE.md, .claude/). Os arquivos dele também são configurados.
Criados (2):
  .agents/skills/sdd-workflow/SKILL.md
  .agents/hooks.json
Alterados (1):
  AGENTS.md: Acrescentado: seção do SDD, SDD_TEST_CMD.
Já estavam certos (1):
  guidelines/py_sdd_toolkit/testing_standard.md
```

Para detalhar: `_invalid()`, que monta o erro com o uso, e a mudança em `factory.py`.

## 5. Critérios de conclusão
- [ ] `--path pasta`, `--path=pasta`, `--claude` e nenhum argumento viram a entrada certa, em qualquer ordem.
- [ ] `--path` sem valor, argumento desconhecido e argumento repetido respondem `INVALID_ARGUMENT`, com exit code `1` e o uso em `stderr`.
- [ ] O texto traz os mesmos caminhos do `--json`, um por linha, com a quantidade em cada título e o motivo dos alterados.
- [ ] Cada `info` sai como `[INFO] <mensagem>` antes das listas; avisos e próxima ação saem como nas outras ações.
- [ ] Ação sem formatador próprio continua respondendo como hoje.
- [ ] `sdd configure-project` e `sdd configure-project --json`, pela `main`, em `tmp_path`, respondem como em 4.1.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
