---
name: bootstrap-notes-reference
description: >-
  Skill temporária de consulta às 20 notas arquiteturais e de especificação do
  py-sdd-toolkit exportadas do Second Brain. Acione sempre que precisar
  validar decisões de arquitetura, padrões Python, máquina de estados, contrato
  JSON ACI, códigos de erro, escopo de funcionalidades (F01-F25), DAG de
  implementação por ondas, padrão AGENTS.md ou o contrato das 10 skills SDD
  durante a construção do toolkit.
---

# Guia Temporário de Consulta às Notas de Arquitetura (bootstrap-notes-reference)

## 1. Propósito e Ciclo de Vida
- Esta skill é um índice temporário de apoio ao desenvolvimento do `py-sdd-toolkit`, reunindo em `references/` todas as 20 notas autorais registradas no caderno `[SB] Engenharia de Software Assistida por IA`.
- Após a conclusão da construção e integração do toolkit, esta pasta inteira (`.agents/skills/bootstrap-notes-reference/`) pode ser removida do repositório sem deixar dependências ou arquivos órfãos.

## 2. Regra de Progressive Disclosure (Como Consultar)
- NUNCA carregue todas as 20 notas de uma vez na janela de contexto.
- Identifique a dúvida ou etapa atual na tabela de mapeamento abaixo e abra exclusivamente os 1 a 3 arquivos `references/<nome_da_nota>.md` pertinentes.
- Em caso de evolução entre datas, notas mais recentes prevalecem sobre detalhes anteriores (por exemplo: [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md) e [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md) detalham e especializam definições iniciais de [NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md](./references/NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md)).

## 3. Mapa Completo das 20 Notas (`references/`)

### A. Arquitetura Core, Empacotamento e Padrões Python

| Arquivo em `references/` | Data | Conteúdo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md](./references/NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md) | 2026-12-09 | Visão consolidada do SDD v2: fronteira toolkit vs. projeto alvo, estrutura `specs/<epico>/<spec>/tasks/`, política de 1 branch por épico, versionamento `SPEC_v<N>.md`, Atomic Design, lista de comandos `sdd`, backpressure e política Git. | Ao validar regras gerais do fluxo SDD, ciclo de vida de specs/tasks, Atomic Design ou fronteiras entre o pacote e o repositório alvo. |
| [NOTA_20261209_padrao_agents_md_sdd.md](./references/NOTA_20261209_padrao_agents_md_sdd.md) | 2026-12-09 | Contrato do `AGENTS.md` / `CLAUDE.md` raiz: bloco `<!-- SDD-CONFIG-START -->` (`SDD_TEST_CMD`, `SDD_CHECK_CMD`), orçamento de 60-120 linhas, proibição de regras de estilo no prompt e tabela de Progressive Disclosure (referências sob demanda, migrado para `guidelines/`). | Ao implementar F01 (parser de configuração), F03 (`sdd init`), templates `AGENTS.md.template`/`CLAUDE.md.template` ou revisar guardrails de Git. |
| [NOTA_20261210_empacotamento_shipping_cli_pypi.md](./references/NOTA_20261210_empacotamento_shipping_cli_pypi.md) | 2026-12-10 | Estrutura de pastas completa do `py-sdd-toolkit` (`src/py_sdd_toolkit/` e `tests/`), arquitetura Ports & Adapters + camada `app/`, direção de dependências entre camadas, `resources/` empacotados e `pyproject.toml` base com `hatchling`. | Ao criar diretórios, configurar `pyproject.toml`, estruturar `cli/`, `app/`, `services/domain/`, `services/integrations/`, `services/utils/` e `resources/`. |
| [NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md](./references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md) | 2026-12-10 | Padrões universais Python (`architecture.md.template`): submódulos granulares, classes callable (`__call__`), fachadas em dois níveis (`__init__.py` + `__all__` + instâncias `snake_case`), isolamento 1 task = arquivos `.py` novos, `allowed_wiring_files`, `# sdd-task:` e especificação dos 9 comandos de observabilidade/auditoria (`report`, `current`, `next`, `loose-ends`, `check-arch`, `trace`, `check-refs`, `graph`, `changelog`). | Ao escrever qualquer submódulo de domínio, implementar `check-arch` (F17), `trace` (F18), `check-refs` (F19), `graph` (F22), `report` (F24), `changelog` (F25) ou ajustar templates `SPEC.md`/`TASK.md`. |
| [NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md](./references/NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md) | 2026-12-10 | Estratégia de escopo estritamente por repositório, roteamento dual `sdd` (humano) vs. `sdd_agent` (JSON sem prompts) sobre os mesmos orquestradores, e papel da futura skill dedicada `sdd-cli`. | Ao implementar F02 (entrypoints `sdd` e `sdd_agent`) ou integrar comandos `sdd_agent` nas skills na Fase 2. |

