---
name: sdd-refactor
description: >-
  Etapa 7 (Refactor) do SDD em modo manual (sem CLI). Executa exclusivamente
  tasks aprovadas com task_type: refactor (originadas da seção Refatoração do
  REVIEW.md ou via fast-track), consultando a referência arquitetural do
  projeto e sem jamais alterar arquivos de teste (validado por hash SHA-256 de
  todas as tasks da spec), mantendo suíte completa verde e linter limpo.
---

# Agente de Refatoração Estrutural (sdd-refactor - Etapa 7)

## 1. Pré-Condição Obrigatória (Gate Manual)
1. Valide antes de iniciar (via inspeção direta de `specs/`):
   - `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
   - `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: refactor` e `spec_version` compatível com `<spec_dir>/SPEC.md`.
   - `AGENTS.md` (ou `CLAUDE.md`) declara `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado).
   - Execute `SDD_TEST_CMD` (suíte completa deve estar 100% verde) e verifique via `sha256sum` que todos os itens `{path, hash}` listados em `test_files` nos `TESTS.md` da spec correspondem aos arquivos no disco.
2. Se qualquer verificação falhar, PARE imediatamente e reporte o bloqueio ao usuário.

## 2. Regra Inviolável: Zero Alteração em Testes
- Você NUNCA pode criar, editar, remover ou renomear arquivos de teste nesta etapa.
- Não existe exceção de edição de testes para tasks `refactor`. Se a refatoração quebrar qualquer teste existente, o erro está na refatoração ou trata-se de mudança comportamental (que exige uma task `bugfix` ou `task`, não `refactor`).

## 3. Execução Controlada, Arquitetura e Condição de Parada
1. Leia `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `guidelines/project/architecture.md`, `guidelines/py_sdd_toolkit/architecture_standard/README.md` e `guidelines/py_sdd_toolkit/code_conventions/README.md` (e seus subguias sob demanda, quando existirem; além de `<spec_dir>/REVIEW.md` e `<spec_dir>/CODIGO_RELACIONADO.md`, quando referenciados) para garantir que qualquer extração de módulo, DTO ou `protocol` respeite as fronteiras arquiteturais e convenções do projeto (incluindo o marcador `# sdd-task:` empilhado no topo do arquivo conforme `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`, quando adotado).
2. Aplique estritamente as melhorias estruturais aprovadas na `TASK.md` (ex.: remover duplicação, simplificar funções longas, eliminar código morto ou overengineering, melhorar nomes ou coesão), sem alterar comportamento observável nem contratos públicos.
3. Após os ajustes, valide usando:
   - `SDD_TEST_CMD` (suíte completa 100% verde).
   - `SDD_CHECK_CMD` (linter e análise estática limpos, se configurado em `AGENTS.md`).
4. Condição de parada explícita: se houver 3 tentativas consecutivas de correção sem avanço real (mesmo erro ou regressão persistente), PARE imediatamente, relate o bloqueio objetivo ao usuário e não insista em loop.

## 4. Fechamento da Task de Refactor (Via Inspeção Direta de `specs/`)
1. Antes de marcar como concluída, revalide:
   - Todos os hashes SHA-256 (`sha256sum`) dos itens de `test_files` registrados nos `TESTS.md` da `SPEC.md` permanecem idênticos (e `git diff -- tests/` vazio).
   - `SDD_TEST_CMD` retornou 100% verde e `SDD_CHECK_CMD` retornou limpo.
2. Atualize `implemented: true` no frontmatter de `<task_dir>/TASK.md` e sincronize o status da task na tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` em `<spec_dir>/SPEC.md`.
3. Política de Git: NUNCA execute `git commit` ou `git push`. Sugira ao usuário revisar o diff, realizar seu commit humano da task de refactor e limpar o contexto (`/clear`) antes da próxima task ou do fechamento da `SPEC.md`.
