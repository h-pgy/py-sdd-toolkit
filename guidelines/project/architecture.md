# Arquitetura do Projeto: py-sdd-toolkit

> Versão mínima, de propósito. A spec `00_04_refatoracao_application` completa este documento. Até lá, `src/` ainda segue a estrutura anterior (`app/`), que não serve de modelo.

Estende [../py_sdd_toolkit/architecture_standard/README.md](../py_sdd_toolkit/architecture_standard/README.md) e [../py_sdd_toolkit/code_conventions/reading_guide.md](../py_sdd_toolkit/code_conventions/reading_guide.md). Aqui fica só o que é próprio deste projeto.

## 1. O que o projeto é

- `resources/`: skills `sdd-*`, templates e guidelines distribuídos aos projetos.
- `cli/`: a única interface. Expõe os mesmos casos de uso em dois comandos, `sdd` (humano) e `sdd_agent` (agente).

## 2. Contrato da CLI

- `sdd` responde em texto ou, com `--json`, em JSON. `sdd_agent` recebe e responde só JSON, sem esperar interação.
- Em modo JSON, `stdout` recebe um único objeto JSON. Logs e tracebacks vão para `stderr`.
- O envelope tem 10 chaves: `schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error` e `next_action`.
- Exit codes: `OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`.
- Só `cli/` conhece o envelope e os exit codes.

## 3. Ainda sem definição

Hierarquia de erros, resultado, estado, comandos, registros, classes base e arquivos de wiring. Se uma task depender de um deles, pare e pergunte ao usuário.
