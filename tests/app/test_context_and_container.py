from collections.abc import Callable
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

import py_sdd_toolkit.app as app_pkg
import py_sdd_toolkit.app.base as base_pkg
from py_sdd_toolkit.app.base.container import BaseContainer
from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.base.use_case import BaseUseCase
from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext


class _SampleInput(BaseModel):
    label: str


class _FakeStateValidator:
    def validate_invariants(self, context: WorkflowContext) -> AbstractState:
        return NeutralState()

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState:
        return NeutralState()


class _ContextEchoUseCase(BaseUseCase[_SampleInput, dict[str, str]]):
    def __init__(
        self,
        context: SharedContext,
        *,
        next_skill: SkillDescriptor | None = None,
    ) -> None:
        super().__init__(
            state_validator=context.state_validator,
            action_registry=context.action_registry,
            skill_registry=context.skill_registry,
        )
        self._app_config = context.config
        self._next_skill = next_skill

    @property
    def action(self) -> str:
        return "echo"

    def _execute(self, input_dto: _SampleInput) -> dict[str, str]:
        return {
            "label": input_dto.label,
            "project_root": str(self._app_config.project_root),
            "debug": str(self._app_config.debug),
        }

    def _build_next_action(self, output: dict[str, str]) -> NextAction | None:
        if self._next_skill is None:
            return None
        return NextAction(
            actor=ActionActor.AGENT,
            action="echo",
            skill=self._next_skill,
        )


class _ContextEchoOrchestrator(BaseOrchestrator[_SampleInput, dict[str, str]]):
    def __init__(
        self,
        context: SharedContext,
        *,
        next_skill: SkillDescriptor | None = None,
    ) -> None:
        self._context = context
        self._next_skill = next_skill

    def create_use_case(self) -> BaseUseCase[_SampleInput, dict[str, str]]:
        return _ContextEchoUseCase(self._context, next_skill=self._next_skill)


class _ContextEchoContainer(BaseContainer[_ContextEchoOrchestrator]):
    def __init__(
        self,
        context: SharedContext,
        *,
        next_skill: SkillDescriptor | None = None,
    ) -> None:
        super().__init__(context)
        self._next_skill = next_skill

    def build(self) -> _ContextEchoOrchestrator:
        return _ContextEchoOrchestrator(self._context, next_skill=self._next_skill)


def test_app_config_validates_coerces_path_sets_default_debug_and_enforces_immutability() -> None:
    default_config = AppConfig(project_root=Path("/tmp/projeto"))
    assert default_config.project_root == Path("/tmp/projeto")
    assert default_config.debug is False

    coerced_config = AppConfig.model_validate({"project_root": "/tmp/outro", "debug": True})
    assert isinstance(coerced_config.project_root, Path)
    assert coerced_config.project_root == Path("/tmp/outro")
    assert coerced_config.debug is True

    with pytest.raises(ValidationError):
        AppConfig.model_validate({})

    mutable_config: Any = default_config
    with pytest.raises(ValidationError):
        mutable_config.debug = True
    with pytest.raises(ValidationError):
        mutable_config.project_root = Path("/tmp/mutado")


def test_shared_context_defaults_aggregates_dependencies_and_enforces_immutability() -> None:
    config = AppConfig(project_root=Path("/tmp/projeto"))

    minimal_context = SharedContext(config=config)
    assert minimal_context.config is config
    assert minimal_context.state_validator is None
    assert minimal_context.action_registry is None
    assert minimal_context.skill_registry is None

    state_validator = _FakeStateValidator()
    action_registry = ActionRegistry()
    skill_registry = SkillRegistry()
    full_context = SharedContext(
        config=config,
        state_validator=state_validator,
        action_registry=action_registry,
        skill_registry=skill_registry,
    )
    assert full_context.config is config
    assert full_context.state_validator is state_validator
    assert full_context.action_registry is action_registry
    assert full_context.skill_registry is skill_registry

    mutable_context: Any = full_context
    with pytest.raises(FrozenInstanceError):
        mutable_context.config = AppConfig(project_root=Path("/tmp/outro"))
    with pytest.raises(FrozenInstanceError):
        mutable_context.action_registry = None


