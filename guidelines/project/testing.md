# Convenções de Testes do Projeto: py-sdd-toolkit

Estende [../py_sdd_toolkit/testing_standard.md](../py_sdd_toolkit/testing_standard.md). Aqui fica só o que é próprio deste projeto. Os contratos testados estão em [architecture.md](architecture.md).

## 1. Sandboxes Isolados (`tmp_path`)

- Testes de `integrations/` e qualquer teste que manipule `specs/` ou Git devem operar apenas em diretórios temporários (`tmp_path`), com repositório Git inicializado no sandbox — nunca sobre o repositório real.

## 2. Contratos da CLI (`cli/`)

- Validar o envelope JSON de 10 chaves em `stdout` (`sdd_agent` e `sdd --json`), logs e tracebacks em `stderr` e os exit codes (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`).
- Teste de ponta a ponta entra por `main` ou `main_agent` e cobre `stdout`, `stderr` e exit code juntos: os três são um contrato só.

## 3. Contratos de `application/`

- **Erro:** verifique com `pytest.raises` e pelos campos do `ApplicationError` (`code`, `status`, `context`, `state`, `warnings`...). `run()` nunca devolve resultado de erro.
- **Rollback:** todo caso de uso com comando testa que a falha desfaz os comandos já concluídos.
- **Estado em duas fases:** use um validador falso, que implementa `StateValidatorPort`. Fase 1 levanta `CorruptedStateError`; fase 2, `BlockedActionError`.

## 4. Ação de teste

- Os testes de ponta a ponta usam uma ação só, na fixture `run_cli` de `tests/conftest.py`. Não crie outra por arquivo de teste.
- Mudança de contrato altera a fixture, não as asserções.
