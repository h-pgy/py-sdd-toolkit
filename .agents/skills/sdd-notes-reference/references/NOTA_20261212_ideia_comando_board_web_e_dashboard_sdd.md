# Ideia de Funcionalidade Futura: Servidor Web Leve com Quadro Kanban (Maquina de Estados) e Dashboard no py-sdd-toolkit

- Data: 2026-12-12
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #ideia, #backlog-futuro, #kanban, #dashboard, #state-machine, #observabilidade, #cli

---

## Contexto e Motivacao

Registrar como funcionalidade futura (backlog pos-nucleo do `py-sdd-toolkit`) um novo comando na CLI `sdd` capaz de subir um servidor web local leve para inspecao visual do andamento do projeto. Embora os agentes de IA operem via `sdd_agent` com saida JSON e desenvolvedores tenham comandos de terminal (`sdd list`, `sdd status`, `sdd report`, `sdd graph`), uma interface visual inspirada em quadros estilo Jira facilita o acompanhamento humano de multiplos epicos, specs e tasks sem exigir ferramentas externas ou sincronizacao manual.

## Conteudo / Decisao / Regras

### 1. Comando Proposto e Perfil Arquitetural

- Comando sugerido: `sdd serve` (ou `sdd ui` / `sdd board`), com opcoes como `--port` e `--open`.
- Politica de estado: Comando utilitario de leitura (read-only), declarado com `NeutralState` na maquina de estados para permitir inspecao a qualquer momento, inclusive em branches protegidas (`main`) ou quando houver bloqueios de fluxo.
- Fonte unica da verdade: Nenhuma persistencia paralela (sem banco de dados proprio ou `state.json`). Toda a visualizacao e derivada em tempo real a partir da leitura dos arquivos em `specs/` e do contexto Git, reutilizando diretamente os servicos de dominio existentes (`state_machine`, `report`, `graph` e `loose-ends`).
- Implementacao leve: Servidor HTTP local embutido (ex.: `http.server` / ASGI minimo ou micro-aplicacao server-side leve com htmx) empacotado no proprio toolkit sem adicionar dependencias pesadas ao nucleo da CLI.

### 2. Quadro Kanban Guiado pela Maquina de Estados (Visao Estilo Jira)

- Agrupamento hierarquico: Filtro e navegacao por epico (`specs/<epico>/`) e por spec (`<NN_nome_spec>/`), exibindo todas as tasks vinculadas.
- Definicao dinamica das colunas (lanes): As colunas do quadro correspondem diretamente aos estados definidos na maquina de estados do toolkit (`TaskState` para o quadro de tasks e `SpecState` para uma visao macro de funcionalidades):
  - Lanes de Tasks (`TaskState`): `TASK_BLOCKED` (bloqueada por `depends_on` ou `spec_version`), `TASK_DRAFT`, `TDD_PENDING`, `TDD_RED_PENDING`, `IMPLEMENTATION_READY` / `REFACTOR_READY` e `TASK_DONE`.
  - Lanes de Specs (`SpecState`): `IDEATION`, `UI_MOCK`, `PLANNING`, `BREAKDOWN`, `EXECUTING_TASKS`, `REVIEW`, `READY_TO_CLOSE` e `DONE`.
- Conteudo dos cards: Identificador e titulo da task, tipo (`task`, `bugfix` ou `refactor`), `spec_version` vinculada, status de integridade do `test_hash`, dependencias (`depends_on`) e indicacao visual de bloqueios ou estados corrompidos (`CorruptedWorkflowStateError`).
- Natureza operacional: Inicialmente focado em visualizacao e diagnostico deterministico (read-only), mantendo as transicoes de estado controladas pelos comandos auditaveis da CLI (`sdd approve`, `sdd mark-implemented`) e pelos gates do fluxo.

### 3. Dashboard de Andamento do Projeto

Consolidacao visual dos indicadores ja calculados pelos comandos de observabilidade (`sdd report`, `sdd list` e `sdd loose-ends`):
- Progresso geral do projeto e percentual de conclusao por epico e por spec.
- Distribuicao de entregas por tipo de tarefa (funcionalidades, bugfixes e refatoracoes).
- Indicadores de estabilidade de contrato (evolucao e media de `spec_version` por spec).
- Indicadores de qualidade e disciplina TDD (media de testes por task, taxa de integridade de `test_hash` vs. uso de `--allow-test-edit`).
- Mapa de gargalos e caminho critico derivado do grafo de dependencias (`sdd graph`) e alerta de pontas soltas (`sdd loose-ends`).

### 4. Encaixe no Planejamento de Implementacao

- Prioridade: Backlog futuro (pos-Fase 2 de integracao final do `py-sdd-toolkit`), a ser desenvolvido somente apos a estabilizacao do nucleo da maquina de estados, dos gates e dos comandos de observabilidade em CLI (`sdd report`, `sdd graph`, `sdd loose-ends`).

## Referencias

- Planejamento de escopo e funcionalidades: `NOTA_20261211_planejamento_escopo_funcionalidades_toolkit`
- Ordem de implementacao e DAG do toolkit: `NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit`
- Arquitetura da maquina de estados e gates: `NOTA_20261212_arquitetura_maquina_estados_e_gates`
- Padroes Python e comandos de observabilidade: `NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd`
