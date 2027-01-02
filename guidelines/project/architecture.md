# Arquitetura do Projeto: py-sdd-toolkit

Estende [../py_sdd_toolkit/architecture_standard/README.md](../py_sdd_toolkit/architecture_standard/README.md) e [../py_sdd_toolkit/code_conventions/reading_guide.md](../py_sdd_toolkit/code_conventions/reading_guide.md). Aqui fica só o que é próprio deste projeto.

## 1. O que o projeto é

O `py-sdd-toolkit` é um pacote Python que leva o fluxo SDD (*Spec-Driven Development*) a outros projetos. Nesse fluxo, uma funcionalidade passa por ideação, especificação, divisão em tasks, testes, implementação e revisão, e cada etapa deixa um artefato em `specs/` que o usuário aprova antes da próxima.

O pacote tem duas partes. As skills `sdd-*`, os templates e as guidelines, em `resources/`, são copiados para o projeto que adota o fluxo e orientam o agente de IA em cada etapa. A CLI cuida do que não pode depender da interpretação do agente: ler o estado do fluxo, validar as regras e bloquear o passo que ainda não pode acontecer. Ela é a única interface do pacote e oferece os mesmos casos de uso em dois comandos: `sdd`, para pessoas, e `sdd_agent`, para agentes.

## 2. Contrato da CLI

### Comandos e entrada

| Comando | Entrada | Resposta |
|---|---|---|
| `sdd <acao> [args] [--json]` | Argumentos | Texto ou, com `--json`, JSON |
| `sdd_agent <acao> [--input <json>]` | JSON | JSON |
| `sdd_agent schema <acao>` ou `sdd_agent <acao> --schema` | Nenhuma | JSON, com o schema da entrada em `data` |

- `sdd_agent` nunca espera interação. A entrada vem de `--input`; sem ele, do pipe; sem os dois, é `{}`. `stdin` fechado conta como sem pipe: vale `{}`.
- Entrada ruim responde `INVALID_ARGUMENT`, com exit code `1`. Vale para JSON inválido, `stdin` com bytes inválidos ou com falha na leitura, argumentos em ação sem binding no `sdd` e chave que a entrada da ação não tem, inclusive em objeto interno. O nome de cada chave vem em `error.violations`.

### Resposta

- O envelope JSON tem 10 chaves: `schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error` e `next_action`.
- Exit codes: `OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`.
- Só `cli/` conhece o envelope e os exit codes.

| Formato | Sucesso | Erro |
|---|---|---|
| JSON (`sdd_agent` e `sdd --json`) | `stdout` | `stdout` |
| Texto (`sdd`) | `stdout` | `stderr` |

- Em modo JSON, `stdout` recebe um único objeto JSON. Logs e tracebacks vão para `stderr`.
- O traceback só sai em exceção inesperada. `ApplicationError` já traz código e mensagem. Se a resposta de erro não puder ser escrita, sai `INTERNAL_ERROR`, e o traceback mostra também o erro original.
- Ctrl+C encerra o processo sem envelope.

O campo `command` de uma resposta de erro:

| Quando falha | `command` |
|---|---|
| Na montagem do contexto | `bootstrap` |
| Sem comando válido em `argv` | `cli` no `sdd`, `agent` no `sdd_agent` |
| Daí em diante | O comando chamado |

## 3. `cli/` por dentro

| Parte | Papel |
|---|---|
| `runner/` | `CliRunner` escolhe o modo e conduz o roteiro; `build_cli_runner()` o monta |
| `parser/` | Lê `argv` e `stdin` de cada modo; guarda os tipos de binding por ação |
| `formatters/` | Texto, envelope JSON e conversão de exceção em resposta |
| `utils/` | Exit code, flags e JSON |
| `models.py` | `CliMode`, `CliIO` (os três streams da chamada) e a tabela de status para exit code |

O roteiro é um só, e a escolha do modo fica à vista no começo do `CliRunner`:

