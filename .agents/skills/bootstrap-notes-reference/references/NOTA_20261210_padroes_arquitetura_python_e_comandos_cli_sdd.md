# Comandos de Observabilidade e Rastreabilidade do py-sdd-toolkit

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #python, #ast, #rastreabilidade, #cli, #py-sdd-toolkit

---

## Contexto e Motivacao

Comandos da CLI `sdd` voltados a metricas, foco de contexto, rastreabilidade de codigo e validacao arquitetural deterministica.

## Conteudo / Decisao / Regras

### Comandos da CLI `sdd` (Observabilidade, Fluxo e Validacao Estatica)

Todos os comandos de leitura, diagnostico e validacao suportam `--json` alem da saida formatada para terminal:
1. `sdd report [<epico>]`: painel consolidado de metricas do projeto ou epico — total de epicos, specs concluidas vs. em andamento, media de `spec_version` por spec (estabilidade de contrato), media de tasks por spec, total de tasks implementadas, distribuicao por `task_type`, media de testes por task e cobertura de testes (quando disponivel pelo `SDD_TEST_CMD`).
2. `sdd current`: cruza a branch Git ativa com `specs/` para identificar o epico ativo, a spec aberta no momento, a task em andamento e seu estagio exato no ciclo SDD (comando de boot para `sdd-workflow` pos-`/clear`).
3. `sdd next [<epico>] [--start]`: resolve o grafo de dependencias (`depends_on`) da spec ativa, identifica a proxima task desbloqueada e exibe o caminho da `TASK.md`, os ponteiros de reuso e a skill exata a acionar (`sdd-tdd` ou `sdd-implementation`).
4. `sdd loose-ends [<epico>]`: varre o repositorio atras de pontas soltas: tasks pendentes, specs com tasks concluidas a espera de `sdd-review` ou do fechamento, itens aprovados (`[x]`) em `REVIEW.md` ainda nao convertidos em tasks, specs em rascunho antigas e branches de epico 100% concluidas ainda nao mergeadas na `main`.
5. `sdd check-arch`: analisador estatico baseado no modulo nativo `ast` do Python que verifica: (a) direcao de dependencias entre camadas e proibicao de imports horizontais entre operacoes; (b) ausencia de wildcard `import *` e de side effects/I/O nos `__init__.py`; (c) isolamento por task. Integrado automaticamente ao `sdd check` e ao `sdd gate`.
6. `sdd trace <caminho_arquivo.py>`: rastreabilidade reversa que le os comentarios `# sdd-task:` no codigo-fonte e os artefatos em `specs/` para listar quais specs e tasks criaram ou modificaram aquele arquivo.
7. `sdd check-refs`: verifica se os ponteiros `arquivo:linha` registrados em `CODIGO_RELACIONADO.md` e `TASK.md` continuam existindo e batendo com os simbolos esperados antes da execucao de uma task.
8. `sdd graph <spec_dir>`: valida a ausencia de dependencias circulares (DAG) entre as tasks da spec e exibe a ordem topologica de execucao destacando paralelismo e gargalos.
9. `sdd changelog [<epico>]`: gera um resumo Markdown limpo consolidando todas as `SPEC.md` concluidas do epico, suas versoes (`spec_version`) e as entregas classificadas por funcionalidades, bugfixes e refatoracoes, pronto para descricao de PR/merge na `main`.

## Referencias

- `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- `NOTA_20261209_padrao_agents_md_sdd`
- `NOTA_20261210_empacotamento_shipping_cli_pypi`
