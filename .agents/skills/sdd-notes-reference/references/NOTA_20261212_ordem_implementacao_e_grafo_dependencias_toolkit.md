# Ordem de Implementacao e Grafo de Dependencias (DAG): py-sdd-toolkit

- Data: 2026-12-12
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #ordem-implementacao, #dag, #dependencias, #planejamento, #arquitetura, #state-machine

---

## Contexto e Motivacao

Definir a sequencia topologica de implementacao das 25 funcionalidades do `py-sdd-toolkit` (catalogadas em `NOTA_20261211_planejamento_escopo_funcionalidades_toolkit`) e suas fundacoes internas, incorporando a arquitetura extensivel da maquina de estados e dos gates deterministicos (`NOTA_20261212_arquitetura_maquina_estados_e_gates`). O objetivo e eliminar bloqueios durante a construcao em Fase 1 (usando as skills stripped sem CLI), garantindo que todos os comandos de dominio ja nascam acoplados ao motor de invariantes e portoes de estado ancorados na branch Git ativa.

---

## Conteudo / Decisao / Regras

### 1. Fundacoes Internas (Pre-Requisitos de Infraestrutura, Dominio e Aplicacao)

Antes dos comandos publicos da CLI, seis blocos internos formam a base do grafo de dependencias:
- `U01` (`services/utils/frontmatter.py` e `markdown_panel.py`): leitura e escrita deterministica de frontmatter YAML (`approved`, `implemented`, `requires_ui_mock`, `task_type`, `spec_version`, `base_commit`, `test_hash`, `depends_on`, `allowed_wiring_files`) e manipulacao do painel `<!-- SDD-TASKS-START -->` / `<!-- SDD-TASKS-END -->`.
- `U02` (`services/utils/hashing.py`): calculo e comparacao deterministica de hashes SHA-256 de arquivos de teste no disco.
- `U03` (`services/utils/backpressure.py`): filtragem de stdout/stderr no sucesso e persistencia de logs brutos em `.sdd/logs/` com extracao de blocos de erro na falha.
- `I01` (`services/integrations/`): driven adapters concretos para Git (`git`), armazenamento de arquivos e templates empacotados (`storage`), execucao de subprocessos (`runner`), ambiente (`environment`) e carregamento de contexto ancorado na branch Git ativa (`context_loader` / `BranchContextLoader`).
- `D01` (`services/domain/state_machine/`): maquina de estados hierarquica (`SpecState` + `TaskState`) derivada em tempo de execucao sem persistencia propria, estruturada em:
  - `base_state.py`: contrato extensivel `AbstractState` (ABC) e `NeutralState` (estado livre para comandos utilitarios).
  - `states.py`: estados concretos encadeados (`NonProtectedBranchState`, `EpicBranchActiveState`, `IdeationApprovedState`, `UiMockReadyState`, `SpecApprovedState`, `TaskApprovedState`, `TddRedPendingState`, `ImplementationReadyState`, `RefactorReadyState`, `AllTasksDoneState`, `SpecCloseReadyState`).
  - `validate_invariants/`: Fase 1 de validacao (detecta contradicoes impossiveis entre artefatos/flags YAML e ciclos em `depends_on`, disparando `CorruptedWorkflowStateError`).
  - `evaluate_current_state/`: diagnostico do estagio saudavel atual da spec e das tasks a partir de `BranchContext`.
  - `assert_command_state/`: Fase 2 de validacao (verifica `required_states` do comando sobre contexto integro, disparando `InvalidWorkflowStateError` com comando recomendado).
- `A01` (`app/orchestrators/base.py`): `BaseCommandOrchestrator` que acopla declarativamente o atributo `required_states` de cada comando ao `BranchContextLoader` (`I01`) e ao `AssertCommandState` (`D01`) antes de invocar a logica especifica do comando.

---

### 2. Taxonomia de Politica de Estado por Comando

