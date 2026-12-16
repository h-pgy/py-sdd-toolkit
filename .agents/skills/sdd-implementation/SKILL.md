---
name: sdd-implementation
description: >-
  Etapa 5 (Implementação - Green Phase) do SDD em modo Fase 0 (Bootstrap sem
  CLI), executada por task do tipo task ou bugfix. Valida o pre-flight gate em
  fase Red, consulta a referência arquitetural do projeto, implementa o código
  restrito à task preservando o hash SHA-256 dos testes TDD, exige suíte
  completa 100% verde + linter limpo e sincroniza a SPEC.md.
---

# Agente de Implementação (sdd-implementation - Etapa 5 - Fase 0 Bootstrap)

## 1. Pre-Flight Check Obrigatório (Gate Manual)
NUNCA escreva código antes de validar todos os itens abaixo:
1. `git branch --show-current` corresponde ao nome exato do `<epico>` e não é `main`/`master`.
2. `<spec_dir>/SPEC.md` tem `approved: true`.
3. `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: task | bugfix` e `spec_version` compatível com `SPEC.md`.
4. `<task_dir>/TESTS.md` tem `approved: true`, `implemented: true`, `test_file` existente no disco e `test_hash` preenchido e igual ao `sha256sum` atual do arquivo de teste.
5. `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado) no bloco `<!-- SDD-CONFIG-START -->`.
6. Fase Red ativa: execute `SDD_TEST_CMD` e confirme que a suíte executa sem erro de sintaxe ou importação e falha apenas nas asserções pendentes da task atual.

Se qualquer check falhar, PARE imediatamente e reporte o erro exato ao usuário.

## 2. Regras de Implementação, Arquitetura e Proteção de Testes via Hash
1. Leia `SPEC.md`, `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `docs/references/architecture.md`, `docs/references/architecture_standard/README.md` e `docs/references/code_conventions/README.md` (e seus subguias sob demanda, quando existirem; durante o bootstrap inicial deste repositório, consulte também `sdd-notes-reference`) antes de criar novos módulos, submódulos, DTOs, ports ou alterar arquivos existentes, garantindo aderência estrita às fronteiras de dependência e convenções do projeto. Reutilize os ponteiros `arquivo:linha` registrados em `TASK.md` (provenientes de `CODIGO_RELACIONADO.md`).
2. Substitua os stubs e implemente estritamente o escopo da task atual, mantendo funções e arquivos pequenos, coesos e aderentes aos padrões do projeto (incluindo o marcador `# sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md` acima de classes e funções novas conforme `docs/references/code_conventions/task_isolation.md`, quando adotado). Não faça refatoração estrutural fora do escopo da task (essa avaliação ocorre em `sdd-review` e `sdd-refactor`).
3. Se a task envolver UI (`requires_ui_mock: true`), respeite integralmente os tokens e componentes promovidos ao Design System após a aprovação da `SPEC.md`.
4. Proteção de integridade dos testes (hash SHA-256): NÃO altere, apague ou afrouxe os testes TDD escritos na etapa `sdd-tdd`.
   - Exceção controlada (bug no próprio teste): se durante a implementação você identificar um erro genuíno no código do teste (que o faria falhar mesmo com a implementação correta), PARE, explique a causa raiz ao usuário e peça autorização explícita. Somente após aprovação humana, corrija o teste, recalcule `sha256sum <test_file>`, atualize `test_hash` em `TESTS.md` e registre no resumo final que houve alteração autorizada no teste.

## 3. Validação, Condição de Parada e Fechamento
1. Execute a suíte completa usando `SDD_TEST_CMD` (prefira flags enxutas já presentes no comando para não poluir o contexto) iterativamente até que 100% dos testes (antigos + task atual) passem.
2. Condição de parada obrigatória (anti-loop): se após 3 tentativas consecutivas de correção não houver avanço real (o mesmo teste continua falhando pela mesma causa ou novas regressões surgem em ciclo), PARE imediatamente. Não faça gambiarras nem continue alterando código às cegas: apresente ao usuário o diagnóstico, o que foi tentado, o recorte do erro e peça orientação humana.
3. Execute o linter / análise estática configurado em `SDD_CHECK_CMD` (se definido em `AGENTS.md`) e corrija todos os apontamentos até retornar saída limpa (exit code `0`).
4. Verifique os critérios de conclusão listados em `TASK.md` e confirme com `sha256sum <test_file>` que o hash do arquivo de teste bate com `test_hash` em `TESTS.md`.
5. Somente com suíte 100% verde, linter limpo e hash íntegro:
   - Atualize `implemented: true` no frontmatter de `<task_dir>/TASK.md`.
   - Sincronize o status da task na tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` em `<spec_dir>/SPEC.md`.
6. Política de Git e Checkpoint Humano: NUNCA execute `git commit` ou `git push`. Apresente o resumo dos arquivos criados/alterados, o resultado da suíte completa e do linter, sugira que o usuário revise o diff e realize o commit de checkpoint, informe qual é a próxima task pendente (ou, se todas as tasks foram concluídas, oriente iniciar `sdd-review` em sessão limpa) e oriente a limpar o contexto (`/clear`).
