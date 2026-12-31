from dataclasses import FrozenInstanceError
from pathlib import Path
from types import MappingProxyType
from typing import Any, ClassVar

import pytest
from pydantic import BaseModel, ConfigDict

import py_sdd_toolkit.application.registry.actions as actions_pkg
from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.application.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.state.base import AbstractSpecState, AbstractState, NeutralState
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


class _SampleInput(BaseModel):
    name: str
    verbose: bool = False


class _NestedTarget(BaseModel):
    retries: int


class _ComplexInput(BaseModel):
    name: str
    count: int
    target: _NestedTarget


class _BatchInput(BaseModel):
    targets: list[_NestedTarget]


class _ExtraAllowedInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str


class _ExtraIgnoredInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str


class _CustomSpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_READY"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _DummyUseCase(BaseUseCase[BaseModel, str]):
    def __init__(self) -> None:
        super().__init__(
            state_validator=None,
            action_registry=None,
            skill_registry=None,
            initial_state=None,
        )

    @property
    def action(self) -> str:
        return "dummy"

    def _execute(self, input_dto: BaseModel, execution: UseCaseExecution) -> str:
        return "ok"


class _DummyComposer(BaseComposer[BaseModel, str]):
    use_case = _DummyUseCase

    def build(self) -> _DummyUseCase:
        return _DummyUseCase()


class _GreetUseCase(BaseUseCase[_SampleInput, str]):
    """Devolve o `project_root` com que foi montado e o nome recebido."""

    def __init__(self, project_root: Path) -> None:
        super().__init__(
            state_validator=None,
            action_registry=None,
            skill_registry=None,
            initial_state=None,
        )
        self._project_root = project_root

    @property
    def action(self) -> str:
        return "greet"

    def _execute(self, input_dto: _SampleInput, execution: UseCaseExecution) -> str:
        return f"{self._project_root}:{input_dto.name}"


class _GreetComposer(BaseComposer[_SampleInput, str]):
    use_case = _GreetUseCase

    def build(self) -> _GreetUseCase:
        return _GreetUseCase(self._context.config.project_root)


class _CustomStateUseCase(_DummyUseCase):
    required_states = (_CustomSpecState,)


class _UnbuildableComposer(BaseComposer[BaseModel, str]):
    use_case = _DummyUseCase

    def build(self) -> _DummyUseCase:
        raise AssertionError("required_states não deveria montar o caso de uso.")


class _UnbuildableCustomStateComposer(_UnbuildableComposer):
    use_case = _CustomStateUseCase


def _failing_composer(stage: str, error: Exception) -> type[BaseComposer[BaseModel, str]]:
    """Composer que levanta `error` na montagem ou na execução."""

    class _FailingUseCase(_DummyUseCase):
        def _execute(self, input_dto: BaseModel, execution: UseCaseExecution) -> str:
            raise error

    class _FailingComposer(BaseComposer[BaseModel, str]):
        use_case = _FailingUseCase

        def build(self) -> _FailingUseCase:
            if stage == "montagem":
                raise error
            return _FailingUseCase()

    return _FailingComposer


def _context(project_root: str) -> SharedContext:
    return SharedContext(config=AppConfig(project_root=Path(project_root)))


def _make_descriptor(
    action: str,
    input_model: type[BaseModel] = _SampleInput,
    description: str = "Ação de teste.",
    composer: type[BaseComposer[Any, Any]] = _DummyComposer,
) -> ActionDescriptor[Any]:
    return ActionDescriptor(
        action=action,
        description=description,
        input_model=input_model,
        composer=composer,
    )


def test_action_descriptor_stores_fields_and_is_immutable() -> None:
    descriptor = ActionDescriptor(
        action="init",
        description="Inicializa o projeto.",
        input_model=_SampleInput,
        composer=_DummyComposer,
    )

    assert descriptor.action == "init"
    assert descriptor.description == "Inicializa o projeto."
    assert descriptor.input_model is _SampleInput
    assert descriptor.composer is _DummyComposer

    mutable_descriptor: Any = descriptor
    with pytest.raises(FrozenInstanceError):
        mutable_descriptor.action = "outro"


def test_action_descriptor_run_returns_result_built_with_received_context() -> None:
    descriptor = _make_descriptor("greet", composer=_GreetComposer)
    input_dto = _SampleInput(name="ana")

    results = [descriptor.run(_context(root), input_dto) for root in ("projeto-a", "projeto-b")]

    assert [(result.status, result.data) for result in results] == [
        (ResultStatus.OK, "projeto-a:ana"),
        (ResultStatus.OK, "projeto-b:ana"),
    ]


