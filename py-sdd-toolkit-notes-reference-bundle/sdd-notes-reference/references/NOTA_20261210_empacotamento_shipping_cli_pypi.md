# Empacotamento, Arquitetura Interna e Shipping do py-sdd-toolkit

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #pypi, #cli, #uvx, #empacotamento, #shipping, #ports-and-adapters, #progressive-disclosure, #agents-md

---

## Contexto e Motivacao

Distribuir o fluxo Spec-Driven Development (SDD v2) como um pacote Python publicado no PyPI (`py-sdd-toolkit`, entrypoint `sdd`) para evitar clonagem manual de repositorios, unificar o motor deterministico que antes residia em um script monolitico (`sdd_tool.py`) e aplicar ao proprio toolkit a mesma arquitetura modular e o mesmo mecanismo de Progressive Disclosure exigidos dos projetos alvo.

## Conteudo / Decisao / Regras

### 1. Decisao Arquitetural de Distribuicao

- Pacote PyPI: `py-sdd-toolkit`, expondo o comando de terminal `sdd`.
- Execucao zero-install via `uvx --from py-sdd-toolkit sdd ...` ou instalacao global via `uv tool install py-sdd-toolkit`, mantendo o ambiente da aplicacao alvo limpo.
- Skills puramente declarativas nos projetos alvo: `.agents/skills/` (ou `.claude/skills/`) passa a conter apenas os 10 arquivos `SKILL.md`, sem scripts `.py` soltos nem duplicacao de templates. Toda a logica deterministica e os templates canonicos residem dentro do pacote `py-sdd-toolkit`.
- Publicacao automatizada no PyPI via GitHub Actions com Trusted Publishing (OIDC) a cada tag de versao.

### 2. Interface de Comandos da CLI (sdd)

Comandos de ergonomia para o desenvolvedor humano:
- `sdd init [--target agents|claude|all] [--stack python|generic]`:
  - `--target agents` (padrao): materializa `.agents/skills/` (com os 10 `SKILL.md`), `AGENTS.md` na raiz (se ausente), `docs/references/architecture.md` (se ausente), pasta `specs/` e entrada `.sdd/` no `.gitignore`.
  - `--target claude`: materializa `.claude/skills/`, `CLAUDE.md` na raiz e `docs/references/architecture.md`.
  - `--target all`: materializa `.agents/skills/` e `AGENTS.md` como arquivos reais e cria symlinks relativos em `.claude/skills` e `CLAUDE.md` apontando para eles, evitando duplicacao e dessincronizacao de regras.
- `sdd update [--target agents|claude|all] [--dry-run]`: atualiza de forma cirurgica apenas os arquivos `SKILL.md` dentro de `sdd-*`, preservando `AGENTS.md`, `CLAUDE.md`, `docs/references/` e outras skills locais do repositorio.
- `sdd doctor`: verifica repositorio Git valido, branch atual diferente de `main`, configuracao `SDD_TEST_CMD` / `SDD_CHECK_CMD` no `AGENTS.md` (ou `CLAUDE.md`), disponibilidade dos executaveis de teste/linter e compatibilidade entre versao da CLI e skills instaladas.
- `sdd new-epic <epico>`: cria a branch Git com o nome exato `<epico>` e inicializa `specs/<epico>/`.
- `sdd list`: exibe resumo consolidado de todos os epicos, specs (`spec_version` e status) e progresso das tasks do repositorio.

Comandos e recursos para agentes de IA (ACI):
- Flag global `--json` nos comandos de leitura, diagnostico e validacao (`status`, `next`, `list`, `gate`, `diff`, `doctor`) para consumo estruturado sem parsing heuristico de texto.
- `sdd next [<spec_dir>]`: retorna diretamente a proxima skill a ser acionada e o caminho alvo.
- Governanca e ciclo de vida: `sdd status`, `sdd gate`, `sdd init-spec`, `sdd init-task`, `sdd bump-spec`, `sdd approve`, `sdd mark-implemented`, `sdd sync`, `sdd test`, `sdd check` e `sdd diff`.

### 3. Progressive Disclosure nos Resources e no Proprio Toolkit

