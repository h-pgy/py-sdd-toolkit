from dataclasses import FrozenInstanceError
from types import MappingProxyType
from typing import Any, ClassVar

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.registry as registry_pkg
import py_sdd_toolkit.application.registry.actions as actions_pkg
from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case import BaseUseCase, NextActionValidator
from py_sdd_toolkit.application.base.use_case.ports import NextActionValidatorPort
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
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import AbstractSpecState, NeutralState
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


class _CustomSpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_READY"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _DummyUseCase(BaseUseCase[BaseModel, str]):
    @property
    def action(self) -> str:
        return "dummy"

    def _execute(self, input_dto: BaseModel) -> str:
        return "ok"


class _DummyOrchestrator(BaseOrchestrator[BaseModel, str]):
    def create_use_case(self) -> BaseUseCase[BaseModel, str]:
        return _DummyUseCase()


def _fake_orchestrator_factory(context: Any) -> BaseOrchestrator[Any, Any]:
    return _DummyOrchestrator()


def _make_descriptor(
    action: str,
    input_model: type[BaseModel] = _SampleInput,
    description: str = "Ação de teste.",
) -> ActionDescriptor:
    return ActionDescriptor(
        action=action,
        description=description,
        input_model=input_model,
        orchestrator_factory=_fake_orchestrator_factory,
    )


def test_action_descriptor_enforces_immutability_and_default_required_states() -> None:
    default_descriptor = ActionDescriptor(
        action="init",
        description="Inicializa o projeto.",
        input_model=_SampleInput,
        orchestrator_factory=_fake_orchestrator_factory,
    )

    assert default_descriptor.action == "init"
    assert default_descriptor.description == "Inicializa o projeto."
    assert default_descriptor.input_model is _SampleInput
    assert default_descriptor.orchestrator_factory is _fake_orchestrator_factory
    assert default_descriptor.required_states == (NeutralState,)

    custom_descriptor = ActionDescriptor(
        action="gate",
        description="Valida gate da spec.",
        input_model=_SampleInput,
        orchestrator_factory=_fake_orchestrator_factory,
        required_states=(_CustomSpecState,),
    )
    assert custom_descriptor.required_states == (_CustomSpecState,)

    mutable_descriptor: Any = default_descriptor
    with pytest.raises(FrozenInstanceError):
        mutable_descriptor.action = "outro"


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


def test_action_registry_validates_internal_next_actions_and_satisfies_validator_port() -> None:
    registry = ActionRegistry()
    registry.register(_make_descriptor("gate"))

    validator_port: NextActionValidatorPort = registry
    next_action_validator = NextActionValidator(action_registry=validator_port)

    agent_next = NextAction(actor=ActionActor.AGENT, action="gate")
    human_next = NextAction(actor=ActionActor.HUMAN, action="gate")
    unknown_next = NextAction(actor=ActionActor.AGENT, action="desconhecida")

    registry.validate_next_action(agent_next)
    registry.validate_next_action(human_next)
    assert next_action_validator(agent_next) == agent_next
    assert next_action_validator(human_next) == human_next

    with pytest.raises(ActionNotFoundError):
        registry.validate_next_action(unknown_next)

    with pytest.raises(ActionNotFoundError):
        next_action_validator(unknown_next)


def test_action_registry_validates_external_next_actions_for_human_and_rejects_agent() -> None:
    registry = ActionRegistry()

    human_external = NextAction(
        actor=ActionActor.HUMAN,
        action="git commit",
        is_external=True,
    )
    registry.validate_next_action(human_external)

    agent_external = NextAction.model_construct(
        actor=ActionActor.AGENT,
        action="git commit",
        params={},
        skill=None,
        is_external=True,
    )
    with pytest.raises(BlockedActionError) as exc_info:
        registry.validate_next_action(agent_external)

    assert exc_info.value.status is ResultStatus.BLOCKED
    assert exc_info.value.code is ErrorCode.INVALID_ARGUMENT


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
    assert set(expected_exports.keys()).issubset(set(registry_pkg.__all__))
    assert set(expected_exports.keys()).issubset(set(app_pkg.__all__))

    for facade in (actions_pkg, registry_pkg, app_pkg):
        for symbol_name, expected_obj in expected_exports.items():
            assert getattr(facade, symbol_name, None) is expected_obj

    assert {
        "DuplicateSkillError",
        "SkillDescriptor",
        "SkillNotFoundError",
        "SkillRegistry",
    }.issubset(set(registry_pkg.__all__))

    assert {
        "BaseCommand",
        "BaseOrchestrator",
        "BaseUseCase",
        "ExecutionResult",
        "NeutralState",
        "SkillRegistry",
    }.issubset(set(app_pkg.__all__))
