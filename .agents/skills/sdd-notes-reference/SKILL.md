---
name: sdd-notes-reference
description: >-
  Skill temporaria de consulta as 20 notas arquiteturais e de especificacao do
  py-sdd-toolkit exportadas do Second Brain. Acione sempre que precisar
  validar decisoes de arquitetura, padroes Python, maquina de estados, contrato
  JSON ACI, codigos de erro, escopo de funcionalidades (F01-F25), DAG de
  implementacao por ondas, padrao AGENTS.md ou o contrato das 10 skills SDD
  durante a construcao do toolkit.
---

# Guia Temporario de Consulta as Notas de Arquitetura (sdd-notes-reference)

## 1. Proposito e Ciclo de Vida
- Esta skill e um indice temporario de apoio ao desenvolvimento do `py-sdd-toolkit`, reunindo em `references/` todas as 20 notas autorais registradas no caderno `[SB] Engenharia de Software Assistida por IA`.
- Apos a conclusao da construcao e integracao do toolkit, esta pasta inteira (`.agents/skills/sdd-notes-reference/`) pode ser removida do repositorio sem deixar dependencias ou arquivos orfaos.

## 2. Regra de Progressive Disclosure (Como Consultar)
- NUNCA carregue todas as 20 notas de uma vez na janela de contexto.
- Identifique a duvida ou etapa atual na tabela de mapeamento abaixo e abra exclusivamente os 1 a 3 arquivos `references/<nome_da_nota>.md` pertinentes.
- Em caso de evolucao entre datas, notas mais recentes prevalecem sobre detalhes anteriores (por exemplo: [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md) e [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md) detalham e especializam definicoes iniciais de [NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md](./references/NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md)).

## 3. Mapa Completo das 20 Notas (`references/`)

### A. Arquitetura Core, Empacotamento e Padroes Python

| Arquivo em `references/` | Data | Conteudo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md](./references/NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md) | 2026-12-09 | Visao consolidada do SDD v2: fronteira toolkit vs. projeto alvo, estrutura `specs/<epico>/<spec>/tasks/`, politica de 1 branch por epico, versionamento `SPEC_v<N>.md`, Atomic Design, lista de comandos `sdd`, backpressure e politica Git. | Ao validar regras gerais do fluxo SDD, ciclo de vida de specs/tasks, Atomic Design ou fronteiras entre o pacote e o repositorio alvo. |
| [NOTA_20261209_padrao_agents_md_sdd.md](./references/NOTA_20261209_padrao_agents_md_sdd.md) | 2026-12-09 | Contrato do `AGENTS.md` / `CLAUDE.md` raiz: bloco `<!-- SDD-CONFIG-START -->` (`SDD_TEST_CMD`, `SDD_CHECK_CMD`), orcamento de 60-120 linhas, proibicao de regras de estilo no prompt e tabela de Progressive Disclosure (`docs/references/`). | Ao implementar F01 (parser de configuracao), F03 (`sdd init`), templates `AGENTS.md.template`/`CLAUDE.md.template` ou revisar guardrails de Git. |
| [NOTA_20261210_empacotamento_shipping_cli_pypi.md](./references/NOTA_20261210_empacotamento_shipping_cli_pypi.md) | 2026-12-10 | Estrutura de pastas completa do `py-sdd-toolkit` (`src/py_sdd_toolkit/` e `tests/`), arquitetura Ports & Adapters + camada `app/`, direcao de dependencias entre camadas, `resources/` empacotados e `pyproject.toml` base com `hatchling`. | Ao criar diretorios, configurar `pyproject.toml`, estruturar `cli/`, `app/`, `services/domain/`, `services/integrations/`, `services/utils/` e `resources/`. |
| [NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md](./references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md) | 2026-12-10 | Padroes universais Python (`architecture.md.template`): submodulos granulares, classes callable (`__call__`), fachadas em dois niveis (`__init__.py` + `__all__` + instancias `snake_case`), isolamento 1 task = arquivos `.py` novos, `allowed_wiring_files`, `# sdd-task:` e especificacao dos 9 comandos de observabilidade/auditoria (`report`, `current`, `next`, `loose-ends`, `check-arch`, `trace`, `check-refs`, `graph`, `changelog`). | Ao escrever qualquer submodulo de dominio, implementar `check-arch` (F17), `trace` (F18), `check-refs` (F19), `graph` (F22), `report` (F24), `changelog` (F25) ou ajustar templates `SPEC.md`/`TASK.md`. |
| [NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md](./references/NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md) | 2026-12-10 | Estrategia de escopo estritamente por repositorio, roteamento dual `sdd` (humano) vs. `sdd_agent` (JSON sem prompts) sobre os mesmos orquestradores, e papel da futura skill dedicada `sdd-cli`. | Ao implementar F02 (entrypoints `sdd` e `sdd_agent`) ou integrar comandos `sdd_agent` nas skills na Fase 2. |

