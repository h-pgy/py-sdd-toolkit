---
spec: 00_proj_bootstrap/00_01_contratos_cli
updated_at: 2026-12-17
---

# Código Relacionado: Contratos Basilar de Aplicação (`app/`) e Borda CLI (`sdd` / `sdd_agent`)

## 1. Resumo da Varredura
- Áreas / diretórios inspecionados: `pyproject.toml`, `src/py_sdd_toolkit/`, `tests/`, `docs/references/architecture.md`, `docs/references/architecture_standard/`, `docs/references/code_conventions/`, `docs/references/testing.md`, `AGENTS.md`, `specs/00_proj_bootstrap/`
- Padrões já adotados no repositório observados nessas áreas: repositório em fase inicial de bootstrap/greenfield em código Python (`src/py_sdd_toolkit/` contém apenas `__init__.py` e `tests/` contém apenas `conftest.py` vazio, sem `main.py`, `cli/`, `app/` ou `services/`). O projeto já adota `hatchling` (`src/` layout), Python `>=3.11`, `pytest`, `ruff`, `mypy --strict`, entrypoints `sdd` e `sdd_agent` declarados em `pyproject.toml`, e documentação normativa da camada `app/`, exceções, DTOs, configuração e checklist arquitetural em `docs/references/`.

## 2. Código Existente Relacionado
*(Repositório em estado greenfield/esqueleto mínimo em `src/py_sdd_toolkit/` — não há módulos de `main.py`, `cli/`, `app/` ou `services/` implementados ainda.)*

| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `src/py_sdd_toolkit/__init__.py:1-5` | `__version__`, `__all__` | Único arquivo Python atual em `src/`; expõe apenas `__version__ = "0.1.0"` | Raiz do pacote onde a fundação de contratos `app/`, `cli/` e `main.py` será acoplada |
| `pyproject.toml:1-3,31-32` | `[build-system]`, `[tool.hatch.build.targets.wheel]` | Configura `hatchling` empacotando `src/py_sdd_toolkit` | Define a estrutura de build e empacotamento do pacote |
| `pyproject.toml:10,15-17` | `requires-python`, `[project.dependencies]` | Declara Python `>=3.11` e apenas `pyyaml>=6.0` em runtime | Lista as dependências atualmente declaradas (sem `pydantic` no momento) |
| `pyproject.toml:19-21` | `[project.scripts]` | Registra os entrypoints `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"` | Contrato de entrypoint CLI dual já declarado, cujo módulo `py_sdd_toolkit.main` ainda não existe |
| `pyproject.toml:23-29` | `[dependency-groups].dev` | Declara `mypy>=1.11`, `pytest>=8.0`, `ruff>=0.6` e `types-pyyaml>=6.0.12` | Ferramentas de validação estática e testes do ambiente de desenvolvimento |
| `pyproject.toml:34-50` | `[tool.pytest.ini_options]`, `[tool.ruff]`, `[tool.mypy]` | Configura `pytest`, `ruff` (line-length 100, `py311`, regras `E/F/I/N/UP/B/SIM/RUF`) e `mypy` (`strict = true`, `packages = ["py_sdd_toolkit"]`) | Restrições determinísticas de lint e tipagem estrita aplicáveis aos contratos de `app/` e `cli/` |
| `AGENTS.md:7-10` | `SDD-CONFIG-START` (`SDD_TEST_CMD`, `SDD_CHECK_CMD`) | Define os comandos determinísticos de teste (`pytest`) e checagem (`ruff` + `mypy`) | Portões de qualidade exigidos no dogfooding do repositório |
| `docs/references/architecture.md:7-33` | Visão Geral, Máquina de Estados e `allowed_wiring_files` | Especializa o padrão universal descrevendo CLI dual, validação em duas fases no orquestrador base e arquivos de wiring permitidos | Alvo explícito de atualização documental da spec e referência arquitetural atual |
| `docs/references/architecture_standard/app_layer.md:1-26` | Camada `app/` (`SharedContext`, `BaseContainer`, `BaseOrchestrator`, `use_cases/`) | Documenta o modelo atual da camada `app/` (`app/context.py`, `app/base.py`, `container.py`, `orchestrator.py`) | Alvo explícito de atualização documental da spec |
| `docs/references/architecture_standard/README.md:39-76` | Organização Lógica e Matriz de Dependências | Define a direção de dependências entre `<interface>/`, `app/` e `services/{domain,integrations,utils}/` | Fronteiras normativas de isolamento entre `cli/`, `app/` e `services/` |
| `docs/references/architecture_standard/checklist.md:14-45` | Checklist de Camadas, `app/`, `services/` e Erros | Lista critérios binários de auditoria para `<interface>/`, `app/`, DTOs e exceções | Referência de conformidade usada por `sdd-architecture-check` / `sdd-review` |
| `docs/references/code_conventions/dtos_and_models.md:1-8` | Convenções de DTOs (`models.py`) | Prioriza `pydantic.BaseModel` com `ConfigDict(frozen=True)` na borda e coleções imutáveis | Convenção atual de DTOs referenciada pela spec (`InputDTO` em Pydantic) |
| `docs/references/code_conventions/exceptions.md:1-7` | Convenções de Exceções (`exceptions.py`) | Define exceções específicas por submódulo e captura centralizada no orquestrador base | Base documental para a separação de exceções `services/` vs. `app/` |
| `docs/references/code_conventions/config_and_globals.md:1-8` | Convenções de Configuração e Estado Global | Define configuração tipada centralizada injetada via `SharedContext` | Convenção vigente relacionada a `app/context.py` |
| `docs/references/testing.md:51-53` | Testes de contrato de `app/` e `cli/` | Descreve testes de `app/` e `cli/` validando orquestração, `required_states`, mapeamento de exceções para exit codes (`1` e `2`) e saída JSON | Referência existente de testes de contrato das camadas `app/` e `cli/` |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:1` | — | Repositório em bootstrap inicial (greenfield); contém apenas a docstring de módulo, sem fixtures ou arquivos de teste coletáveis ainda |

## 4. Pontos de Atenção e Dependências de Impacto
- **Dependência `pydantic` ainda ausente em `pyproject.toml:15-17`:** o arquivo declara apenas `pyyaml>=6.0` em `[project.dependencies]`. A adoção de `pydantic.BaseModel` para validação fail-fast de `InputDTO` e geração de JSON Schema exige adicionar `pydantic` às dependências do projeto (e validar compatibilidade com `mypy --strict`).
- **Entrypoints CLI já declarados sem módulo correspondente (`pyproject.toml:19-21`):** `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"` já estão fixados em `[project.scripts]`, mas `src/py_sdd_toolkit/main.py` ainda não existe.
- **`mypy` em modo estrito (`pyproject.toml:46-50`):** `strict = true` sobre `packages = ["py_sdd_toolkit"]` (Python 3.11) impõe tipagem completa para genéricos (`ExecutionResult[TOutput]`, `BaseCommand[TInput, TOutput]`, `ReversibleCommand[TInput, TOutput]`), `Protocol` e fábricas do `ActionRegistry`.
- **Alinhamento documental em `docs/references/`:** além de `app_layer.md` e `architecture.md` citados em `IDEACAO.md`, `architecture_standard/README.md:42-49,72` e `architecture_standard/checklist.md:25-29,45` também referenciam o modelo anterior (`BaseContainer -> BaseOrchestrator` sem `BaseUseCase`, `BaseCommand`/`ReversibleCommand`, `ResultProtocol` e `ActionRegistry`).
- **Specs irmãs em `specs/00_proj_bootstrap/` ainda não aprovadas (`approved: false`):** `specs/proj_bootstrap/02_init_projeto/SPEC.md` e `specs/proj_bootstrap/03_autodocumentacao_readme_dominio/SPEC.md` foram redigidas antes desta spec sobre contratos preliminares e deverão ser revisadas após a aprovação desta spec.