Para evitar "casa de ferreiro, espeto de pau", tanto os `resources/` distribuidos pelo pacote quanto o proprio repositorio `py-sdd-toolkit` adotam a pasta `docs/references/` para documentos de referencia sob demanda:
- `AGENTS.md` (e `CLAUDE.md`) permanece enxuto (abaixo de 60 a 120 linhas) e contem a tabela de Progressive Disclosure com gatilhos explicitos apontando para `docs/references/architecture.md` (e opcionalmente `docs/references/testing.md` e `docs/references/design-system.md`).
- `docs/references/architecture.md` concentra todas as regras arquiteturais do projeto (camadas, direcao de dependencias, isolamento de modulos, contratos de DTOs e excecoes).
- As skills `sdd-planning`, `sdd-breakdown`, `sdd-implementation` e `sdd-refactor` consultam obrigatoriamente `docs/references/architecture.md` sempre que especificarem, fatiarem ou criarem/alterarem modulos.
- No repositorio `py-sdd-toolkit`, o proprio `docs/references/architecture.md` documenta as regras da arquitetura hexagonal (Ports & Adapters) do toolkit, servindo de guia vivo durante o dogfooding.

### 4. Arquitetura Interna do py-sdd-toolkit (Ports & Adapters + Camada App)

Organizacao modular inspirada em Ports & Adapters com subdominios autocontidos e camada de orquestracao:

```text
py-sdd-toolkit/
├── pyproject.toml
├── AGENTS.md
├── CLAUDE.md -> AGENTS.md
├── README.md
├── docs/
│   └── references/
│       ├── architecture.md               # Referencia arquitetural do proprio toolkit
│       └── testing.md                    # Convencoes de testes e fixtures do toolkit
├── specs/                                # Dogfooding: o proprio toolkit desenvolvido via SDD
├── src/
│   └── py_sdd_toolkit/
│       ├── __init__.py                   # Versao do pacote (__version__)
│       ├── main.py                       # Entrypoint minimo (chama cli.router.run)
│       ├── cli/                          # Driving Adapter (parse de args e formatacao)
│       │   ├── router.py
│       │   ├── formatter.py              # Saida dual: texto humano vs --json
│       │   └── commands/
│       │       ├── setup_cmds.py         # init, update, doctor, new-epic
│       │       ├── workflow_cmds.py      # status, next, list, gate
│       │       ├── artifact_cmds.py      # init-spec, init-task, approve, mark-implemented, bump-spec, sync
│       │       └── quality_cmds.py       # test, check, diff
│       ├── app/                          # Camada de Aplicacao (composicao e orquestracao entre dominios)
│       │   ├── container.py              # Instancia adapters de integrations/ e injeta nas ports
│       │   └── orchestrators/
│       │       ├── setup_orchestrator.py       # Orquestra scaffold + doctor
│       │       ├── workflow_orchestrator.py    # Orquestra gate + state_machine + lifecycle + quality + status
│       │       └── inspection_orchestrator.py  # Orquestra status + state_machine + quality
│       ├── services/
│       │   ├── domain/                   # Submodulos 100% autocontidos e isolados entre si
│       │   │   ├── state_machine/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py     # Excecoes proprias do subdominio
│       │   │   │   ├── models.py         # Entidades e DTOs de input/output do subdominio
│       │   │   │   └── service.py        # Regras puras de transicao de estado
│       │   │   ├── scaffold/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py
│       │   │   │   ├── models.py         # InitInput/Output, UpdateInput/Output, NewEpicInput/Output
│       │   │   │   ├── ports.py          # ResourceLoaderPort, FileSystemPort, GitPort
│       │   │   │   └── service.py
│       │   │   ├── gate/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py
│       │   │   │   ├── models.py         # GateInput, GateOutput, CheckResult
│       │   │   │   ├── ports.py          # ArtifactStorePort, GitPort, ConfigPort
│       │   │   │   └── service.py
│       │   │   ├── lifecycle/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py
│       │   │   │   ├── models.py         # InitSpecInput/Output, InitTaskInput/Output, ApproveInput/Output, etc.
│       │   │   │   ├── ports.py          # ArtifactStorePort, GitPort, TemplatePort
│       │   │   │   └── service.py
│       │   │   ├── status/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py
│       │   │   │   ├── models.py         # StatusInput/Output, NextStepInput/Output, ListInput/Output
│       │   │   │   ├── ports.py          # ArtifactStorePort, GitPort
│       │   │   │   └── service.py
│       │   │   ├── quality/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── exceptions.py
│       │   │   │   ├── models.py         # TestInput/Output, CheckInput/Output, DiffInput/Output
│       │   │   │   ├── ports.py          # CommandRunnerPort, GitPort, ConfigPort
│       │   │   │   └── service.py
│       │   │   └── doctor/
│       │   │       ├── __init__.py
│       │   │       ├── exceptions.py
│       │   │       ├── models.py         # DoctorInput, DoctorOutput, DiagnosticItem
│       │   │       ├── ports.py          # GitPort, ConfigPort, EnvironmentPort
│       │   │       └── service.py
│       │   ├── integrations/             # Driven Adapters (Git, runner, disco, resources, ambiente)
│       │   │   ├── git/
│       │   │   │   ├── __init__.py
│       │   │   │   └── adapter.py
│       │   │   ├── runner/
│       │   │   │   ├── __init__.py
│       │   │   │   └── adapter.py
│       │   │   ├── storage/
│       │   │   │   ├── __init__.py
│       │   │   │   └── adapter.py
│       │   │   └── environment/
│       │   │       ├── __init__.py
│       │   │       └── adapter.py
│       │   └── utils/                    # Funcoes e utilitarios transversais compartilhados
│       │       ├── frontmatter.py
│       │       ├── markdown_panel.py
│       │       ├── hashing.py
│       │       └── backpressure.py
│       └── resources/                    # Artefatos materializados pelo `sdd init` nos projetos alvo
│           ├── AGENTS.md.template
│           ├── CLAUDE.md.template
│           ├── references/
│           │   └── architecture.md.template
│           ├── templates/                # IDEACAO, MOCK, CODIGO_RELACIONADO, SPEC, TASK, TESTS, REVIEW
│           └── skills/                   # Apenas os 10 SKILL.md declarativos
│               ├── sdd-workflow/SKILL.md
│               ├── sdd-ideation/SKILL.md
│               ├── sdd-ui-mock/SKILL.md
│               ├── sdd-planning/SKILL.md
│               ├── sdd-code-discovery/SKILL.md
│               ├── sdd-breakdown/SKILL.md
│               ├── sdd-tdd/SKILL.md
│               ├── sdd-implementation/SKILL.md
│               ├── sdd-review/SKILL.md
│               └── sdd-refactor/SKILL.md
└── tests/                                # Espelha exatamente src/py_sdd_toolkit/
    ├── cli/
    ├── app/
    └── services/
        ├── domain/
        │   ├── state_machine/
        │   ├── scaffold/
        │   ├── gate/
        │   ├── lifecycle/
        │   ├── status/
        │   ├── quality/
        │   └── doctor/
        ├── integrations/
        └── utils/
```

