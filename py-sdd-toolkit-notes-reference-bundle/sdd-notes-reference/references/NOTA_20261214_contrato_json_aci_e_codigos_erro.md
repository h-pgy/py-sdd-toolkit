# Contrato Canonico de Saida JSON (ACI) e Codigos de Erro (py-sdd-toolkit)

- Data: 2026-12-14
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #py-sdd-toolkit, #aci, #json, #cli, #sdd-agent, #exit-codes, #contratos

---

## Contexto e Motivacao

Consolidar o contrato canonico de Agent-Computer Interface (ACI) do `py-sdd-toolkit` antes da implementacao da Onda 0 (`BaseCommandOrchestrator` e formatter da CLI). Os entrypoints `sdd` e `sdd_agent` compartilham os mesmos orquestradores internos em `app/orchestrators/` e delegam a serializacao de saida ao formatter da camada `cli/`. O entrypoint `sdd_agent` emite JSON por padrao e opera sem prompts interativos em stdin, enquanto o entrypoint `sdd` emite texto formatado para leitura humana no terminal e aceita a flag global `--json` para produzir exatamente o mesmo envelope JSON do `sdd_agent`.

## Conteudo / Decisao / Regras

### 1. Regras de Fluxo de Saida (stdout e stderr)

- Em execucoes JSON (`sdd_agent` ou `sdd --json`), o processo escreve unica e exclusivamente um objeto JSON valido em `stdout`, sem banners, barras de progresso ou mensagens auxiliares misturadas.
- Qualquer rastreamento tecnico de baixo nivel vai para `stderr`.
- Todas as excecoes conhecidas de dominio, integracao, configuracao e validacao sao capturadas no `BaseCommandOrchestrator` (A01) e convertidas no envelope JSON padrao antes do encerramento do processo.

### 2. Tabela de Codigos de Saida (Exit Codes)

| Exit Code | Status no Envelope | Categoria de Execucao | Excecoes e Origens Mapeadas |
|---|---|---|---|
| 0 | ok | Sucesso deterministico | Comando concluido, suite verde, linter limpo ou diagnostico sem bloqueios |
| 1 | blocked | Bloqueio de fluxo ou validacao | `InvalidWorkflowStateError`, falha em gate, falha de testes ou linter, violacao de `check-arch`, ponteiro quebrado em `check-refs`, ambiguidade de spec ativa, configuracao ausente em `AGENTS.md` ou argumento invalido |
| 2 | corrupted | Estado corrompido do workflow | `CorruptedWorkflowStateError` disparado na Fase 1 (`validate_invariants`) por contradicao estrutural entre flags YAML ou ciclo em `depends_on` |
| 3 | error | Falha interna ou de ambiente | Erro inesperado de I/O, Git indisponivel no sistema ou excecao nao prevista fora das regras de dominio |

Quando o exit code for 2 (`corrupted`), todos os comandos que exigem estado especifico permanecem travados ate correcao humana nos artefatos, enquanto comandos utilitarios declarados com `NeutralState` (como `doctor`, `list`, `report`, `loose-ends`, `trace`, `check-arch`, `check-refs`, `test` e `check`) continuam operacionais para diagnostico.

### 3. Estrutura Fixa do Envelope JSON

Todo comando retorna exatamente oito chaves de primeiro nivel, evitando ausencia de campos ou variacao de esquema entre subcomandos:

