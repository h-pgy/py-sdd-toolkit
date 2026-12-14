# Arquitetura SDD v2 (Abstrata e Portavel): Spec/Tasks, Atomic Design, Fast-Track, Review/Refactor e Governanca por CLI (py-sdd-toolkit)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skills, #tdd, #atomic-design, #fast-track, #governanca-deterministica, #agents-md, #brownfield, #aci, #backpressure, #spec-versioning, #review, #refactor, #git-branch, #py-sdd-toolkit

---

## Contexto e Motivacao

Consolidacao final da arquitetura generica e portavel de Spec-Driven Development (SDD v2), distribuida via pacote PyPI `py-sdd-toolkit` (comando `sdd`), com otimizacao pratica na camada de execucao para a stack Python do autor (`uv run pytest`, `ruff` como linter principal e `mypy` complementar, sobrescreviveis via `AGENTS.md` / `CLAUDE.md`). Separa especificacao macro (funcionalidade) de execucao granular (tasks tipadas como `task | bugfix | refactor`), adota ciclo de vida spec-anchored com versionamento explicito em conflito de contrato, politica de 1 branch por epico (nome exato `<epico>`) e 1 commit humano por task, revisao adversarial pos-tasks (`sdd-review` + `REVIEW.md` enxuto dividido em Bugfixes e Refatoracao), refatoracao isolada com protecao estrita de testes via hash (`sdd-refactor`), descoberta transversal de codigo relacionado, Atomic Design completo, contrapressao de contexto (backpressure), contrato de Agent-Computer Interface (ACI) e referencia arquitetural por Progressive Disclosure em `docs/references/architecture.md`.

## Conteudo / Decisao / Regras

### 1. Fronteira de Reuso (Pacote py-sdd-toolkit vs. Projeto Alvo)

- Pacote `py-sdd-toolkit` (distribuido no PyPI e executado via `uvx` ou `uv tool install`): centraliza o motor deterministico de governanca (CLI `sdd`), os templates canonicos de Markdown (`IDEACAO`, `MOCK`, `CODIGO_RELACIONADO`, `SPEC`, `TASK`, `TESTS`, `REVIEW`), o template inicial de `docs/references/architecture.md` e os 10 arquivos declarativos `SKILL.md` empacotados em `resources/`.
- Skills declarativas no projeto alvo (`.agents/skills/` e/ou `.claude/skills/`): contem exclusivamente os 10 arquivos `SKILL.md`, sem scripts `.py` soltos nem templates duplicados dentro das pastas de skills.
- Projeto alvo (`AGENTS.md` / `CLAUDE.md` + `docs/references/`): define stack, arquitetura (`docs/references/architecture.md`), convencoes de testes (`docs/references/testing.md`), localizacao do catalogo de Design System (`docs/references/design-system.md`), comando oficial de testes (`SDD_TEST_CMD`), comando de linter/analise estatica (`SDD_CHECK_CMD`), politica de 1 branch por epico (`<epico>`) e proibicao estrita de commits automaticos por IA. O `AGENTS.md` / `CLAUDE.md` raiz permanece enxuto (meta abaixo de 60 a 120 linhas) e aciona `docs/references/architecture.md` via Progressive Disclosure sempre que novos modulos forem planejados ou implementados.

### 2. Estrutura de Diretorios (Epico -> Spec -> Tasks), Branching e Ciclo de Vida da Spec

- Politica de Branch e Commits:
  - Cada epico em `specs/<epico>/` corresponde a uma branch Git com o nome exato `<epico>` (sem prefixos como `epic/`).
  - A CLI `sdd` (`init-spec` e `gate`) verifica `git rev-parse --abbrev-ref HEAD` e bloqueia (fail-fast) caso o repositorio esteja na `main` ou em outra branch divergente do `<epico>`, imprimindo o comando Git exato (`git checkout -b <epico>` ou `git checkout <epico>`) para o desenvolvedor humano executar.
  - O desenvolvedor humano realiza 1 commit por task concluida dentro da branch do epico.
  - Ao aprovar a `SPEC.md` (`sdd approve`), a CLI grava automaticamente `base_commit: <hash>` (via `git rev-parse HEAD`) no frontmatter da `SPEC.md`, permitindo gerar o diff consolidado da spec mesmo com multiplos commits de task.