```text
main() -> CliRunner.run(argv)
            ├─ sdd        -> _run_human: lê argv        ; responde em texto ou --json
            └─ sdd_agent  -> _run_agent: lê argv e stdin; responde em JSON
                    └─ passo comum: executar a ação -> capturar o erro -> escrever a resposta
```

- `_run_human` e `_run_agent` dizem só o que é próprio do modo: como ler e como responder.
- Só o passo comum transforma exceção em resposta. `parser/` pode trocar um erro de leitura por um `ApplicationError`, mas não monta resposta.
- Na resposta de erro, `context` e `state` vazios viram o valor padrão do envelope.
- `main.py` só escolhe o modo e chama o runner.

## 4. `application/` por dentro

### Contexto e composição (`context.py`, `bootstrap.py`, `base/`)

- `build_shared_context()` cria um `SharedContext` novo por chamada, sem global. `bootstrap.py` é o único lugar que registra ações.
- Toda ação passa por um `BaseComposer`. O `__init__` dele recebe só o `SharedContext`, `use_case` declara a classe que ele monta e `build()` devolve o caso de uso pronto para `run()`.
- `build()` passa ao caso de uso `state_validator`, `action_registry` e `skill_registry` do contexto. `initial_state` não vem do contexto: `None` vale `NeutralState()`. Os quatro são obrigatórios; quem não tem um deles passa `None`. O caso de uso com `__init__` próprio também os recebe e os repassa a `super().__init__()`.

```python
class InitComposer(BaseComposer[InitInput, InitOutput]):
    use_case = InitUseCase

    def build(self) -> InitUseCase:
        return InitUseCase(
            state_validator=self._context.state_validator,
            action_registry=self._context.action_registry,
            skill_registry=self._context.skill_registry,
            initial_state=None,
        )
```

### Execução (`base/`)

```python
class BaseUseCase(ABC, Generic[TInput, TOutput]):
    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]: ...   # só devolve sucesso; erro sobe

    @property
    @abstractmethod
    def action(self) -> str: ...
    @abstractmethod
    def _execute(self, input_dto: TInput, execution: UseCaseExecution) -> TOutput: ...

    # ganchos opcionais
    def _resolve_context(self, input_dto: TInput) -> WorkflowContext: ...
    def _build_next_action(self, output: TOutput) -> NextAction | None: ...


class UseCaseExecution:   # nasce em cada run() e morre com ele
    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut: ...
    def add_warning(self, warning: WarningItem) -> None: ...
```

- `run()` é `@final` e não guarda nada na instância. O que é da execução vive em `UseCaseExecution`, inclusive os avisos de `add_warning()`.
- Em qualquer falha, inclusive Ctrl+C, `run()` desfaz os commands em ordem inversa e deixa o erro subir.
- O `ApplicationError` sobe com `context`, `state` e `warnings` preenchidos, com os avisos do rollback. Nas outras exceções, os avisos do rollback vão só para o log.

### Commands (`commands/`)

Padrão Command, próprio deste projeto: não faz parte do padrão geral nem vale para os projetos que adotam o toolkit. Não confundir com os comandos da CLI (seção 2).

- Um command é um passo de um caso de uso, com `execute()` e `undo()`. O caso de uso o roda por `execution.run_command()`, e é isso que garante o rollback.
- Ele é da camada `application/` e fica em `application/commands/`, nunca dentro do caso de uso: coordena o que o passo precisa de `domain/`, `integrations/` e `utils/`, e pode executar outra ação. Essas camadas não conhecem commands nem `undo()`.
- O `undo()` de um `IrreversibleCommand` levanta `IrreversibleCommandError`, que vira aviso no rollback.
- Só se desfaz o command que terminou. O que falha no meio limpa o próprio rastro antes de levantar o erro.
- O command guarda o que precisa para se desfazer. Por isso nasce dentro de `_execute` e nunca fica no caso de uso.

