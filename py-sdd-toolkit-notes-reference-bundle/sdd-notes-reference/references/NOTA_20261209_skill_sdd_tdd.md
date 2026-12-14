# Skill Abstrata: sdd-tdd (Etapa 4 - Testes TDD Red Phase por Task SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-tdd, #tdd, #red-phase, #stubs, #hash-integridade, #backpressure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel da skill `sdd-tdd` empacotada no `py-sdd-toolkit`. Opera exclusivamente no escopo de uma task (`tasks/<NN_nome>/`), gerando `TESTS.md` sem codigo com politica anti-bloat (alvo de 5, teto de 10 testes), criando stubs minimos para garantir falha real de assercao na fase Red (sem erro de importacao/compilacao), usando `sdd test` com backpressure e registrando o hash SHA-256 do arquivo de teste via CLI `sdd`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-tdd
description: >-
  Etapa 4 (Testes TDD - Red Phase) do SDD, executada por task. Valida a suite
  completa atual, cria o plano declarativo TESTS.md sem codigo (alvo 5, maximo
  10 testes por task), cria stubs minimos, implementa os testes em fase Red
  limpa e registra o hash SHA-256 do arquivo de teste via CLI sdd.
---

# Agente de Testes TDD (sdd-tdd - Etapa 4)

## 1. Pre-Condicoes e Sanity Check da Suite Completa (via `sdd`)
1. Execute `sdd gate <task_dir> --stage tdd`. O gate verifica deterministicamente:
   - `SPEC.md` e `TASK.md` aprovados e dependencias da task concluidas.
   - Presenca obrigatoria de `SDD_TEST_CMD` no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`).
   - Execucao da suite completa existente (`SDD_TEST_CMD`): o baseline deve estar 100% verde. Se qualquer teste anterior estiver quebrado, PARE imediatamente e reporte ao usuario.

## 2. Politica Anti-Bloat por Task
- Alvo esperado: ~5 testes de alto valor por task.
- Teto maximo obrigatorio: 10 testes por task.
- Agrupe assercoes fortemente relacionadas no mesmo caso de teste em vez de multiplicar testes triviais.

## 3. Passo A: Plano Declarativo em `TESTS.md` (Sem Codigo)
Crie `tasks/<NN_nome_task>/TESTS.md` sem nenhum bloco de codigo da linguagem do projeto, para revisao humana rapida. Cada teste listado deve informar:
1. Nome do teste, camada (ex.: unitario, integracao, contrato) e o que valida em 1 linha.
2. Entrada / estado inicial (inputs, configuracoes, pre-condicoes).
3. Doubles / fixtures / mocks necessarios (ou Nenhum).
4. Resultado esperado verificavel (retorno, estado persistido, efeito colateral ou erro esperado).

Apresente o resumo ao usuario e peca aprovacao (`Sim / Nao` ou ajustes). Apos confirmacao explicita, execute `sdd approve <task_dir>/TESTS.md`.

## 4. Passo B: Stubs Minimos, Implementacao dos Testes e Fase Red Limpa
1. Consulte `docs/references/architecture.md` e `docs/references/testing.md` (via `AGENTS.md` / `CLAUDE.md`) para posicionar stubs e arquivos de teste exatamente nas camadas e diretorios previstos pela arquitetura do projeto.
2. Crie stubs minimos nos modulos/arquivos da task (assinaturas de funcoes, classes ou endpoints vazios lancando `NotImplementedError` ou erro equivalente da stack) apenas para que os novos testes importem e compilem sem erro estrutural. Nao implemente a logica de negocio nesta etapa.
3. Implemente os testes no local e convencao da stack. Se precisar checar a execucao intermediaria dos testes, use sempre `sdd test` (nunca rode o runner bruto com log verboso).
4. Registre o caminho do arquivo de teste e valide a fase Red via:
   `sdd mark-implemented <task_dir>/TESTS.md --test-file <caminho_arquivo_teste> --run-tests`
5. A fase Red so e valida quando:
   - A suite completa (`SDD_TEST_CMD`) e executada sem erros de sintaxe, importacao ou coleta.
   - Todos os testes de entregas anteriores continuam passando e apenas os novos testes da task falham pela ausencia de implementacao (stubs / assercoes pendentes).
   - A CLI calcula e persiste o hash SHA-256 do arquivo de teste no frontmatter de `TESTS.md` (`test_hash`).
6. NUNCA execute `git commit`. Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-implementation` para esta task.
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