### B. Maquina de Estados, Gates e Contrato ACI (JSON e Erros)

| Arquivo em `references/` | Data | Conteudo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md) | 2026-12-12 | Maquina de estados derivada em tempo de execucao (`BranchContext`, sem `state.json`), hierarquia `SpecState` + `TaskState`, `AbstractState` + `NeutralState`, ancoragem na branch Git ativa, pipeline em duas fases (`validate_invariants` -> `CorruptedWorkflowStateError` vs. `assert_command_state` -> `InvalidWorkflowStateError`). | Ao implementar D01 (`services/domain/state_machine/`), `BranchContextLoader` (I01), `BaseCommandOrchestrator` (A01) ou definir `required_states` de qualquer comando. |
| [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md) | 2026-12-14 | Contrato canonico de saida JSON (stdout puro vs. stderr), tabela de exit codes (`0=ok`, `1=blocked`, `2=corrupted`, `3=error`), envelope fixo de 8 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `data`, `error`, `next_action`), catalogo completo de 16 `error.code` e 4 exemplos de payload. | Ao implementar `cli/formatter.py`, `BaseCommandOrchestrator` (A01), tratamento de excecoes ou testes de contrato da CLI `sdd_agent` / `sdd --json`. |

### C. Escopo, Planejamento de Ondas (DAG) e Backlog Futuro

| Arquivo em `references/` | Data | Conteudo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md](./references/NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md) | 2026-12-11 | Estrategia de bootstrap em 3 fases (Fase 0 stripped, Fase 1 construcao, Fase 2 integracao) e catalogo completo das 25 funcionalidades (`F01` a `F25`) com escopo e casos de uso. | Ao iniciar o planejamento (`SPEC.md`) ou decupagem (`TASK.md`) de qualquer funcionalidade `F01` a `F25`. |
| [NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md](./references/NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md) | 2026-12-12 | Grafo de dependencias (DAG), fundacoes internas (`U01`-`U03`, `I01`, `D01`, `A01`), taxonomia de `required_states` por comando, sequenciamento topologico em 6 ondas (Onda 0 a Onda 5), caminho critico e trilhas paralelizaveis. | Ao decidir qual epico, spec ou funcionalidade implementar a seguir e verificar pre-requisitos obrigatorios entre blocos. |
| [NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md](./references/NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md) | 2026-12-12 | Especificacao preliminar de backlog futuro (pos-Fase 2): comando `sdd serve`/`board` read-only com `NeutralState`, quadro Kanban guiado por `TaskState`/`SpecState` e dashboard visual derivando metricas em tempo real. | Apenas apos concluir o nucleo (Ondas 0-5) e a Fase 2, ou para garantir que `state_machine`/`report`/`graph` permaneçam reutilizaveis como servicos puros. |

### D. Especificacao Declarativa das 10 Skills SDD (`resources/skills/`)

