# Arquitetura do Projeto: py-sdd-toolkit

Este documento especializa a arquitetura do repositório `py-sdd-toolkit`, adotando e estendendo integralmente [architecture_standard/README.md](architecture_standard/README.md) e [code_conventions/README.md](code_conventions/README.md) sem conflitar com suas fronteiras de dependência e invariantes.

---

## 1. Mapeamento Específico (`src/py_sdd_toolkit/`)

- **Interface (`main.py` + `cli/`):** única interface de entrada do projeto. `cli/router.py` roteia os entrypoints `sdd` (humano) e `sdd_agent` / `sdd --json` (agente), instancia o caso de uso via `Container(shared_context).build()` e formata a saída em `cli/formatter.py`.
- **Aplicação (`app/`):** define `BaseCommandOrchestrator` em `app/base.py` como classe base concreta dos orquestradores de comando.
- **Domínio (`services/domain/`):** capacidades coesas do ciclo SDD (`state_machine/`, `scaffold/`, `gate/`, `lifecycle/`, `status/`, `quality/`, `doctor/`).
- **Integrações (`services/integrations/`):** adapters para Git, filesystem, subprocessos, ambiente e carregamento de templates.
- **Utilitários (`services/utils/`):** parsing YAML/frontmatter, hashing SHA-256 e manipulação AST.
- **Ativos empacotados (`resources/`):** skills SDD, templates de artefatos (`SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`) e referências distribuídas pelo `sdd init`.
- **`allowed_wiring_files`:** `__init__.py` de agrupadores, `app/context.py` e `cli/router.py`.

---

## 2. Máquina de Estados, `BaseCommandOrchestrator` e Contrato ACI

- **Sem `state.json`:** o estado (`SpecState` + `TaskState`) é derivado em tempo de execução a partir do `BranchContext` ancorado na branch Git ativa.
- **Pré-condições em `BaseCommandOrchestrator`:** todo orquestrador concreto declara `required_states` com estados derivados de `AbstractState`. Comandos autorizados a rodar mesmo em estados corrompidos devem declarar explicitamente `required_states = (NeutralState(),)`.
- **Pipeline em duas fases:**
  1. `validate_invariants`: detecta contradições entre artefatos/YAML ou ciclos em `depends_on` -> `CorruptedWorkflowStateError` (exit code `2`).
  2. `assert_command_state`: valida `required_states` do comando -> `InvalidWorkflowStateError` (exit code `1`).
- **Contrato JSON ACI (`sdd_agent` / `sdd --json`):** stdout exclusivamente JSON com envelope fixo de 8 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `data`, `error`, `next_action`) e exit codes `0=ok`, `1=blocked`, `2=corrupted`, `3=error`.
