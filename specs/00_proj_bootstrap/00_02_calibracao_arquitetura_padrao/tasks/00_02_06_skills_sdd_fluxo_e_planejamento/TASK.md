---
approved: true
implemented: true
task_type: docs
requires_tests: false
spec_version: 2
depends_on:
  - 00_02_01_migracao_numeracao_specs
  - 00_02_05_arquitetura_projeto_agents_e_skills_internas
allowed_wiring_files:
  - .agents/skills/sdd-workflow/SKILL.md
  - .agents/skills/sdd-ideation/SKILL.md
  - .agents/skills/sdd-ui-mock/SKILL.md
  - .agents/skills/sdd-planning/SKILL.md
  - .agents/skills/sdd-code-discovery/SKILL.md
  - .agents/skills/sdd-breakdown/SKILL.md
allowed_existing_files: []
fast_track: false
---

# Task 06: Alinhamento das Skills SDD de Fluxo, Ideação, Planning e Breakdown (6 skills)

## 1. Objetivo
Calibrar e desacoplar as 6 primeiras skills universais do ciclo SDD (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery` e `sdd-breakdown`) conforme as Seções 4.6 e 4.7 da `SPEC.md`: estrutura hierárquica `<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/`, caminhos `guidelines/project/` e `guidelines/py_sdd_toolkit/`, Regra da Âncora Arquitetural Única por Spec, Regra da Unidade Arquitetural Natural Única por Task, Mapa Arquitetural e DI na `TASK.md`, remoção de acoplamento ao bootstrap/repositório local e redação neutra do modo manual.

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` e branch `00_proj_bootstrap`).
- `00_02_05_arquitetura_projeto_agents_e_skills_internas` (`guidelines/project/`, `guidelines/py_sdd_toolkit/`, `AGENTS.md` e `bootstrap-notes-reference` já ativos).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `.agents/skills/sdd-workflow/SKILL.md:4-30` — orquestrador master acoplado à "Fase 0", `docs/references/` e `sdd-notes-reference`.
- `.agents/skills/sdd-ideation/SKILL.md:4-42` — ideação sem Regra da Âncora Arquitetural Única e citando `sdd-notes-reference`.
- `.agents/skills/sdd-ui-mock/SKILL.md:4-17` — UI Mock citando "Fase 0" e `docs/references/design-system.md`.
- `.agents/skills/sdd-planning/SKILL.md:4-37` — planning citando `app/`, "orquestrador base", `ports`, `docs/references/` e `sdd-notes-reference`.
- `.agents/skills/sdd-code-discovery/SKILL.md:37` — template impondo formato de pasta `spec: <epico>/<NN_nome_spec>`.
- `.agents/skills/sdd-breakdown/SKILL.md:4-73` — breakdown citando `docs/references/`, `sdd-notes-reference`, `app/context.py`, `tasks/<NN_nome>/` e "5 a 10 testes".

## 4. Escopo de Criação/Alteração da Task

```text
.agents/
└── skills/
    ├── sdd-workflow/SKILL.md        # [A] Numeração <EE>_<SS>_<TT>, guidelines/, redação
    │                                #     neutra, remove sdd-notes-reference e bootstrap
    ├── sdd-ideation/SKILL.md        # [A] Âncora Arquitetural Única (4 tipos), guidelines/,
    │                                #     redação neutra e bootstrap-notes-reference (única)
    ├── sdd-ui-mock/SKILL.md         # [A] guidelines/project/design_system.md e redação neutra
    ├── sdd-planning/SKILL.md        # [A] Âncora + Mapa de componentes na Seção 3 da SPEC,
    │                                #     application/BaseUseCase/BaseComposer/protocols,
    │                                #     guidelines/ e remove sdd-notes-reference
    ├── sdd-code-discovery/SKILL.md  # [A] Remove imposição de formato de pasta na linha 37
    └── sdd-breakdown/SKILL.md       # [A] Unidade Arquitetural Natural Única (5 unidades +
                                     #     exceção justificada), Mapa Arquitetural e DI,
                                     #     <EE>_<SS>_<TT>, remove "5 a 10 testes" e
                                     #     sdd-notes-reference
```