- Estrutura canonica:
  - `specs/<epico>/<NN_nome_spec>/IDEACAO.md`
  - `specs/<epico>/<NN_nome_spec>/MOCK.md` e `mock.html` (condicional quando `requires_ui_mock: true`)
  - `specs/<epico>/<NN_nome_spec>/CODIGO_RELACIONADO.md` (artefato utilitario padronizado gerado/atualizado por `sdd-code-discovery` contendo apenas codigo existente relacionado, sem gate proprio de aprovacao)
  - `specs/<epico>/<NN_nome_spec>/SPEC.md` (contrato macro ativo da funcionalidade com `spec_version: <N>` e `base_commit: <hash>` no frontmatter + referencia ao codigo relacionado + bloco sincronizado automaticamente de controle das tasks)
  - `specs/<epico>/<NN_nome_spec>/SPEC_v<N>.md` (snapshots historicos gerados automaticamente via `sdd bump-spec` quando uma nova task exige alterar contratos da spec vigente)
  - `specs/<epico>/<NN_nome_spec>/REVIEW.md` (relatorio enxuto da revisao adversarial dividido diretamente em Bugfixes (B1...) e Refatoracao (R1...), agrupados por blocos tematicos com checkboxes para aprovacao seletiva humana)
  - `specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md` (escopo autocontido, `task_type: task | bugfix | refactor` e `spec_version: <N>` gravados automaticamente no frontmatter YAML, dependencias, referencia a `CODIGO_RELACIONADO.md` com os ponteiros de reuso da task e escopo de criacao/alteracao definido pelo breakdown)
  - `specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TESTS.md` (plano de testes da task sem codigo, alvo esperado de 5 e maximo de 10 testes, com registro de caminho e hash SHA-256 do arquivo de teste; nao se aplica a tasks com `task_type: refactor`)
- Politica de ciclo de vida (Spec-Anchored com Versionamento):
  - A `SPEC.md` permanece viva como ancora da funcionalidade ao longo de sua evolucao. Bugfixes, refatoracoes e mudancas triviais entram como novas tasks na spec relacionada (`task_type: bugfix`, `task_type: refactor` ou `task_type: task`).
  - Toda `TASK.md` registra no frontmatter YAML a `spec_version` vigente da `SPEC.md` no momento de sua criacao (preenchida automaticamente pelo `sdd init-task`), garantindo rastreabilidade exata entre cada entrega e a versao do contrato (`SPEC.md` ativa ou `SPEC_v<N>.md`).
  - Se uma nova task contradisser algo definido na `SPEC.md`, a skill `sdd-breakdown` aciona `sdd bump-spec <spec_dir>` para salvar a versao anterior (`SPEC_v1.md`, etc.), incrementa `spec_version` na `SPEC.md` ativa, atualiza o contrato e solicita nova aprovacao humana antes de seguir. Tasks ja implementadas preservam sua `spec_version` historica; tasks pendentes com `spec_version` defasada sao sinalizadas pelo `sdd gate` para revisao antes da execucao.
  - Excecao para legado sem spec: caso uma mudanca pequena ou bugfix recaia sobre codigo legado que ainda nao possui `SPEC.md`, nao se cria uma spec artificial sem proposito maior; o usuario avalia caso a caso se resolve fora da cerimonia completa do SDD.

### 3. Conjunto de Skills Portaveis (9 de Fluxo + 1 Utilitaria Transversal)

