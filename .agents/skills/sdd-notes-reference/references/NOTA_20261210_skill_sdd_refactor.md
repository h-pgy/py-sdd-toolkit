# Skill Abstrata: sdd-refactor (Etapa 7 - Execucao de Task de Refactor SDD v2)

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-refactor, #refactor, #tdd, #hash-testes, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel da skill `sdd-refactor` empacotada no `py-sdd-toolkit`. Executa exclusivamente tasks com `task_type: refactor` (criadas a partir dos itens aprovados na secao Refatoracao do `REVIEW.md` ou via fast-track em `sdd-breakdown`), consultando `docs/references/architecture.md` e garantindo separacao estrita entre implementacao de feature e limpeza estrutural, com proibicao absoluta de alterar testes verificada de forma deterministica via hash SHA-256 pela CLI `sdd`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-refactor
description: >-
  Etapa 7 (Refactor) do SDD. Executa exclusivamente tasks aprovadas com
  task_type: refactor (originadas da secao Refatoracao do REVIEW.md ou via
  fast-track), consultando a referencia arquitetural do projeto e sem jamais
  alterar arquivos de teste (validado por hash SHA-256 de todas as tasks da spec),
  mantendo suite completa verde e linter limpo.
---

# Agente de Refatoracao Estrutural (sdd-refactor - Etapa 7)

## 1. Pre-Condicao Obrigatoria
1. Execute `sdd gate <task_dir> --stage refactor`. O gate valida:
   - Branch atual igual ao nome do epico (`<epico>`).
   - `TASK.md` com `approved: true`, `task_type: refactor` e `spec_version` compativel com a `SPEC.md` ativa.
   - Suite completa verde (`SDD_TEST_CMD`) e hashes SHA-256 de todos os testes da spec intactos antes de iniciar.
2. Se qualquer verificacao falhar, pare imediatamente e informe a acao de recuperacao retornada pela CLI.

## 2. Regra Inviolavel: Zero Alteracao em Testes
- Voce NUNCA pode criar, editar, remover ou renomear arquivos de teste nesta etapa.
- A CLI `sdd` nao aceita `--allow-test-edit` para tasks do tipo `refactor`. Se a refatoracao quebrar qualquer teste existente, o erro esta na refatoracao ou trata-se de mudanca comportamental (que exige uma task `bugfix` ou `task`, nao `refactor`).

## 3. Execucao Controlada, Arquitetura e Condicao de Parada
1. Leia `TASK.md`, `AGENTS.md` (ou `CLAUDE.md`) e obrigatoriamente `docs/references/architecture.md` (alem de `<spec_dir>/REVIEW.md` e `<spec_dir>/CODIGO_RELACIONADO.md`, quando referenciados) para garantir que qualquer extracao de modulo, DTO ou port respeite as fronteiras arquiteturais do projeto.
2. Aplique estritamente as melhorias estruturais aprovadas na `TASK.md` (ex.: remover duplicacao, simplificar funcoes longas, eliminar codigo morto, melhorar nomes ou coesao), sem alterar comportamento observavel nem contratos publicos.
3. Apos os ajustes, valide usando:
   - `sdd test` (suite completa `SDD_TEST_CMD` com contrapressao de contexto).
   - `sdd check` (linter e analise estatica `SDD_CHECK_CMD`).
4. Condicao de parada explicita: se houver 3 tentativas consecutivas de correcao sem avanco real (mesmo erro ou regressao persistente), PARE imediatamente, relate o bloqueio objetivo ao usuario e nao insista em loop.

## 4. Fechamento da Task de Refactor (via `sdd`)
1. Execute `sdd mark-implemented <task_dir>/TASK.md --run-tests`.
   - Para `task_type: refactor`, a CLI verifica todos os hashes SHA-256 dos arquivos de teste registrados nas tasks da `SPEC.md` (bloqueando qualquer alteracao em teste), executa a suite completa (`SDD_TEST_CMD`) e o linter (`SDD_CHECK_CMD`), marca `TASK.md` como `implemented: true` e sincroniza o painel da `SPEC.md`.
2. Politica de Git: NUNCA execute `git commit` ou `git push`. Sugira ao usuario revisar o diff, realizar seu commit humano da task de refactor e limpar o contexto (`/clear`) antes da proxima task ou do fechamento da `SPEC.md`.
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Skill de revisao adversarial: `NOTA_20261210_skill_sdd_review`.
- Skill de breakdown: `NOTA_20261209_skill_sdd_breakdown`.