| Chave | Tipo | Obrigatoriedade | Descricao |
|---|---|---|---|
| `schema_version` | string | Sempre presente | Versao fixa do contrato ACI (`"1.0"`) |
| `status` | string | Sempre presente | Valores permitidos: `"ok"`, `"blocked"`, `"corrupted"` ou `"error"` |
| `exit_code` | integer | Sempre presente | Codigo numerico do processo: `0`, `1`, `2` ou `3` |
| `command` | string | Sempre presente | Nome canonico do subcomando executado (ex.: `"gate"`, `"next"`, `"mark-implemented"`) |
| `context` | object | Sempre presente | Metadados resolvidos pelo `BranchContextLoader` (`branch`, `epic`, `spec_dir`, `task_dir`) |
| `data` | object | Sempre presente | Payload tipado especifico do comando em caso de sucesso, ou objeto vazio `{}` em caso de falha |
| `error` | object ou null | Null quando status e `"ok"` | Detalhes estruturados da falha contendo `code`, `message`, `violations` e `log_path` |
| `next_action` | object ou null | Presente em bloqueios e roteamento | Orientacao deterministica de proximo passo contendo `actor` (`"agent"` ou `"human"`), `command` e `skill` |

### 4. Catalogo de Codigos de Erro (`error.code`)

| Codigo (`error.code`) | Exit Code | Gatilho Deterministico |
|---|---|---|
| `PROTECTED_BRANCH` | 1 | Comando de dominio executado em `main`, `master` ou HEAD destacada |
| `BRANCH_MISMATCH` | 1 | Branch Git ativa diverge do epico informado ou do caminho da spec alvo |
| `AMBIGUOUS_ACTIVE_SPEC` | 1 | Comando implicito (`current` ou `next`) encontrou duas ou mais specs com `implemented: false` na mesma branch |
| `GATE_PRECONDITION_FAILED` | 1 | Artefato anterior ausente ou com `approved: false` / `implemented: false` |
| `SPEC_VERSION_OUTDATED` | 1 | Task pendente possui `spec_version` menor que a `spec_version` ativa da `SPEC.md` |
| `TEST_COUNT_OUT_OF_BOUNDS` | 1 | Plano `TESTS.md` fora da faixa permitida (maximo de 10 testes por task) |
| `TEST_HASH_MISMATCH` | 1 | Arquivo de teste alterado apos a fase Red sem `--allow-test-edit` (ou alteracao proibida durante `refactor`) |
| `TESTS_FAILED` | 1 | Execucao de `SDD_TEST_CMD` retornou codigo diferente de zero (ou retornou zero na fase Red de `TESTS.md`) |
| `CHECK_FAILED` | 1 | Execucao de `SDD_CHECK_CMD` (linter ou analise estatica externa) retornou codigo diferente de zero |
| `ARCH_VIOLATION` | 1 | Auditoria estatica `sdd check-arch` detectou violacao de camada, fachada, assinatura `__call__`, escopo de arquivos ou comentario `# sdd-task:` |
| `REFS_BROKEN` | 1 | Ponteiro `arquivo:linha` registrado em `CODIGO_RELACIONADO.md` ou `TASK.md` nao existe ou diverge do simbolo esperado |
| `CONFIG_MISSING` | 1 | Arquivo `AGENTS.md`/`CLAUDE.md` ausente ou `SDD_TEST_CMD` nao definido no bloco de configuracao |
| `INVALID_ARGUMENT` | 1 | Caminho inexistente, flag incompativel (ex.: `--allow-test-edit` em task `refactor`) ou alvo malformado |
| `INVARIANT_VIOLATION` | 2 | Contradicao impossivel entre artefatos e flags YAML detectada na Fase 1 de `validate_invariants` |
| `CYCLIC_TASK_DEPENDENCY` | 2 | Dependencia circular detectada no grafo `depends_on` entre tasks da spec |
| `INTERNAL_ERROR` | 3 | Falha nao tratada de sistema operacional, permissao de disco ou executavel Git ausente |

### 5. Exemplos Canonicos de Payload

#### Sucesso em Comando de Roteamento (`sdd_agent next`)