Todo comando da CLI declara sua politica de entrada em `required_states`:
- Comandos utilitarios (`required_states = (NeutralState(),)`): F01 (`config`), F03 (`init`), F04 (`update`), F05 (`doctor`), F14 (`test`), F15 (`check`), F17 (`check-arch`), F18 (`trace`), F19 (`check-refs`), F23 (`loose-ends`), F24 (`list`/`report`) e F25 (`changelog`). Pulam a verificacao de estado e permanecem operacionais mesmo diante de estado corrompido para diagnostico do repositorio.
- Comandos de dominio (estados restritos derivados de `AbstractState`): F06 (`new-epic` -> `NonProtectedBranchState`), F07 (`init-spec` -> `EpicBranchActiveState`), F12 (`sync` -> `EpicBranchActiveState`), F09 (`bump-spec` -> `SpecApprovedState`), F08 (`init-task` -> `SpecApprovedState`), F10 (`approve` -> estado precedente do artefato alvo), F16 (`diff` -> `SpecApprovedState`), F13 (`gate` -> estado mapeado por `--stage`), F11 (`mark-implemented` -> estado de conclusao do artefato), F20 (`status`/`current` -> `EpicBranchActiveState`), F21 (`next` -> `EpicBranchActiveState`) e F22 (`graph` -> `EpicBranchActiveState`).

---

### 3. Visao Geral do Grafo de Dependencias (DAG de Baixo para Cima)

```text
[Fundacoes: U01 (YAML/Panel) | U02 (SHA-256) | U03 (Backpressure) | I01 (Adapters + BranchContextLoader) | D01 (State Machine: ABC/Invariants/Gates)]
       │                            │                   │                  │                                         │
       │                            │                   │                  ├────────────────────┬────────────────────┤
       │                            │                   │                  ▼                    ▼                    │
       ▼                            │                   │            [Onda 0]          A01 (BaseOrchestrator)        │
[Onda 0] F01 (Config AGENTS.md) ────┼───────────────────┼─────────────┘                         │                    │
       │                            │                   │                                       │                    │
       ├────────────────────────────┼───────────────────┼───► [Onda 1] ◄────────────────────────┘                    │
       │                            │                   │      F06 (new-epic)                                        │
       │                            │                   │        └─► F07 (init-spec)                                 │
       │                            │                   │              ├─► F12 (sync)                                │
       │                            │                   │              ├─► F09 (bump-spec)                           │
       │                            │                   │              ├─► F08 (init-task)                           │
       │                            │                   │              └─► F10 (approve)                             │
       │                            │                   │                    │                                       │
       ▼                            │                   ▼                    ▼                                       │
[Onda 2]                            │             F14 (test)           F16 (diff) ◄── D01/A01                        │
  F17 (check-arch) ◄── U01 + I01    │                │  │                                                            │
  F19 (check-refs) ◄── I01          │                │  └──────────┐                                                 │
       │                            │                ▼             ▼                                                 │
       └─► F15 (check) ◄── F01+U03  │          [Onda 3]      F13 (gate) ◄── D01 + A01 + U02 + F10                    │
                │                   │             │                │                                                 │
                └───────────────────┴─────────────┴─► F11 (mark-implemented) ◄── D01 + A01 + U02 + F12               │
                                                             │                                                       │
                                                             ▼                                                       │
[Onda 4] F22 (graph) ◄── F08 + D01    F20 (status/current) ◄─┴───────── D01 + A01 + I01                              │
              │                              │   │                                                                   │
              └────────► F21 (next) ◄────────┘   └─► F23 (loose-ends)                                                │
         F18 (trace) ◄── F08 + F17    F24 (list/report) ◄── U02 + F11    F25 (changelog)                             │
                                                                                                                     │
                                                             ▼                                                       │
[Onda 5] F02 (Roteamento Dual sdd / sdd_agent + Exit Codes 1/2) ──► F05 (doctor) ──► F03 (init) ──► F04 (update)
```

---

### 4. Sequenciamento Topologico por Ondas de Implementacao

