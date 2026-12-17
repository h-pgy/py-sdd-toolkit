---
spec: proj_bootstrap/02_init_projeto
updated_at: 2026-12-17
---

# Código Relacionado: Inicialização de Projeto (`sdd init`) e Bundle de Resources

## 1. Resumo da Varredura
- Áreas / diretórios inspecionados: `pyproject.toml`, `src/py_sdd_toolkit/`, `tests/`, `docs/references/`, `.agents/skills/`, `.claude/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `specs/`
- Padrões já adotados no repositório observados nessas áreas: repositório em fase inicial de bootstrap/greenfield em código Python (`src/py_sdd_toolkit/` contém apenas `__init__.py` e `tests/` contém apenas `conftest.py` vazio, sem `main.py`, `cli/`, `app/`, `services/` nem `resources/`). O projeto já adota `hatchling` (`src/` layout), `pytest`, `ruff`, `mypy --strict`, governança SDD via `AGENTS.md` com symlink `CLAUDE.md -> AGENTS.md`, symlink `.claude/skills -> ../.agents/skills`, 11 skills SDD gerais + 1 skill temporária (`sdd-notes-reference`), e documentação arquitetural/convenções em `docs/references/`.

## 2. Código Existente Relacionado
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `pyproject.toml:1-3` | `[build-system]` | Configura `hatchling` como backend de build do pacote | Controla o empacotamento do wheel, incluindo futuros ativos de `resources/` |
| `pyproject.toml:15-17` | `[project.dependencies]` | Declara apenas `pyyaml>=6.0` sobre Python `>=3.11` | Define dependências de runtime atualmente disponíveis (além da stdlib, como `importlib.resources` e `tomllib`) |
| `pyproject.toml:19-21` | `[project.scripts]` | Declara os entrypoints `sdd` (`py_sdd_toolkit.main:main`) e `sdd_agent` (`py_sdd_toolkit.main:main_agent`) | Entrypoints já registrados para a interface CLI (`sdd init` e `sdd_agent init`), cujo módulo `main.py` ainda não existe |
| `pyproject.toml:31-32` | `[tool.hatch.build.targets.wheel]` | Configura `packages = ["src/py_sdd_toolkit"]` | Define a raiz do pacote incluído no wheel gerado pelo `hatchling` |
| `pyproject.toml:34-50` | `[tool.pytest.ini_options]`, `[tool.ruff]`, `[tool.mypy]` | Configura `pytest`, `ruff` (py311, 100 chars) e `mypy` (`strict = true`, `packages = ["py_sdd_toolkit"]`) | Restrições determinísticas de testes, lint e tipagem estrita aplicáveis ao código da spec |
| `src/py_sdd_toolkit/__init__.py:1-5` | `__version__`, `__all__` | Único arquivo Python em `src/`; expõe apenas `__version__ = "0.1.0"` | Raiz do pacote (ainda greenfield, sem `main.py`, `cli/`, `app/`, `services/` ou `resources/`) |
| `AGENTS.md:1-29` | `SDD-CONFIG-START` / tabela de referências | Define `SDD_TEST_CMD`, `SDD_CHECK_CMD`, política Git e ponteiros para `docs/references/` do dogfooding | Convenção atual do repositório (específica deste repo, fora do bundle) usada como referência de estrutura para `sdd_agents.md` |
| `CLAUDE.md` | symlink `CLAUDE.md -> AGENTS.md` | Espelha `AGENTS.md` na raiz do repositório via symlink relativo | Padrão de symlink já adotado no repositório e reproduzido pelo `sdd init` |
| `.claude/skills` | symlink `skills -> ../.agents/skills` | Espelha `.agents/skills` em `.claude/skills` via symlink relativo | Padrão de symlink já adotado no repositório e reproduzido pelo `sdd init` |
| `.gitignore:226-227` | `.sdd/` | Ignora diretório temporário local `.sdd/` ao final do arquivo | Exemplo já presente no repositório da entrada gerenciada de forma idempotente pelo `sdd init` |
| `.agents/skills/sdd-*/SKILL.md` (11 diretórios) | `sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-review`, `sdd-refactor`, `sdd-architecture-check` | Skills operacionais do fluxo SDD em modo Fase 0 (Bootstrap sem CLI) | Conjunto das 11 skills gerais atualmente versionadas no repositório que correspondem ao bundle de skills da spec |
| `.agents/skills/sdd-notes-reference/SKILL.md:1-30` | `sdd-notes-reference` | Skill temporária de consulta às notas arquiteturais específicas do `py-sdd-toolkit` | Ativo exclusivo do dogfooding deste repositório (explicitamente fora do bundle) |
| `docs/references/architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`) | Padrão Arquitetural Universal | Define camadas `app/`, `services/{domain,integrations,utils}/`, orquestrador base e checklist binário | Documentação universal existente que fundamenta tanto o bundle quanto o esqueleto gerado pelo `sdd init` |
| `docs/references/code_conventions/` (8 arquivos `.md`) | Convenções de Código SDD | Define granularidade, classes, funções, DTOs, exceções, config/env e isolamento por task (`# sdd-task:`) | Documentação universal existente prevista para o bundle e aplicável ao dogfooding da implementação |
| `docs/references/architecture.md:1-33` | Especialização Arquitetural `py-sdd-toolkit` | Especializa o padrão universal para este repo (CLI dual, `resources/`, máquina de estados e `allowed_wiring_files`) | Referência arquitetural deste repositório (fora do bundle) que rege o dogfooding da própria spec |
| `docs/references/testing.md:1-63` | Convenções de Testes e Sandboxes | Documenta estrutura espelhada `tests/`, anti-bloat (5–10), isolamento por camada e ciclo TDD/SHA-256 | Contém diretrizes universais mescladas com subdomínios e contratos específicos do `py-sdd-toolkit` |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:1` | — | Repositório em bootstrap inicial (greenfield); contém apenas docstring de módulo, sem fixtures ou arquivos de teste ainda |

## 4. Pontos de Atenção e Dependências de Impacto
- **Estado greenfield em `src/` e `tests/`:** os entrypoints `py_sdd_toolkit.main:main` e `py_sdd_toolkit.main:main_agent` (`pyproject.toml:20-21`) ainda não têm módulo `src/py_sdd_toolkit/main.py` correspondente, e `tests/` não possui nenhum teste coletável ainda.
- **Referências hardcoded a `docs/references/` em 10 das 11 skills existentes (divergência com `docs/sdd_references/`):** apenas `sdd-code-discovery/SKILL.md:24` referencia documentos indiretamente via `AGENTS.md`; todas as outras 10 skills apontam diretamente para `docs/references/`:
  - `.agents/skills/sdd-architecture-check/SKILL.md:6,7,21,22,28,29,33,45`
  - `.agents/skills/sdd-breakdown/SKILL.md:5,19,41`
  - `.agents/skills/sdd-ideation/SKILL.md:22`
  - `.agents/skills/sdd-implementation/SKILL.md:25,26`
  - `.agents/skills/sdd-planning/SKILL.md:19,35`
  - `.agents/skills/sdd-refactor/SKILL.md:27`
  - `.agents/skills/sdd-review/SKILL.md:25`
  - `.agents/skills/sdd-tdd/SKILL.md:47`
  - `.agents/skills/sdd-ui-mock/SKILL.md:17`
  - `.agents/skills/sdd-workflow/SKILL.md:15`
- **Referências cruzadas internas a `docs/references/` dentro da própria documentação universal:** arquivos atualmente em `docs/references/` referenciam uns aos outros com o caminho `docs/references/...` ou `@docs/references/...` (`architecture_standard/README.md:7,22`, `architecture_standard/app_layer.md:9`, `architecture_standard/services_modules.md:20,23,24`, `architecture_standard/checklist.md:11,12`, `code_conventions/README.md:3`, `code_conventions/exceptions.md:7`), além de `AGENTS.md:20,26-28`.
- **Menções residuais à skill temporária `sdd-notes-reference` dentro de 5 skills gerais:** `sdd-breakdown/SKILL.md:19`, `sdd-ideation/SKILL.md:22`, `sdd-implementation/SKILL.md:25`, `sdd-planning/SKILL.md:19` e `sdd-workflow/SKILL.md:15` citam `sdd-notes-reference` (que não faz parte do bundle distribuído a projetos terceiros).
- **Mistura de regras universais e específicas em `docs/references/testing.md`:** as linhas `17-24` (árvore de subdomínios `state_machine`, `scaffold`, `gate`, `lifecycle`, `status`, `quality`, `doctor`) e a linha `52` (exceções `InvalidWorkflowStateError` / `CorruptedWorkflowStateError` e envelope JSON ACI) são específicas do `py-sdd-toolkit`, enquanto o restante do documento descreve regras universais.
- **Dependências declaradas em `pyproject.toml:15-17`:** apenas `pyyaml>=6.0` está instalado em `[project.dependencies]`; `pydantic` e `pydantic-settings` (citados em `docs/references/code_conventions/dtos_and_models.md:5` e `config_and_globals.md:5`) não estão nas dependências atuais do pacote.
