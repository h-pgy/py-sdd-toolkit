# Arquitetura do Projeto: py-sdd-toolkit

> Arquitetura-alvo. Até a spec de refatoração, `src/` ainda usa `app/`, `BaseContainer` e `BaseOrchestrator`.

Estende [../py_sdd_toolkit/architecture_standard/README.md](../py_sdd_toolkit/architecture_standard/README.md) e [../py_sdd_toolkit/code_conventions/reading_guide.md](../py_sdd_toolkit/code_conventions/reading_guide.md). Aqui fica só o que é próprio deste projeto: invariantes, fronteiras e arquivos de wiring. O inventário de classes está no código.

---

## 1. Visão geral

O toolkit tem duas partes: os ativos de `resources/` (skills `sdd-*`, templates e guidelines distribuídos aos projetos) e uma CLI dual sobre os casos de uso de `application/`. As skills conduzem o agente; a CLI valida e faz as transições de estado.

---

## 2. Borda: `main.py` e `cli/`

- `main.py` só expõe `main()` (`sdd`) e `main_agent()` (`sdd_agent`), que chamam `build_cli_runner()`. Não tem bootstrap, `try/except`, acesso a `sys.*` nem import de `application/`.
- `sdd` é o modo humano: texto legível no terminal ou, com `--json`, o envelope JSON.
- `sdd_agent` é o modo agente: entrada JSON sem bloqueio (`--input` ou `stdin` não-TTY), JSON Schema por ação (`schema <action>` ou `<action> --schema`) e só JSON na saída.
- Em modo JSON, `stdout` recebe um único objeto JSON válido. Logs e tracebacks vão para `stderr`.
- Só `cli/` conhece `schema_version`, o exit code (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`) e o envelope de 10 chaves: `schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error` e `next_action`.
- `cli/` importa só `application/`, `utils/` e stdlib.

---

## 3. Invariantes de `application/`

- **Contexto:** `build_shared_context()` cria um grafo novo por invocação, sem saber qual interface o chamou.
- **Erros:** `ErrorCode` é o catálogo único de códigos. De `ApplicationError` derivam `BlockedActionError` (`BLOCKED`), `CorruptedStateError` (`CORRUPTED`) e `InternalApplicationError` (`ERROR`). Exceção própria de um submódulo herda delas e mora nele.
- **Resultado:** `ExecutionResult` com status `OK` não tem `error`; com qualquer outro, tem. `NextAction` externa (`is_external=True`) exige ator humano. As funções `ok_result()`, `blocked_result()`, `corrupted_result()` e `failed_result()` ficam separadas do modelo.
- **Estado:** vem da branch Git e dos artefatos do repositório a cada execução, sem arquivo de estado paralelo. A validação tem duas fases: invariantes (falha vira `CORRUPTED`) e pré-condições (falha vira `BLOCKED`).
- **Comandos:** `BaseCommand` tem `execute()` e `undo()`. O `undo()` desfaz o efeito ou lança `IrreversibleCommandError`.
- **Caso de uso:** `run()` e `__call__()` são `@final`. Em ordem: valida o estado, executa os comandos em pilha LIFO local, desfaz se algo falhar (`rollback()` idempotente), valida a `NextAction` e converte `ApplicationError` em resultado. Exceção inesperada vira `INTERNAL_ERROR`, com log em `stderr`.
- **Registros:** toda ação e toda skill citada em `NextAction` está registrada. A entrada é validada contra o `InputDTO` antes de executar e, se falhar, vira `INVALID_ARGUMENT`.

---

## 4. Arquivos de wiring

Uma ação nova normalmente altera arquivos destes grupos. Liste em `allowed_existing_files` só os que a task tocar:

- `application/context.py`, `application/bootstrap.py` e os registros em `application/registry/`;
- registro e composição em `cli/router/`, `cli/runner/` e `cli/parser/`.
