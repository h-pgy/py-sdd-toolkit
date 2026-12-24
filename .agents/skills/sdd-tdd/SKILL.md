---
name: sdd-tdd
description: >-
  Etapa 4 (Testes TDD - Red Phase) do SDD em modo Fase 0 (Bootstrap sem CLI),
  executada por task. Valida a suíte completa atual, cria o plano declarativo
  TESTS.md sem código (alvo 5, máximo 15 testes por task), cria stubs mínimos,
  implementa os testes em fase Red limpa e registra os hashes SHA-256 dos
  arquivos de teste em `test_files` no `TESTS.md`.
---

# Agente de Testes TDD (sdd-tdd - Etapa 4 - Fase 0 Bootstrap)

## 1. Pré-Condições e Sanity Check da Suíte Completa (Gate Manual)
1. Valide antes de iniciar:
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e não é `main`/`master`.
   - `<spec_dir>/SPEC.md` tem `approved: true`.
   - `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `spec_version` compatível com `SPEC.md`, todas as tasks listadas em `depends_on` têm `implemented: true`, e a combinação `(task_type, requires_tests)` exige TDD:
     - `task_type: task | bugfix`: exige `requires_tests: true` (ou omitido por retrocompatibilidade). Se `requires_tests: false`, PARE imediatamente e reporte estado corrompido (`task`/`bugfix` nunca podem pular TDD).
     - `task_type: docs | config | deploy`: só entra em `sdd-tdd` se `requires_tests: true` estiver explicitamente definido. Se `requires_tests: false` (ou omitido), PARE imediatamente, não crie `TESTS.md` e oriente o usuário a seguir diretamente para `sdd-implementation`.
     - `task_type: refactor`: PARE imediatamente e redirecione para `sdd-refactor`.
   - `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` válido dentro do bloco `<!-- SDD-CONFIG-START -->`. Se `SDD_TEST_CMD` estiver ausente ou vazio, PARE imediatamente e informe ao usuário (nunca chute o runner de testes).
2. Execute `SDD_TEST_CMD` para validar o baseline da suíte completa:
   - O baseline deve estar 100% verde. Se qualquer teste anterior estiver quebrado, PARE imediatamente e reporte ao usuário.
   - Exceção de bootstrap inicial (greenfield): se ainda não existir nenhum teste no repositório e o runner retornar código de "nenhum teste coletado" (ex.: exit code `5` no `pytest`), registre explicitamente "baseline inicial sem testes prévios" e prossiga normalmente.

## 2. Política Anti-Bloat por Task
- Alvo esperado: ~5 testes de alto valor por task.
- Teto padrão: 15 testes por task.
- Agrupe asserções fortemente relacionadas no mesmo caso de teste em vez de multiplicar testes triviais, mas **nunca crie testes inchados** misturando múltiplos cenários ou comportamentos distintos apenas para caber no teto.
- Sempre que perceber que seria necessário inchar testes para respeitar o teto de 15, **pergunte antes ao usuário** se ele libera ultrapassar o limite; com liberação explícita, escreva a quantidade necessária de testes focados e registre a liberação no cabeçalho de `TESTS.md`.

## 3. Passo A: Plano Declarativo em `TESTS.md` (Sem Código)
Crie `<task_dir>/TESTS.md` com o frontmatter YAML canônico:
```yaml
---
approved: false
implemented: false
test_files: []
---
```
Escreva o corpo de `TESTS.md` sem nenhum bloco de código da linguagem do projeto, para revisão humana rápida. Cada teste listado deve informar:
1. Nome do teste, camada (ex.: unitário, integração, contrato) e o que valida em 1 linha.
2. Entrada / estado inicial (inputs, configurações, pré-condições).
3. Doubles / fixtures / mocks necessários (ou Nenhum).
4. Resultado esperado verificável (retorno, estado persistido, efeito colateral ou erro esperado).

Apresente o resumo ao usuário e peça aprovação (`Sim / Não` ou ajustes). Após confirmação explícita (`Sim`), atualize `approved: true` no frontmatter de `<task_dir>/TESTS.md`.

## 4. Passo B: Stubs Mínimos, Implementação dos Testes e Fase Red Limpa
1. Consulte `docs/references/architecture.md`, `docs/references/code_conventions/task_isolation.md` e `docs/references/testing.md` (via `AGENTS.md` / `CLAUDE.md`, quando existirem) para posicionar stubs e arquivos de teste exatamente nas camadas e diretórios previstos pela arquitetura do projeto.
2. Crie stubs mínimos nos módulos/arquivos da task (assinaturas de funções, classes ou endpoints vazios lançando `NotImplementedError` ou erro equivalente da stack, já com `# sdd-task:` quando adotado) apenas para que os novos testes importem e compilem sem erro estrutural. Não implemente a lógica de negócio nesta etapa.
   - **Fail-safe de isolamento de arquivos (em `task_type: task`):** crie arquivos `.py` novos e altere apenas arquivos já listados em `allowed_wiring_files` ou `allowed_existing_files` na `TASK.md`. Se ao criar stubs ou testes surgir conflito que exija alterar outro arquivo `.py` existente, **NUNCA** o edite silenciosamente: **PARE**, explique o arquivo afetado, o conflito e a mudança mínima necessária, e peça **autorização explícita do usuário**. Somente após confirmação explícita, registre o arquivo e a justificativa em `allowed_existing_files` na `TASK.md` e aplique a alteração mínima.
3. Implemente os testes no local e convenção da stack.
4. Execute a suíte completa (`SDD_TEST_CMD`) e valide a fase Red limpa:
   - A suíte executa sem erros de sintaxe, importação ou coleta.
   - Todos os testes de entregas anteriores continuam passando e apenas os novos testes da task falham pela ausência de implementação (stubs / asserções pendentes).
5. Calcule o hash SHA-256 de cada arquivo de teste criado executando `sha256sum <caminho_arquivo_teste>` (ou equivalente com `hashlib` em Python) e atualize o frontmatter de `<task_dir>/TESTS.md` usando sempre o campo uniforme `test_files` (mesmo quando houver apenas 1 arquivo):
   - `test_files:` com itens `- path: "<caminho_arquivo_teste>"` e `hash: "<sha256_hex>"`
   - `implemented: true`
6. NUNCA execute `git commit`. Oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-implementation` para esta task.
