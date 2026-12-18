---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 04_action_registry
  - 05_cli_models_e_formatter
allowed_wiring_files:
  - src/py_sdd_toolkit/cli/__init__.py
fast_track: false
---

# Task 06: Roteador CLI Dual (`CliRouter`) e Composition Root (`main.py`)

## 1. Objetivo
Implementar `CliRouter` (`cli/router.py`) para o despacho dual `sdd` (humano + flag global `--json`) e `sdd_agent` (JSON em `--input`/`stdin`/`{}`, consulta de JSON Schema por ação e execução estritamente não-bloqueante), além do composition root `main.py` expondo os entrypoints `main` (`sdd`) e `main_agent` (`sdd_agent`) declarados em `pyproject.toml`.

## 2. Dependências Prévias
- `04_action_registry` (fornece `ActionRegistry`, `ActionDescriptor` e `SharedContext` com `action_registry`).
- `05_cli_models_e_formatter` (fornece `CliMode`, `CliCommandBinding`, `SCHEMA_VERSION`, `STATUS_TO_EXIT_CODE` e `cli/formatter.py`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:19-21` — `[project.scripts]` já declara `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `src/py_sdd_toolkit/app/registry/actions.py` — `ActionRegistry` (`get`, `input_schema`, `validate_input`) (Task 04).
- `src/py_sdd_toolkit/app/registry/skills.py` — `SkillRegistry` (Task 01).
- `src/py_sdd_toolkit/app/context.py` — `AppConfig`, `SharedContext` (Tasks 03–04).
- `src/py_sdd_toolkit/cli/models.py` e `src/py_sdd_toolkit/cli/formatter.py` — modelos e formatação dual (Task 05).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/cli/router.py` — `CliRouter` com:
    - `dispatch_agent(argv, stdin=..., stdout=..., stderr=...) -> int`: suporta `schema <action>` e `<action> --schema` (retornando envelope JSON com `data: {"action": ..., "json_schema": ...}`), lê JSON via `--input`, `stdin` não-TTY não vazio ou `{}`, valida via `ActionRegistry.validate_input`, executa o orquestrador via `orchestrator_factory(context)` e emite exclusivamente JSON válido no `stdout` (sem jamais invocar `input()`).
    - `dispatch_human(argv, stdout=..., stderr=...) -> int`: suporta flag global `--json` (antes ou depois do subcomando), delega parse de flags ao `CliCommandBinding` da ação (ou fallback sem argumentos), valida o payload contra o mesmo `InputDTO` no `ActionRegistry` e formata a saída conforme modo humano ou `--json`.
  - `src/py_sdd_toolkit/main.py` — composition root expondo `main(argv: Sequence[str] | None = None) -> int` e `main_agent(argv: Sequence[str] | None = None) -> int`, instanciando `SharedContext`, `ActionRegistry`, `SkillRegistry` e `CliRouter` por invocação (sem estado global mutável) e capturando qualquer erro inesperado de bootstrap com `exit_code = 3`, envelope JSON válido em modo JSON/agente e rastreamento apenas em `stderr`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/cli/__init__.py` — reexportar `CliRouter`.

## 5. Critérios Objetivos de Conclusão
1. `sdd_agent schema <action>` e `sdd_agent <action> --schema` retornam `exit_code = 0` e envelope JSON com `status == "ok"` e `data == {"action": <action>, "json_schema": <schema>}`.
2. `dispatch_agent` lê payload de `--input`, de `stdin` não-TTY ou assume `{}` quando omitido, valida via `ActionRegistry.validate_input`, executa o orquestrador e emite exclusivamente um único objeto JSON válido em `stdout`.
3. Erros de ação inexistente ou JSON/schema inválido em `dispatch_agent` retornam `exit_code = 1` (`BLOCKED`, `INVALID_ARGUMENT`) com envelope JSON válido em `stdout` e nunca bloqueiam em prompts interativos.
4. `dispatch_human` suporta `--json` antes ou depois do subcomando produzindo o mesmo envelope JSON canônico, e em modo humano usa `CliCommandBinding` validando o payload contra o mesmo `InputDTO` da ação.
5. `main()` e `main_agent()` não mantêm estado global mutável entre chamadas e convertem erros inesperados de bootstrap em `exit_code = 3` (JSON válido em `stdout` no modo agente/JSON; traceback apenas em `stderr`).
6. Cobertura de 5 a 10 testes unitários em `tests/cli/` e `tests/test_main.py` com `ruff` e `mypy --strict` limpos.