Skills de fluxo:
1. `sdd-workflow`: Orquestrador master. Consulta `sdd status` (ou `sdd next`) antes de rotear qualquer etapa, exige `SDD_TEST_CMD` e `SDD_CHECK_CMD` no `AGENTS.md` (fail-fast), impoe validacao da branch `<epico>`, proibe commits por IA, aciona a CLI `sdd` como caixa-preta e orienta limpeza de contexto (`/clear`) e checkpoints humanos de Git entre etapas.
2. `sdd-ideation`: Etapa 1. Descoberta de baixo atrito (Sim/Nao, opcoes numeradas), leitura de ideacao pre-existente, subdivisao proativa de escopos grandes e definicao de `requires_ui_mock`.
3. `sdd-ui-mock`: Etapa 1.5 (condicional). Acionada quando `requires_ui_mock: true`. Aplica Atomic Design completo (Camada 0 de tokens minimos + 5 camadas: Atomos, Moleculas, Organismos, Templates e Paginas) e documenta o delta de novos itens em `MOCK.md`, sem ainda promover para o catalogo vivo do Design System.
4. `sdd-planning`: Etapa 2. Consulta obrigatoriamente `docs/references/architecture.md` (via `AGENTS.md` / `CLAUDE.md`) e aciona `sdd-code-discovery` para gerar `CODIGO_RELACIONADO.md` antes de consolidar a `SPEC.md` macro da funcionalidade (arquitetura, modulos, contratos, modelo de dados, integracoes e criterios de aceite macro), sem detalhar tasks nem testes unitarios. Somente apos aprovacao humana da `SPEC.md`, a CLI marca `IDEACAO.md` e `MOCK.md` como implementados de forma atomica, grava `base_commit` na `SPEC.md` e libera a promocao do delta visual ao catalogo vivo do Design System.
5. `sdd-breakdown`: Etapa 3. Agente separado que fatia a `SPEC.md` aprovada em tasks autocontidas e independentemente testaveis em `tasks/<NN_nome>/` (`task_type: task | bugfix | refactor` e `spec_version` no YAML), respeitando as regras estruturais de `docs/references/architecture.md`. Le `CODIGO_RELACIONADO.md` (acionando `sdd-code-discovery` sob demanda apenas se precisar complementar o levantamento), registra diretamente em cada `TASK.md` os ponteiros `arquivo:linha` de codigo existente a reutilizar e define o que cada task vai criar ou alterar. Tambem atua como ponto de entrada do fast-track (bugfixes, refatoracoes e mudancas triviais) e converte itens aprovados do `REVIEW.md` em tasks (`--type bugfix` para Bugfixes e `--type refactor` para Refatoracao). Caso uma nova task conflite com a `SPEC.md` vigente, versiona a spec (`bump-spec`), atualiza o contrato e pede nova aprovacao.
6. `sdd-tdd`: Etapa 4 (Red Phase, por task `task` ou `bugfix`; pulada para `task_type: refactor`). Roda a suite completa (`sdd gate` / `sdd test`) antes de escrever novos testes para garantir baseline 100% verde. Gera `TESTS.md` sem codigo (alvo de 5, maximo de 10 testes por task) para aprovacao humana. Cria stubs minimos (assinaturas vazias lancando `NotImplementedError` ou equivalente) para que o codigo importe/compile sem erro estrutural e o teste falhe exclusivamente nas assercoes. Registra o caminho e o hash SHA-256 do arquivo de teste via CLI.
7. `sdd-implementation`: Etapa 5 (Green Phase, por task `task` ou `bugfix`). Executa gate deterministico previo, consulta `docs/references/architecture.md` antes de criar ou alterar modulos, implementa apenas o codigo da task reutilizando os ponteiros mapeados e sem alterar os testes TDD (validado por hash SHA-256, com desbloqueio controlado via `--allow-test-edit` apenas sob autorizacao humana quando houver bug no proprio teste), executa validacoes iterativas via `sdd test` e `sdd check` (com teto de parada de 3 tentativas consecutivas sem avanco real), exige passagem integral da suite completa (`SDD_TEST_CMD`) e do linter (`SDD_CHECK_CMD`), sincroniza a `SPEC.md` e sugere checkpoint humano de commit (nunca faz refactor estrutural fora do escopo nem commita automaticamente).
8. `sdd-review`: Etapa 6 (Revisao Adversarial e Convergencia, por spec, em sessao limpa e modo somente leitura para codigo). Acionada quando todas as tasks da `SPEC.md` estao com `implemented: true`. Le `SPEC.md` e o diff consolidado retornado por `sdd diff <spec_dir>` em postura cetica e escreve `<spec_dir>/REVIEW.md` em formato enxuto dividido em Bugfixes (B1...) e Refatoracao (R1...), organizados por blocos tematicos com checkboxes. Se o usuario nao marcar nenhum item, libera o fechamento direto da `SPEC.md`.
9. `sdd-refactor`: Etapa 7 (Execucao de Refactor, por task com `task_type: refactor`). Consulta `docs/references/architecture.md` para garantir aderencia estrutural, executa exclusivamente os ajustes aprovados pelo usuario (originados da secao Refatoracao do `REVIEW.md` ou de fast-track), com proibicao absoluta de alterar qualquer arquivo de teste (validada de forma deterministica pela CLI `sdd` contra todos os hashes SHA-256 das tasks da spec, sem aceitar `--allow-test-edit`), mantendo `sdd test` verde e `sdd check` limpo (teto de 3 tentativas sem avanco real) e sugerindo checkpoint humano de commit.

