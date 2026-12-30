"""Fixtures compartilhadas da suite de testes do py-sdd-toolkit."""

import io
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, Literal, Protocol

import pytest
from pydantic import BaseModel

from py_sdd_toolkit.application.base import BaseOrchestrator, BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.bootstrap import SharedContextFactory
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
)
from py_sdd_toolkit.application.registry.actions import ActionDescriptor, ActionRegistry
from py_sdd_toolkit.application.registry.skills import SkillRegistry
from py_sdd_toolkit.application.state.base import AbstractState
from py_sdd_toolkit.application.state.models import StateSnapshot, WorkflowContext
from py_sdd_toolkit.application.state.protocols import StateValidatorPort

Outcome = Literal["ok", "blocked", "corrupted", "crash"]


@dataclass(frozen=True)
class CliRun:
    """O que uma chamada da CLI deixa para quem a chamou."""

    exit_code: int
    stdout: str
    stderr: str


class RunCli(Protocol):
    """Chama um entrypoint com a acao `demo` registrada e os streams em memoria."""

    def __call__(
        self,
        entrypoint: Callable[[Sequence[str]], int],
        argv: Sequence[str],
        *,
        outcome: Outcome = "ok",
        stdin: str = "",
        context_error: Exception | None = None,
        composition_error: Exception | None = None,
    ) -> CliRun: ...


# Sem docstring: o pydantic a copiaria para o JSON Schema que os testes comparam.
class DemoInput(BaseModel):
    name: str = "padrao"


class _DemoState(AbstractState):
    """Estado nao neutro, para o envelope mostrar um estado que nao e o padrao."""

    name: ClassVar[str] = "DEMO"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self)


class _DemoStateValidator:
    """Validador falso: a fase 1 falha quando o estado deve parecer corrompido."""

    def __init__(self, outcome: Outcome) -> None:
        self._outcome = outcome

    def validate_invariants(self, context: WorkflowContext) -> AbstractState:
        if self._outcome == "corrupted":
            raise CorruptedStateError(message="corrompido")
        return _DemoState()

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState:
        return _DemoState()


class _DemoUseCase(BaseUseCase[DemoInput, dict[str, str]]):
    """Caso de uso cujo resultado e escolhido por `outcome`."""

    required_states = (_DemoState,)

    def __init__(self, *, outcome: Outcome, state_validator: StateValidatorPort | None) -> None:
        super().__init__(state_validator=state_validator)
        self._outcome = outcome

    @property
    def action(self) -> str:
        return "demo"

    def _execute(self, input_dto: DemoInput, execution: UseCaseExecution) -> dict[str, str]:
        if self._outcome == "blocked":
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED, message="bloqueado"
            )
        if self._outcome == "crash":
            raise RuntimeError("falha inesperada")
        return {"name": input_dto.name}


class _DemoOrchestrator(BaseOrchestrator[DemoInput, dict[str, str]]):
    """Monta o caso de uso `demo` a partir do contexto compartilhado."""

    def __init__(
        self, context: SharedContext, outcome: Outcome, composition_error: Exception | None
    ) -> None:
        self._context = context
        self._outcome = outcome
        self._composition_error = composition_error

    def create_use_case(self) -> _DemoUseCase:
        if self._composition_error is not None:
            raise self._composition_error
        return _DemoUseCase(
            outcome=self._outcome, state_validator=self._context.state_validator
        )


def _demo_context(outcome: Outcome, composition_error: Exception | None) -> SharedContext:
    action_registry = ActionRegistry()
    action_registry.register(
        ActionDescriptor(
            action="demo",
            description="Acao de teste.",
            input_model=DemoInput,
            orchestrator_factory=lambda context: _DemoOrchestrator(
                context, outcome, composition_error
            ),
            required_states=_DemoUseCase.required_states,
        )
    )
    return SharedContext(
        config=AppConfig(project_root=Path("projeto-demo")),
        state_validator=_DemoStateValidator(outcome),
        action_registry=action_registry,
        skill_registry=SkillRegistry(),
    )


@pytest.fixture
def run_cli(monkeypatch: pytest.MonkeyPatch) -> RunCli:
    """Executa a CLI de ponta a ponta com a unica acao de teste da suite."""

    def _run(
        entrypoint: Callable[[Sequence[str]], int],
        argv: Sequence[str],
        *,
        outcome: Outcome = "ok",
        stdin: str = "",
        context_error: Exception | None = None,
        composition_error: Exception | None = None,
    ) -> CliRun:
        def _create_context() -> SharedContext:
            if context_error is not None:
                raise context_error
            return _demo_context(outcome, composition_error)

        stdout, stderr = io.StringIO(), io.StringIO()
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
        monkeypatch.setattr(sys, "stdout", stdout)
        monkeypatch.setattr(sys, "stderr", stderr)
        monkeypatch.setattr(SharedContextFactory, "create", staticmethod(_create_context))
        exit_code = entrypoint(argv)
        return CliRun(exit_code, stdout.getvalue(), stderr.getvalue())

    return _run
