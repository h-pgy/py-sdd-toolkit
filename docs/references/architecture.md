# Arquitetura do Projeto: py-sdd-toolkit

Este documento define as regras arquiteturais obrigatorias do repositorio `py-sdd-toolkit` (Ports & Adapters + camada `app/`), servindo como referencia viva para `sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review` e `sdd-refactor`.

---

## 1. Estrutura de Diretorios

```text
py-sdd-toolkit/
├── pyproject.toml
├── AGENTS.md
├── CLAUDE.md -> AGENTS.md
├── docs/references/
│   ├── architecture.md
│   └── testing.md
├── specs/                          # Dogfooding SDD (<epico>/<NN_nome_spec>/)
├── src/py_sdd_toolkit/
│   ├── __init__.py                 # __version__
│   ├── main.py                     # Entrypoints minimos (sdd e sdd_agent)
│   ├── cli/                        # Driving Adapter (parse de args e formatacao dual)
│   │   ├── router.py
│   │   ├── formatter.py            # Texto humano vs JSON ACI canonico
│   │   └── commands/               # setup_cmds, workflow_cmds, artifact_cmds, quality_cmds
│   ├── app/                        # Camada de Aplicacao (composicao e orquestracao)
│   │   ├── container.py            # Injecao de adapters de integrations/ nas ports
│   │   └── orchestrators/
│   │       ├── base.py             # BaseCommandOrchestrator (required_states)
│   │       └── ...                 # Orquestradores por fluxo/comando
│   ├── services/
│   │   ├── domain/                 # Submodulos granulares 100% autocontidos e isolados
│   │   │   ├── state_machine/
│   │   │   ├── scaffold/
│   │   │   ├── gate/
│   │   │   ├── lifecycle/
│   │   │   ├── status/
│   │   │   ├── quality/
│   │   │   └── doctor/
│   │   ├── integrations/           # Driven Adapters (git, runner, storage, environment, context_loader)
│   │   └── utils/                  # Utilitarios transversais puros (frontmatter, markdown_panel, hashing, backpressure)
│   └── resources/                  # Templates e SKILL.md empacotados (Fase 2)
└── tests/                          # Espelha exatamente src/py_sdd_toolkit/
```

---

## 2. Camadas e Direcao de Dependencias

| Camada | Responsabilidade | Pode Importar | Proibido Importar |
|---|---|---|---|
| `cli/` | Parse de argumentos, chamada aos orchestrators de `app/` e formatacao de saida (humano ou JSON ACI). | `app/` | `services/domain/`, `services/integrations/` |
| `app/` | Composicao (`container.py`), injecao de adapters nas portas e orquestracao entre submodulos (`orchestrators/`). | `services/domain/`, `services/integrations/`, `services/utils/` | `cli/` |
| `services/domain/<grupo>/<operacao>/` | Regras de negocio puras em submodulos granulares autocontidos. | `services/utils/`, stdlib/tipos puros | Outros submodulos de `services/domain/`, `services/integrations/`, `app/`, `cli/` |
| `services/integrations/` | Driven adapters para Git, filesystem, templates empacotados, subprocessos e ambiente. | `services/utils/`, bibliotecas externas | `services/domain/`, `app/`, `cli/` |
| `services/utils/` | Funcoes transversais puras (YAML frontmatter, painel Markdown, SHA-256, backpressure). | stdlib, libs utilitarias (`pyyaml`) | `services/integrations/`, `services/domain/`, `app/`, `cli/` |

---

## 3. Submodulos Granulares de Dominio e Contrato Callable (`__call__`)

Cada operacao de negocio em `services/domain/<grupo>/<operacao>/` e uma ilha autocontida com:
- `__init__.py`: define `__all__` expondo exclusivamente a classe callable, `InputDTO`, `OutputDTO` e excecoes publicas do submodulo.
- `exceptions.py`: excecoes especificas da operacao.
- `models.py`: DTOs tipados de entrada e saida (ex.: `@dataclass(frozen=True)`) e entidades locais.
- `ports.py`: contratos de dependencia via `typing.Protocol` (quando houver I/O externo).
- `service.py`: **uma unica classe principal** de servico.

Regras do `service.py`:
- `__init__` recebe exclusivamente dependencias injetadas via portas (`ports.py`) e parametros puros com valores padrao.
- Execucao exclusivamente via `__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output`.
- Metodos auxiliares internos devem ser privados (`_helper`); e proibido expor outros metodos publicos alem de `__call__`.

---

## 4. Fachadas em Dois Niveis (`__init__.py` + `__all__`)

1. **Nivel 1 (Submodulo granular):** `services/domain/<grupo>/<operacao>/__init__.py` declara `__all__` com `[Service, InputDTO, OutputDTO, ...Exceptions]`.
2. **Nivel 2 (Agrupador de dominio):** `services/domain/<grupo>/__init__.py` atua como fachada curada com seu proprio `__all__`, selecionando o que fica visivel para `app/`.
   - **Submodulos puros (sem portas externas):** o agrupador pode exportar tanto a classe (`ValidarIntegridadeHashes`) quanto uma instancia pronta em `snake_case` (`validar_integridade_hashes = ValidarIntegridadeHashes()`).
   - **Submodulos com portas externas:** o agrupador exporta apenas classe, DTOs e excecoes; o `app/container.py` instancia com os adapters reais e expoe em `snake_case` para os orchestrators.
3. **Importacao limpa:** e estritamente proibido usar `import *` ou executar I/O, comandos Git ou subprocessos no import ou dentro de `__init__`.

---

## 5. Maquina de Estados, Orquestrador Base e Contrato ACI

- **Sem `state.json`:** o estado (`SpecState` + `TaskState`) e derivado em tempo de execucao a partir do `BranchContext` ancorado na branch Git ativa.
- **Politica declarativa de entrada:** todo orquestrador herda de `BaseCommandOrchestrator` (`app/orchestrators/base.py`) e declara `required_states`:
  - Comandos utilitarios usam `required_states = (NeutralState(),)` (operam mesmo sob estado corrompido para diagnostico).
  - Comandos de dominio usam estados concretos derivados de `AbstractState`.
- **Pipeline em duas fases:**
  1. `validate_invariants`: detecta contradicoes impossiveis entre artefatos/YAML ou ciclos em `depends_on` -> `CorruptedWorkflowStateError` (exit code `2`).
  2. `assert_command_state`: valida `required_states` do comando -> `InvalidWorkflowStateError` (exit code `1`).
- **Contrato JSON ACI (`sdd_agent` / `sdd --json`):** stdout exclusivamente JSON com envelope fixo de 8 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `data`, `error`, `next_action`) e exit codes `0=ok`, `1=blocked`, `2=corrupted`, `3=error`.

---

## 6. Isolamento Fisico por Task e Rastreabilidade (`# sdd-task:`)

- **1 task = arquivos `.py` novos:** em `task_type: task`, toda nova logica nasce em arquivos `.py` novos (status `A` no Git).
- **Excecoes controladas:**
  - `task_type: bugfix` e `task_type: refactor` podem editar arquivos `.py` existentes.
  - Arquivos de composicao/roteamento (`__init__.py` de agrupadores, `app/container.py`, `cli/router.py`) listados explicitamente em `allowed_wiring_files` no frontmatter da `TASK.md`.
- **Marcador de rastreabilidade:** toda `class` ou `def` nova criada em uma task deve conter imediatamente acima da assinatura (ou dos decoradores):
  ```python
  # sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md
  ```