```json
{
  "schema_version": "1.0",
  "status": "ok",
  "exit_code": 0,
  "command": "next",
  "context": {
    "branch": "sdd-core",
    "epic": "sdd-core",
    "spec_dir": "specs/sdd-core/01_fundacoes_e_estado",
    "task_dir": "specs/sdd-core/01_fundacoes_e_estado/tasks/01_frontmatter_e_hashing"
  },
  "data": {
    "spec_state": "EXECUTING_TASKS",
    "task_state": "TDD_PENDING",
    "task_type": "task",
    "spec_version": 1,
    "reuse_pointers": [
      "src/py_sdd_toolkit/services/utils/frontmatter.py:1"
    ]
  },
  "error": null,
  "next_action": {
    "actor": "agent",
    "command": "sdd_agent gate specs/sdd-core/01_fundacoes_e_estado/tasks/01_frontmatter_e_hashing --stage tdd",
    "skill": "sdd-tdd"
  }
}
```

#### Bloqueio de Portao ou Pre-Condicao (Exit Code 1)

```json
{
  "schema_version": "1.0",
  "status": "blocked",
  "exit_code": 1,
  "command": "init-spec",
  "context": {
    "branch": "main",
    "epic": null,
    "spec_dir": null,
    "task_dir": null
  },
  "data": {},
  "error": {
    "code": "PROTECTED_BRANCH",
    "message": "Comandos de dominio nao podem ser executados na branch protegida main.",
    "violations": [
      {
        "rule": "NonProtectedBranchState",
        "target": "main",
        "detail": "Branch ativa deve corresponder ao epico sdd-core."
      }
    ],
    "log_path": null
  },
  "next_action": {
    "actor": "human",
    "command": "git checkout -b sdd-core",
    "skill": null
  }
}
```

#### Falha de Execucao com Backpressure (`sdd_agent test` / `check` / `mark-implemented`)

```json
{
  "schema_version": "1.0",
  "status": "blocked",
  "exit_code": 1,
  "command": "mark-implemented",
  "context": {
    "branch": "sdd-core",
    "epic": "sdd-core",
    "spec_dir": "specs/sdd-core/01_fundacoes_e_estado",
    "task_dir": "specs/sdd-core/01_fundacoes_e_estado/tasks/01_frontmatter_e_hashing"
  },
  "data": {},
  "error": {
    "code": "TESTS_FAILED",
    "message": "Suite de testes falhou (2 falhas em 14 testes).",
    "violations": [
      {
        "rule": "SDD_TEST_CMD",
        "target": "tests/services/utils/test_frontmatter.py::test_parse_invalid_yaml",
        "detail": "AssertionError: esperado FrontmatterParseError, obtido ValueError"
      }
    ],
    "log_path": ".sdd/logs/test_20261214_075300.log"
  },
  "next_action": {
    "actor": "agent",
    "command": "sdd_agent test",
    "skill": "sdd-implementation"
  }
}
```

#### Estado Corrompido Detectado na Fase 1 (Exit Code 2)

```json
{
  "schema_version": "1.0",
  "status": "corrupted",
  "exit_code": 2,
  "command": "gate",
  "context": {
    "branch": "sdd-core",
    "epic": "sdd-core",
    "spec_dir": "specs/sdd-core/01_fundacoes_e_estado",
    "task_dir": "specs/sdd-core/01_fundacoes_e_estado/tasks/02_maquina_estados"
  },
  "data": {},
  "error": {
    "code": "INVARIANT_VIOLATION",
    "message": "Contradicao estrutural detectada nos metadados do repositorio.",
    "violations": [
      {
        "rule": "TaskRequiresApprovedSpec",
        "target": "specs/sdd-core/01_fundacoes_e_estado/tasks/02_maquina_estados/TASK.md",
        "detail": "TASK.md existe enquanto SPEC.md esta com approved: false."
      }
    ],
    "log_path": null
  },
  "next_action": {
    "actor": "human",
    "command": "sdd approve specs/sdd-core/01_fundacoes_e_estado/SPEC.md",
    "skill": null
  }
}
```

## Referencias

- Roteamento dual CLI: `NOTA_20261210_roteamento_cli_sdd_agent_e_skills`
- Arquitetura da maquina de estados e gates: `NOTA_20261212_arquitetura_maquina_estados_e_gates`
- Ordem de implementacao e DAG: `NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit`
- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