### 5. Regras de Fronteira entre Camadas (Direcao de Dependencias)

- `services/utils/`: livre para utilizar bibliotecas externas de apoio transversal (ex.: `pyyaml`, `pandas`, etc.) alem da biblioteca padrao. Proibido importar `integrations/`, `domain/`, `app/` ou `cli/`.
- `services/integrations/`: livre para utilizar bibliotecas externas que simplifiquem os adapters (ex.: `requests`, `httpx`, SDKs, drivers). Proibido importar `domain/`, `app/` ou `cli/`.
- `services/domain/<subdominio>/`: cada subdominio e uma ilha autocontida com seus proprios `exceptions.py`, `models.py` (DTOs de input e output + entidades locais), `ports.py` (`typing.Protocol`) e `service.py`. Pode importar `services/utils/` e bibliotecas de dados/tipos, mas e estritamente proibido importar outro subdominio de `services/domain/` ou adapters concretos de `services/integrations/`.
- `app/`: instancia os adapters de `services/integrations/`, injeta nas ports dos subdominios de `services/domain/` e orquestra fluxos que envolvem multiplos subdominios (podendo tambem acionar `utils/` ou `integrations/` quando necessario). Proibido importar `cli/`.
- `cli/`: faz apenas o parse dos argumentos de linha de comando, aciona os orchestrators de `app/` e formata os DTOs de output (texto humano ou `--json`). Proibido importar diretamente `services/domain/` ou `services/integrations/`.

### 6. Configuracao Base do pyproject.toml

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "py-sdd-toolkit"
version = "0.1.0"
description = "CLI portavel e motor deterministico para Spec-Driven Development (SDD v2) com agentes de IA."
readme = "README.md"
requires-python = ">=3.11"
license = { text = "AGPL-3.0-or-later" }
authors = [
    { name = "Henrique Pougy" }
]
dependencies = [
    "pyyaml>=6.0",
]

[project.scripts]
sdd = "py_sdd_toolkit.main:main"

[tool.hatch.build.targets.wheel]
packages = ["src/py_sdd_toolkit"]
```

## Referencias

- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`
- Orquestrador SDD: `NOTA_20261209_skill_sdd_workflow`