@pytest.mark.parametrize("stage", ["montagem", "execucao"])
def test_action_descriptor_run_lets_error_rise(stage: str) -> None:
    error = RuntimeError("falha inesperada")
    descriptor = _make_descriptor("fail", composer=_failing_composer(stage, error))

    with pytest.raises(RuntimeError) as exc_info:
        descriptor.run(_context("projeto"), _SampleInput(name="ana"))

    assert exc_info.value is error


@pytest.mark.parametrize(
    ("composer", "required_states"),
    [
        pytest.param(_UnbuildableComposer, (NeutralState,), id="padrao"),
        pytest.param(_UnbuildableCustomStateComposer, (_CustomSpecState,), id="proprio"),
    ],
)
def test_action_descriptor_reads_required_states_without_building(
    composer: type[BaseComposer[Any, Any]],
    required_states: tuple[type[AbstractState], ...],
) -> None:
    descriptor = _make_descriptor("gate", composer=composer)

    assert descriptor.required_states == required_states


def test_action_exceptions_inherit_expected_hierarchy_and_codes() -> None:
    not_found = ActionNotFoundError("init")
    assert isinstance(not_found, BlockedActionError)
    assert not_found.status is ResultStatus.BLOCKED
    assert not_found.code is ErrorCode.INVALID_ARGUMENT
    assert "init" in not_found.message
    assert "init" in str(not_found)

    duplicate = DuplicateActionError("status")
    assert isinstance(duplicate, InternalApplicationError)
    assert duplicate.status is ResultStatus.ERROR
    assert duplicate.code is ErrorCode.INTERNAL_ERROR
    assert "status" in duplicate.message
    assert "status" in str(duplicate)


def test_action_registry_registers_queries_and_lists_actions() -> None:
    registry = ActionRegistry()
    init_descriptor = _make_descriptor("init", description="Inicializa o projeto.")
    status_descriptor = _make_descriptor("status", description="Exibe o estado atual.")

    assert registry.list_actions() == ()
    assert registry.has("init") is False

    registry.register(init_descriptor)
    registry.register(status_descriptor)

    assert registry.has("init") is True
    assert registry.has("status") is True
    assert registry.has("review") is False
    assert registry.get("init") == init_descriptor
    assert registry.get("status") == status_descriptor

    listed = registry.list_actions()
    assert isinstance(listed, tuple)
    assert listed == (init_descriptor, status_descriptor)


def test_action_registry_rejects_duplicate_registration_and_unknown_actions() -> None:
    registry = ActionRegistry()
    original = _make_descriptor("init", description="Descrição original.")
    duplicate = _make_descriptor("init", description="Descrição duplicada.")

    registry.register(original)

    with pytest.raises(DuplicateActionError):
        registry.register(duplicate)

    assert registry.get("init") == original
    assert registry.get("init").description == "Descrição original."

    with pytest.raises(ActionNotFoundError):
        registry.get("acao-inexistente")


def test_action_registry_generates_deterministic_input_schema_and_fails_for_unknown_action(
) -> None:
    registry = ActionRegistry()
    registry.register(_make_descriptor("init", input_model=_SampleInput))

    first_schema = registry.input_schema("init")
    second_schema = registry.input_schema("init")
    expected_schema = _SampleInput.model_json_schema()

    assert first_schema == expected_schema
    assert second_schema == first_schema
    assert "name" in first_schema["properties"]
    assert "verbose" in first_schema["properties"]
    assert first_schema["required"] == ["name"]

    with pytest.raises(ActionNotFoundError):
        registry.input_schema("desconhecida")


def test_action_input_validator_accepts_valid_json_string_and_mapping_payloads() -> None:
    validator = ActionInputValidator()
    descriptor = _make_descriptor("init", input_model=_SampleInput)

    from_json = validator(descriptor, '{"name": "spec_01"}')
    assert isinstance(from_json, _SampleInput)
    assert from_json.name == "spec_01"
    assert from_json.verbose is False

    from_mapping = validator(
        descriptor,
        MappingProxyType({"name": "spec_02", "verbose": True}),
    )
    assert isinstance(from_mapping, _SampleInput)
    assert from_mapping.name == "spec_02"
    assert from_mapping.verbose is True


