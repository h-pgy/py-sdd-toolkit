# Planejamento Minimo de Escopo e Casos de Uso: py-sdd-toolkit

- Data: 2026-12-11
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #escopo, #planejamento, #bootstrap, #cli, #sdd-agent, #casos-de-uso

---

## Contexto e Motivacao

Para evitar dependencia circular durante a criacao do `py-sdd-toolkit` (usar skills que exigem comandos da CLI `sdd` / `sdd_agent` antes de o pacote existir), o desenvolvimento segue tres fases:
1. Fase 0 (Bootstrap sem CLI): remover temporariamente qualquer referencia aos comandos `sdd` / `sdd_agent` nas skills (versao stripped), enviando-as ao repositorio GitHub do toolkit para guiar o desenvolvimento inicial via SDD manipulando arquivos Markdown/YAML e comandos nativos (`pytest`, `ruff`, `mypy`, `git diff`).
2. Fase 1 (Construcao e Validacao do Toolkit): desenvolver cada epico e funcionalidade do `py-sdd-toolkit` listados abaixo utilizando as skills stripped e dogfooding arquitetural.
3. Fase 2 (Integracao Final): apos o pacote estar implementado e validado, atualizar as skills para delegar a governanca deterministica a `sdd_agent` e incluir a skill `sdd-cli`.

---

## Conteudo / Decisao / Regras

### 1. Nucleo Arquitetural, Configuracao e Roteamento Dual

#### F01. Leitura e Validacao de Configuracao (`AGENTS.md` / `CLAUDE.md`)
- Escopo: Parser deterministico do bloco `<!-- SDD-CONFIG-START -->` para extrair `SDD_TEST_CMD` e `SDD_CHECK_CMD`, com bloqueio fail-fast caso `SDD_TEST_CMD` esteja ausente ou vazio.
- Caso de uso: Impedir que agentes de IA chutem comandos de teste ou linter, garantindo que toda validacao execute a suite oficial configurada no repositorio.

#### F02. Roteamento Dual de CLI (`sdd` e `sdd_agent`)
- Escopo: Dois entrypoints no `pyproject.toml`: `sdd` (saida formatada para humanos no terminal) e `sdd_agent` (saida JSON deterministica por padrao, sem prompts interativos, voltada a agentes de IA).
- Caso de uso: Permitir que desenvolvedores operem o fluxo no terminal de forma legivel enquanto agentes (Antigravity, Claude Code) consomem contratos JSON estruturados sem parsing de texto.

---

### 2. Setup, Inicializacao e Diagnostico (`scaffold` e `doctor`)

#### F03. Inicializacao de Projeto (`sdd init` / `sdd_agent init`)
- Escopo: Materializacao no repositorio alvo Python (`--target agents|claude|all`) de `.agents/skills/` e/ou `.claude/skills/` (com symlinks relativos no modo `all`), `AGENTS.md`/`CLAUDE.md`, diretorio `specs/` e entrada `.sdd/` no `.gitignore`.
- Caso de uso: Configurar um repositorio novo ou brownfield para operar com SDD v2 em nivel estritamente de projeto, sem alterar configuracoes globais da maquina.

#### F04. Atualizacao de Skills (`sdd update` / `sdd_agent update`)
- Escopo: Substituicao cirurgica apenas dos arquivos `SKILL.md` empacotados (`sdd-*`), suportando `--target` e `--dry-run`, preservando `AGENTS.md` e skills customizadas do projeto.
- Caso de uso: Atualizar as regras do fluxo SDD nos projetos existentes quando novas versoes do `py-sdd-toolkit` forem publicadas no PyPI sem sobrescrever regras locais.

#### F05. Diagnostico de Ambiente (`sdd doctor` / `sdd_agent doctor`)
- Escopo: Verificacao de repositorio Git valido, branch ativa diferente de `main`, bloco de configuracao valido, disponibilidade dos executaveis de teste/linter e compatibilidade entre versao do pacote e skills instaladas.
- Caso de uso: Validar rapidamente se o ambiente local e o repositorio estao prontos antes de iniciar um ciclo de desenvolvimento assistido por IA.

#### F06. Criacao de Epico (`sdd new-epic` / `sdd_agent new-epic`)
- Escopo: Criacao da branch Git do epico e do diretorio `specs/<epico>/`.
- Caso de uso: Iniciar um novo epico pelo desenvolvedor humano garantindo o alinhamento 1:1 entre a pasta de especificacoes e a branch Git.

---

### 3. Ciclo de Vida de Artefatos e Maquina de Estados (`lifecycle` e `state_machine`)

#### F07. Inicializacao de Spec (`sdd init-spec` / `sdd_agent init-spec`)
- Escopo: Validacao fail-fast de que a branch Git atual e `<epico>` e criacao idempotente da pasta da spec e de `IDEACAO.md` a partir dos templates empacotados, configurando `requires_ui_mock` (`--ui-mock`).
- Caso de uso: Abrir uma nova funcionalidade (ou subdividir um epico durante a ideacao) sem risco de criar artefatos na branch `main` ou em epico errado.

