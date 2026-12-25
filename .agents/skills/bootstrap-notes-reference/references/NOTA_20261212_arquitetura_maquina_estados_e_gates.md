# Arquitetura Estrategica da Maquina de Estados e Gates Deterministicos (py-sdd-toolkit)

- Data: 2026-12-12
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #state-machine, #arquitetura, #gates, #governanca, #cli

---

## Contexto e Motivacao

Consolidar as decisoes estrategicas de arquitetura da maquina de estados do `py-sdd-toolkit` antes da elaboracao da `SPEC.md` correspondente. O desenho endereca cinco preocupacoes centrais no desenvolvimento assistido por agentes de IA:
- Impedir que agentes pulem etapas obrigatorias do fluxo (como avancar da ideacao para a implementacao sem spec aprovada, ou encerrar uma task sem passar pela fase Red do TDD).
- Evitar dessincronizacao de metadados eliminando qualquer arquivo de estado paralelo (como `state.json`).
- Desacoplar a logica de governanca e ciclo de vida da logica interna de cada comando da CLI, permitindo adicionar novos estados e regras de verificacao sem modificar os orquestradores existentes.
- Suportar interrupcoes e desenvolvimento paralelo por meio de troca de branches Git, mantendo cada fluxo isolado e ancorado no epico da branch ativa.
- Separar bloqueios normais de fluxo (tentativa prematura de avanco em um repositorio integro) de estados corrompidos (contradicoes estruturais entre artefatos e flags YAML), travando imediatamente comandos dependentes de estado em caso de inconsistencia.

## Conteudo / Decisao / Regras

### 1. Estado Derivado em Tempo de Execucao

A maquina de estados nao mantem persistencia propria. O estado vigente e calculado deterministicamente a cada invocacao a partir de um contexto imutavel (`BranchContext`) construido pela camada de integracao com base na branch Git ativa, na existencia fisica dos artefatos em `specs/` e nos campos YAML do frontmatter (`approved`, `implemented`, `requires_ui_mock`, `spec_version`, `base_commit`, `task_type`, `test_hash` e `depends_on`).

### 2. Modelagem Hierarquica (Spec e Task)

Para acomodar multiplas tarefas dentro de uma mesma funcionalidade e fluxos de fast-track (`bugfix` e `refactor`) apos a entrega inicial, a avaliacao e dividida em dois niveis acoplados:
- Ciclo de vida da Spec (`SpecState`): cobre desde a ausencia de spec (`NO_SPEC`) ate o encerramento (`DONE`), passando por `IDEATION`, `UI_MOCK`, `PLANNING`, `BREAKDOWN`, `EXECUTING_TASKS`, `REVIEW` e `READY_TO_CLOSE`.
- Ciclo de vida da Task (`TaskState`): avaliado durante `EXECUTING_TASKS`, distinguindo tarefas bloqueadas por dependencia ou versao de spec (`TASK_BLOCKED`), rascunho (`TASK_DRAFT`), pendencia de especificacao ou execucao Red de testes (`TDD_PENDING`, `TDD_RED_PENDING`), prontidao para implementacao ou refatoracao (`IMPLEMENTATION_READY`, `REFACTOR_READY`) e conclusao (`TASK_DONE`).

### 3. Taxonomia de Comandos e Politica Declarativa de Entrada

Existe uma separacao explicita entre a maquina de estados (dominio puro em `services/domain/state_machine/`) e os comandos (orquestradores em `app/orchestrators/`). Todo comando declara de forma declarativa sua politica de entrada por meio de uma tupla de estados aceitos (`required_states`):
- Comandos utilitarios (estado neutro): declaram `NeutralState`, um estado livre que aprova a execucao incondicionalmente. Abrange setup e diagnostico (`init`, `update`, `doctor`), execucao tecnica isolada (`test`, `check`, `check-arch`, `check-refs`) e observabilidade global (`list`, `report`, `loose-ends`, `trace`, `changelog`).
- Comandos de dominio (estados restritos): declaram subclasses concretas de `AbstractState` (como `EpicBranchActiveState`, `IdeationApprovedState` e `SpecApprovedState`). Uma classe base de orquestrador aciona automaticamente a verificacao da maquina de estados antes de executar a logica especifica do comando.

### 4. Ancoragem na Branch Git e Isolamento de Contexto Paralelo

Toda resolucao de estado parte obrigatoriamente da branch Git ativa:
- O nome da branch ativa identifica o epico correspondente em `specs/<active_branch>/`. Branches protegidas (`main`, `master`, `HEAD`) bloqueiam imediatamente comandos de dominio.
- Multiplas specs na mesma branch sao avaliadas de forma isolada: quando um caminho especifico e informado, apenas o subgrafo daquela spec e inspecionado, tolerando outras specs pausadas no mesmo epico.
- Comandos implicitos sem caminho (`current` e `next`) filtram apenas as specs abertas (`implemented: false`) da branch ativa. Se houver mais de uma spec aberta na mesma branch, a CLI exige desambiguacao explicita em vez de adivinhar o alvo.

### 5. Extensibilidade via Contrato Abstrato e Submodulos Granulares

Para facilitar a criacao de novos estados e checagens sem alterar o motor de despacho:
- O dominio define uma classe abstrata base (`AbstractState`) que encapsula a verificacao de violacoes e a indicacao do proximo comando recomendado, alem da implementacao concreta de `NeutralState`. Estados concretos podem compor as verificacoes de estados anteriores por heranca ou composicao.
- Seguindo a arquitetura granular do projeto, o dominio `state_machine` e dividido em submodulos autocontidos com seus proprios modelos, excecoes e servicos callable: `validate_invariants`, `evaluate_current_state` e `assert_command_state`.

### 6. Pipeline em Duas Fases e Segregacao de Erros (Portao vs. Corrupcao)

Antes de liberar qualquer comando que nao seja estritamente neutro, a maquina de estados executa duas etapas sequenciais:
- Fase 1 (Validacao de Invariantes): verifica contradicoes impossiveis no repositorio (como artefatos downstream aprovados ou implementados sem upstream aprovado, tasks vinculadas a spec nao aprovada, `TESTS.md` em task de refactor, ou tasks concluidas com dependencias pendentes). Qualquer violacao dispara `CorruptedWorkflowStateError` (`exit code 2` na CLI), travando todos os comandos dependentes de estado ate revisao humana, enquanto comandos utilitarios neutros continuam disponiveis para diagnostico.
- Fase 2 (Validacao de Portao): executada apenas se o estado estiver integro. Verifica se o contexto atual satisfaz os estados exigidos pelo comando. Caso contrario, dispara `InvalidWorkflowStateError` (`exit code 1` na CLI), informando os motivos do bloqueio e o comando recomendado para o agente seguir o fluxo correto.

## Referencias

- Planejamento de escopo: `NOTA_20261211_planejamento_escopo_funcionalidades_toolkit`
- Ordem de implementacao e DAG: `NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit`
- Padroes de arquitetura Python: `NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd`
- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