def test_action_input_validator_converts_invalid_json_and_schema_errors_to_blocked_violations(
) -> None:
    validator = ActionInputValidator()
    descriptor = _make_descriptor("gate", input_model=_ComplexInput)

    with pytest.raises(BlockedActionError) as json_exc:
        validator(descriptor, "{invalido")

    assert json_exc.value.status is ResultStatus.BLOCKED
    assert json_exc.value.code is ErrorCode.INVALID_ARGUMENT
    assert len(json_exc.value.violations) == 1
    assert json_exc.value.violations[0].rule == "invalid_json"
    assert json_exc.value.violations[0].target == "input"
    assert json_exc.value.violations[0].detail

    with pytest.raises(BlockedActionError) as schema_exc:
        validator(descriptor, {"count": 1, "target": {"retries": "nao-inteiro"}})

    assert schema_exc.value.status is ResultStatus.BLOCKED
    assert schema_exc.value.code is ErrorCode.INVALID_ARGUMENT
    assert "gate" in schema_exc.value.message
    targets = {violation.target for violation in schema_exc.value.violations}
    assert "name" in targets
    assert "target.retries" in targets
    assert all(violation.rule and violation.detail for violation in schema_exc.value.violations)

    with pytest.raises(BlockedActionError) as root_exc:
        validator(descriptor, "[]")

    assert root_exc.value.status is ResultStatus.BLOCKED
    assert root_exc.value.code is ErrorCode.INVALID_ARGUMENT
    assert len(root_exc.value.violations) == 1
    assert root_exc.value.violations[0].target == "input"


@pytest.mark.parametrize(
    ("input_model", "payload", "target"),
    [
        pytest.param(
            _SampleInput, {"name": "spec_01", "nome": "ana"}, "nome", id="primeiro_nivel"
        ),
        pytest.param(
            _ComplexInput,
            {"name": "spec_01", "count": 1, "target": {"retries": 1, "x": 1}},
            "target.x",
            id="objeto_interno",
        ),
        pytest.param(
            _BatchInput,
            {"targets": [{"retries": 1, "x": 1}]},
            "targets.0.x",
            id="item_de_lista",
        ),
    ],
)
def test_action_input_validator_blocks_unknown_key(
    input_model: type[BaseModel], payload: dict[str, Any], target: str
) -> None:
    descriptor = _make_descriptor("gate", input_model=input_model)

    with pytest.raises(BlockedActionError) as exc_info:
        ActionInputValidator()(descriptor, payload)

    assert exc_info.value.code is ErrorCode.INVALID_ARGUMENT
    assert [(item.rule, item.target) for item in exc_info.value.violations] == [
        ("extra_forbidden", target)
    ]


@pytest.mark.parametrize(
    "input_model",
    [
        pytest.param(_ExtraAllowedInput, id="allow"),
        pytest.param(_ExtraIgnoredInput, id="ignore"),
    ],
)
def test_action_input_validator_blocks_unknown_key_even_if_model_accepts_it(
    input_model: type[BaseModel],
) -> None:
    descriptor = _make_descriptor("gate", input_model=input_model)

    with pytest.raises(BlockedActionError) as exc_info:
        ActionInputValidator()(descriptor, {"name": "spec_01", "nome": "ana"})

    assert [item.target for item in exc_info.value.violations] == ["nome"]


def test_action_input_validator_reports_unknown_key_and_invalid_value_together() -> None:
    descriptor = _make_descriptor("gate", input_model=_SampleInput)

    with pytest.raises(BlockedActionError) as exc_info:
        ActionInputValidator()(descriptor, {"name": 1, "nome": "ana"})

    assert sorted(item.target for item in exc_info.value.violations) == ["name", "nome"]


def test_action_registry_instances_are_isolated_and_public_facades_export_contracts() -> None:
    registry_a = ActionRegistry()
    registry_b = ActionRegistry()
    descriptor = _make_descriptor("init")

    registry_a.register(descriptor)

    assert registry_b.list_actions() == ()
    assert registry_b.has("init") is False

    expected_exports: dict[str, object] = {
        "ActionDescriptor": ActionDescriptor,
        "ActionInputValidator": ActionInputValidator,
        "ActionNotFoundError": ActionNotFoundError,
        "ActionRegistry": ActionRegistry,
        "DuplicateActionError": DuplicateActionError,
    }

    assert set(actions_pkg.__all__) == set(expected_exports.keys())
    for symbol_name, expected_obj in expected_exports.items():
        assert getattr(actions_pkg, symbol_name, None) is expected_obj
