# Arquitetura do Projeto: py-sdd-toolkit

Este documento define a arquitetura específica do repositório `py-sdd-toolkit`, **adotando e estendendo integralmente** o padrão base definido em [architecture_standard/README.md](architecture_standard/README.md) (camada `app/` desacoplada de interface com orquestrador base, fronteiras por DTOs de entrada e saída, submódulos granulares `__call__`, fachadas em dois níveis e convenções em [code_conventions/README.md](code_conventions/README.md)).

Qualquer decisão aqui não pode conflitar com as fronteiras de dependência e invariantes de [architecture_standard/README.md](architecture_standard/README.md).

---

## 1. Organização Lógica dos Arquivos no `py-sdd-toolkit`

A organização do código em `src/py_sdd_toolkit/` (com testes espelhados em `tests/`) segue a lógica do motor de governança SDD:

- **Ponto de entrada e interface (`main.py` + `cli/`):** `cli/` é a única interface de entrada do projeto, responsável por rotear os entrypoints `sdd` (humano) e `sdd_agent` / `sdd --json` (agente) em `cli/router.py`, acionar os orquestradores de `app/` e formatar a saída via `cli/formatter.py`. Proibido importar `services/domain/` ou `services/integrations/`.
- **Camada de Aplicação (`app/`):** desacoplada da CLI e de bibliotecas de interface. `app/context.py` mantém o `SharedContext`, `app/base.py` define `BaseContainer` e `BaseCommandOrchestrator`, e `app/use_cases/<caso_de_uso>/` isola cada comando/fluxo com seu próprio `container.py` e `orchestrator.py`:
  - `container.py` (herda de `BaseContainer`, recebe `SharedContext` no `__init__`) atua exclusivamente como **factory do orquestrador** (`build() -> BaseCommandOrchestrator`), conectando adapters de `services/integrations/` às portas de `services/domain/`.
  - `orchestrator.py` (herda de `BaseCommandOrchestrator`) recebe as dependências prontas no `__init__` e **executa** o fluxo do caso de uso (`orchestrator(input_dto) -> output_dto`).
  - Em produção, `cli/router.py` monta o orquestrador via `Container(shared_context).build()` e o executa; nos testes unitários, o orquestrador é instanciado diretamente com *doubles*/*fakes*, sem depender do container.
- **Domínio (`services/domain/`):** agrupado por capacidades coesas do ciclo SDD (ex.: `state_machine/`, `scaffold/`, `gate/`, `lifecycle/`, `status/`, `quality/`, `doctor/`), onde cada operação é um submódulo granular autocontido (`__call__`) sem dependência horizontal entre irmãos.
- **Integrações (`services/integrations/`):** *driven adapters* para Git, filesystem, subprocessos, ambiente e carregamento de templates.
- **Utilitários (`services/utils/`):** funções puras transversais (ex.: parsing YAML/frontmatter, hashing SHA-256, manipulação AST).
- **Ativos empacotados (`resources/`):** skills SDD, templates de artefatos (`SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`) e referências distribuídas pelo `sdd init`.
- **Arquivos de wiring específicos (`allowed_wiring_files`):** neste repositório, restringem-se a `__init__.py` de agrupadores, `app/context.py` e `cli/router.py`. Cada novo caso de uso cria seus próprios `container.py` e `orchestrator.py` em `app/use_cases/<caso_de_uso>/` como arquivos novos.

---

## 2. Máquina de Estados, `BaseCommandOrchestrator` e Contrato ACI

- **Sem `state.json`:** o estado (`SpecState` + `TaskState`) é derivado em tempo de execução a partir do `BranchContext` ancorado na branch Git ativa.
- **Especialização do Orquestrador Base:** todo orquestrador concreto herda de `BaseCommandOrchestrator` (`app/base.py`) e declara `required_states` com os estados concretos derivados de `AbstractState` em que o comando pode executar. Comandos que podem rodar mesmo em estados corrompidos precisam declarar isso explicitamente definindo `required_states = (NeutralState(),)`.
- **Pipeline em duas fases:**
  1. `validate_invariants`: detecta contradições impossíveis entre artefatos/YAML ou ciclos em `depends_on` -> `CorruptedWorkflowStateError` (exit code `2`).
  2. `assert_command_state`: valida `required_states` do comando -> `InvalidWorkflowStateError` (exit code `1`).
- **Contrato JSON ACI (`sdd_agent` / `sdd --json`):** stdout exclusivamente JSON com envelope fixo de 8 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `data`, `error`, `next_action`) e exit codes `0=ok`, `1=blocked`, `2=corrupted`, `3=error`.