Skill utilitaria transversal (nao e etapa do fluxo):
10. `sdd-code-discovery`: Puramente descritiva do codigo existente. Explora o repositorio e persiste/atualiza `<spec_dir>/CODIGO_RELACIONADO.md` em formato tabular padronizado com ponteiros `arquivo:linha` (nunca copias de codigo), listando apenas Resumo da Varredura, Codigo Existente Relacionado, Testes/Fixtures Existentes Relacionados e Pontos de Atencao/Impacto. Nao propoe arquitetura, nao define o que sera criado, nao mapeia tasks individuais (papel de cada `TASK.md`) e nao faz investigacao de causa raiz. Invocada por `sdd-planning` (e sob demanda por `sdd-breakdown`), preferencialmente em subagente isolado quando suportado, sem alterar codigo nem exigir gate proprio de aprovacao.

### 4. Contrato Abstrato de Atomic Design (sdd-ui-mock e promocao pos-sdd-planning)

- Camada 0 (Design Tokens minimos obrigatorios):
  1. Cores semanticas (superficies, texto/foreground, acao/marca, bordas/divisores, estados semanticos: sucesso, alerta, erro, informacao). Proibicao de valores hardcoded nos componentes.
  2. Tipografia (familias, escala de tamanhos, pesos e alturas de linha).
  3. Espacamento (escala modular para padding, margin e gap).
  4. Geometria e bordas (espessuras e escala de border-radius).
  5. Elevacao e camadas (sombras/contraste de superficie e escala de z-index).
  6. Responsividade e movimento (breakpoints e transicoes curtas).
- 5 Camadas obrigatorias:
  1. Atomos: elementos indivisiveis com estados minimos (`default`, `hover`, `focus-visible`, `active`, `disabled`, `error`).
  2. Moleculas: composicoes simples com responsabilidade funcional unica.
  3. Organismos: secoes funcionais completas e reutilizaveis.
  4. Templates: esqueletos estruturais de layout sem dados reais (grid, colunas, slots, responsividade).
  5. Paginas: instancias concretas com dados realistas validando estado normal, vazio (empty state), carregamento (loading), erro e estresse de conteudo.
- Governanca de promocao: durante `sdd-ui-mock`, novos tokens e componentes ficam apenas como delta em `MOCK.md`. A promocao efetiva ao catalogo vivo do Design System do projeto so ocorre apos a aprovacao da `SPEC.md` em `sdd-planning`, evitando poluicao do catalogo caso restricoes tecnicas exijam revisao do mock.

### 5. Motor Deterministico de Governanca (py-sdd-toolkit / CLI sdd), ACI e Backpressure

