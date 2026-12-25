# Convenções de Testes do Projeto: py-sdd-toolkit

Este documento especializa as convenções de testes deste repositório, **adotando e estendendo obrigatoriamente** [../py_sdd_toolkit/testing_standard.md](../py_sdd_toolkit/testing_standard.md). Abaixo estão registradas exclusivamente as regras, sandboxes e contratos de teste específicos do `py-sdd-toolkit`.

---

## 1. Espelhamento Específico do Repositório (`tests/`)

Seguindo a topologia alvo descrita em [architecture.md](architecture.md), a suíte espelha `src/py_sdd_toolkit/`:

```text
tests/
├── conftest.py
├── cli/                           # Contratos da borda dual (sdd e sdd_agent)
├── application/                   # Contexto, base, registros, comandos, estado e use_cases/
├── domain/                        # Regras puras por grupo/operação (com doubles de protocols.py)
├── integrations/                  # Adapters externos em sandboxes temporários (Git, filesystem)
└── utils/                         # Utilitários técnicos puros ou em tmp_path
```

---

## 2. Sandboxes Git e Filesystem Isolados (`tmp_path`)

- Testes de `integrations/` e quaisquer testes que manipulem estrutura de diretórios `specs/` ou operações Git devem operar **exclusivamente** em diretórios temporários criados via fixture `tmp_path` do `pytest`.
- Repositórios Git de teste devem ser inicializados isoladamente dentro de `tmp_path` (`git init`, commits e branches locais no sandbox) — **nunca** execute operações Git de escrita ou testes sobre o repositório real do projeto.

---

## 3. Contratos da Borda CLI Dual (`cli/`) e Camada `application/`

- **Envelope JSON ACI (`cli/`):**
  - Validar a presença exata das **10 chaves fixas** do envelope canônico (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`) e a conformidade do campo `schema_version`.
  - Validar que, nos modos `sdd_agent` e `sdd --json`, `stdout` emite exclusivamente um único objeto JSON válido, enquanto logs e tracebacks técnicos são direcionados a `stderr`.
- **Mapeamento `ResultStatus -> exit_code` (`cli/`):**
  - `OK` → `0`
  - `BLOCKED` → `1`
  - `CORRUPTED` → `2`
  - `ERROR` → `3`
- **Exceções e validação em duas fases (`application/`):**
  - Validar a tradução determinística das exceções da hierarquia `ApplicationError`: `BlockedActionError` (`BLOCKED` → exit code `1`), `CorruptedStateError` (`CORRUPTED` → exit code `2`) e `InternalApplicationError` (`ERROR` / `INTERNAL_ERROR` → exit code `3`).
  - Validar o respeito às duas fases de estado (Fase 1 invariantes → `CorruptedStateError`; Fase 2 pré-condições → `BlockedActionError`), o rollback idempotente em falha e os invariantes de `ExecutionResult` e `NextAction`.

---

## 4. Execução Determinística

- Execute a suíte completa e as verificações de estilo/tipagem **exclusivamente** através de `SDD_TEST_CMD` e `SDD_CHECK_CMD` declarados no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` da raiz.