### Erros (`error_handling/`)

| Exceção | Status | Quando usar |
|---|---|---|
| `ApplicationError` | O que receber | Raiz. Levante uma das três abaixo |
| `BlockedActionError` | `BLOCKED` | Entrada inválida, pré-condição ou gate |
| `CorruptedStateError` | `CORRUPTED` | Invariante de estado violado |
| `InternalApplicationError` | `ERROR` | Erro de programação ou de montagem detectado pelo código |

- A exceção de um submódulo de `application/` herda de uma das três e fica no `exceptions.py` dele.
- Os códigos ficam em `ErrorCode`.
- Qualquer outra exceção é inesperada e sobe como está. A `cli/` responde `INTERNAL_ERROR`.

### Resultado (`results/`)

- `ExecutionResult` com status `ok` não tem `error`; os outros status exigem.
- `NextAction` externa exige `actor=human`.
- Nada aqui conhece `exit_code` nem `schema_version`.

### Estado (`state/`)

- O estado do fluxo é derivado do Git e dos artefatos a cada execução, sem arquivo de estado paralelo.
- A validação tem duas fases, em `StateValidatorPort`: `validate_invariants` levanta `CorruptedStateError`; `assert_preconditions`, `BlockedActionError`.
- Com `required_states = (NeutralState,)`, que é o padrão, o validador não é chamado, e a ação não detecta estado corrompido. A ação que depende do estado declara os que aceita.

### Registros (`registry/actions/`, `registry/skills/`)

```python
@dataclass(frozen=True)
class ActionDescriptor(Generic[TInput]):   # TInput é um BaseModel
    action: str
    description: str
    input_model: type[TInput]
    composer: type[BaseComposer[TInput, Any]]

    @property
    def required_states(self) -> tuple[type[AbstractState], ...]: ...   # os de composer.use_case
    def run(self, context: SharedContext, input_dto: TInput) -> ExecutionResult[Any]: ...
```

- Quem executa uma ação chama só `descriptor.run(context, input_dto)`, que monta o caso de uso pelo composer. O erro da montagem ou da execução sobe como está.
- `required_states` do descritor só informa, sem montar o caso de uso. Quem bloqueia é `BaseUseCase.run()`.
- O registro guarda ações de entradas diferentes e devolve `ActionDescriptor[BaseModel]`. Dali em diante, quem garante o DTO certo é a validação da entrada.
- Nome repetido é erro interno.
- Próxima ação ou skill não registrada não muda o status nem apaga o erro original: `next_action` sai vazio, com o aviso `NEXT_ACTION_UNREGISTERED`.

### Log

- `logging.getLogger(__name__)`, sem configurar handler. O destino é `stderr`.

## 5. Registrar uma ação

Além da pasta do caso de uso, uma ação nova altera no máximo dois arquivos que já existem. Os dois entram em `allowed_existing_files` da `TASK.md`. `main.py` não muda.

**1. `application/bootstrap.py`**, em `build_shared_context()`, sempre:

```python
action_registry.register(
    ActionDescriptor[InitInput](   # o tipo explícito liga a checagem do mypy
        action="init",
        description="...",
        input_model=InitInput,
        composer=InitComposer,   # a classe, não o objeto
    )
)
```

Com `ActionDescriptor[InitInput](...)`, o `mypy` recusa `input_model` ou composer de outra entrada. Sem o tipo, dentro do `register(...)`, o erro passa e só aparece na execução.

**2. `cli/runner/factory.py`**, nos bindings padrão de `build_cli_runner()`, só se a ação recebe argumentos no `sdd`:

```python
def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = ...,   # padrão: os do projeto
    agent_bindings: Mapping[str, CliAgentCommandBinding] = ...,
) -> CliRunner: ...
```

O binding diz como ler os argumentos e, se preciso, como mostrar o sucesso em texto. Sem ele, a ação roda no `sdd` só sem argumentos, e no `sdd_agent` nada muda.
