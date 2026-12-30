from typing import Any

import pytest

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.base as base_pkg
from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.base.use_case.ports import LoggerPort
from py_sdd_toolkit.application.commands.base import IrreversibleCommand
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.application.results.status import ResultStatus


class _FakeLogger:
    def __init__(self) -> None:
        self.warnings: list[tuple[object, tuple[object, ...]]] = []
        self.exceptions: list[tuple[object, tuple[object, ...]]] = []

    def warning(self, msg: object, *args: object) -> None:
        self.warnings.append((msg, args))

    def exception(self, msg: object, *args: object) -> None:
        self.exceptions.append((msg, args))


class _RecordingIrreversibleCommand(IrreversibleCommand[str, str]):
    def __init__(self, name: str, events: list[str]) -> None:
        self._name = name
        self._events = events

    def execute(self, input_dto: str) -> str:
        self._events.append(f"execute:{self._name}:{input_dto}")
        return f"irreversible:{self._name}:{input_dto}"


def test_base_orchestrator_enforces_abstract_contract() -> None:
    class _OrchestratorMissingFactory(BaseOrchestrator[str, str]):
        pass

    for abstract_cls in (BaseOrchestrator, _OrchestratorMissingFactory):
        cls_ref: Any = abstract_cls
        with pytest.raises(TypeError):
            cls_ref()


def test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state() -> None:
    events: list[str] = []
    created_instances: list[BaseUseCase[bool, str]] = []

    class _StatefulFlowUseCase(BaseUseCase[bool, str]):
        @property
        def action(self) -> str:
            return "orchestrated"

        def _execute(self, input_dto: bool, execution: UseCaseExecution) -> str:
            if input_dto:
                execution.run_command(_RecordingIrreversibleCommand("audit", events), "fail-run")
                raise BlockedActionError(
                    code=ErrorCode.GATE_PRECONDITION_FAILED,
                    message="Falha intencional na primeira execução.",
                )
            return "second-run-ok"

    class _SampleOrchestrator(BaseOrchestrator[bool, str]):
        def __init__(self, logger: LoggerPort) -> None:
            self._logger = logger

        def create_use_case(self) -> BaseUseCase[bool, str]:
            use_case = _StatefulFlowUseCase(logger=self._logger)
            created_instances.append(use_case)
            return use_case

    logger = _FakeLogger()
    orchestrator = _SampleOrchestrator(logger=logger)

    first_result = orchestrator.execute(True)
    second_result = orchestrator.execute(False)

    assert len(created_instances) == 2
    assert created_instances[0] is not created_instances[1]

    assert first_result.status is ResultStatus.BLOCKED
    assert first_result.has_warnings is True
    assert len(first_result.warnings) == 1
    assert first_result.warnings[0].code == "ROLLBACK_IRREVERSIBLE"

    assert second_result.status is ResultStatus.OK
    assert second_result.data == "second-run-ok"
    assert second_result.warnings == ()
    assert second_result.error is None


def test_base_facade_exports_orchestrator_preserving_app_exports() -> None:
    assert "BaseOrchestrator" in base_pkg.__all__
    assert getattr(base_pkg, "BaseOrchestrator", None) is BaseOrchestrator

    assert "BaseOrchestrator" in app_pkg.__all__
    assert getattr(app_pkg, "BaseOrchestrator", None) is BaseOrchestrator

    assert {
        "BaseCommand",
        "ExecutionResult",
        "ExecutionResultFactory",
        "IrreversibleCommand",
        "IrreversibleCommandError",
        "NeutralState",
        "SkillRegistry",
    }.issubset(set(app_pkg.__all__))
