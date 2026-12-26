---
spec: 00_proj_bootstrap/00_05_autodocumentacao_readme_dominio
updated_at: 2026-12-15
---

# Codigo Relacionado: Autodocumentacao via README.md em Dois Niveis de Servicos

## 1. Resumo da Varredura
- Areas / diretorios inspecionados: `src/py_sdd_toolkit/`, `tests/`, `docs/references/`, `.agents/skills/`
- Padroes ja adotados no repositorio observados nessas areas: repositorio em fase inicial de bootstrap (`src/py_sdd_toolkit/` contem apenas `__init__.py`; ainda nao ha modulos em `services/domain/`, `services/integrations/` ou `services/utils/`). As regras arquiteturais e o fluxo de governanca ja estao documentados em `docs/references/architecture.md` e nas skills `.agents/skills/sdd-*/SKILL.md`.

## 2. Codigo Existente Relacionado
| Arquivo:Linha | Simbolo / Entidade | Responsabilidade Atual | Relacao com a Spec |
|---|---|---|---|
| `pyproject.toml:19-21` | `[project.scripts]` | Declara os entrypoints `sdd` (`py_sdd_toolkit.main:main`) e `sdd_agent` (`py_sdd_toolkit.main:main_agent`) | Ponto de entrada onde a CLI sera ligada |
| `src/py_sdd_toolkit/__init__.py:1-5` | `__version__` | Define metadado inicial do pacote `py-sdd-toolkit` | Raiz do pacote onde serao criados `services/`, `app/`, `cli/` e `main.py` |
| `docs/references/architecture.md:7-43` | `Estrutura de Diretorios` | Define a arvore `services/domain/`, `services/integrations/` e `services/utils/` | Base estrutural onde o padrao de `README.md` em dois niveis sera aplicado |
| `docs/references/architecture.md:47-56` | `Camadas e Direcao de Dependencias` | Define responsabilidades e fronteiras de `domain/`, `integrations/` e `utils/` | Orienta o conteudo de `## O que Nao Contem` e `## Fora de Escopo` dos `README.md` |
| `docs/references/architecture.md:75-82` | `Fachadas em Dois Niveis` | Define `__init__.py` + `__all__` nos niveis de agrupador e submodulo | Padrao irmao de organizacao em dois niveis ao qual os `README.md` se alinham |
| `docs/references/architecture.md:98-107` | `Isolamento Fisico por Task` | Define `1 task = arquivos .py novos` e excecoes via `allowed_wiring_files` | Local onde `services/<camada>/<grupo>/README.md` deve ser previsto como arquivo elegivel |
| `.agents/skills/sdd-planning/SKILL.md:33-36` | `Escopo da SPEC.md` | Define secoes macro da spec, incluindo Arquitetura e Componentes | Recebera gatilho para prever `README.md` de agrupador/unidade no planejamento |
| `.agents/skills/sdd-breakdown/SKILL.md:31-42` | `Template de TASK.md` | Define `allowed_wiring_files` e escopo de criacao/alteracao por task | Recebera gatilho para incluir `README.md` da unidade e `README.md` do agrupador |
| `.agents/skills/sdd-implementation/SKILL.md:25-26` | `Fluxo de Implementacao` | Orienta aderencia estrita a `architecture.md` ao criar modulos | Recebera gatilho obrigatorio de criacao/atualizacao dos `README.md` nos dois niveis |
| `.agents/skills/sdd-review/SKILL.md:22-28` | `Auditoria Adversarial` | Compara `SPEC.md` e `architecture.md` com o `git diff` | Recebera checagem de presenca, secoes obrigatorias e sincronia dos `README.md` |
| `.agents/skills/sdd-notes-reference/references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md:16-45,94` | `architecture.md.template` e `sdd check-arch` | Especifica template arquitetural e fiscalizacao estatica via `ast` (F17) | Referencia para registrar o futuro requisito de validacao dos `README.md` no `check-arch` |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suite | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py` | — | Repositorio em bootstrap inicial; ainda nao existem testes para `services/` ou `check-arch` (F17) |

## 4. Pontos de Atencao e Dependencias de Impacto
- `src/py_sdd_toolkit/services/` ainda nao existe fisicamente (greenfield); os subdiretorios `domain/`, `integrations/` e `utils/` serao criados nas proximas specs de implementacao.
- A adicao do requisito de `README.md` em dois niveis para `services/domain/`, `services/integrations/` e `services/utils/` impacta tanto `docs/references/architecture.md` quanto o contrato das 4 skills de governanca (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) e o escopo futuro de `sdd check-arch` (F17).
- `allowed_wiring_files` em `docs/references/architecture.md:103` atualmente cita apenas arquivos `.py` de composicao (`__init__.py`, `container.py`, `router.py`); precisa passar a permitir explicitamente `services/<camada>/<grupo>/README.md` quando uma unidade nova e criada ou removida.