| Arquivo em `references/` | Data | Conteudo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261209_skill_sdd_workflow.md](./references/NOTA_20261209_skill_sdd_workflow.md) | 2026-12-09 | `SKILL.md` do orquestrador master `sdd-workflow`: maquina de estados de roteamento, estrutura canonica, fast-track, politica Git e `/clear`. | Ao empacotar `resources/skills/sdd-workflow/SKILL.md` ou ajustar integracao com `sdd_agent`. |
| [NOTA_20261209_skill_sdd_ideation.md](./references/NOTA_20261209_skill_sdd_ideation.md) | 2026-12-09 | `SKILL.md` da Etapa 1 (`sdd-ideation`): descoberta de baixo atrito, subdivisao proativa, `requires_ui_mock` e fechamento via `sdd init-spec` / `sdd approve`. | Ao empacotar ou revisar `resources/skills/sdd-ideation/SKILL.md`. |
| [NOTA_20261209_skill_sdd_ui_mock.md](./references/NOTA_20261209_skill_sdd_ui_mock.md) | 2026-12-09 | `SKILL.md` da Etapa 1.5 (`sdd-ui-mock`): Camada 0 (6 categorias de tokens), 5 camadas do Atomic Design, geracao de `MOCK.md` e `mock.html` sem promocao prematura. | Ao empacotar ou revisar `resources/skills/sdd-ui-mock/SKILL.md`. |
| [NOTA_20261209_skill_sdd_planning.md](./references/NOTA_20261209_skill_sdd_planning.md) | 2026-12-09 | `SKILL.md` da Etapa 2 (`sdd-planning`): consulta a `architecture.md`, invocacao de `sdd-code-discovery`, contrato macro de `SPEC.md`, promocao pos-aprovacao e gravacao atomica de `base_commit`. | Ao empacotar ou revisar `resources/skills/sdd-planning/SKILL.md` e template `SPEC.md`. |
| [NOTA_20261209_skill_sdd_code_discovery.md](./references/NOTA_20261209_skill_sdd_code_discovery.md) | 2026-12-09 | `SKILL.md` da skill utilitaria `sdd-code-discovery` e template obrigatorio de `CODIGO_RELACIONADO.md` com ponteiros `arquivo:linha` (puramente descritiva, sem gate proprio). | Ao empacotar `resources/skills/sdd-code-discovery/SKILL.md`, template `CODIGO_RELACIONADO.md` ou implementar `check-refs` (F19). |
| [NOTA_20261209_skill_sdd_breakdown.md](./references/NOTA_20261209_skill_sdd_breakdown.md) | 2026-12-09 | `SKILL.md` da Etapa 3 (`sdd-breakdown`): decupagem em DAG de tasks, modo pos-review (`REVIEW.md`), modo fast-track (`task`/`bugfix`/`refactor`) e versionamento com `sdd bump-spec`. | Ao empacotar `resources/skills/sdd-breakdown/SKILL.md` ou implementar `init-task` (F08) e `bump-spec` (F09). |
| [NOTA_20261209_skill_sdd_tdd.md](./references/NOTA_20261209_skill_sdd_tdd.md) | 2026-12-09 | `SKILL.md` da Etapa 4 (`sdd-tdd`): sanity check de baseline verde, plano `TESTS.md` sem codigo (alvo 5, teto 10), stubs minimos em fase Red e registro de `test_hash` SHA-256. | Ao empacotar `resources/skills/sdd-tdd/SKILL.md`, template `TESTS.md` ou implementar validacao Red em F11/F13. |
| [NOTA_20261209_skill_sdd_implementation.md](./references/NOTA_20261209_skill_sdd_implementation.md) | 2026-12-09 | `SKILL.md` da Etapa 5 (`sdd-implementation`): pre-flight gate, protecao de testes via hash (excecao `--allow-test-edit`), backpressure, teto de 3 tentativas (anti-loop) e fechamento via `mark-implemented`. | Ao empacotar `resources/skills/sdd-implementation/SKILL.md` ou implementar F11 (`mark-implemented`) e F13 (`gate`). |
| [NOTA_20261210_skill_sdd_review.md](./references/NOTA_20261210_skill_sdd_review.md) | 2026-12-10 | `SKILL.md` da Etapa 6 (`sdd-review`): revisao adversarial somente leitura via `sdd diff`, template enxuto de `REVIEW.md` dividido em `Bugfixes` (`B1...`) e `Refatoracao` (`R1...`). | Ao empacotar `resources/skills/sdd-review/SKILL.md`, template `REVIEW.md` ou implementar `diff` (F16) e `loose-ends` (F23). |
| [NOTA_20261210_skill_sdd_refactor.md](./references/NOTA_20261210_skill_sdd_refactor.md) | 2026-12-10 | `SKILL.md` da Etapa 7 (`sdd-refactor`): execucao de tasks `refactor` com proibicao absoluta de alterar testes (valida todos os `test_hash` da spec, recusa `--allow-test-edit`) e teto de 3 tentativas. | Ao empacotar `resources/skills/sdd-refactor/SKILL.md` ou implementar a trilha `refactor` em F11/F13. |

## 4. Atalhos Rapidos por Tipo de Duvida
- Preciso conferir exit codes, chaves do JSON ou `error.code` -> [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md).
- Preciso saber o que construir primeiro ou quais sao as dependencias de uma feature -> [NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md](./references/NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md).
- Preciso conferir `SpecState`, `TaskState`, invariantes ou `AbstractState`/`NeutralState` -> [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md).
- Preciso conferir regras de `__call__`, `__all__`, `allowed_wiring_files`, `# sdd-task:` ou `check-arch` -> [NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md](./references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md).
- Preciso conferir arvore de diretorios do pacote ou `pyproject.toml` -> [NOTA_20261210_empacotamento_shipping_cli_pypi.md](./references/NOTA_20261210_empacotamento_shipping_cli_pypi.md).
- Preciso conferir escopo e casos de uso de uma funcionalidade `F01`-`F25` -> [NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md](./references/NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md).