#### Onda 0: Fundacoes, Maquina de Estados e Leitura Fail-Fast de Configuracao
Objetivo: construir as pecas sem dependencias externas entre comandos, estabelecer o motor extensivel de estados e validar o contrato de execucao do repositorio.
1. U01, U02, U03, I01, D01 e A01 (Fundacoes internas)
   - Pre-requisitos diretos: nenhum (biblioteca padrao Python, `pyyaml`, `ast`, `hashlib`, `subprocess`).
   - Desbloqueia: todas as ondas subsequentes (F01 a F25).
   - Motivo da ordem: como todos os comandos de dominio da Onda 1 em diante herdam de A01 (`BaseCommandOrchestrator`) e validam invariantes e portoes via D01 + `BranchContextLoader` (I01), a maquina de estados completa precisa estar pronta antes de qualquer comando de dominio ser implementado. U01, U02, U03 e o nucleo puro de D01 podem ser desenvolvidos em paralelo.
2. F01 - Leitura e Validacao de Configuracao (`AGENTS.md` / `CLAUDE.md`)
   - Pre-requisitos diretos: I01 (`storage`), A01 (com `NeutralState`).
   - Desbloqueia: F14 (`test`), F15 (`check`), F13 (`gate`), F11 (`mark-implemented`) e F05 (`doctor`).
   - Motivo da ordem: extrai `SDD_TEST_CMD` e `SDD_CHECK_CMD` do bloco `<!-- SDD-CONFIG-START -->` em modo fail-fast; sem essa leitura validada, nenhum comando de execucao ou verificacao pode rodar.

#### Onda 1: Ciclo Basico de Artefatos e Contratos Protegidos por Estado
Objetivo: permitir criar epicos, specs, tasks e registrar aprovacoes humanas com verificacao automatica de invariantes e portoes desde a primeira chamada.
3. F06 - Criacao de Epico (`new-epic`)
   - Pre-requisitos diretos: I01 (Git + storage), D01 + A01 (`NonProtectedBranchState`).
   - Desbloqueia: F07 (`init-spec`).
   - Motivo da ordem: estabelece a branch `<epico>` e a pasta raiz `specs/<epico>/` exigidas pela ancoragem de branch das etapas seguintes.
4. F07 - Inicializacao de Spec (`init-spec`)
   - Pre-requisitos diretos: U01 (frontmatter), I01 (Git + templates empacotados), D01 + A01 (`EpicBranchActiveState`), F06.
   - Desbloqueia: F12 (`sync`), F09 (`bump-spec`), F08 (`init-task`), F10 (`approve`).
   - Motivo da ordem: cria de forma idempotente a estrutura da spec e `IDEACAO.md` a partir dos templates canonicos apos validar a branch ativa.
5. F12 - Sincronizacao do Painel da Spec (`sync`)
   - Pre-requisitos diretos: U01 (frontmatter + painel Markdown), I01 (storage), D01 + A01 (`EpicBranchActiveState`), F07.
   - Desbloqueia: F08 (`init-task`), F11 (`mark-implemented`).
   - Motivo da ordem: como `init-task` e `mark-implemented` atualizam automaticamente a tabela de tasks dentro de `SPEC.md`, o motor de sincronizacao precisa existir antes deles.
6. F09 - Versionamento de Contrato (`bump-spec`)
   - Pre-requisitos diretos: U01, I01, D01 + A01 (`SpecApprovedState`), F07.
   - Desbloqueia: evolucao de contratos em `sdd-breakdown` antes de F08 e F10.
   - Motivo da ordem: arquiva `SPEC.md` como `SPEC_v<N>.md`, incrementa `spec_version` e redefine `approved: false`, exigindo que a spec ja tenha sido aprovada ao menos uma vez.
7. F08 - Inicializacao de Task e Fast-Track (`init-task`)
   - Pre-requisitos diretos: U01, I01, D01 + A01 (`SpecApprovedState`), F07 (`SPEC.md` com `spec_version`), F12 (`sync`).
   - Desbloqueia: F10 (`approve`), F11 (`mark-implemented`), F13 (`gate`), F22 (`graph`), F18 (`trace`).
   - Motivo da ordem: materializa `TASK.md` herdando `spec_version` ativa, `task_type` e `allowed_wiring_files`, bloqueando criacao se a spec ainda estiver em ideacao, mock ou planejamento.
