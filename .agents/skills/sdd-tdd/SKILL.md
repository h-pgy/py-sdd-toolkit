---
name: sdd-tdd
description: >-
  Etapa 4 (Testes TDD - Red Phase) do SDD em modo Fase 0 (Bootstrap sem CLI),
  executada por task. Valida a suite completa atual, cria o plano declarativo
  TESTS.md sem codigo (alvo 5, maximo 10 testes por task), cria stubs minimos,
  implementa os testes em fase Red limpa e registra o hash SHA-256 do arquivo
  de teste em TESTS.md.
---

# Agente de Testes TDD (sdd-tdd - Etapa 4 - Fase 0 Bootstrap)

## 1. Pre-Condicoes e Sanity Check da Suite Completa (Gate Manual)
1. Valide antes de iniciar:
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<spec_dir>/SPEC.md` tem `approved: true`.
   - `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `task_type: task | bugfix`, `spec_version` compativel com `SPEC.md`, e todas as tasks listadas em `depends_on` tem `implemented: true`.
   - `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` valido dentro do bloco `<!-- SDD-CONFIG-START -->`. Se `SDD_TEST_CMD` estiver ausente ou vazio, PARE imediatamente e informe ao usuario (nunca chute o runner de testes).
2. Execute `SDD_TEST_CMD` para validar o baseline da suite completa:
   - O baseline deve estar 100% verde. Se qualquer teste anterior estiver quebrado, PARE imediatamente e reporte ao usuario.
   - Excecao de bootstrap inicial (greenfield): se ainda nao existir nenhum teste no repositorio e o runner retornar codigo de "nenhum teste coletado" (ex.: exit code `5` no `pytest`), registre explicitamente "baseline inicial sem testes previos" e prossiga normalmente.

## 2. Politica Anti-Bloat por Task
- Alvo esperado: ~5 testes de alto valor por task.
- Teto maximo obrigatorio: 10 testes por task.
- Agrupe assercoes fortemente relacionadas no mesmo caso de teste em vez de multiplicar testes triviais.

## 3. Passo A: Plano Declarativo em `TESTS.md` (Sem Codigo)
Crie `<task_dir>/TESTS.md` com o frontmatter YAML canonico:
```yaml
---
approved: false
implemented: false
test_file: ""
test_hash: ""
---
```
Escreva o corpo de `TESTS.md` sem nenhum bloco de codigo da linguagem do projeto, para revisao humana rapida. Cada teste listado deve informar:
1. Nome do teste, camada (ex.: unitario, integracao, contrato) e o que valida em 1 linha.
2. Entrada / estado inicial (inputs, configuracoes, pre-condicoes).
3. Doubles / fixtures / mocks necessarios (ou Nenhum).
4. Resultado esperado verificavel (retorno, estado persistido, efeito colateral ou erro esperado).

Apresente o resumo ao usuario e peca aprovacao (`Sim / Nao` ou ajustes). Apos confirmacao explicita (`Sim`), atualize `approved: true` no frontmatter de `<task_dir>/TESTS.md`.

## 4. Passo B: Stubs Minimos, Implementacao dos Testes e Fase Red Limpa
1. Consulte `docs/references/architecture.md` e `docs/references/testing.md` (via `AGENTS.md` / `CLAUDE.md`, quando existirem) para posicionar stubs e arquivos de teste exatamente nas camadas e diretorios previstos pela arquitetura do projeto.
2. Crie stubs minimos nos modulos/arquivos da task (assinaturas de funcoes, classes ou endpoints vazios lancando `NotImplementedError` ou erro equivalente da stack) apenas para que os novos testes importem e compilem sem erro estrutural. Nao implemente a logica de negocio nesta etapa.
3. Implemente os testes no local e convencao da stack.
4. Execute a suite completa (`SDD_TEST_CMD`) e valide a fase Red limpa:
   - A suite executa sem erros de sintaxe, importacao ou coleta.
   - Todos os testes de entregas anteriores continuam passando e apenas os novos testes da task falham pela ausencia de implementacao (stubs / assercoes pendentes).
5. Calcule o hash SHA-256 do arquivo de teste criado executando `sha256sum <caminho_arquivo_teste>` (ou equivalente com `hashlib` em Python) e atualize o frontmatter de `<task_dir>/TESTS.md`:
   - `test_file: "<caminho_arquivo_teste>"`
   - `test_hash: "<sha256_hex>"`
   - `implemented: true`
6. NUNCA execute `git commit`. Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-implementation` para esta task.
