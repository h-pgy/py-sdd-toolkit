---
spec: 00_proj_bootstrap/00_03_correcao_fluxo_sdd
updated_at: 2026-12-25
---

# Código Relacionado: Correção do Fluxo SDD

As linhas citadas são do commit `459693d`.

## 1. Resumo da Varredura
- Áreas inspecionadas: `.agents/skills/`, `guidelines/`, `specs/`, `AGENTS.md`, `pyproject.toml` e `.claude/`. Em `src/` e `tests/`, só contagem de nomes.
- Padrões observados: estado em frontmatter YAML, uma skill por etapa, padrão universal em `guidelines/py_sdd_toolkit/` e especialização em `guidelines/project/`.
- `CLAUDE.md` aponta para `AGENTS.md`, e `.claude/skills` aponta para `.agents/skills`: editar a origem basta.

## 2. Código Existente Relacionado

| Arquivo:Linha | Trecho | Responsabilidade atual | Relação com a spec |
|---|---|---|---|
| `.agents/skills/sdd-workflow/SKILL.md:34-45` | Máquina de estados | Decide a próxima etapa | Sem rota para `TASK.md` não aprovada; review não reabre |
| `.agents/skills/sdd-breakdown/SKILL.md:50-54` | `task_type` e `requires_tests` | Define quem passa por TDD | Seis tipos e três flags viram quatro tipos |
| `.agents/skills/sdd-breakdown/SKILL.md:66` | Snippets da `TASK.md` | Pede blocos "curtos" | Falta dizer o que entra e o que fica fora |
| `.agents/skills/sdd-breakdown/SKILL.md:75-90` | Fast-track e versionamento | Mudança em spec existente | Fast-track vira skill própria |
| `.agents/skills/sdd-planning/SKILL.md:66-67` | `base_commit` | Grava o HEAD a cada aprovação | Apaga o ponto de partida do review |
| `.agents/skills/sdd-tdd/SKILL.md:59-61` | Fase Red e hashes | Trava os testes da task | Não trata contrato substituído nem teste já travado |
| `.agents/skills/sdd-implementation/SKILL.md:36-42` | Isolamento e proteção de testes | Limita o que pode ser editado | Repete `task_isolation.md` |
| `.agents/skills/sdd-refactor/SKILL.md:22-23` | "Zero alteração em testes" | Proíbe mover ou renomear teste | Impede a refatoração de `app/` |
| `.agents/skills/sdd-review/SKILL.md:20-30` | Coleta e análise | Revisa o diff desde `base_commit` | Sem limite de tamanho nem critério para documentação |
| `.agents/skills/sdd-architecture-check/SKILL.md:33` | Classificação "mental" | Audita o checklist | Não informa o que foi coberto |
| `.agents/skills/sdd-create-use-case/SKILL.md:23-62` | Anatomia do caso de uso | Repete `application_layer.md` | Sai; o conteúdo próprio vai para o guia |
| `.agents/skills/toolkit-create-command/SKILL.md:16,44,63,71,90` | Pré-requisito e factories | Especializa o caso de uso | Troca os nomes de C2 |
| `guidelines/py_sdd_toolkit/architecture_standard/` | Padrão arquitetural (4 arquivos) | Camadas, fachadas e checklist | Concentra C1, C3, C4, C5, C9 e C13 |
| `guidelines/py_sdd_toolkit/code_conventions/` | Convenções (8 arquivos) | Um guia por elemento | C1, C3 e C4; `task_isolation.md` é reescrito |
| `guidelines/py_sdd_toolkit/testing_standard.md:63-71` | Ciclo TDD e hash | Repete o passo a passo de `sdd-tdd` | Vira a regra de quando um teste travado muda |
| `guidelines/project/architecture.md` | Arquitetura-alvo | 1.003 palavras, boa parte inventário | Fica com invariantes, fronteiras e wiring |
| `AGENTS.md:18,21-31` | Git e referências | Regras lidas em toda sessão | C6, C7 e C12 |
| `pyproject.toml:44` | `[tool.ruff.lint]` | `line-length = 100` | O marcador `# sdd-task:` passa do limite em 18 das 27 tasks |

## 3. Testes e Fixtures Existentes Relacionados

| Arquivo:Linha | Suíte | O que cobre hoje |
|---|---|---|
| `tests/` | 146 testes em 26 arquivos | Código de `app/` e `cli/`. Nenhum lê skill, guideline ou frontmatter de spec |

## 4. Pontos de Atenção
- **Estado em uso:** 52 artefatos têm `approved` no frontmatter. Nenhum código de `src/` lê esses campos, então a troca por `status` só afeta Markdown.
- **Ordem:** `toolkit-create-command` depende de `sdd-create-use-case`. A remoção da skill e o ajuste do ponteiro vão na mesma task.
- **Specs `00_04` e `00_05`:** estão com `needs_review: true` e citam pastas antigas (`docs/references/`, `services/`). O planning delas corrige isso; esta spec só muda o número e o formato do estado.
- **Specs fechadas:** `00_01` e `00_02` continuam citando os números antigos das specs seguintes, como registro histórico.