#### F08. Inicializacao de Task e Fast-Track (`sdd init-task` / `sdd_agent init-task`)
- Escopo: Criacao da `TASK.md` gravando automaticamente no YAML `task_type`, `spec_version` vigente da `SPEC.md`, dependencias (`--depends-on`) e flag `--fast-track`, acionando sincronizacao da `SPEC.md`.
- Caso de uso: Fatiar uma `SPEC.md` aprovada em tarefas executaveis, converter itens aprovados do `REVIEW.md` ou abrir correcoes e refatoracoes rapidas ligadas a uma spec existente.

#### F09. Versionamento de Contrato (`sdd bump-spec` / `sdd_agent bump-spec`)
- Escopo: Incremento de `spec_version` na `SPEC.md` ativa.
- Caso de uso: Registrar evolucoes ou mudancas de contrato exigidas por uma nova task.

#### F10. Aprovacao Humana Atomica (`sdd approve` / `sdd_agent approve`)
- Escopo: Registro da aprovacao no frontmatter de artefatos Markdown (`IDEACAO.md`, `MOCK.md`, `SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`). Quando executado em `SPEC.md`, grava `base_commit` (`git rev-parse HEAD`) se ainda estiver vazio.
- Caso de uso: Formalizar gates de decisao humana de forma atomica e estabelecer o commit-base exato para o diff consolidado da revisao futura.

#### F11. Fechamento e Validacao de Implementacao (`sdd mark-implemented` / `sdd_agent mark-implemented`)
- Escopo: Transicao controlada para concluido:
  - `TESTS.md`: roda `SDD_TEST_CMD` exigindo falha controlada (fase Red com stubs), calcula e grava os hashes SHA-256 dos testes.
  - `TASK.md`: valida a integridade dos hashes de teste, roda `SDD_TEST_CMD` (100% verde) e `SDD_CHECK_CMD` (limpo) e sincroniza `SPEC.md`.
  - `SPEC.md`: verifica todas as tasks concluidas e `REVIEW.md` sem pendencias, roda `SDD_TEST_CMD` e `SDD_CHECK_CMD` e encerra a spec.
- Caso de uso: Garantir que nenhuma etapa ou tarefa seja dada como concluida sem passar pelas travas deterministicas de teste, lint e integridade de hash.

#### F12. Sincronizacao do Painel da Spec (`sdd sync` / `sdd_agent sync`)
- Escopo: Recalculo automatico da tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` na `SPEC.md`, refletindo status, `task_type` e `spec_version` de cada task.
- Caso de uso: Manter o painel de progresso da `SPEC.md` sempre fiel ao estado real dos arquivos em `tasks/`, eliminando edicao manual propensa a erro.

---

### 4. Gates Deterministicos e Controle de Qualidade (`gate` e `quality`)

#### F13. Verificacao de Pre-Condicoes por Etapa (`sdd gate` / `sdd_agent gate`)
- Escopo: Validacao deterministica antes de cada etapa (`--stage mock|planning|breakdown|tdd|implementation|review|refactor`), checando branch `<epico>`, aprovacao de insumos anteriores, compatibilidade de `spec_version`, integridade de hashes SHA-256 e baseline verde da suite.
- Caso de uso: Bloquear em fail-fast qualquer tentativa de iniciar uma etapa do fluxo SDD com pre-requisitos ausentes, branch errada ou regressao na suite de testes.

#### F14. Execucao de Testes com Contrapressao (`sdd test` / `sdd_agent test`)
- Escopo: Wrapper sobre `SDD_TEST_CMD` que suprime logs verbosos no sucesso (retornando linha unica ou JSON enxuto) e, na falha, salva o log bruto em `.sdd/logs/` retornando apenas os blocos de erro e falhas.
- Caso de uso: Preservar a janela de contexto dos agentes de IA durante ciclos iterativos de TDD e implementacao.

#### F15. Execucao de Linter e Analise Estatica (`sdd check` / `sdd_agent check`)
- Escopo: Wrapper sobre `SDD_CHECK_CMD` combinado com `check-arch`, aplicando contrapressao de contexto (saida minima no sucesso e apenas apontamentos objetivos na falha).
- Caso de uso: Validar estilo, tipagem estatica e regras arquiteturais do projeto antes do fechamento de qualquer task.

#### F16. Diff Consolidado da Spec (`sdd diff` / `sdd_agent diff`)
- Escopo: Execucao do `git diff` do codigo alterado na rodada, ignorando `specs/`.
- Caso de uso: Fornecer a `sdd-review` o conjunto exato de alteracoes de codigo produzidas em todas as tasks da rodada para revisao adversarial.

---

### 5. Validacao Arquitetural Estatica e Rastreabilidade (`check-arch`, `trace`, `check-refs`)

#### F17. Auditoria Estatica de Arquitetura Python (`sdd check-arch` / `sdd_agent check-arch`)
- Escopo: Analisador baseado em `ast` e `git diff` que verifica: direcao de dependencias entre camadas, proibicao de imports horizontais entre operacoes, ausencia de `import *` e I/O em `__init__.py`, isolamento por task e presenca do comentario `# sdd-task:`.
- Caso de uso: Impor deterministicamente os padroes universais de arquitetura limpa e rastreabilidade sem depender da memoria ou disciplina do LLM.

