# Convenções de Testes do Projeto: py-sdd-toolkit

> Versão mínima, de propósito. A spec `00_04_refatoracao_application` completa este documento.

Estende [../py_sdd_toolkit/testing_standard.md](../py_sdd_toolkit/testing_standard.md). Aqui fica só o que é próprio deste projeto.

## 1. Sandboxes Isolados (`tmp_path`)

- Testes de `integrations/` e qualquer teste que manipule `specs/` ou Git devem operar apenas em diretórios temporários (`tmp_path`), com repositório Git inicializado no sandbox — nunca sobre o repositório real.

## 2. Contratos da CLI (`cli/`)

- Validar o envelope JSON de 10 chaves em `stdout` (`sdd_agent` e `sdd --json`), logs e tracebacks em `stderr` e os exit codes (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`), conforme [architecture.md](architecture.md).

## 3. Ainda sem definição

Contratos de teste de `application/` (hierarquia de erros, resultado e fases de validação), que acompanham a seção 3 de [architecture.md](architecture.md).