### B. Máquina de Estados, Gates e Contrato ACI (JSON e Erros)

| Arquivo em `references/` | Data | Conteúdo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md) | 2026-12-12 | Máquina de estados derivada em tempo de execução (`BranchContext`, sem `state.json`), hierarquia `SpecState` + `TaskState`, `AbstractState` + `NeutralState`, ancoragem na branch Git ativa, pipeline em duas fases (`validate_invariants` -> `CorruptedWorkflowStateError` vs. `assert_command_state` -> `InvalidWorkflowStateError`). | Ao implementar D01 (`services/domain/state_machine/`), `BranchContextLoader` (I01), `BaseCommandOrchestrator` (A01) ou definir `required_states` de qualquer comando. |
| [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md) | 2026-12-14 | Contrato canônico de saída JSON (stdout puro vs. stderr), tabela de exit codes (`0=ok`, `1=blocked`, `2=corrupted`, `3=error`), envelope fixo de 8 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `data`, `error`, `next_action`), catálogo completo de 16 `error.code` e 4 exemplos de payload. | Ao implementar `cli/formatter.py`, `BaseCommandOrchestrator` (A01), tratamento de exceções ou testes de contrato da CLI `sdd_agent` / `sdd --json`. |

### C. Escopo, Planejamento de Ondas (DAG) e Backlog Futuro

| Arquivo em `references/` | Data | Conteúdo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md](./references/NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md) | 2026-12-11 | Estratégia de bootstrap em 3 fases (Fase 0 stripped, Fase 1 construção, Fase 2 integração) e catálogo completo das 25 funcionalidades (`F01` a `F25`) com escopo e casos de uso. | Ao iniciar o planejamento (`SPEC.md`) ou decupagem (`TASK.md`) de qualquer funcionalidade `F01` a `F25`. |
| [NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md](./references/NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md) | 2026-12-12 | Grafo de dependências (DAG), fundações internas (`U01`-`U03`, `I01`, `D01`, `A01`), taxonomia de `required_states` por comando, sequenciamento topológico em 6 ondas (Onda 0 a Onda 5), caminho crítico e trilhas paralelizáveis. | Ao decidir qual épico, spec ou funcionalidade implementar a seguir e verificar pré-requisitos obrigatórios entre blocos. |
| [NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md](./references/NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md) | 2026-12-12 | Especificação preliminar de backlog futuro (pós-Fase 2): comando `sdd serve`/`board` read-only com `NeutralState`, quadro Kanban guiado por `TaskState`/`SpecState` e dashboard visual derivando métricas em tempo real. | Apenas após concluir o núcleo (Ondas 0-5) e a Fase 2, ou para garantir que `state_machine`/`report`/`graph` permaneçam reutilizáveis como serviços puros. |

### D. Especificação Declarativa das 10 Skills SDD (`resources/skills/`)