#### F18. Rastreabilidade Reversa de Codigo (`sdd trace` / `sdd_agent trace`)
- Escopo: Leitura dos marcadores `# sdd-task:` em um arquivo `.py` cruzada com os artefatos em `specs/` para listar quais specs e tasks criaram ou alteraram o arquivo.
- Caso de uso: Permitir auditoria rapida da origem e motivacao de qualquer trecho de codigo durante manutencao, debugging ou revisao.

#### F19. Verificacao de Ponteiros de Codigo (`sdd check-refs` / `sdd_agent check-refs`)
- Escopo: Validacao de que os ponteiros `arquivo:linha` e simbolos registrados em `CODIGO_RELACIONADO.md` e `TASK.md` continuam existindo e correspondendo ao codigo atual.
- Caso de uso: Detectar ponteiros desatualizados antes de iniciar uma task (`sdd-tdd` ou `sdd-implementation`), evitando que o agente edite ou estenda simbolos deslocados.

---

### 6. Observabilidade, Roteamento de Fluxo e Documentacao

#### F20. Diagnostico de Estado e Contexto Ativo (`sdd status` e `sdd current`)
- Escopo: `sdd status <spec_dir>` inspeciona o estado completo de uma spec (artefatos, tasks por tipo, `spec_version`, `REVIEW.md` e branch); `sdd current` cruza a branch Git ativa com `specs/` para identificar automaticamente o epico, a spec e a task em curso.
- Caso de uso: Permitir que `sdd-workflow` recupere imediatamente o contexto exato apos um `/clear` sem que o usuario precise informar caminhos manualmente.

#### F21. Resolucao de Proxima Acao (`sdd next` / `sdd_agent next`)
- Escopo: Resolucao do grafo de dependencias (`depends_on`) da spec ativa (ou informada) para apontar a proxima task desbloqueada, seus ponteiros de reuso e a skill exata a acionar (`sdd-tdd`, `sdd-implementation`, `sdd-refactor` ou `sdd-review`).
- Caso de uso: Automatizar o roteamento de proxima entrega em specs com multiplas tasks interdependentes.

#### F22. Validacao de Grafo de Dependencias (`sdd graph` / `sdd_agent graph`)
- Escopo: Validacao de aciclicidade (DAG) entre as tasks de uma spec e exibicao da ordem topologica destacando trilhas paralelas e gargalos.
- Caso de uso: Garantir que o fatiamento gerado por `sdd-breakdown` nao possua dependencias circulares antes da execucao.

#### F23. Deteccao de Pontas Soltas (`sdd loose-ends` / `sdd_agent loose-ends`)
- Escopo: Varredura no repositorio (ou epico) identificando tasks nao implementadas, specs com tasks concluidas pendentes de `sdd-review` ou fechamento final, itens `[x]` em `REVIEW.md` ainda nao convertidos em tasks, rascunhos antigos e branches de epico 100% concluidas ainda nao mergeadas.
- Caso de uso: Evitar trabalho esquecido ou specs abertas antes de encerrar um epico e realizar o merge na `main`.

#### F24. Listagem e Metricas Consolidadas (`sdd list` e `sdd report`)
- Escopo: `sdd list` exibe visao resumida de epicos, specs e progresso; `sdd report [<epico>]` consolida indicadores do projeto/epico (specs concluidas vs. abertas, media de `spec_version`, distribuicao por `task_type`, media de testes por task e cobertura de testes).
- Caso de uso: Acompanhar a evolucao, estabilidade de contratos e qualidade das entregas assistidas por IA ao longo do tempo.

#### F25. Geracao de Changelog de Epico (`sdd changelog` / `sdd_agent changelog`)
- Escopo: Consolidacao em Markdown limpo de todas as `SPEC.md` concluidas de um epico, suas versoes (`spec_version`) e entregas classificadas por funcionalidades, bugfixes e refatoracoes.
- Caso de uso: Gerar automaticamente a descricao estruturada de Pull Request ou release notes ao integrar a branch `<epico>` na `main`.

---

## Referencias

- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- Empacotamento PyPI: `NOTA_20261210_empacotamento_shipping_cli_pypi`
- Padroes Python e novos comandos CLI: `NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd`
- Roteamento dual CLI: `NOTA_20261210_roteamento_cli_sdd_agent_e_skills`
