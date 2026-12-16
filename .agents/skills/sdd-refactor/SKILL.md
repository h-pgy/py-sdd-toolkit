---
name: sdd-refactor
description: >-
  Etapa 7 (Refactor) do SDD em modo Fase 0 (Bootstrap sem CLI). Executa
  exclusivamente tasks aprovadas com task_type: refactor (originadas da secao
  Refatoracao do REVIEW.md ou via fast-track), consultando a referencia
  arquitetural do projeto e sem jamais alterar arquivos de teste (validado por
  hash SHA-256 de todas as tasks da spec), mantendo suite completa verde e
  linter limpo.
---

# Agente de Refatoracao Estrutural (sdd-refactor - Etapa 7 - Fase 0 Bootstrap)

## 1. Pre-Condicao Obrigatoria (Gate Manual)
1. Valide antes de iniciar:
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: refactor` e `spec_version` compativel com `<spec_dir>/SPEC.md`.
   - `AGENTS.md` (ou `CLAUDE.md`) declara `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado).
   - Execute `SDD_TEST_CMD` (suite completa deve estar 100% verde) e verifique via `sha256sum` que todos os `test_file` registrados nos `TESTS.md` da spec correspondem aos respectivos `test_hash`.
2. Se qualquer verificacao falhar, PARE imediatamente e reporte o bloqueio ao usuario.

## 2. Regra Inviolavel: Zero Alteracao em Testes
- Voce NUNCA pode criar, editar, remover ou renomear arquivos de teste nesta etapa.
- Nao existe excecao de edicao de testes para tasks `refactor`. Se a refatoracao quebrar qualquer teste existente, o erro esta na refatoracao ou trata-se de mudanca comportamental (que exige uma task `bugfix` ou `task`, nao `refactor`).

## 3. Execucao Controlada, Arquitetura e Condicao de Parada
1. Leia `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `docs/references/architecture.md`, `docs/references/architecture_standard/README.md` e `docs/references/code_conventions/README.md` (e seus subguias sob demanda, quando existirem; alem de `<spec_dir>/REVIEW.md` e `<spec_dir>/CODIGO_RELACIONADO.md`, quando referenciados) para garantir que qualquer extracao de modulo, DTO ou port respeite as fronteiras arquiteturais e convencoes do projeto.
2. Aplique estritamente as melhorias estruturais aprovadas na `TASK.md` (ex.: remover duplicacao, simplificar funcoes longas, eliminar codigo morto, melhorar nomes ou coesao), sem alterar comportamento observavel nem contratos publicos.
3. Apos os ajustes, valide usando:
   - `SDD_TEST_CMD` (suite completa 100% verde).
   - `SDD_CHECK_CMD` (linter e analise estatica limpos, se configurado em `AGENTS.md`).
4. Condicao de parada explicita: se houver 3 tentativas consecutivas de correcao sem avanco real (mesmo erro ou regressao persistente), PARE imediatamente, relate o bloqueio objetivo ao usuario e nao insista em loop.

## 4. Fechamento da Task de Refactor (Direto em Markdown/YAML)
1. Antes de marcar como concluida, revalide:
   - Todos os hashes SHA-256 (`sha256sum`) dos `test_file` registrados nos `TESTS.md` da `SPEC.md` permanecem identicos (e `git diff -- tests/` vazio).
   - `SDD_TEST_CMD` retornou 100% verde e `SDD_CHECK_CMD` retornou limpo.
2. Atualize `implemented: true` no frontmatter de `<task_dir>/TASK.md` e sincronize o status da task na tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` em `<spec_dir>/SPEC.md`.
3. Politica de Git: NUNCA execute `git commit` ou `git push`. Sugira ao usuario revisar o diff, realizar seu commit humano da task de refactor e limpar o contexto (`/clear`) antes da proxima task ou do fechamento da `SPEC.md`.
