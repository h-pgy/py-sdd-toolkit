# Padrão Universal de Testes e TDD (SDD)

Este documento define as **convenções universais de organização, escrita, isolamento e governança de testes** para projetos Python que adotam [architecture_standard/README.md](architecture_standard/README.md) e [code_conventions/reading_guide.md](code_conventions/reading_guide.md).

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
├── domain/                        # Testes unitários puros (<grupo>/<operacao>/test_<operacao>.py)
├── integrations/                  # Testes de integração controlada (<recurso>/)
└── utils/                         # Testes de utilitários técnicos
```

- Arquivos de teste seguem o padrão `test_<modulo_ou_operacao>.py`.
- Cada operação de `domain/<grupo>/<operacao>/`, item de `domain/<grupo>/shared/<nome>/`, caso de uso em `application/use_cases/<caso_de_uso>/` ou client em `integrations/<recurso>/` mantém seus testes no diretório espelhado correspondente.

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
  - Testam `use_case.py` diretamente injetando dependências e *doubles* no `__init__` (sem exigir `composer.py` nos testes unitários), validando coordenação, conversão de exceções e comportamento *stateless* entre chamadas consecutivas.
  - Quando necessário, testam `composer.py` isoladamente com `SharedContext` configurado com *doubles* de teste.
- **`integrations/` (integração controlada):**
  - Operam exclusivamente em diretórios temporários isolados (`tmp_path`) ou com transporte/cliente externo mockado — nunca alteram recursos reais do ambiente ou do repositório.
- **`utils/` (utilitários técnicos):**
  - Funções puras testadas de forma determinística ou utilizando exclusivamente `tmp_path` quando houver leitura/escrita de arquivos.
- **`<interface>/` (testes de contrato da borda):**
  - Validam parse de entrada, delegação ao caso de uso em `application/` e formatação da saída/erros da interface, sem duplicar testes de regras internas do domínio.

---

## 4. Testes Travados (Hash SHA-256)

O passo a passo do TDD está na skill `sdd-tdd`. Ao fim da fase Red, os testes da task ficam travados: o hash de cada arquivo entra em `<spec_dir>/tests.sha256`, no formato do `sha256sum` (uma linha por arquivo, com o caminho a partir da raiz). Para conferir, rode na raiz `sha256sum -c <spec_dir>/tests.sha256`.

Teste travado só muda ou sai nos casos abaixo, com a mudança escrita e aprovada pelo usuário. Nunca apague nem afrouxe um teste para a suíte passar. Acrescentar teste novo a um arquivo já travado é permitido: basta regravar o hash.

Teste de comportamento que já existe (lógica sem teste, guarda antes de um `refactor`) passa de primeira. Marque-o assim no `TESTS.md` e prove que ele detecta o erro: quebre o código por um instante, veja-o falhar e desfaça.

| Caso | O que fazer |
|---|---|
| O teste contradiz a `TASK.md` ou a `SPEC.md`, ou não passa no linter | Pare, mostre o erro e peça o "Sim" antes de corrigir |
| Um comportamento da `TASK.md` ficou sem teste | Pare, proponha o teste e peça o "Sim". Ele precisa falhar sem a implementação |
| Uma `task` troca um contrato | A `TASK.md` lista os testes que saem ou são reescritos e por quê. A troca acontece na fase Red |
| Um `refactor` move ou renomeia teste ou o código que ele importa | A `TASK.md` lista os arquivos. Mudam só caminho, imports e nomes, inclusive em texto. Prove com `pytest --collect-only -q`, igual antes e depois, e com `diff <(git show HEAD:<antigo>) <novo>`, sem mudar o que a asserção verifica |

Depois de mudar:
- regrave o hash em todo `tests.sha256` que lista o arquivo, mesmo o de outra spec (`grep -l <arquivo> specs/*/*/tests.sha256`);
- se o arquivo mudou de lugar ou saiu, remova a linha antiga; se o `tests.sha256` ficar vazio, apague-o;
- em `refactor`, não trave teste que não estava travado;
- cite a mudança no resumo final; em `refactor`, com a lista antes -> depois.