def test_shared_context_instances_are_isolated_without_global_state() -> None:
    context_a = SharedContext(
        config=AppConfig(project_root=Path("/tmp/projeto_a")),
        action_registry=ActionRegistry(),
        skill_registry=SkillRegistry(),
    )
    context_b = SharedContext(
        config=AppConfig(project_root=Path("/tmp/projeto_b")),
        action_registry=ActionRegistry(),
        skill_registry=SkillRegistry(),
    )

    assert context_a.action_registry is not None
    assert context_a.skill_registry is not None
    assert context_b.action_registry is not None
    assert context_b.skill_registry is not None

    skill = SkillDescriptor(name="sdd-tdd", description="Etapa TDD.")
    descriptor = ActionDescriptor(
        action="echo",
        description="Ação isolada.",
        input_model=_SampleInput,
        orchestrator_factory=lambda ctx: _ContextEchoContainer(ctx).build(),
    )
    context_a.skill_registry.register(skill)
    context_a.action_registry.register(descriptor)

    assert context_a.action_registry.has("echo") is True
    assert context_a.skill_registry.has("sdd-tdd") is True
    assert context_b.config.project_root == Path("/tmp/projeto_b")
    assert context_b.action_registry.list_actions() == ()
    assert context_b.skill_registry.skills == ()


def test_base_container_enforces_abstract_contract_and_builds_typed_orchestrator() -> None:
    class _PartialContainer(BaseContainer[_ContextEchoOrchestrator]):
        pass

    shared_context = SharedContext(
        config=AppConfig(project_root=Path("/tmp/container_proj"), debug=True),
    )

    for abstract_cls in (BaseContainer, _PartialContainer):
        cls_ref: Any = abstract_cls
        with pytest.raises(TypeError):
            cls_ref(shared_context)

    container = _ContextEchoContainer(shared_context)
    orchestrator = container.build()
    assert isinstance(orchestrator, _ContextEchoOrchestrator)

    result = orchestrator.execute(_SampleInput(label="ping"))
    assert result.status is ResultStatus.OK
    assert result.data == {
        "label": "ping",
        "project_root": str(Path("/tmp/container_proj")),
        "debug": "True",
    }


def test_action_descriptor_orchestrator_factory_integrates_with_shared_context_and_container(
) -> None:
    action_registry = ActionRegistry()
    skill_registry = SkillRegistry()
    skill = SkillDescriptor(name="sdd-implementation", description="Implementação da task.")
    skill_registry.register(skill)

    def _build_orchestrator(context: SharedContext) -> _ContextEchoOrchestrator:
        return _ContextEchoContainer(context, next_skill=skill).build()

    typed_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]] = _build_orchestrator
    descriptor = ActionDescriptor(
        action="echo",
        description="Executa ação de eco usando contexto compartilhado.",
        input_model=_SampleInput,
        orchestrator_factory=typed_factory,
    )
    action_registry.register(descriptor)

    shared_context = SharedContext(
        config=AppConfig(project_root=Path("/tmp/integracao")),
        state_validator=_FakeStateValidator(),
        action_registry=action_registry,
        skill_registry=skill_registry,
    )

    resolved = action_registry.get("echo")
    orchestrator = resolved.orchestrator_factory(shared_context)
    result = orchestrator.execute(_SampleInput(label="fluxo"))

    assert result.status is ResultStatus.OK
    assert result.error is None
    assert result.data == {
        "label": "fluxo",
        "project_root": str(Path("/tmp/integracao")),
        "debug": "False",
    }
    assert result.next_action == NextAction(
        actor=ActionActor.AGENT,
        action="echo",
        skill=skill,
    )


def test_public_facades_export_context_and_container_preserving_existing_app_exports() -> None:
    expected_base_exports: dict[str, object] = {
        "BaseContainer": BaseContainer,
    }
    expected_app_exports: dict[str, object] = {
        "AppConfig": AppConfig,
        "SharedContext": SharedContext,
        "BaseContainer": BaseContainer,
    }

    assert set(expected_base_exports.keys()).issubset(set(base_pkg.__all__))
    assert getattr(base_pkg, "BaseContainer", None) is BaseContainer
    assert {
        "BaseOrchestrator",
        "BaseUseCase",
        "CommandExecutor",
        "LoggerPort",
        "LoggerType",
        "NextActionValidator",
        "NextActionValidatorPort",
        "SkillValidatorPort",
        "StatePreconditionValidator",
        "UseCaseErrorHandler",
        "UseCaseLoggerFactory",
    }.issubset(set(base_pkg.__all__))

    assert set(expected_app_exports.keys()).issubset(set(app_pkg.__all__))
    for symbol_name, expected_obj in expected_app_exports.items():
        assert getattr(app_pkg, symbol_name, None) is expected_obj

    assert {
        "ActionDescriptor",
        "ActionInputValidator",
        "ActionRegistry",
        "BaseCommand",
        "BaseOrchestrator",
        "BaseUseCase",
        "ExecutionResult",
        "ExecutionResultFactory",
        "NeutralState",
        "SkillRegistry",
        "StateValidatorPort",
    }.issubset(set(app_pkg.__all__))
