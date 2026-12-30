from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.base as base_pkg
from py_sdd_toolkit.application.base.container import BaseContainer
from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import AbstractState, NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext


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

    def _execute(self, input_dto: _SampleInput, execution: UseCaseExecution) -> dict[str, str]:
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


def test_base_facade_exports_container_preserving_existing_base_and_app_exports() -> None:
    assert "BaseContainer" in base_pkg.__all__
    assert getattr(base_pkg, "BaseContainer", None) is BaseContainer
    assert {
        "BaseOrchestrator",
        "BaseUseCase",
        "LoggerPort",
        "LoggerType",
        "NextActionValidator",
        "StatePreconditionValidator",
        "UseCaseErrorHandler",
        "UseCaseExecution",
        "UseCaseLoggerFactory",
    }.issubset(set(base_pkg.__all__))

    assert "BaseContainer" in app_pkg.__all__
    assert getattr(app_pkg, "BaseContainer", None) is BaseContainer
