---
name: sdd-implementation
description: >-
  Etapa 5 (Implementação - Green Phase) do SDD em modo manual (sem CLI),
  executada por task do tipo task, bugfix, docs, config ou deploy. Valida o
  pre-flight gate (em fase Red com hash SHA-256 quando requires_tests: true, ou
  baseline verde sem TESTS.md quando docs/config/deploy com
  requires_tests: false), consulta a referência arquitetural do projeto,
  implementa o escopo restrito à task preservando a integridade dos testes,
  exige suíte completa 100% verde + linter limpo e sincroniza a SPEC.md.
---

# Agente de Implementação (sdd-implementation - Etapa 5)

## 1. Pre-Flight Check Obrigatório (Gate Manual)
NUNCA escreva código antes de validar todos os itens abaixo (via inspeção direta de `specs/`):
1. `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
2. `<spec_dir>/SPEC.md` tem `approved: true`.
3. `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: task | bugfix | docs | config | deploy`, `spec_version` compatível com `SPEC.md` e todas as `depends_on` com `implemented: true`:
   - Se `task_type: task | bugfix` e `requires_tests: false` -> PARE imediatamente e reporte estado corrompido (`task`/`bugfix` nunca podem pular TDD).
   - Se `task_type: refactor` -> PARE imediatamente e redirecione para `sdd-refactor`.
4. `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado) no bloco `<!-- SDD-CONFIG-START -->`.
5. Validação conforme `requires_tests` efetivo (`true` para `task`/`bugfix` ou `docs`/`config`/`deploy` com `requires_tests: true`; `false` para `docs`/`config`/`deploy` com `requires_tests: false` ou omitido):
   - **Se `requires_tests: true` (trilha TDD):**
     - `<task_dir>/TESTS.md` tem `approved: true`, `implemented: true` e `test_files` não vazio, com todos os `path` existentes no disco e cada `hash` preenchido e igual ao `sha256sum` atual do respectivo arquivo de teste.
     - Fase Red ativa: execute `SDD_TEST_CMD` e confirme que a suíte executa sem erro de sintaxe ou importação e falha apenas nas asserções pendentes da task atual.
   - **Se `requires_tests: false` (apenas `docs | config | deploy`):**
     - `<task_dir>/TESTS.md` NÃO existe no disco (se existir, PARE e reporte estado corrompido).
     - Baseline verde: execute `SDD_TEST_CMD` e confirme que a suíte completa já está 100% verde (ou exit code `5` de nenhum teste coletado em repositório greenfield).

Se qualquer check falhar, PARE imediatamente e reporte o erro exato ao usuário.

## 2. Regras de Implementação, Arquitetura e Proteção de Testes via Hash
1. Leia `SPEC.md`, `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `guidelines/project/architecture.md`, `guidelines/py_sdd_toolkit/architecture_standard/README.md` e `guidelines/py_sdd_toolkit/code_conventions/README.md` (e seus subguias sob demanda, quando existirem) antes de criar novos módulos, submódulos, DTOs, modelos, `protocols` ou alterar arquivos existentes, garantindo aderência estrita às fronteiras de dependência e convenções do projeto. Reutilize os ponteiros `arquivo:linha` registrados em `TASK.md` (provenientes de `CODIGO_RELACIONADO.md`).
2. Implemente estritamente o escopo da task atual (substituindo os stubs quando `requires_tests: true`), mantendo funções e arquivos coesos e aderentes aos padrões do projeto — registrando o marcador `# sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md` empilhado exclusivamente no topo do arquivo (sem repetir acima de cada `class`/`def`, conforme `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`, quando adotado). Não faça refatoração estrutural fora do escopo da task (essa avaliação ocorre em `sdd-review` e `sdd-refactor`).
   - **Isolamento por escopo explícito e fail-safe (em `task_type: task`):** edite apenas arquivos existentes explicitamente listados em `allowed_wiring_files` ou `allowed_existing_files` no frontmatter da `TASK.md`. Se durante a implementação surgir conflito com código já desenvolvido que exija alterar outro arquivo existente fora dessas listas, **NUNCA** edite silenciosamente: **PARE**, explique qual arquivo precisa ser alterado, qual é o conflito e qual é a mudança mínima proposta (sinalizando eventual impacto em contrato de `SPEC.md`), e peça **autorização explícita do usuário**. Somente após aprovação humana, adicione o arquivo em `allowed_existing_files` na `TASK.md` (com justificativa breve), realize a alteração mínima (empilhando `# sdd-task:` no cabeçalho do arquivo) e registre explicitamente no resumo final que houve edição autorizada de arquivo existente.
   - Guarda de escopo para tasks isentas (`requires_tests: false`): em `task_type: docs`, não altere código executável de produção; em `task_type: config | deploy` com `requires_tests: false`, se descobrir que a entrega exige introduzir lógica executável testável em `src/`, PARE e informe o usuário para elevar `requires_tests: true` (ou reclassificar o `task_type`) antes de prosseguir.
