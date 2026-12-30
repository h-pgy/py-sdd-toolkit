---
status: approved
task_type: task
spec_version: 3
depends_on:
  - 00_04_07_erro_sobe_do_caso_de_uso
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/application/__init__.py
  - src/py_sdd_toolkit/application/bootstrap.py
  - src/py_sdd_toolkit/application/context.py
  - src/py_sdd_toolkit/application/base/__init__.py
  - src/py_sdd_toolkit/application/base/container.py
  - src/py_sdd_toolkit/application/base/orchestrator.py
  - src/py_sdd_toolkit/application/registry/__init__.py
  - src/py_sdd_toolkit/application/registry/actions/input_validator.py
  - src/py_sdd_toolkit/application/registry/actions/models.py
  - src/py_sdd_toolkit/application/registry/actions/registry.py
  - src/py_sdd_toolkit/cli/router/executor.py
  - src/py_sdd_toolkit/cli/runner/factory.py
  - tests/conftest.py
  - tests/test_main.py
  - tests/application/**
  - tests/cli/router/test_router.py
  - tests/cli/router/dispatchers/test_dispatchers.py
---

# Task 08: Composer e registro de ações

## 1. Objetivo
Deixar pronto o caminho para registrar uma ação: o composer recebe o contexto e devolve o caso de uso, e o descritor da ação guarda o composer, executa a ação e diz em que estados ela roda. O descritor é genérico na entrada, para o `mypy` conferir se `input_model` é a entrada do composer. `BaseContainer` e `BaseOrchestrator` saem, já que o caso de uso não tem mais estado a esconder.

A unidade é do tipo 6: a composição de `application/`. As fachadas de `application/` e `application/registry/` ficam vazias aqui.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/container.py` e `orchestrator.py`: o que `BaseComposer` substitui.
- `src/py_sdd_toolkit/application/registry/actions/models.py`: `ActionDescriptor`.
- `src/py_sdd_toolkit/application/bootstrap.py`: `SharedContextFactory.create`.
- `src/py_sdd_toolkit/cli/router/executor.py`: `_execute_action()`, que chama a factory do descritor.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] seções 4 e 5: o descritor com composer, run() e required_states,
                                     # e o registro com ActionDescriptor[InitInput](...)
src/py_sdd_toolkit/
├── application/
│   ├── __init__.py              # [A] fica vazio
│   ├── bootstrap.py             # [A] SharedContextFactory vira build_shared_context()
│   ├── context.py               # [A] só a docstring, que cita containers
│   ├── base/
│   │   ├── __init__.py          # [A] entra BaseComposer, saem os dois antigos
│   │   ├── composer.py          # [C] BaseComposer
│   │   ├── container.py         # [D]
│   │   └── orchestrator.py      # [D]
│   └── registry/
│       ├── __init__.py          # [A] fica vazio
│       └── actions/
│           ├── models.py            # [A] genérico na entrada; composer, run() e required_states lido do caso de uso
│           ├── registry.py          # [A] só tipos: recebe ActionDescriptor[Any], devolve ActionDescriptor[BaseModel]
│           └── input_validator.py   # [A] só tipos: ActionDescriptor[BaseModel]
└── cli/
    ├── router/executor.py       # [A] chama descriptor.run(); ActionDescriptor[BaseModel] nas assinaturas
    └── runner/factory.py        # [A] usa build_shared_context
tests/
├── conftest.py                  # [A] run_cli usa um composer e build_shared_context
├── test_main.py                 # [A] a falha na inicialização troca build_shared_context
├── application/
│   ├── base/test_composer.py       # [C] testes do BaseComposer
│   ├── base/test_container.py      # [D]
│   ├── base/test_orchestrator.py   # [D]
│   └── (os da seção 4)             # [A]
└── cli/router/
    ├── test_router.py                    # [A] orchestrator vira composer
    └── dispatchers/test_dispatchers.py   # [A] idem
```

## 4. Testes que mudam
- `test_container.py` e `test_orchestrator.py`: saem inteiros, com os contratos. O que ainda vale fica em `test_composer.py` (o contexto chega ao caso de uso) e em `test_use_case.py` (nada passa de uma execução para outra, da task 06).
- `test_action_descriptor_enforces_immutability_and_default_required_states`: `required_states` deixa de ser passado e passa a vir do caso de uso do composer, tanto o padrão quanto um próprio.
- `test_shared_context_factory_creates_isolated_context_per_invocation`: usa `build_shared_context()`.
- `test_shared_context_instances_are_isolated_without_global_state`: usa um composer.
- `test_app_facade_exports_context_preserving_existing_app_exports`: sai, porque só verifica a fachada.
- Os demais testes de fachada de `tests/application/` perdem as linhas sobre `application` e `application.registry`. As fachadas das unidades (`results/`, `state/`, `commands/`...) continuam verificadas.
- `test_next_action.py`, `test_use_case.py` e `test_action_registry.py`: a factory falsa que registra a ação vira um composer falso. Fora o teste do descritor, acima, nenhuma asserção muda por isso.
- Os testes da `cli/` que criam `BaseOrchestrator` passam a registrar um composer, com as mesmas asserções. O que o orquestrador falso fazia em `execute()` (anotar a chamada, levantar o erro) passa para o `_execute()` do caso de uso falso.
- `tests/conftest.py`: `_DemoOrchestrator` vira um composer, e `composition_error` é levantado no `build()`.
- Como o composer só recebe o contexto, o falso que precisa de outro dado (`outcome`, a lista de chamadas, o erro) é uma classe definida dentro da função que o monta.

## 5. Snippets

**Composer.** Só guarda o contexto. Cada composer concreto declara em `use_case` a classe que monta, cria os clients que precisa e devolve o caso de uso. O `mypy` não confere se `use_case` foi declarado nem se é a classe que `build()` devolve. Um erro ali só afeta o que o descritor informa: quem bloqueia é `BaseUseCase.run()`.

```python
class BaseComposer(ABC, Generic[TInput, TOutput]):
    use_case: ClassVar[type[BaseUseCase[Any, Any]]]

    def __init__(self, context: SharedContext) -> None: ...
    @abstractmethod
    def build(self) -> BaseUseCase[TInput, TOutput]:
        """Devolve o caso de uso concreto, que herda de BaseUseCase, pronto para run()."""
```

**Descritor.** Guarda a classe do composer e esconde a montagem de quem executa. `required_states` deixa de ser um campo preenchido à parte e lê o do caso de uso, sem montá-lo. Continua dataclass: não há dado externo a validar. Composer, contexto e resultado são importados só para tipagem, para não fechar um ciclo com o registro. Erro na montagem ou na execução sobe como está.

`TInput` liga `input_model` ao composer. Para o `mypy` conferir, quem registra declara o tipo: `ActionDescriptor[InitInput](...)`. Sem ele, dentro do `register(...)`, um DTO trocado passa e só falha na execução. Um composer tipado com `Any` também escapa.

```python
TInput = TypeVar("TInput", bound=BaseModel)


@dataclass(frozen=True)
class ActionDescriptor(Generic[TInput]):
    action: str
    description: str
    input_model: type[TInput]
    composer: type[BaseComposer[TInput, Any]]

    @property
    def required_states(self) -> tuple[type[AbstractState], ...]:
        return self.composer.use_case.required_states

    def run(self, context: SharedContext, input_dto: TInput) -> ExecutionResult[Any]:
        use_case = self.composer(context).build()
        return use_case.run(input_dto)
```

**Registro.** Guarda ações de entradas diferentes, então o tipo exato se perde ali. Quem registra pode passar qualquer descritor; quem consulta só sabe que a entrada é um `BaseModel`, e a validação da entrada garante o DTO certo antes do `run()`.

```python
def register(self, descriptor: ActionDescriptor[Any]) -> None: ...
def get(self, action: str) -> ActionDescriptor[BaseModel]: ...
```

**Montagem do contexto.** Cria os registros a cada chamada. É aqui que uma ação nova é registrada, antes do `return`. Nome repetido levanta `DuplicateActionError` e a CLI responde `bootstrap`.

```python
def build_shared_context(
    *, project_root: Path | None = None, debug: bool = False
) -> SharedContext:
    action_registry = ActionRegistry()
    skill_registry = SkillRegistry()
    return SharedContext(
        config=AppConfig(project_root=project_root or Path.cwd(), debug=debug),
        action_registry=action_registry,
        skill_registry=skill_registry,
    )
```

**Quem executa.** Em `CliActionExecutor`:

```python
return descriptor.run(self._context, input_dto)
```

Para detalhar: a troca de `build_shared_context` na fixture `run_cli`, feita no módulo que o importa (`cli/runner/factory.py`).

## 6. Critérios de conclusão
- [ ] O composer entrega ao caso de uso o que está no `SharedContext`, e `BaseComposer` sem `build()` não instancia.
- [ ] Uma ação registrada com `composer=XComposer` roda pela CLI nos dois modos.
- [ ] `ActionDescriptor.run()` monta o caso de uso com o contexto recebido, devolve o resultado dele e deixa o erro subir.
- [ ] `ActionDescriptor.required_states` devolve os do caso de uso, o padrão e um próprio, sem chamar `build()`.
- [ ] Em `register(ActionDescriptor[B](...))`, o `mypy` acusa um composer cuja entrada é `A` (conferir com um arquivo temporário fora do repositório). O `architecture.md` mostra o registro com o tipo explícito.
- [ ] As seções 4 e 5 do `architecture.md` batem com o código, sem `use_case_factory`.
- [ ] `build_shared_context()` devolve registros novos a cada chamada, com `project_root` igual ao diretório atual quando não informado.
- [ ] `application/__init__.py` e `application/registry/__init__.py` estão vazios, inclusive sem marcador `# sdd-task:`.
- [ ] `grep -rnE "BaseContainer|BaseOrchestrator|orchestrator_factory|SharedContextFactory" src tests` sai vazio.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
