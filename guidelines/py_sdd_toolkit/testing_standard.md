# Padrão Universal de Testes e TDD (SDD)

Este documento define as **convenções universais de organização, escrita, isolamento e governança de testes** para projetos Python que adotam [architecture_standard/README.md](architecture_standard/README.md) e [code_conventions/README.md](code_conventions/README.md).

> [!IMPORTANT]
> **Regra de Adoção e Extensão Obrigatória:**
> - Este padrão é universal e agnóstico de domínio.
> - Quando o projeto definir especializações locais em `guidelines/project/testing.md`, ele **deve obrigatoriamente referenciar e estender** `guidelines/py_sdd_toolkit/testing_standard.md`, acrescentando apenas contratos, fixtures e sandboxes específicos do projeto — **sem conflitar** com as regras de testes atômicos, anti-bloat e isolamento por camada definidas abaixo.

---

## 1. Estrutura Espelhada (`tests/`)

A árvore `tests/` espelha diretamente a topologia de `src/<pacote>/`:

```text
tests/
├── conftest.py
├── <interface>/                   # Contratos da borda (cli/, api/, web/, workers/)
├── application/                   # Casos de uso, composição e contratos base
│   └── use_cases/
├── domain/                        # Testes unitários puros (<grupo>/test_<operacao>.py)
├── integrations/                  # Testes de integração controlada (<recurso>/)
└── utils/                         # Testes de utilitários técnicos
```

- Arquivos de teste seguem o padrão `test_<modulo_ou_operacao>.py`.
- Cada operação de `domain/<grupo>/<operacao>/`, caso de uso em `application/use_cases/<caso_de_uso>/` ou client em `integrations/<recurso>/` mantém seus testes no diretório espelhado correspondente.

---

## 2. Testes Atômicos e Política Anti-Bloat

- **Regra padrão — 1 comportamento / 1 `assert` por teste:** cada teste valida um único comportamento observável ou invariante de contrato, com nome descritivo que deixa clara a condição e o resultado esperado.
  - Múltiplos `assert` no mesmo teste são admitidos apenas quando estritamente ligados à verificação do **mesmo** estado ou contrato resultante (prefira comparar diretamente o DTO ou objeto esperado sempre que possível).
- **Sem meta numérica artificial:** não há quantidade mínima ou meta fixa por task; escreva exatamente os testes necessários para cobrir os comportamentos, contratos e caminhos de erro relevantes da unidade.
- **Proibição de testes de baixo valor:**
  - Não escreva testes para getters/setters triviais ou atribuições sem lógica.
  - Não teste validações nativas de Pydantic ou `dataclass` sem regra customizada do domínio.
  - Não teste diretamente métodos privados (`_helper`) — valide sempre o comportamento observável pela fronteira pública.
- **Parametrização para variações de entrada:** utilize `@pytest.mark.parametrize` para exercitar variações de entrada do mesmo comportamento ou regra de validação, evitando duplicar funções de teste quase idênticas.
- **Alerta de escopo em ~15 testes atômicos:** atingir ou superar ~15 testes atômicos em uma única task é exclusivamente um **sinal de alerta** para revisar se a task está grande demais (ou solicitar liberação explícita ao usuário para ultrapassar o limite) — **nunca** justificativa para fundir comportamentos distintos ou inchar testes existentes.

---

## 3. Isolamento por Camada e *Doubles*

- **`domain/` (unitários puros):**
  - Nunca acessam filesystem real, banco de dados, rede, Git ou subprocessos.
  - Injetam *doubles*/*fakes* em memória implementando os contratos `typing.Protocol` definidos no `protocols.py` da operação.
- **`application/` (casos de uso e contratos de aplicação):**
  - Testam `use_case.py` diretamente injetando dependências e *doubles* no `__init__` (sem exigir `composer.py` nos testes unitários), validando coordenação, mapeamento uniforme de exceções e comportamento *stateless* entre chamadas consecutivas.
  - Quando necessário, testam `composer.py` isoladamente com `SharedContext` configurado com *doubles* de teste.
- **`integrations/` (integração controlada):**
  - Operam exclusivamente em diretórios temporários isolados (`tmp_path`) ou com transporte/cliente externo mockado — nunca alteram recursos reais do ambiente ou do repositório.
- **`utils/` (utilitários técnicos):**
  - Funções puras testadas de forma determinística ou utilizando exclusivamente `tmp_path` quando houver leitura/escrita de arquivos.
- **`<interface>/` (testes de contrato da borda):**
  - Validam parse de entrada, delegação ao caso de uso em `application/` e formatação da saída/erros da interface, sem duplicar testes de regras internas do domínio.

---

## 4. Ciclo TDD (Red → Green) e Integridade por Hash SHA-256

1. **Comandos determinísticos do projeto:** execute sempre os comandos `SDD_TEST_CMD` (suíte completa) e `SDD_CHECK_CMD` (linter e análise estática, quando configurado) declarados no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`) da raiz.
2. **Baseline verde (pré-condição):** antes de escrever novos testes, rode `SDD_TEST_CMD` e confirme que 100% da suíte existente passa (admitindo retorno de "nenhum teste coletado" apenas no bootstrap inicial sem testes prévios).
3. **Plano declarativo (`TESTS.md`) sem código:** antes de criar stubs ou testes, documente o plano de testes em `TESTS.md` (nome, camada, comportamento validado em 1 linha, entrada/estado inicial, *doubles*/fixtures e resultado esperado) para aprovação humana explícita, sem blocos de código.
4. **Stubs mínimos (Fase Red limpa):** crie apenas as assinaturas mínimas dos módulos da task lançando `NotImplementedError`, com o marcador `# sdd-task:` empilhado no topo do arquivo (conforme [code_conventions/task_isolation.md](code_conventions/task_isolation.md)). A suíte deve executar sem erros de sintaxe, importação ou coleta, falhando apenas nas asserções pendentes da task atual.
5. **Trava de integridade SHA-256 (`test_files`):** ao concluir a fase Red, registre no frontmatter de `TESTS.md` o campo uniforme `test_files` listando `- path` e `hash` (calculado via `sha256sum` para cada arquivo de teste da task, mesmo quando houver apenas 1 arquivo):
   - **Na implementação (Fase Green):** é proibido alterar, apagar ou afrouxar os testes aprovados. Ao identificar um bug genuíno no próprio teste, pare, obtenha autorização explícita do usuário, corrija o teste e atualize o `hash` correspondente em `test_files`.
   - **Na refatoração:** é estritamente proibido alterar qualquer arquivo de teste; todos os hashes registrados em `test_files` nas tasks da spec devem permanecer intactos.
