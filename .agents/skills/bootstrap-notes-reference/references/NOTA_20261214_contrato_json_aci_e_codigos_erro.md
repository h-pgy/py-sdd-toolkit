# Codigos de Saida e de Erro da CLI (py-sdd-toolkit)

- Data: 2026-12-14
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #aci, #json, #cli, #sdd-agent, #exit-codes, #contratos

---

## Contexto e Motivacao

Consolidar os codigos de saida e de erro do `py-sdd-toolkit`. O entrypoint `sdd_agent` emite JSON por padrao e opera sem prompts interativos em stdin, enquanto o entrypoint `sdd` emite texto formatado para leitura humana no terminal e aceita a flag global `--json` para produzir exatamente o mesmo envelope JSON do `sdd_agent`.

## Conteudo / Decisao / Regras

### 1. Regras de Fluxo de Saida (stdout e stderr)

- Em execucoes JSON (`sdd_agent` ou `sdd --json`), o processo escreve unica e exclusivamente um objeto JSON valido em `stdout`, sem banners, barras de progresso ou mensagens auxiliares misturadas.
- Qualquer rastreamento tecnico de baixo nivel vai para `stderr`.

### 2. Tabela de Codigos de Saida (Exit Codes)

| Exit Code | Status no Envelope | Categoria de Execucao | Excecoes e Origens Mapeadas |
|---|---|---|---|
| 0 | ok | Sucesso deterministico | Comando concluido, suite verde, linter limpo ou diagnostico sem bloqueios |
| 1 | blocked | Bloqueio de fluxo ou validacao | Falha em gate, falha de testes ou linter, violacao de `check-arch`, ponteiro quebrado em `check-refs`, ambiguidade de spec ativa, configuracao ausente em `AGENTS.md` ou argumento invalido |
| 2 | corrupted | Estado corrompido do workflow | Fase 1 da validacao de estado: contradicao estrutural entre artefatos ou ciclo em `depends_on` |
| 3 | error | Falha interna ou de ambiente | Erro inesperado de I/O, Git indisponivel no sistema ou excecao nao prevista fora das regras de dominio |

Quando o exit code for 2 (`corrupted`), todos os comandos que exigem estado especifico permanecem travados ate correcao humana nos artefatos, enquanto comandos utilitarios declarados com `NeutralState` (como `doctor`, `list`, `report`, `loose-ends`, `trace`, `check-arch`, `check-refs`, `test` e `check`) continuam operacionais para diagnostico.

### 3. Catalogo de Codigos de Erro (`error.code`)

| Codigo (`error.code`) | Exit Code | Gatilho Deterministico |
|---|---|---|
| `PROTECTED_BRANCH` | 1 | Comando de dominio executado em `main`, `master` ou HEAD destacada |
| `BRANCH_MISMATCH` | 1 | Branch Git ativa diverge do epico informado ou do caminho da spec alvo |
| `AMBIGUOUS_ACTIVE_SPEC` | 1 | Comando implicito (`current` ou `next`) encontrou duas ou mais specs abertas na mesma branch |
| `GATE_PRECONDITION_FAILED` | 1 | Artefato anterior ausente ou nao aprovado |
| `SPEC_VERSION_OUTDATED` | 1 | `spec_version` da task pendente defasada em relacao a `SPEC.md` |
| `TEST_COUNT_OUT_OF_BOUNDS` | 1 | Plano `TESTS.md` fora da faixa permitida |
| `TEST_HASH_MISMATCH` | 1 | Arquivo de teste alterado apos a fase Red sem autorizacao |
| `TESTS_FAILED` | 1 | Execucao de `SDD_TEST_CMD` retornou codigo diferente de zero (ou retornou zero na fase Red de `TESTS.md`) |
| `CHECK_FAILED` | 1 | Execucao de `SDD_CHECK_CMD` (linter ou analise estatica externa) retornou codigo diferente de zero |
| `ARCH_VIOLATION` | 1 | Auditoria estatica `sdd check-arch` detectou violacao |
| `REFS_BROKEN` | 1 | Ponteiro `arquivo:linha` registrado em `CODIGO_RELACIONADO.md` ou `TASK.md` nao existe ou diverge do simbolo esperado |
| `CONFIG_MISSING` | 1 | Arquivo `AGENTS.md`/`CLAUDE.md` ausente ou `SDD_TEST_CMD` nao definido no bloco de configuracao |
| `INVALID_ARGUMENT` | 1 | Caminho inexistente, flag incompativel ou alvo malformado |
| `INVARIANT_VIOLATION` | 2 | Contradicao impossivel entre artefatos detectada na Fase 1 |
| `CYCLIC_TASK_DEPENDENCY` | 2 | Dependencia circular detectada no grafo `depends_on` entre tasks da spec |
| `INTERNAL_ERROR` | 3 | Falha nao tratada de sistema operacional, permissao de disco ou executavel Git ausente |

## Referencias

- Roteamento dual CLI: `NOTA_20261210_roteamento_cli_sdd_agent_e_skills`
- Arquitetura da maquina de estados e gates: `NOTA_20261212_arquitetura_maquina_estados_e_gates`
- Ordem de implementacao e DAG: `NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit`
- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