8. F10 - Aprovacao Humana Atomica (`approve`)
   - Pre-requisitos diretos: U01, I01 (`git rev-parse HEAD` para gravar `base_commit`), D01 + A01 (estado precedente do artefato alvo), F07, F08.
   - Desbloqueia: F16 (`diff`), F13 (`gate`), F11 (`mark-implemented`).
   - Motivo da ordem: valida a cadeia de precedencia antes de gravar `approved: true` e, ao aprovar `SPEC.md`, fecha atomicamente `IDEACAO.md`/`MOCK.md` e grava `base_commit` no frontmatter.

#### Onda 2: Execucao Controlada, Diff Consolidado e Auditoria Estatica
Objetivo: construir os sensores deterministicos de qualidade, diff e conformidade arquitetural que alimentam os gates e fechamentos.
9. F14 - Execucao de Testes com Contrapressao (`test`)
   - Pre-requisitos diretos: F01 (`SDD_TEST_CMD`), U03 (backpressure), I01 (runner), A01 (`NeutralState`).
   - Desbloqueia: F13 (`gate`), F11 (`mark-implemented`).
   - Motivo da ordem: encapsula a execucao da suite completa com filtragem de ruido, sendo reutilizado tanto no pre-flight (`gate`) quanto nas transicoes Red/Green (`mark-implemented`).
10. F16 - Diff Consolidado da Spec (`diff`)
    - Pre-requisitos diretos: U01 (leitura de `base_commit`), I01 (`Git diff`), D01 + A01 (`SpecApprovedState`), F10 (`approve` na `SPEC.md`).
    - Desbloqueia: fluxo `sdd-review` e verificacao de escopo alterado desde o commit-base da spec.
    - Motivo da ordem: depende diretamente do `base_commit` gravado por F10 e do portao `SpecApprovedState` para isolar alteracoes fora de `specs/`.
11. F19 - Verificacao de Ponteiros de Codigo (`check-refs`)
    - Pre-requisitos diretos: I01 (storage), A01 (`NeutralState`).
    - Desbloqueia: F13 (`gate`).
    - Motivo da ordem: valida antes de cada task se os ponteiros `arquivo:linha` registrados em `CODIGO_RELACIONADO.md` e `TASK.md` continuam integros no codigo atual.
12. F17 - Auditoria Estatica de Arquitetura Python (`check-arch`)
    - Pre-requisitos diretos: U01 (leitura de `allowed_wiring_files` e `task_type` em `TASK.md`), I01 (`Git diff`/status para isolar arquivos `.py` novos vs. modificados), A01 (`NeutralState`), modulos `ast` e `tokenize`.
    - Desbloqueia: F15 (`check`), F13 (`gate`), F18 (`trace`).
    - Motivo da ordem: verifica camadas, proibicao de imports horizontais, fachadas `__init__.py` + `__all__`, assinatura `__call__`, regra de 1 task = arquivos `.py` novos e comentario `# sdd-task:`.
13. F15 - Execucao de Linter e Analise Estatica (`check`)
    - Pre-requisitos diretos: F01 (`SDD_CHECK_CMD`), U03 (backpressure), I01 (runner), A01 (`NeutralState`), F17 (`check-arch`).
    - Desbloqueia: F11 (`mark-implemented`).
    - Motivo da ordem: combina `SDD_CHECK_CMD` (ex.: `ruff` + `mypy`) e `check-arch` sob um unico comando com contrapressao de contexto.

#### Onda 3: Gates Deterministicos e Transicoes Protegidas
Objetivo: acoplar os sensores da Onda 2 e os hashes SHA-256 (U02) nas travas obrigatorias de entrada e saida de cada etapa.
14. F13 - Verificacao de Pre-Condicoes por Etapa (`gate`)
    - Pre-requisitos diretos: D01 + A01 (mapeamento `--stage` para `AbstractState`), U01 (frontmatter), U02 (verificacao de hashes SHA-256 dos testes antes de `implementation` e `refactor`), I01 (`BranchContextLoader`), F01, F10 (`approved: true`), F14 (`test` para baseline verde), F17 (`check-arch`), F19 (`check-refs`).
    - Desbloqueia: entrada segura em todas as etapas (`mock`, `planning`, `breakdown`, `tdd`, `implementation`, `review`, `refactor`).
    - Motivo da ordem: agrega a maquina de estados em duas fases (invariantes + portao) aos sensores deterministicos em uma barreira fail-fast unica antes de qualquer agente tocar em artefatos ou codigo.
