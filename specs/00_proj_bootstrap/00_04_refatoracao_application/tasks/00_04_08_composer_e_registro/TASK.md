---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_04_07_erro_sobe_do_caso_de_uso
allowed_existing_files:
  - src/py_sdd_toolkit/application/__init__.py
  - src/py_sdd_toolkit/application/bootstrap.py
  - src/py_sdd_toolkit/application/context.py
  - src/py_sdd_toolkit/application/base/__init__.py
  - src/py_sdd_toolkit/application/base/container.py
  - src/py_sdd_toolkit/application/base/orchestrator.py
  - src/py_sdd_toolkit/application/registry/__init__.py
  - src/py_sdd_toolkit/application/registry/actions/models.py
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
Deixar pronto o caminho para registrar uma ação: o composer recebe o contexto e devolve o caso de uso, e o descritor guarda como chamá-lo. `BaseContainer` e `BaseOrchestrator` saem, já que o caso de uso não tem mais estado a esconder.

A unidade é do tipo 6: a composição de `application/`. As fachadas de `application/` e `application/registry/` ficam vazias aqui.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/container.py` e `orchestrator.py`: o que `BaseComposer` substitui.
- `src/py_sdd_toolkit/application/registry/actions/models.py`: `ActionDescriptor`.
- `src/py_sdd_toolkit/application/bootstrap.py`: `SharedContextFactory.create`.
- `src/py_sdd_toolkit/cli/router/executor.py`: `_execute_action()`, que chama a factory do descritor.

## 3. Arquivos
```text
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
│       └── actions/models.py    # [A] use_case_factory; sai required_states
└── cli/
    ├── router/executor.py       # [A] monta e executa o caso de uso
    └── runner/factory.py        # [A] usa build_shared_context
tests/
├── conftest.py                  # [A] run_cli usa use_case_factory e build_shared_context
├── test_main.py                 # [A] a falha na inicialização troca build_shared_context
├── application/
│   ├── base/test_composer.py       # [C] testes do BaseComposer
│   ├── base/test_container.py      # [D]
│   ├── base/test_orchestrator.py   # [D]
│   └── (os da seção 4)             # [A]
└── cli/router/
    ├── test_router.py                    # [A] orchestrator vira use_case_factory
    └── dispatchers/test_dispatchers.py   # [A] idem
```

## 4. Testes que mudam
- `test_container.py` e `test_orchestrator.py`: saem inteiros, com os contratos.
- `test_action_descriptor_enforces_immutability_and_default_required_states`: perde `required_states`.
- `test_shared_context_factory_creates_isolated_context_per_invocation`: usa `build_shared_context()`.
- `test_shared_context_instances_are_isolated_without_global_state`: usa um composer.
- `test_app_facade_exports_context_preserving_existing_app_exports`: sai, porque só verifica a fachada.
- Os demais testes de fachada de `tests/application/` perdem as linhas sobre `application` e `application.registry`. As fachadas das unidades (`results/`, `state/`, `commands/`...) continuam verificadas.
- Os testes da `cli/` que criam `BaseOrchestrator` passam a registrar `use_case_factory`, com as mesmas asserções.

## 5. Snippets

**Composer.** Só guarda o contexto. Cada composer concreto cria os clients que precisa e devolve o caso de uso.

```python
class BaseComposer(ABC, Generic[TInput, TOutput]):
    def __init__(self, context: SharedContext) -> None: ...
    @abstractmethod
    def build(self) -> BaseUseCase[TInput, TOutput]: ...
```

**Descritor.** `required_states` sai: ninguém o lia, e o que vale é o do caso de uso.

```python
@dataclass(frozen=True)
class ActionDescriptor:
    action: str
    description: str
    input_model: type[BaseModel]
    use_case_factory: Callable[[SharedContext], BaseUseCase[Any, Any]]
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
use_case = descriptor.use_case_factory(self._context)
return use_case.run(input_dto)
```

Para detalhar: a troca de `build_shared_context` na fixture `run_cli`, feita no módulo que o importa (`cli/runner/factory.py`).

## 6. Critérios de conclusão
- [ ] O composer entrega ao caso de uso o que está no `SharedContext`, e `BaseComposer` sem `build()` não instancia.
- [ ] Uma ação registrada com `use_case_factory=lambda context: XComposer(context).build()` roda pela CLI nos dois modos.
- [ ] `build_shared_context()` devolve registros novos a cada chamada, com `project_root` igual ao diretório atual quando não informado.
- [ ] `application/__init__.py` e `application/registry/__init__.py` estão vazios.
- [ ] `grep -rnE "BaseContainer|BaseOrchestrator|orchestrator_factory|SharedContextFactory" src tests` sai vazio.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
