---
name: sdd-refactor
description: >-
  Etapa 7 do SDD (refactor) em modo manual (sem CLI). Executa task do tipo
  refactor sem mudar comportamento nem contrato, com os testes travados por
  hash. Só move ou renomeia teste quando a TASK.md aprovada lista os arquivos.
---

# Refactor (`sdd-refactor`, etapa 7)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3). Só `refactor` passa por aqui.
2. `SDD_TEST_CMD` está verde e `sha256sum -c <spec_dir>/tests.sha256` passa, se o arquivo existir.
3. Leia a `TASK.md`, a `SPEC.md`, `guidelines/project/architecture.md` e só os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicarem para o que vai mudar.

## 2. Refatorar
1. Aplique só as melhorias aprovadas na `TASK.md`. Se o comportamento ou um contrato público precisar mudar, pare: é `task` ou `bugfix`.
2. Não altere teste. A exceção são os arquivos que a `TASK.md` lista para mover ou renomear, como diz a seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`.
3. Só edite arquivo existente que esteja em `allowed_existing_files`, com o marcador `# sdd-task:` no topo do arquivo em `src/`. Se precisar de outro, siga `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`.

## 3. Fechar
1. Rode `SDD_TEST_CMD` e `SDD_CHECK_CMD` até passarem. Depois de 3 tentativas sem avanço, pare e mostre o diagnóstico.
2. Se moveu ou renomeou testes, regrave os hashes dos testes movidos (seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`); rode `sha256sum -c` de novo e confirme em `git status --short -- tests/` que só mudaram os testes listados.
3. Ponha a `TASK.md` em `done` e atualize o painel da `SPEC.md`.