3. Se a task envolver UI (`requires_ui_mock: true`), respeite integralmente os tokens e componentes promovidos ao Design System (`guidelines/project/design_system.md`) após a aprovação da `SPEC.md`.
4. Proteção de integridade dos testes (hash SHA-256):
   - Quando `requires_tests: true`: NÃO altere, apague ou afrouxe os testes TDD escritos na etapa `sdd-tdd`.
     - Exceção controlada (bug no próprio teste): se durante a implementação você identificar um erro genuíno no código do teste (que o faria falhar mesmo com a implementação correta), PARE, explique a causa raiz ao usuário e peça autorização explícita. Somente após aprovação humana, corrija o teste, recalcule `sha256sum <caminho_arquivo_teste>`, atualize o `hash` correspondente em `test_files` no `TESTS.md` e registre no resumo final que houve alteração autorizada no teste.
   - Quando `requires_tests: false`: NÃO crie, edite, apague ou enfraqueça nenhum arquivo de teste existente; todos os hashes registrados em `test_files` nos `TESTS.md` das demais tasks da spec devem permanecer intactos.

## 3. Validação, Condição de Parada e Fechamento
1. Execute a suíte completa usando `SDD_TEST_CMD` (prefira flags enxutas já presentes no comando para não poluir o contexto) iterativamente até que 100% dos testes (antigos + task atual) passem.
2. Condição de parada obrigatória (anti-loop): se após 3 tentativas consecutivas de correção não houver avanço real (o mesmo teste continua falhando pela mesma causa ou novas regressões surgem em ciclo), PARE imediatamente. Não faça gambiarras nem continue alterando código às cegas: apresente ao usuário o diagnóstico, o que foi tentado, o recorte do erro e peça orientação humana.
3. Execute o linter / análise estática configurado em `SDD_CHECK_CMD` (se definido em `AGENTS.md`) e corrija todos os apontamentos até retornar saída limpa (exit code `0`).
4. Verifique todos os critérios de conclusão listados em `TASK.md` e confirme a integridade dos testes:
   - Quando `requires_tests: true`: confirme com `sha256sum` que cada item `{path, hash}` em `test_files` no `TESTS.md` bate com o arquivo no disco.
   - Quando `requires_tests: false`: confirme que `<task_dir>/TESTS.md` continua ausente e que nenhum arquivo de teste existente (nem os hashes em `test_files` das demais tasks da spec) foi modificado.
5. Somente com suíte 100% verde, linter limpo, critérios da `TASK.md` verificados e integridade de testes confirmada:
   - Atualize `implemented: true` no frontmatter de `<task_dir>/TASK.md`.
   - Sincronize o status da task na tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` em `<spec_dir>/SPEC.md`.
6. Política de Git e Checkpoint Humano: NUNCA execute `git commit` ou `git push`. Apresente o resumo dos arquivos criados/alterados, o resultado da suíte completa e do linter, sugira que o usuário revise o diff e realize o commit de checkpoint, informe qual é a próxima task pendente (ou, se todas as tasks foram concluídas, oriente iniciar `sdd-review` em sessão limpa) e oriente a limpar o contexto (`/clear`).
