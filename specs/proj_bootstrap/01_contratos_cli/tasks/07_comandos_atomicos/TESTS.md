---
approved: true
implemented: true
test_files:
  - path: "tests/app/commands/test_commands.py"
    hash: "255a132e6973e9496d25d8f692185d8681dafffcc286cfa688331e7b19ee97b4"
---

# Plano de Testes — Task 07: Comandos Atômicos (`app/commands/`)

- **Baseline da suíte antes da task:** 36 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/commands/test_commands.py`
- **Total planejado:** 5 testes unitários/contrato (dentro da faixa de 5 a 7 testes definida na `TASK.md` e do alvo de ~5 testes da política anti-bloat).

---

## Casos de Teste

### 1. `test_base_command_and_reversible_command_enforce_abstract_execute_and_undo`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `BaseCommand` e `ReversibleCommand` são classes abstratas e exigem a implementação concreta tanto de `execute()` quanto de `undo()`.
- **Entrada / Estado inicial:** Tentativas de instanciar diretamente `BaseCommand` e `ReversibleCommand`, além de quatro subclasses parciais (duas de `BaseCommand` e duas de `ReversibleCommand`) implementando apenas `execute()` ou apenas `undo()`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais no teste herdando de `BaseCommand` e `ReversibleCommand` com implementações incompletas.
- **Resultado esperado:** Todas as seis tentativas de instanciação lançam `TypeError`; `ReversibleCommand` é subclasse de `BaseCommand`.

### 2. `test_reversible_command_executes_typed_io_and_reverts_state_on_undo`
- **Camada:** Unitário
- **O que valida:** Garante que uma subclasse concreta de `ReversibleCommand` executa `execute(input_dto)` retornando saída tipada e aplicando efeito colateral em memória, e reverte integralmente o estado ao chamar `undo()`.
- **Entrada / Estado inicial:** Um estado mutável em memória inicializado com um valor base e uma instância concreta de `ReversibleCommand` acionada com um input tipado para alterar esse estado.
- **Doubles / Fixtures / Mocks:** Subclasse concreta local de `ReversibleCommand` operando apenas sobre estado em memória (sem filesystem ou I/O externo).
- **Resultado esperado:** A instância satisfaz `isinstance(..., BaseCommand)` e `isinstance(..., ReversibleCommand)`; `execute(input_dto)` retorna o valor tipado esperado e modifica o estado em memória; `undo()` retorna `None` e restaura o estado exatamente ao valor inicial.

### 3. `test_irreversible_command_requires_only_execute_and_raises_on_undo`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `IrreversibleCommand` exige apenas a implementação de `execute()`, executa normalmente e lança `IrreversibleCommandError` identificando a própria subclasse concreta ao invocar `undo()`.
- **Entrada / Estado inicial:** Tentativas de instanciar `IrreversibleCommand` diretamente e via subclasse sem `execute()`; instanciação de uma subclasse concreta nomeada implementando apenas `execute()`, seguida de chamada a `execute(input_dto)` e depois a `undo()`.
- **Doubles / Fixtures / Mocks:** Subclasse concreta local de `IrreversibleCommand` implementando exclusivamente `execute()`.
- **Resultado esperado:** Instanciar `IrreversibleCommand` diretamente ou sem `execute()` lança `TypeError`; `IrreversibleCommand` herda de `BaseCommand` e não de `ReversibleCommand`; a subclasse concreta executa `execute(input_dto)` retornando o output tipado esperado; chamar `undo()` lança `IrreversibleCommandError` cuja mensagem contém o nome exato da classe concreta do comando.

### 4. `test_irreversible_command_error_contract_inherits_internal_application_error`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `IrreversibleCommandError` herda de `InternalApplicationError` (`status == ResultStatus.ERROR`, `code == ErrorCode.INTERNAL_ERROR`) e inclui o nome do comando na mensagem da exceção.
- **Entrada / Estado inicial:** Instanciação direta de `IrreversibleCommandError` passando um nome de comando explícito (ex.: `"PublishReleaseCommand"`).
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A exceção é instância de `InternalApplicationError` e `ApplicationError`, apresenta `status == ResultStatus.ERROR`, `code == ErrorCode.INTERNAL_ERROR`, `violations == ()` e `log_path is None`, e contém o nome do comando tanto em `error.message` quanto em `str(error)`.

### 5. `test_commands_public_facades_export_all_contracts_and_preserve_app_exports`
- **Camada:** Contrato
- **O que valida:** Garante que `app.commands` e a fachada `app` reexportam `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` e `IrreversibleCommandError` em `__all__` sem quebrar exports existentes de `app`.
- **Entrada / Estado inicial:** Importação de `py_sdd_toolkit.app.commands` e `py_sdd_toolkit.app` com inspeção de seus atributos públicos e listas `__all__`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `app.commands.__all__` contém exatamente os quatro contratos públicos da task apontando para suas classes canônicas; `app.__all__` reexporta os mesmos quatro símbolos por referência idêntica e preserva os exports prévios das tasks anteriores.
