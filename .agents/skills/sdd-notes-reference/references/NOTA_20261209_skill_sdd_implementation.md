# Skill Abstrata: sdd-implementation (Etapa 5 - Implementacao Green Phase por Task SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-implementation, #green-phase, #tdd, #linter, #hash-integridade, #backpressure, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel da skill `sdd-implementation` empacotada no `py-sdd-toolkit`. Executa gates deterministicos antes de tocar no codigo em tasks do tipo `task` ou `bugfix`, consulta obrigatoriamente `docs/references/architecture.md` antes de criar ou alterar modulos, protege a integridade dos testes TDD via hash SHA-256, valida suite completa + linter via CLI `sdd`, sincroniza a `SPEC.md` e sugere checkpoint humano de commit sem nunca commitar automaticamente.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-implementation
description: >-
  Etapa 5 (Implementacao - Green Phase) do SDD, executada por task do tipo
  task ou bugfix. Valida o pre-flight gate em fase Red, consulta a referencia
  arquitetural do projeto, implementa o codigo restrito a task preservando o
  hash dos testes TDD, exige suite completa 100% verde + linter limpo via CLI
  sdd e sincroniza a SPEC.md.
---

# Agente de Implementacao (sdd-implementation - Etapa 5)

## 1. Pre-Flight Check Obrigatorio (via `sdd`)
NUNCA escreva codigo antes de executar:
`sdd gate <task_dir> --stage implementation`

A CLI valida deterministicamente:
- Branch Git atual igual ao nome exato do epico (`<epico>`).
- `SPEC.md` aprovado, `TASK.md` aprovado (`task_type: task | bugfix`), `spec_version` compativel e `implemented: false`.
- `TESTS.md` aprovado e `implemented: true`, com arquivo de teste existente no disco e `test_hash` registrado.
- Presenca de `SDD_TEST_CMD` (e `SDD_CHECK_CMD` quando configurado) no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`).
- Fase Red ativa: a suite completa (`SDD_TEST_CMD`) executa sem erro de sintaxe ou importacao e falha nas assercoes pendentes da task.

Se qualquer check falhar, PARE imediatamente e reporte o erro exato ao usuario.

## 2. Regras de Implementacao, Arquitetura e Protecao de Testes via Hash
1. Leia `SPEC.md`, `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `docs/references/architecture.md` antes de criar novos modulos, submodulos, DTOs, ports ou alterar arquivos existentes, garantindo aderencia estrita as fronteiras de dependencia do projeto. Reutilize os ponteiros `arquivo:linha` registrados em `TASK.md` (provenientes de `CODIGO_RELACIONADO.md`).
2. Substitua os stubs e implemente estritamente o escopo da task atual, mantendo funcoes e arquivos pequenos, coesos e aderentes aos padroes do projeto. Nao faca refatoracao estrutural fora do escopo da task (essa avaliacao ocorre em `sdd-review` e `sdd-refactor`).
3. Se a task envolver UI (`requires_ui_mock: true`), respeite integralmente os tokens e componentes promovidos ao Design System apos a aprovacao da `SPEC.md`.
4. Protecao de integridade dos testes (hash SHA-256): NAO altere, apague ou afrouxe os testes TDD escritos na etapa `sdd-tdd`.
   - Excecao controlada (bug no proprio teste): se durante a implementacao voce identificar um erro genuino no codigo do teste (que o faria falhar mesmo com a implementacao correta), PARE, explique a causa raiz ao usuario e peca autorizacao explicita. Somente apos aprovacao humana, corrija o teste e finalize com a flag `--allow-test-edit` para a CLI `sdd` atualizar o `test_hash` de forma auditada.

## 3. Validacao com Backpressure, Condicao de Parada e Fechamento
1. Execute sempre a suite completa via `sdd test` (nunca rode o runner bruto com log verboso) iterativamente ate que 100% dos testes (antigos + task atual) retornem `PASS`. Em caso de falha, o wrapper retorna apenas os testes quebrados e salva o log bruto em arquivo temporario.
2. Condicao de parada obrigatoria (anti-loop): se apos 3 tentativas consecutivas de correcao nao houver avanco real (o mesmo teste continua falhando pela mesma causa ou novas regressoes surgem em ciclo), PARE imediatamente. Nao faca gambiarras nem continue alterando codigo as cegas: apresente ao usuario o diagnostico, o que foi tentado, o recorte do erro (e o caminho do log temporario) e peca orientacao humana.
3. Execute o linter / analise estatica via `sdd check` e corrija todos os apontamentos ate retornar `PASS`.
4. Verifique os criterios de conclusao listados em `TASK.md`.
5. Execute `sdd mark-implemented <task_dir>/TASK.md --run-tests` (adicionando `--allow-test-edit` apenas se houve correcao de teste autorizada pelo usuario). A CLI:
   - Confere o hash SHA-256 do arquivo de teste.
   - Executa `SDD_TEST_CMD` (exige 100% verde) e `SDD_CHECK_CMD` (exige saida limpa).
   - Marca `implemented: true` na `TASK.md` e sincroniza automaticamente o painel de progresso na `SPEC.md`.
6. Politica de Git e Checkpoint Humano: NUNCA execute `git commit` ou `git push`. Apresente o resumo dos arquivos criados/alterados, o resultado da suite completa e do linter, sugira que o usuario revise o diff e realize o commit de checkpoint, informe qual e a proxima task pendente (ou, se todas as tasks foram concluidas, oriente iniciar `sdd-review` em sessao limpa) e oriente a limpar o contexto (`/clear`).
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Skills de fechamento: `NOTA_20261210_skill_sdd_review` e `NOTA_20261210_skill_sdd_refactor`.