- Nenhuma skill altera manualmente flags YAML (`approved`, `implemented`, `test_hash`, `spec_version`, `base_commit`) nem o painel de progresso das tasks na `SPEC.md`.
- Comandos obrigatorios da CLI `sdd` (suportando `--json` nos comandos de leitura/validacao):
  - `sdd init [--target agents|claude|all] [--stack python|generic]`: materializa skills declarativas, `AGENTS.md`/`CLAUDE.md`, `docs/references/architecture.md` e `specs/`.
  - `sdd update [--target agents|claude|all] [--dry-run]`: atualiza apenas os arquivos `SKILL.md` das skills SDD.
  - `sdd doctor`: valida saude do ambiente Git, configuracao do `AGENTS.md` e ferramentas instaladas.
  - `sdd new-epic <epico>`: cria a branch Git `<epico>` e o diretorio `specs/<epico>/`.
  - `sdd list`: lista epicos, specs e progresso de tasks do repositorio.
  - `sdd status <spec_dir>` e `sdd next [<spec_dir>]`: diagnosticam o estado real (incluindo branch atual vs. `<epico>`, tasks por `task_type` e estado de `REVIEW.md`) e indicam a proxima etapa valida.
  - `sdd init-spec <epico> <nome_spec> [--ui-mock]`: valida que a branch Git atual e exatamente `<epico>` (fail-fast se nao for) e cria estrutura e `IDEACAO.md` a partir dos templates empacotados no toolkit.
  - `sdd init-task <spec_dir> <nome_task> [--type task|bugfix|refactor] [--depends-on ...] [--fast-track]`: cria `tasks/<NN_nome>/TASK.md` gravando automaticamente `task_type` e a `spec_version` ativa da `SPEC.md` no YAML, e sincroniza `SPEC.md`.
  - `sdd bump-spec <spec_dir>`: arquiva a `SPEC.md` vigente como `SPEC_v<N>.md`, incrementa `spec_version` no frontmatter da `SPEC.md` ativa e redefine `approved: false` para revalidacao humana quando uma nova task conflitar com a spec atual.
  - `sdd diff <spec_dir>`: le `base_commit` da `SPEC.md` e retorna o diff consolidado (`git diff <base_commit>..HEAD -- ':!specs/'`) de todas as tasks da rodada para consumo pela `sdd-review`.
  - `sdd test`: wrapper de execucao da suite completa (`SDD_TEST_CMD`) com filtro de contrapressao de contexto (reutilizado internamente por `gate` e `mark-implemented`).
  - `sdd check`: wrapper de execucao do linter e analise estatica (`SDD_CHECK_CMD`) com filtro de contrapressao de contexto (reutilizado internamente por `mark-implemented`).
  - `sdd gate <alvo> --stage <etapa>`: valida pre-condicoes deterministicas: branch Git igual a `<epico>` (fail-fast), frontmatter, existencia de arquivos, compatibilidade de `spec_version` em tasks pendentes, contagem de testes, hashes de teste (inclusive todos os hashes da spec para `--stage refactor`) e execucao da suite completa `SDD_TEST_CMD`.
  - `sdd approve <arquivo_md>`: marca `approved: true` apos confirmacao humana explicita. Quando executado sobre `SPEC.md`, marca automaticamente `IDEACAO.md` e `MOCK.md` (se existir) como `implemented: true` de forma atomica e grava `base_commit` (`git rev-parse HEAD`) no frontmatter da `SPEC.md`.
  - `sdd mark-implemented <arquivo_md> [--run-tests] [--allow-test-edit]`:
    - Para `TESTS.md`: executa `SDD_TEST_CMD` esperando falha controlada (fase Red com stubs), calcula e grava o hash SHA-256 do arquivo de teste no frontmatter e marca `implemented: true`.
    - Para `TASK.md` (`task` ou `bugfix`): valida integridade do hash SHA-256 do arquivo de teste da task (bloqueia se alterado sem `--allow-test-edit` autorizado pelo usuario), executa `SDD_TEST_CMD` completo (100% verde) e `SDD_CHECK_CMD` (linter sem erros), marca `implemented: true` e sincroniza a `SPEC.md`.
    - Para `TASK.md` (`refactor`): recusa `--allow-test-edit`, valida a integridade dos hashes SHA-256 de TODOS os arquivos de teste registrados nas tasks da `SPEC.md`, executa `SDD_TEST_CMD` completo (100% verde) e `SDD_CHECK_CMD` (linter sem erros), marca `implemented: true` e sincroniza a `SPEC.md`.
    - Para `SPEC.md`: verifica todas as tasks concluidas e `REVIEW.md` aprovado (sem pendencias abertas), executa `SDD_TEST_CMD` e `SDD_CHECK_CMD` e fecha a spec.
  - `sdd sync <spec_dir>`: recalcula e atualiza o bloco de controle de tasks dentro da `SPEC.md` (`<!-- SDD-TASKS-START -->` / `<!-- SDD-TASKS-END -->`), exibindo tambem `task_type` (`task`, `bugfix`, `refactor`) e `spec_version` de cada task.
