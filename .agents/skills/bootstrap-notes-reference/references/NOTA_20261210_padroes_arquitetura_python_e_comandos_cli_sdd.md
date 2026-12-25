# Padroes Universais de Arquitetura Python e Comandos de Observabilidade/Rastreabilidade do py-sdd-toolkit

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #python, #arquitetura, #ports-and-adapters, #callable-services, #ast, #rastreabilidade, #cli, #py-sdd-toolkit

---

## Contexto e Motivacao

Consolidar os padroes universais de arquitetura e codigo limpo em Python que o `py-sdd-toolkit` distribui para os projetos alvo (via `resources/references/architecture_standard.md` + `architecture.md.template` especifico do projeto e fiscalizacao estatica) e aplica em si mesmo por dogfooding, somados aos novos comandos da CLI `sdd` voltados a metricas, foco de contexto, rastreabilidade de codigo e validacao arquitetural deterministica.

> Nota de evolução: todo projeto alvo deve possuir `docs/references/architecture_standard.md` (padrão universal: camada `app/` obrigatória e desacoplada de framework de interface com classe base de orquestrador, interface de entrada intercambiável, fronteiras por DTOs de entrada e saída, submódulos granulares e isolamento por task) e implementar seu próprio `docs/references/architecture.md` referenciando e estendendo o padrão sem conflitos — verificado na checagem de `sdd init` (F03) e `sdd check-arch` (F17).

## Conteudo / Decisao / Regras

### 1. Padroes Universais de Arquitetura e Codigo Python (`architecture.md.template` e `sdd check-arch`)

#### 1.1 Camadas e Direcao de Dependencias

- Adaptadores de Entrada (`cli/`, views/rotas HTTP): realizam apenas parse de entrada, acionamento da camada `app/` e formatacao de saida. Proibido importar `services/domain/` ou `services/integrations/`.
- Camada de Aplicacao (`app/container.py` e `app/orchestrators/`): instancia adapters concretos de `services/integrations/`, injeta nas portas dos servicos de dominio e orquestra fluxos que combinam multiplos submodulos. Proibido importar adaptadores de entrada (`cli/` ou rotas).
- Camada de Dominio (`services/domain/`): regras de negocio puras organizadas em submodulos granulares autocontidos. Pode importar `services/utils/` e bibliotecas puras de dados/tipos; estritamente proibido importar submodulos irmaos ou adapters concretos de `services/integrations/`.
- Camada de Integracoes (`services/integrations/`): driven adapters para recursos externos (Git, filesystem, subprocessos, bancos, APIs). Proibido importar `domain/`, `app/` ou `cli/`.
- Camada de Utilitarios (`services/utils/`): funcoes transversais puras. Proibido importar `integrations/`, `domain/`, `app/` ou `cli/`.

#### 1.2 Submodulos Granulares de Dominio

- Cada operacao de negocio e um submodulo autocontido com seus proprios `__init__.py`, `exceptions.py`, `models.py`, `ports.py` e `service.py`.
- Diretorios de dominio mais amplos (ex.: `services/domain/gate/`, `services/domain/status/`) atuam exclusivamente como agrupadores organizacionais (namespaces), sem compartilhar arquivos internos entre si e sem importacao horizontal entre submodulos irmaos.

```text
services/domain/gate/
├── __init__.py                        # Fachada curada do agrupador (__all__ + instancias puras em snake_case)
├── validar_branch_ativa/              # Submodulo autocontido (Task 01)
│   ├── __init__.py                    # Define __all__ com Service, InputDTO, OutputDTO e Exceptions
│   ├── exceptions.py                  # BranchDivergenteError
│   ├── models.py                      # ValidarBranchInput, ValidarBranchOutput
│   ├── ports.py                       # GitPort (typing.Protocol)
│   └── service.py                     # Classe callable ValidarBranchAtiva
└── validar_integridade_hashes/        # Submodulo autocontido (Task 02)
    ├── __init__.py                    # Define __all__ com Service, InputDTO, OutputDTO e Exceptions
    ├── exceptions.py                  # HashTesteVioladoError
    ├── models.py                      # ValidarHashesInput, ValidarHashesOutput
    ├── ports.py                       # Portas locais (quando aplicavel)
    └── service.py                     # Classe callable ValidarIntegridadeHashes
```

#### 1.3 Contrato de Servico Invocavel (`__call__`)

