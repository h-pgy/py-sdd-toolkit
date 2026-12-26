---
name: sdd-tdd
description: >-
  Etapa 4 (Testes TDD - Red Phase) do SDD em modo manual (sem CLI), executada
  por task. Valida a suíte completa atual, cria o plano declarativo TESTS.md
  sem código com testes atômicos (1 comportamento / 1 assert, alerta de escopo
  em ~15 testes), cria stubs mínimos com # sdd-task: no topo do arquivo,
  implementa os testes em fase Red limpa e registra os hashes SHA-256 dos
  arquivos de teste em `test_files` no `TESTS.md`.
---

# Agente de Testes TDD (sdd-tdd - Etapa 4)

## 1. Pré-Condições e Sanity Check da Suíte Completa (Gate Manual)
1. Valide antes de iniciar (via inspeção direta de `specs/`):
   - `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
   - `<spec_dir>/SPEC.md` tem `approved: true`.
   - `<task_dir>/TASK.md` tem `approved: true`, `implemented: false`, `spec_version` compatível com `SPEC.md`, todas as tasks listadas em `depends_on` têm `implemented: true`, e a combinação `(task_type, requires_tests)` exige TDD:
     - `task_type: task | bugfix`: exige `requires_tests: true` (ou omitido por retrocompatibilidade). Se `requires_tests: false`, PARE imediatamente e reporte estado corrompido (`task`/`bugfix` nunca podem pular TDD).
     - `task_type: docs | config | deploy`: só entra em `sdd-tdd` se `requires_tests: true` estiver explicitamente definido. Se `requires_tests: false` (ou omitido), PARE imediatamente, não crie `TESTS.md` e oriente o usuário a seguir diretamente para `sdd-implementation`.
     - `task_type: refactor`: PARE imediatamente e redirecione para `sdd-refactor`.
   - `AGENTS.md` (ou `CLAUDE.md`) na raiz declara `SDD_TEST_CMD` válido dentro do bloco `<!-- SDD-CONFIG-START -->`. Se `SDD_TEST_CMD` estiver ausente ou vazio, PARE imediatamente e informe ao usuário (nunca chute o runner de testes).
2. Execute `SDD_TEST_CMD` para validar o baseline da suíte completa:
   - O baseline deve estar 100% verde. Se qualquer teste anterior estiver quebrado, PARE imediatamente e reporte ao usuário.
   - Exceção de repositório greenfield: se ainda não existir nenhum teste no repositório e o runner retornar código de "nenhum teste coletado" (ex.: exit code `5` no `pytest`), registre explicitamente "baseline inicial sem testes prévios" e prossiga normalmente.

## 2. Testes Atômicos e Política Anti-Bloat
Siga integralmente `guidelines/py_sdd_toolkit/testing_standard.md` (e `guidelines/project/testing.md`, quando existir):
- **Testes atômicos (1 comportamento / 1 `assert` por teste):** cada caso de teste valida um único comportamento observável ou invariante de contrato, com nome descritivo. Múltiplos `assert` no mesmo teste são admitidos apenas quando estritamente ligados à verificação do **mesmo** estado/contrato resultante (prefira comparar diretamente o DTO/objeto esperado sempre que possível).
- **Sem meta numérica artificial e anti-bloat real:** não há quantidade mínima fixa de testes por task; escreva exatamente os testes necessários para cobrir comportamentos, contratos e caminhos de erro relevantes. Proíba testes de baixo valor (getters/setters triviais, validações nativas de Pydantic/`dataclass` sem regra customizada, testes diretos de métodos privados `_helper`).
- **Parametrização:** utilize `@pytest.mark.parametrize` (ou equivalente da stack) para variações de entrada do mesmo comportamento, evitando duplicar funções quase idênticas.
- **Alerta de escopo em ~15 testes atômicos:** atingir ou superar ~15 testes atômicos na mesma task é exclusivamente um **sinal de alerta** para revisar se a task está grande demais ou pedir liberação explícita ao usuário — **nunca** justificativa para fundir comportamentos distintos ou inchar testes. Com liberação explícita do usuário, escreva a quantidade necessária de testes atômicos focados e registre a liberação no cabeçalho de `TESTS.md`.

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
1. Consulte `guidelines/py_sdd_toolkit/testing_standard.md`, `guidelines/project/testing.md` (quando existir), `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md` (via `AGENTS.md` / `CLAUDE.md`, quando existirem) para posicionar stubs e arquivos de teste exatamente nas camadas e diretórios previstos pela arquitetura do projeto (espelhando `src/<pacote>/` em `tests/`).
2. Crie stubs mínimos nos módulos/arquivos da task (assinaturas de funções, classes ou endpoints vazios lançando `NotImplementedError` ou erro equivalente da stack) apenas para que os novos testes importem e compilem sem erro estrutural. Não implemente a lógica de negócio nesta etapa.
   - **Rastreabilidade no topo do arquivo:** registre o marcador `# sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md` empilhado exclusivamente no cabeçalho do arquivo (sem repetir acima de cada `class`/`def`), conforme `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`.
   - **Isolamento por escopo explícito e fail-safe (em `task_type: task`):** crie arquivos novos e altere apenas arquivos explicitamente listados em `allowed_wiring_files` ou `allowed_existing_files` na `TASK.md`. Se ao criar stubs ou testes surgir conflito que exija alterar outro arquivo existente fora dessas listas, **NUNCA** o edite silenciosamente: **PARE**, explique o arquivo afetado, o conflito e a mudança mínima necessária, e peça **autorização explícita do usuário**. Somente após confirmação explícita, registre o arquivo e a justificativa em `allowed_existing_files` na `TASK.md` e aplique a alteração mínima.
3. Implemente os testes no local e convenção da stack, respeitando o isolamento por camada (`domain/` com *doubles* de `protocols.py`, `application/` testando `use_case.py` diretamente com *doubles*, `integrations/` com recursos isolados/`tmp_path` ou transporte mockado).
4. Execute a suíte completa (`SDD_TEST_CMD`) e valide a fase Red limpa:
   - A suíte executa sem erros de sintaxe, importação ou coleta.
   - Todos os testes de entregas anteriores continuam passando e apenas os novos testes da task falham pela ausência de implementação (stubs / asserções pendentes).
5. Calcule o hash SHA-256 de cada arquivo de teste criado executando `sha256sum <caminho_arquivo_teste>` (ou equivalente com `hashlib` em Python) e atualize o frontmatter de `<task_dir>/TESTS.md` usando sempre o campo uniforme `test_files` (mesmo quando houver apenas 1 arquivo):
   - `test_files:` com itens `- path: "<caminho_arquivo_teste>"` e `hash: "<sha256_hex>"`
   - `implemented: true`
6. NUNCA execute `git commit`. Oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-implementation` para esta task.
