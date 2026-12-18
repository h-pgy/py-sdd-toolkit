---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 02_estado_abstrato_e_execution_result
allowed_wiring_files: []
fast_track: false
---

# Task 05: Modelos de Borda CLI (`cli/models.py`) e Formatador Dual (`cli/formatter.py`)

## 1. Objetivo
Implementar os contratos da camada de borda `cli/` responsáveis por desacoplar apresentação e protocolo de saída da camada `app/`: `CliMode`, `CliCommandBinding`, as constantes `SCHEMA_VERSION = "1.0"` e `STATUS_TO_EXIT_CODE`, o envelope JSON ACI canônico de 10 chaves, a formatação de `next_action` por modo (humano, agente e externo) e a renderização legível em modo humano.

## 2. Dependências Prévias
- `02_estado_abstrato_e_execution_result` (fornece `ResultProtocol`, `ExecutionResult`, `ResultStatus`, `NextAction`, `SkillDescriptor`, `StateSnapshot`, `WorkflowContext`, `ExecutionError`, `WarningItem`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/results/` — `ResultProtocol`, `ResultStatus`, `ActionActor`, `NextAction`, `ExecutionError`, `WarningItem`, `WorkflowContext` (Tasks 01–02).
- `src/py_sdd_toolkit/app/state/models.py` — `StateSnapshot` (Task 02).
- `docs/references/architecture_standard/README.md:69-75` — `cli/` importa apenas `app/` (nunca `services/`).
- `docs/references/testing.md:51-53` — testes de contrato de `cli/` validando mapeamento de exit codes e envelope JSON.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/cli/__init__.py` — fachada do pacote `cli` (`__all__`).
  - `src/py_sdd_toolkit/cli/models.py` — `CliMode(StrEnum)` (`HUMAN`, `AGENT`) e `CliCommandBinding` (dataclass imutável vinculando `action` a `parse_human_args` e `render_human` opcionais).
  - `src/py_sdd_toolkit/cli/formatter.py` — `SCHEMA_VERSION = "1.0"`, `STATUS_TO_EXIT_CODE = {OK: 0, BLOCKED: 1, CORRUPTED: 2, ERROR: 3}`, formatação de envelope JSON ACI de 10 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`), formatação de `next_action` conforme `CliMode` (`sdd ...`, `sdd_agent ... --input '...'`, ou literal quando `is_external=True`, com `skill` sendo `next_action.skill.name` ou `None`) e renderização humana (`format_human` delegando para `binding.render_human` ou usando saída padrão legível).

## 5. Critérios Objetivos de Conclusão
1. `STATUS_TO_EXIT_CODE` mapeia deterministicamente `OK -> 0`, `BLOCKED -> 1`, `CORRUPTED -> 2` e `ERROR -> 3`.
2. O envelope JSON emitido por `cli/formatter.py` possui exatamente as 10 chaves fixas de primeiro nível com `schema_version == "1.0"` e é sempre JSON válido parseável por `json.loads()`.
3. `next_action` no JSON adapta `command` conforme o modo (`sdd <action> ...` em humano, `sdd_agent <action> --input '...'` em agente, comando literal quando `is_external=True`) e serializa `skill` como `next_action.skill.name` ou `null`.
4. `format_human` utiliza `binding.render_human` quando definido e, caso contrário, renderiza de forma legível status, dados, warnings, erros/violações e próximo passo sugerido.
5. `cli/models.py` e `cli/formatter.py` consomem apenas `ResultProtocol` / contratos públicos de `app/` (sem importar `services/`).
6. Cobertura de 5 a 10 testes unitários em `tests/cli/` com `ruff` e `mypy --strict` limpos.