- Cada `service.py` define uma unica classe principal de servico.
- O `__init__` recebe exclusivamente dependencias por injecao nas portas (`typing.Protocol` definidos no `ports.py` local) e parametros puros com valores padrao.
- A execucao do servico ocorre exclusivamente via `__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output`, recebendo a DTO de entrada do proprio submodulo e devolvendo a DTO de saida do proprio submodulo.
- Metodos auxiliares internos da classe devem ser privados (prefixados com `_`), sendo proibido expor outros metodos publicos alem de `__call__`.

#### 1.4 Fachadas em Dois Niveis (`__init__.py` + `__all__`) e Instancias em `snake_case`

- Nivel 1 (Submodulo granular): `services/domain/<grupo>/<operacao>/__init__.py` define obrigatoriamente `__all__` listando exclusivamente a classe de servico callable, a DTO de entrada, a DTO de saida e as excecoes publicas daquele submodulo.
- Nivel 2 (Agrupador de dominio): `services/domain/<grupo>/__init__.py` funciona como fachada curada do dominio amplo, definindo seu proprio `__all__` e pincando apenas as exportacoes dos submodulos que devem ser visiveis para a camada `app/`.
- Exportacao de instancias prontas em `snake_case` (ergonomia de funcao):
  - Submodulos puros (sem portas externas de `integrations/`): quando o construtor nao exige adapters externos, o `__init__.py` do agrupador ja instancia a classe callable em `snake_case` (ex.: `validar_integridade_hashes = ValidarIntegridadeHashes()`) e exporta tanto a instancia (`validar_integridade_hashes`) quanto a classe (`ValidarIntegridadeHashes`) em `__all__`, permitindo uso direto como funcao tipada (`from ...gate import validar_integridade_hashes`).
  - Submodulos com portas externas: como `services/domain/` nao pode importar adapters de `services/integrations/`, o `__init__.py` exporta apenas a classe callable e os DTOs; o `app/container.py` instancia os servicos injetando os adapters reais e os expoe em `snake_case` para os orchestrators.
- Guardrail de importacao limpa: `__init__.py` e `__init__` de servicos servem exclusivamente para declarar imports, armazenar dependencias e instanciar servicos puros em memoria. E estritamente proibido executar comandos Git, ler arquivos de disco ou realizar chamadas externas no import ou dentro de `__init__`.

#### 1.5 Isolamento Fisico por Entrega (1 Task = Preferencialmente Arquivos .py Novos) e Excecoes Controladas

- Regra padrao para `task_type: task`: toda nova logica de negocio, submodulo ou adapter deve nascer preferencialmente em arquivos `.py` novos (status `A` no Git) com nomes semanticos, evitando alteracoes silenciosas em arquivos `.py` criados por tasks anteriores.
- Excecoes explicitas:
  1. `task_type: bugfix` ou `task_type: refactor`: autorizados a modificar arquivos `.py` existentes dentro do escopo aprovado na `TASK.md` (sob protecao integral dos hashes SHA-256 de teste no caso de `refactor`).
  2. Arquivos de composicao/roteamento (`allowed_wiring_files`): arquivos-cola estruturais (`__init__.py` de agrupadores, `app/context.py`, `cli/router.py`, `urls.py` em projetos Django) declarados na `TASK.md`.
  3. Arquivos `.py` existentes fora do wiring (`allowed_existing_files`): permitidos em `task_type: task` quando houver extensao necessaria ou conflito com codigo ja desenvolvido, desde que explicitamente listados em `allowed_existing_files` no frontmatter da `TASK.md`, justificados no corpo da task e autorizados explicitamente pelo usuario. Se o conflito so for descoberto durante `sdd-tdd` ou `sdd-implementation`, aplica-se o fail-safe: o agente PARA, explica o conflito e pede autorizacao explicita antes de atualizar `allowed_existing_files` e editar o arquivo.

#### 1.6 Rastreabilidade Obrigatoria no Codigo (`# sdd-task:`)

- Toda `class` ou `def` nova criada em uma task deve conter, imediatamente acima de sua assinatura (ou acima dos decoradores), o comentario padronizado: `# sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md`
- Na fase Red (`sdd-tdd`), os stubs gerados ja nascem carimbados com o comentario `# sdd-task:` da task ativa.
- No fechamento (`sdd mark-implemented`), a CLI valida via `ast` + `tokenize` + `git diff` que todas as classes e funcoes novas possuem a referencia exata da task corrente.

### 2. Evolucao dos Templates e Skills SDD (`resources/templates/` e `resources/skills/`)