- Contrapressao de Contexto (Backpressure) e Padrao Python (`uv + pytest + ruff + mypy`):
  - Stack padrao configurada para os projetos do autor: `SDD_TEST_CMD` com `uv run pytest -q --tb=short --no-header` e `SDD_CHECK_CMD` com `uv run ruff check . && uv run mypy .`, permanecendo editaveis no `AGENTS.md` caso outro projeto use outra stack.
  - Quando `exit code == 0` (sucesso): `sdd test` e `sdd check` suprimem toda a saida detalhada e imprimem apenas uma linha limpa (ex.: `PASS: suite de testes verde (exit 0, 2.8s)` ou `PASS: linter limpo (exit 0)`).
  - Quando `exit code != 0` (falha): a CLI grava o log bruto completo em `.sdd/logs/` (ou arquivo temporario), extrai apenas os itens que quebraram (blocos FAILED/ERRORS e resumo final do pytest; apontamentos de erro do ruff/mypy) omitindo testes aprovados e ruido, e informa o caminho do log completo.
- Contrato de ACI (Agent-Computer Interface):
  - Poka-yoke e caminhos sem ambiguidade: a CLI resolve e valida caminhos de forma consistente a partir da raiz do repositorio (ou absolutos), usando subcomandos e flags descritivos que minimizem erros de invocacao pelo LLM.
  - Mensagens de erro orientadas a recuperacao: qualquer falha ou bloqueio de gate (`exit code != 0`) declara explicitamente qual pre-condicao falhou e imprime o comando exato de recuperacao ou a acao humana necessaria.
  - Execucao como caixa-preta: as skills instruem o agente a executar `sdd <comando>` diretamente via terminal (usando `--help` ou `--json`), sem carregar o codigo-fonte do toolkit na janela de contexto.
- Regra Fail-Fast de Comandos: `SDD_TEST_CMD` e `SDD_CHECK_CMD` sao lidos do `AGENTS.md` (ou `CLAUDE.md`) em formato estruturado. Se `SDD_TEST_CMD` estiver ausente ou vazio, a CLI aborta com erro explicito, proibindo o agente de inferir ou chutar o runner.
- Politica de Git: agentes de IA sao estritamente proibidos de executar `git commit`, `git push`, `git checkout` ou alterar historico/branch. O controle de versao, a troca de branch do epico e os checkpoints de commit por task sao responsabilidade exclusiva do desenvolvedor humano.

## Referencias

- Empacotamento e arquitetura do toolkit: `NOTA_20261210_empacotamento_shipping_cli_pypi`.
- Notas das skills no mesmo caderno: `NOTA_20261209_skill_sdd_*` e `NOTA_20261210_skill_sdd_review`, `NOTA_20261210_skill_sdd_refactor`.
- Padrao de AGENTS.md: `NOTA_20261209_padrao_agents_md_sdd`.
- Referencias teoricas no caderno: Anthropic (Building effective agents, Agent Skills), Martin Fowler (Understanding Spec-Driven-Development), HumanLayer (Writing a good CLAUDE.md, Context-Efficient Backpressure), GitHub Spec Kit, Fabio Akita (Competente o Suficiente).
