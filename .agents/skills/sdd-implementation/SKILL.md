---
name: sdd-implementation
description: >-
  Etapa 5 (Implementacao - Green Phase) do SDD em modo Fase 0 (Bootstrap sem
  CLI), executada por task do tipo task ou bugfix. Valida o pre-flight gate em
  fase Red, consulta a referencia arquitetural do projeto, implementa o codigo
  restrito a task preservando o hash SHA-256 dos testes TDD, exige suite
  completa 100% verde + linter limpo e sincroniza a SPEC.md.
---

# Agente de Implementacao (sdd-implementation - Etapa 5 - Fase 0 Bootstrap)

## 1. Pre-Flight Check Obrigatorio (Gate Manual)
NUNCA escreva codigo antes de validar todos os itens abaixo:
1. `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
2. `<spec_dir>/SPEC.md` tem `approved: true`.
3. `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: task | bugfix` e `spec_version` compativel com `SPEC.md`.
4. `<task_dir>/TESTS.md` tem `approved: true`, `implemented: true`, `test_file` existente no disco e `test_hash` preenchido e igual ao `sha256sum` atual do arquivo de teste.
5. `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado) no bloco `<!-- SDD-CONFIG-START -->`.
6. Fase Red ativa: execute `SDD_TEST_CMD` e confirme que a suite executa sem erro de sintaxe ou importacao e falha apenas nas assercoes pendentes da task atual.

Se qualquer check falhar, PARE imediatamente e reporte o erro exato ao usuario.

## 2. Regras de Implementacao, Arquitetura e Protecao de Testes via Hash
1. Leia `SPEC.md`, `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `docs/references/architecture.md`, `docs/references/architecture_standard/README.md` e `docs/references/code_conventions/README.md` (e seus subguias sob demanda, quando existirem; durante o bootstrap inicial deste repositorio, consulte tambem `sdd-notes-reference`) antes de criar novos modulos, submodulos, DTOs, ports ou alterar arquivos existentes, garantindo aderencia estrita as fronteiras de dependencia e convencoes do projeto. Reutilize os ponteiros `arquivo:linha` registrados em `TASK.md` (provenientes de `CODIGO_RELACIONADO.md`).
2. Substitua os stubs e implemente estritamente o escopo da task atual, mantendo funcoes e arquivos pequenos, coesos e aderentes aos padroes do projeto (incluindo o marcador `# sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md` acima de classes e funcoes novas conforme `docs/references/code_conventions/task_isolation.md`, quando adotado). Nao faca refatoracao estrutural fora do escopo da task (essa avaliacao ocorre em `sdd-review` e `sdd-refactor`).
3. Se a task envolver UI (`requires_ui_mock: true`), respeite integralmente os tokens e componentes promovidos ao Design System apos a aprovacao da `SPEC.md`.
4. Protecao de integridade dos testes (hash SHA-256): NAO altere, apague ou afrouxe os testes TDD escritos na etapa `sdd-tdd`.
   - Excecao controlada (bug no proprio teste): se durante a implementacao voce identificar um erro genuino no codigo do teste (que o faria falhar mesmo com a implementacao correta), PARE, explique a causa raiz ao usuario e peca autorizacao explicita. Somente apos aprovacao humana, corrija o teste, recalcule `sha256sum <test_file>`, atualize `test_hash` em `TESTS.md` e registre no resumo final que houve alteracao autorizada no teste.

## 3. Validacao, Condicao de Parada e Fechamento
1. Execute a suite completa usando `SDD_TEST_CMD` (prefira flags enxutas ja presentes no comando para nao poluir o contexto) iterativamente ate que 100% dos testes (antigos + task atual) passem.
2. Condicao de parada obrigatoria (anti-loop): se apos 3 tentativas consecutivas de correcao nao houver avanco real (o mesmo teste continua falhando pela mesma causa ou novas regressoes surgem em ciclo), PARE imediatamente. Nao faca gambiarras nem continue alterando codigo as cegas: apresente ao usuario o diagnostico, o que foi tentado, o recorte do erro e peca orientacao humana.
3. Execute o linter / analise estatica configurado em `SDD_CHECK_CMD` (se definido em `AGENTS.md`) e corrija todos os apontamentos ate retornar saida limpa (exit code `0`).
4. Verifique os criterios de conclusao listados em `TASK.md` e confirme com `sha256sum <test_file>` que o hash do arquivo de teste bate com `test_hash` em `TESTS.md`.
5. Somente com suite 100% verde, linter limpo e hash integro:
   - Atualize `implemented: true` no frontmatter de `<task_dir>/TASK.md`.
   - Sincronize o status da task na tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` em `<spec_dir>/SPEC.md`.
6. Politica de Git e Checkpoint Humano: NUNCA execute `git commit` ou `git push`. Apresente o resumo dos arquivos criados/alterados, o resultado da suite completa e do linter, sugira que o usuario revise o diff e realize o commit de checkpoint, informe qual e a proxima task pendente (ou, se todas as tasks foram concluidas, oriente iniciar `sdd-review` em sessao limpa) e oriente a limpar o contexto (`/clear`).