- Template `SPEC.md`: adiciona secao obrigatoria de "Arquivos de Composicao e Roteamento" dividida em (a) Novos arquivos de composicao a criar e (b) Arquivos de composicao existentes apenas referenciados para registro (ex.: `urls.py`, `router.py`, `container.py`, `__init__.py`).
- Template `TASK.md`: adiciona no frontmatter YAML os campos `allowed_wiring_files: [...]` (arquivos de composicao/roteamento que a task pode editar) e `allowed_existing_files: [...]` (excecoes explicitas e justificadas para alterar outros arquivos `.py` existentes com autorizacao humana).
- Ajustes nas skills (`sdd-planning`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-refactor`):
  - `sdd-planning` + `sdd-code-discovery`: mapeiam explicitamente os arquivos de composicao novos e referenciados na `SPEC.md`.
  - `sdd-breakdown`: fatia as tasks como novos submodulos granulares (`.py` novos) e preenche `allowed_wiring_files` em cada `TASK.md`.
  - `sdd-tdd`: gera stubs de classes callable (`__call__`) ja carimbados com `# sdd-task:`.
  - `sdd-implementation`: respeita o isolamento de arquivos novos, implementa apenas dentro do escopo autorizado e preserva `# sdd-task:`.

### 3. Novos Comandos da CLI `sdd` (Observabilidade, Fluxo e Validacao Estatica)

Todos os comandos de leitura, diagnostico e validacao suportam `--json` alem da saida formatada para terminal:
1. `sdd report [<epico>]`: painel consolidado de metricas do projeto ou epico — total de epicos, specs concluidas vs. em andamento, media de `spec_version` por spec (estabilidade de contrato), media de tasks por spec, total de tasks implementadas, distribuicao por `task_type` (`task`, `bugfix`, `refactor`), media de testes por task, percentual de hashes integros vs. `--allow-test-edit` e cobertura de testes (quando disponivel pelo `SDD_TEST_CMD`).
2. `sdd current`: cruza a branch Git ativa com `specs/` para identificar o epico ativo, a spec aberta no momento, a task em andamento e seu estagio exato no ciclo SDD (comando de boot para `sdd-workflow` pos-`/clear`).
3. `sdd next [<epico>] [--start]`: resolve o grafo de dependencias (`depends_on`) da spec ativa, identifica a proxima task desbloqueada e exibe o caminho da `TASK.md`, os ponteiros de reuso e a skill exata a acionar (`sdd-tdd` ou `sdd-implementation`).
4. `sdd loose-ends [<epico>]`: varre o repositorio atras de pontas soltas — tasks com `implemented: false`, specs aprovadas com tasks concluidas pendentes de `sdd-review` ou fechamento final (`SPEC.md` com `implemented: false`), itens aprovados (`[x]`) em `REVIEW.md` ainda nao convertidos em tasks, specs em rascunho (`approved: false`) antigas e branches de epico 100% concluidas ainda nao mergeadas na `main`.
5. `sdd check-arch`: analisador estatico baseado no modulo nativo `ast` do Python que verifica: (a) direcao de dependencias entre camadas e proibicao de imports horizontais entre submodulos irmaos; (b) presenca de `__init__.py` com `__all__` nos dois niveis de dominio; (c) ausencia de wildcard `import *` e de side effects/I/O nos `__init__.py`; (d) conformidade das classes de servico com `__call__(input_dto) -> output_dto` sem outros metodos publicos; (e) regra de isolamento por task respeitando `allowed_wiring_files`, `allowed_existing_files`, `bugfix` e `refactor`. Integrado automaticamente ao `sdd check` e ao `sdd gate`.
6. `sdd trace <caminho_arquivo.py>`: rastreabilidade reversa que le os comentarios `# sdd-task:` no codigo-fonte e os artefatos em `specs/` para listar exatamente quais specs e tasks criaram ou modificaram cada classe/funcao daquele arquivo.
7. `sdd check-refs`: verifica se os ponteiros `arquivo:linha` registrados em `CODIGO_RELACIONADO.md` e `TASK.md` continuam existindo e batendo com os simbolos esperados antes da execucao de uma task.
8. `sdd graph <spec_dir>`: valida a ausencia de dependencias circulares (DAG) entre as tasks da spec e exibe a ordem topologica de execucao destacando paralelismo e gargalos.
9. `sdd changelog [<epico>]`: gera um resumo Markdown limpo consolidando todas as `SPEC.md` concluidas do epico, suas versoes (`spec_version`) e as entregas classificadas por funcionalidades, bugfixes e refatoracoes, pronto para descricao de PR/merge na `main`.

## Referencias

- `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- `NOTA_20261209_padrao_agents_md_sdd`
- `NOTA_20261210_empacotamento_shipping_cli_pypi`