15. F11 - Fechamento e Validacao de Implementacao (`mark-implemented`)
    - Pre-requisitos diretos: D01 + A01 (`TddRedPendingState`, `ImplementationReadyState`, `RefactorReadyState`, `SpecCloseReadyState`), U01, U02 (gravacao de `test_hash` na fase Red de `TESTS.md`; validacao de integridade do `test_hash` da task em `task`/`bugfix`; validacao de todos os `test_hash` da spec em `refactor`), F10, F12 (`sync`), F14 (`test`), F15 (`check`).
    - Desbloqueia: F20 (`status`/`current`), F21 (`next`), F23 (`loose-ends`), F24 (`list`/`report`), F25 (`changelog`).
    - Motivo da ordem: exige estado valido de saida, hashes integros, suite verde e linter/arquitetura limpos antes de marcar qualquer artefato como concluido.

#### Onda 4: Grafo de Tasks, Roteamento de Fluxo e Observabilidade
Objetivo: construir os comandos de leitura, navegacao, auditoria reversa e metricas sobre o estado consolidado pelas Ondas 1 a 3.
16. F22 - Validacao de Grafo de Dependencias (`graph`)
    - Pre-requisitos diretos: U01 (`depends_on` nas `TASK.md`), D01 + A01 (`EpicBranchActiveState` e rotina de deteccao de ciclos compartilhada com `validate_invariants`), F08 (`init-task`).
    - Desbloqueia: F21 (`next`).
    - Motivo da ordem: valida aciclicidade (DAG) e ordem topologica das tasks antes que `next` calcule qual tarefa esta desbloqueada.
17. F20 - Diagnostico de Estado e Contexto Ativo (`status` e `current`)
    - Pre-requisitos diretos: D01 (`EvaluateCurrentState`) + A01 (`EpicBranchActiveState`), U01, I01 (`BranchContextLoader`), F07, F08, F10, F11.
    - Desbloqueia: F21 (`next`), F23 (`loose-ends`).
    - Motivo da ordem: cruza branch Git ativa com specs abertas (implementando desambiguacao quando houver multiplas specs na mesma branch) para diagnosticar o estagio exato apos um `/clear`.
18. F21 - Resolucao de Proxima Acao (`next`)
    - Pre-requisitos diretos: F20 (`status`/`current`) e F22 (`graph`).
    - Desbloqueia: roteamento automatico de proxima skill e proxima task em `sdd-workflow`.
    - Motivo da ordem: combina o estado atual (F20) com a ordenacao topologica de dependencias (F22).
19. F23 - Deteccao de Pontas Soltas (`loose-ends`)
    - Pre-requisitos diretos: U01, I01 (Git branches), A01 (`NeutralState`), F20 (`status`).
    - Desbloqueia: auditoria de fechamento antes do merge de epico na `main`.
20. F18 - Rastreabilidade Reversa de Codigo (`trace`)
    - Pre-requisitos diretos: I01 (storage), A01 (`NeutralState`), F08 (tasks em `specs/`) e convencao `# sdd-task:` fiscalizada em F17.
    - Desbloqueia: auditoria reversa de origem de classes e funcoes no codigo-fonte.
21. F24 - Listagem e Metricas Consolidadas (`list` e `report`)
    - Pre-requisitos diretos: U01 (`spec_version`, `task_type`, `test_hash`, `implemented`), U02 (integridade de hashes vs. `--allow-test-edit`), A01 (`NeutralState`), F11, F14.
    - Desbloqueia: painel de acompanhamento de qualidade e estabilidade de contratos.
