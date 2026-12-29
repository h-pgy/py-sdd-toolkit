---
name: sdd-tdd
description: >-
  Etapa 4 do SDD (TDD, fase Red) em modo manual (sem CLI), por task do tipo task
  ou bugfix. Escreve o plano TESTS.md sem código, cria stubs e testes que falham
  só por falta de implementação e trava os testes por hash SHA-256.
---

# TDD (`sdd-tdd`, etapa 4)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3). Só `task` e `bugfix` passam por aqui.
2. Leia a `TASK.md`, a `SPEC.md`, `guidelines/py_sdd_toolkit/testing_standard.md`, `guidelines/project/testing.md` (se existir) e o que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar para os stubs. Se a task não bate mais com o que as dependências entregaram, pare.
3. Rode `SDD_TEST_CMD`: a suíte precisa estar verde, fora falha explicada (gate comum).
4. Se `TESTS.md` já existe, retome: em `draft`, acerte-o pela `TASK.md` atual e reapresente; em `approved`, vá para a seção 3.

## 2. Planejar em `TESTS.md`
1. Derive os testes dos critérios de conclusão e dos contratos da `TASK.md`, incluindo os caminhos de falha, e não dos snippets: um erro no snippet precisa fazer algum teste falhar.
2. Escreva sem código. Cada teste diz nome, camada, o que valida em 1 linha, entrada, doubles e resultado esperado.
3. Se a `TASK.md` troca um contrato, liste os testes antigos que saem ou são reescritos.
4. Se passar de ~15 testes, reveja o tamanho da task ou peça liberação ao usuário e registre-a no `TESTS.md`. Nunca junte comportamentos para caber.
5. O frontmatter é só `status: draft`. Peça aprovação e, com o "Sim", mude para `approved`.

## 3. Stubs e fase Red
1. Prepare o código para os testes rodarem:
   - função, método ou classe nova: só a assinatura, lançando `NotImplementedError`;
   - DTO, exceção, constante e `Protocol` novos: completos, porque não têm comportamento a testar;
   - código que já existe: mantenha o corpo. Mude só a assinatura, se o contrato pedir;
   - `# sdd-task: <caminho da TASK.md>` no topo de cada arquivo de código em `src/`.
2. Só edite arquivo existente que esteja em `allowed_existing_files`. Se precisar de outro, siga `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`.
3. Escreva os testes na pasta que espelha `src/`. Se a unidade já tem arquivo de teste, use-o.
4. Rode `SDD_TEST_CMD`: nenhum erro de sintaxe, importação ou coleta, e só os testes novos e os antigos reescritos pelo contrato falham (por falta de implementação em `task`, ou pelo defeito atual em `bugfix`), salvo os de comportamento que já existe (seção 4 de `testing_standard.md`). Fora os listados no plano, os antigos continuam passando.
5. Rode `SDD_CHECK_CMD` e corrija o que vier dos testes. Aceite só o que o stub incompleto explica.
6. Registre cada arquivo de teste em `<spec_dir>/tests.sha256` como diz a seção 4 de `testing_standard.md` e ponha `TESTS.md` em `locked`.