Manter todas as skills enxutas, focadas em regras universais e agnósticas de domínio (adotando redação neutra *"em modo manual (sem CLI)"* / *"via inspeção direta de `specs/`"* em vez de *"Fase 0 (Bootstrap sem CLI)"*). **Exceção temporária controlada:** apenas `sdd-ideation/SKILL.md` mantém referência neutra a `bootstrap-notes-reference`; todas as outras 5 skills removem completamente qualquer menção à skill de notas.

## 5. Contratos e Snippets de Referência

### Matriz de Ajustes por Skill
- **`sdd-workflow/SKILL.md`:** estrutura `specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/` e branch `<EE>_<epico>`; caminhos `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/`; remove "Fase 0", `py-sdd-toolkit` local e `sdd-notes-reference`.
- **`sdd-ideation/SKILL.md`:** adiciona a **Regra da Âncora Arquitetural Única por Spec** (escolher exatamente 1 entre: **Vertical (Feature)**, **Interface / Front-end**, **Fundação**, **Transversal** — nunca misturando > 1 âncora); atualiza `specs/<EE>_<epico>/<EE>_<SS>_<spec>/`, `guidelines/project/` e `guidelines/py_sdd_toolkit/`; atualiza referência `sdd-notes-reference` → **`bootstrap-notes-reference`** com redação neutra.
- **`sdd-ui-mock/SKILL.md`:** substitui `docs/references/design-system.md` por `guidelines/project/design_system.md` (via `AGENTS.md`) e adota redação neutra.
- **`sdd-planning/SKILL.md`:** exige na Seção 3 da `SPEC.md` a declaração do **Tipo de Âncora Arquitetural** e o mapa de componentes por camada (`application/use_cases/`, `domain/`, `integrations/`, `utils/`, `<interface>/`); atualiza termos para `application/`, `BaseUseCase`, `BaseComposer`, `protocols`, `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/README.md`; remove `sdd-notes-reference` e redação de Fase 0.
- **`sdd-code-discovery/SKILL.md`:** altera linha 37 do template removendo a imposição de formato de nomeação de pasta (`spec: <epico>/<NN_nome_spec>` → campo neutro como `spec: <caminho_da_spec>` ou identificador da spec sem impor padrão de pasta).
- **`sdd-breakdown/SKILL.md`:**
  - `tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md`, `application/context.py`, `guidelines/project/` e `guidelines/py_sdd_toolkit/`;
  - **Regra da Unidade Arquitetural Natural Única por Task** (5 unidades naturais padrão: `1` operação de `domain/<grupo>/<operacao>/`, `1` integração `integrations/<recurso>/`, `1` módulo `utils/<tema>.py`, `1` caso de uso `application/use_cases/<caso_de_uso>/` [teto rígido: nunca > 1], ou `1` unidade/borda de `<interface>/`; mais **6ª opção governada — outra unidade coesa *(exceção justificada)***: apenas quando nenhuma das 5 unidades acima se aplicar, com justificativa breve na `TASK.md` destacada na aprovação humana) + regras **Anti-Micro-Task** e **Anti-Macro-Task**;
  - Bloco enxuto **Mapa Arquitetural e DI** na `TASK.md` (adaptado à camada alvo; quando não se aplicar, registrar `"Não se aplica"` com justificativa breve em 1 linha);
  - Remove a métrica "testáveis em 5 a 10 testes" (substituindo por critérios objetivos testáveis por testes atômicos conforme `guidelines/py_sdd_toolkit/testing_standard.md`, com alerta de revisão acima de ~15 testes);
  - Remove `sdd-notes-reference` e redação de Fase 0.

## 6. Critérios Objetivos de Conclusão
1. Todas as 6 skills em `.agents/skills/` (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`) refletem integralmente a matriz da Seção 4.7 e as regras da Seção 4.6 da `SPEC.md`.
2. Zero ocorrências de `Fase 0`, `docs/references/`, `docs/sdd_references/`, `sdd-notes-reference`, `app/context.py`, `5 a 10 testes`, `ports` ou `orquestrador base` nessas 6 skills.
3. Apenas `sdd-ideation/SKILL.md` referencia `bootstrap-notes-reference`; as outras 5 skills não citam nenhuma skill de notas nem contratos locais do repositório.
4. `sdd-code-discovery/SKILL.md:37` não impõe mais formato de nomeação de pasta no template de `CODIGO_RELACIONADO.md`.
5. Zero alterações em `src/`, `tests/` e `pyproject.toml`; `SDD_TEST_CMD` e `SDD_CHECK_CMD` permanecem 100% verdes.