22. F25 - Geracao de Changelog de Epico (`changelog`)
    - Pre-requisitos diretos: U01 (`spec_version`, `task_type`, `implemented`), A01 (`NeutralState`), F11.
    - Desbloqueia: geracao automatica de resumo para Pull Request/merge na `main`.

#### Onda 5: Roteamento Dual, Diagnostico de Ambiente e Distribuicao
Objetivo: expor a interface dual para humanos e agentes, padronizar codigos de saida de erro da maquina de estados e empacotar o scaffolding completo.
23. F02 - Roteamento Dual de CLI (`sdd` e `sdd_agent`)
    - Pre-requisitos diretos: todos os orquestradores das Ondas 0 a 4 implementados e excecoes de estado (`InvalidWorkflowStateError` -> exit code 1; `CorruptedWorkflowStateError` -> exit code 2).
    - Desbloqueia: consumo estruturado em JSON sem prompts interativos pelos agentes de IA (Fase 2).
    - Motivo da ordem: consolida os dois entrypoints (`sdd` e `sdd_agent`) sobre os contratos definitivos de input/output e tratamento uniforme de falhas de portao e corrupcao.
24. F05 - Diagnostico de Ambiente (`doctor`)
    - Pre-requisitos diretos: F01 (configuracao), I01 (Git, environment, runner), A01 (`NeutralState`), F02 (versao do pacote).
    - Desbloqueia: validacao integrada de saude do ambiente e compatibilidade CLI vs. skills.
25. F03 - Inicializacao de Projeto (`init`)
    - Pre-requisitos diretos: I01 (storage/resource loader), A01 (`NeutralState`), F01 (template `AGENTS.md`/`CLAUDE.md`) e todos os templates + 11 `SKILL.md` definitivos empacotados em `resources/`.
    - Desbloqueia: instalacao do fluxo SDD v2 em novos repositorios e projetos brownfield.
26. F04 - Atualizacao de Skills (`update`)
    - Pre-requisitos diretos: I01 (resource loader), A01 (`NeutralState`) e F03 (estrutura de destino `.agents/skills/` e `.claude/skills/`).
    - Desbloqueia: atualizacao cirurgica das skills em repositorios existentes a cada nova release no PyPI.

---

### 5. Gargalos Criticos vs. Trilhas Paralelizaveis

- Caminho critico (gargalos estruturais): `U01 + I01 (BranchContextLoader) + D01 (State Machine) + A01 (BaseOrchestrator) -> F01 (Config) -> F06/F07 (Epic/Spec) -> F12 (sync) -> F08 (init-task) -> F10 (approve) -> F14 (test) -> F13 (gate) / F11 (mark-implemented) -> F20/F21 (status/next) -> F02 (sdd_agent)`.
- Trilhas que podem ser desenvolvidas em paralelo:
  - Na Onda 0: `U01` (YAML/painel), `U02` (SHA-256), `U03` (backpressure) e o nucleo puro de `D01` (`AbstractState`, `NeutralState`, `ValidateStateInvariants`, `EvaluateCurrentState`, `AssertCommandState`) nao tem dependencia entre si.
  - Na Onda 2: `F14` (`test`), `F16` (`diff`), `F19` (`check-refs`) e `F17` (`check-arch`) podem ser desenvolvidos em paralelo assim que a Onda 1 estiver concluida.
  - Na Onda 4: `F18` (`trace`), `F23` (`loose-ends`), `F24` (`list`/`report`) e `F25` (`changelog`) sao independentes entre si e podem ser executados em qualquer ordem apos F11 e F20.

---

## Referencias

- Arquitetura da maquina de estados e gates: `NOTA_20261212_arquitetura_maquina_estados_e_gates`
- Escopo e casos de uso: `NOTA_20261211_planejamento_escopo_funcionalidades_toolkit`
- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- Empacotamento PyPI: `NOTA_20261210_empacotamento_shipping_cli_pypi`
- Padroes Python e novos comandos CLI: `NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd`
- Roteamento dual CLI: `NOTA_20261210_roteamento_cli_sdd_agent_e_skills`