| Arquivo em `references/` | Data | Conteúdo Principal | Quando Consultar |
|---|---|---|---|
| [NOTA_20261209_skill_sdd_workflow.md](./references/NOTA_20261209_skill_sdd_workflow.md) | 2026-12-09 | `SKILL.md` do orquestrador master `sdd-workflow`: máquina de estados de roteamento, estrutura canônica, fast-track, política Git e `/clear`. | Ao empacotar `resources/skills/sdd-workflow/SKILL.md` ou ajustar integração com `sdd_agent`. |
| [NOTA_20261209_skill_sdd_ideation.md](./references/NOTA_20261209_skill_sdd_ideation.md) | 2026-12-09 | `SKILL.md` da Etapa 1 (`sdd-ideation`): descoberta de baixo atrito, subdivisão proativa, `requires_ui_mock` e fechamento via `sdd init-spec` / `sdd approve`. | Ao empacotar ou revisar `resources/skills/sdd-ideation/SKILL.md`. |
| [NOTA_20261209_skill_sdd_ui_mock.md](./references/NOTA_20261209_skill_sdd_ui_mock.md) | 2026-12-09 | `SKILL.md` da Etapa 1.5 (`sdd-ui-mock`): Camada 0 (6 categorias de tokens), 5 camadas do Atomic Design, geração de `MOCK.md` e `mock.html` sem promoção prematura. | Ao empacotar ou revisar `resources/skills/sdd-ui-mock/SKILL.md`. |
| [NOTA_20261209_skill_sdd_planning.md](./references/NOTA_20261209_skill_sdd_planning.md) | 2026-12-09 | `SKILL.md` da Etapa 2 (`sdd-planning`): consulta a `architecture.md`, invocação de `sdd-code-discovery`, contrato macro de `SPEC.md`, promoção pós-aprovação e gravação atômica de `base_commit`. | Ao empacotar ou revisar `resources/skills/sdd-planning/SKILL.md` e template `SPEC.md`. |
| [NOTA_20261209_skill_sdd_code_discovery.md](./references/NOTA_20261209_skill_sdd_code_discovery.md) | 2026-12-09 | `SKILL.md` da skill utilitária `sdd-code-discovery` e template obrigatório de `CODIGO_RELACIONADO.md` com ponteiros `arquivo:linha` (puramente descritiva, sem gate próprio). | Ao empacotar `resources/skills/sdd-code-discovery/SKILL.md`, template `CODIGO_RELACIONADO.md` ou implementar `check-refs` (F19). |
| [NOTA_20261209_skill_sdd_breakdown.md](./references/NOTA_20261209_skill_sdd_breakdown.md) | 2026-12-09 | `SKILL.md` da Etapa 3 (`sdd-breakdown`): decupagem em DAG de tasks, modo pós-review (`REVIEW.md`), modo fast-track (`task`/`bugfix`/`refactor`) e versionamento com `sdd bump-spec`. | Ao empacotar `resources/skills/sdd-breakdown/SKILL.md` ou implementar `init-task` (F08) e `bump-spec` (F09). |
| [NOTA_20261209_skill_sdd_tdd.md](./references/NOTA_20261209_skill_sdd_tdd.md) | 2026-12-09 | `SKILL.md` da Etapa 4 (`sdd-tdd`): sanity check de baseline verde, plano `TESTS.md` sem código (alvo 5, teto 10), stubs mínimos em fase Red e registro de `test_hash` SHA-256. | Ao empacotar `resources/skills/sdd-tdd/SKILL.md`, template `TESTS.md` ou implementar validação Red em F11/F13. |
| [NOTA_20261209_skill_sdd_implementation.md](./references/NOTA_20261209_skill_sdd_implementation.md) | 2026-12-09 | `SKILL.md` da Etapa 5 (`sdd-implementation`): pre-flight gate, proteção de testes via hash (exceção `--allow-test-edit`), backpressure, teto de 3 tentativas (anti-loop) e fechamento via `mark-implemented`. | Ao empacotar `resources/skills/sdd-implementation/SKILL.md` ou implementar F11 (`mark-implemented`) e F13 (`gate`). |
| [NOTA_20261210_skill_sdd_review.md](./references/NOTA_20261210_skill_sdd_review.md) | 2026-12-10 | `SKILL.md` da Etapa 6 (`sdd-review`): revisão adversarial somente leitura via `sdd diff`, template enxuto de `REVIEW.md` dividido em `Bugfixes` (`B1...`) e `Refatoração` (`R1...`). | Ao empacotar `resources/skills/sdd-review/SKILL.md`, template `REVIEW.md` ou implementar `diff` (F16) e `loose-ends` (F23). |
| [NOTA_20261210_skill_sdd_refactor.md](./references/NOTA_20261210_skill_sdd_refactor.md) | 2026-12-10 | `SKILL.md` da Etapa 7 (`sdd-refactor`): execução de tasks `refactor` com proibição absoluta de alterar testes (valida todos os `test_hash` da spec, recusa `--allow-test-edit`) e teto de 3 tentativas. | Ao empacotar `resources/skills/sdd-refactor/SKILL.md` ou implementar a trilha `refactor` em F11/F13. |

## 4. Atalhos Rápidos por Tipo de Dúvida
- Preciso conferir exit codes, chaves do JSON ou `error.code` -> [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](./references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md).
- Preciso saber o que construir primeiro ou quais são as dependências de uma feature -> [NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md](./references/NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md).
- Preciso conferir `SpecState`, `TaskState`, invariantes ou `AbstractState`/`NeutralState` -> [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](./references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md).
- Preciso conferir regras de `__call__`, `__all__`, `allowed_wiring_files`, `# sdd-task:` ou `check-arch` -> [NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md](./references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md).
- Preciso conferir árvore de diretórios do pacote ou `pyproject.toml` -> [NOTA_20261210_empacotamento_shipping_cli_pypi.md](./references/NOTA_20261210_empacotamento_shipping_cli_pypi.md).
- Preciso conferir escopo e casos de uso de uma funcionalidade `F01`-`F25` -> [NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md](./references/NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md).
