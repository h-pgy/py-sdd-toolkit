import json
import shlex
from pathlib import Path
from typing import Any, ClassVar

import pytest
from pydantic import BaseModel, ValidationError

import py_sdd_toolkit.cli as cli_pkg
import py_sdd_toolkit.cli.formatters as formatters_pkg
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.protocol import ResultProtocol
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import AbstractSpecState, NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import (
    SCHEMA_VERSION,
    FormattedNextAction,
    JsonEnvelope,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils.json import serialize_json

_EXPECTED_ENVELOPE_KEYS = {
    "schema_version",
    "status",
    "exit_code",
    "command",
    "context",
    "state",
    "data",
    "warnings",
    "error",
    "next_action",
}


class _SamplePayload(BaseModel):
    title: str
    root_path: Path
    status: ResultStatus


class _SampleSpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_APPROVED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _FakeProtocolResult:
    def __init__(
        self,
        *,
        action: str,
        next_action: NextAction | None = None,
    ) -> None:
        self._action = action
        self._next_action = next_action
        self._context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")
        self._state = NeutralState().to_snapshot()

    @property
    def status(self) -> ResultStatus:
        return ResultStatus.OK

    @property
    def action(self) -> str:
        return self._action

    @property
    def data(self) -> dict[str, str]:
        return {"origem": "protocolo"}

    @property
    def error(self) -> ExecutionError | None:
        return None

    @property
    def warnings(self) -> tuple[WarningItem, ...]:
        return ()

    @property
    def next_action(self) -> NextAction | None:
        return self._next_action

    @property
    def context(self) -> WorkflowContext:
        return self._context

    @property
    def state(self) -> StateSnapshot:
        return self._state

    @property
    def is_ok(self) -> bool:
        return True

    @property
    def has_errors(self) -> bool:
        return False

    @property
    def has_warnings(self) -> bool:
        return False


class _SpyNextActionFormatter(NextActionFormatter):
    def __init__(self, response: FormattedNextAction) -> None:
        self._response = response
        self.calls: list[tuple[NextAction, CliMode]] = []

    def __call__(self, next_action: NextAction, mode: CliMode) -> FormattedNextAction:
        self.calls.append((next_action, mode))
        return self._response


def test_next_action_formatter_formats_human_mode_with_and_without_params_and_skill() -> None:
    formatter = NextActionFormatter()

    simple_action = NextAction(actor=ActionActor.AGENT, action="status")
    simple_formatted = formatter(simple_action, CliMode.HUMAN)
    assert simple_formatted == FormattedNextAction(
        actor="agent",
        command="sdd status",
        skill=None,
    )

    skill = SkillDescriptor(name="sdd-tdd", description="Etapa TDD.")
    parametrized_action = NextAction(
        actor=ActionActor.HUMAN,
        action="gate",
        params={"task_id": "11", "strict_mode": True},
        skill=skill,
    )
    parametrized_formatted = formatter(parametrized_action, CliMode.HUMAN)
    assert parametrized_formatted == FormattedNextAction(
        actor="human",
        command="sdd gate --strict-mode --task-id 11",
        skill="sdd-tdd",
    )

    mutable_formatted: Any = parametrized_formatted
    with pytest.raises(ValidationError):
        mutable_formatted.command = "mutado"


def test_next_action_formatter_formats_agent_mode_with_sorted_json_input() -> None:
    formatter = NextActionFormatter()

    simple_action = NextAction(actor=ActionActor.AGENT, action="status")
    assert formatter(simple_action, CliMode.AGENT) == FormattedNextAction(
        actor="agent",
        command="sdd_agent status",
        skill=None,
    )

    skill = SkillDescriptor(name="sdd-implementation", description="Implementação.")
    parametrized_action = NextAction(
        actor=ActionActor.AGENT,
        action="gate",
        params={"z_label": "revisão", "a_task": "11"},
        skill=skill,
    )
    formatted = formatter(parametrized_action, CliMode.AGENT)
    expected_payload = '{"a_task": "11", "z_label": "revisão"}'
    assert formatted == FormattedNextAction(
        actor="agent",
        command=f"sdd_agent gate --input '{expected_payload}'",
        skill="sdd-implementation",
    )
    assert json.loads(expected_payload) == {"a_task": "11", "z_label": "revisão"}


def test_next_action_formatter_preserves_literal_command_for_external_actions() -> None:
    formatter = NextActionFormatter()
    external_action = NextAction(
        actor=ActionActor.HUMAN,
        action="git commit -m 'feat: cli'",
        params={"ignored": True},
        is_external=True,
    )

    expected = FormattedNextAction(
        actor="human",
        command="git commit -m 'feat: cli'",
        skill=None,
    )
    assert formatter(external_action, CliMode.HUMAN) == expected
    assert formatter(external_action, CliMode.AGENT) == expected


def test_next_action_formatter_agent_command_quotes_single_quote_safely() -> None:
    formatter = NextActionFormatter()
    params = {
        "branch": "feat/o'connor",
        "note": "a'b''c",
    }
    next_action = NextAction(
        actor=ActionActor.AGENT,
        action="plan",
        params=params,
    )

    formatted = formatter(next_action, CliMode.AGENT)
    tokens = shlex.split(formatted.command)

    assert len(tokens) == 4
    assert tokens[:3] == ["sdd_agent", "plan", "--input"]
    assert json.loads(tokens[3]) == params


def test_next_action_formatter_agent_command_neutralizes_shell_metacharacters() -> None:
    formatter = NextActionFormatter()
    params = {
        "cmd": "'; rm -rf /; echo '$(whoami)' `id` | cat > /tmp/pwn",
        "env": "$HOME/${USER}",
    }
    next_action = NextAction(
        actor=ActionActor.AGENT,
        action="verify",
        params=params,
    )

    formatted = formatter(next_action, CliMode.AGENT)
    expected_payload = serialize_json(params, sort_keys=True)

    assert formatted.command == f"sdd_agent verify --input {shlex.quote(expected_payload)}"
    tokens = shlex.split(formatted.command)
    assert len(tokens) == 4
    assert tokens[:3] == ["sdd_agent", "verify", "--input"]
    assert json.loads(tokens[3]) == params


def test_next_action_formatter_agent_command_preserves_canonical_format_for_plain_payloads() -> (
    None
):
    formatter = NextActionFormatter()
    plain_params = {"step": 2, "spec": "01_contratos_cli"}
    with_params = NextAction(
        actor=ActionActor.AGENT,
        action="plan",
        params=plain_params,
    )
    without_params = NextAction(
        actor=ActionActor.AGENT,
        action="status",
    )

    formatted_with_params = formatter(with_params, CliMode.AGENT)
    formatted_without_params = formatter(without_params, CliMode.AGENT)

    assert (
        formatted_with_params.command
        == """sdd_agent plan --input '{"spec": "01_contratos_cli", "step": 2}'"""
    )
    tokens = shlex.split(formatted_with_params.command)
    assert tokens[:3] == ["sdd_agent", "plan", "--input"]
    assert json.loads(tokens[3]) == plain_params
    assert formatted_without_params.command == "sdd_agent status"


def test_json_result_formatter_builds_ten_key_aci_envelope_across_statuses() -> None:
    formatter: ResultFormatterProtocol = JsonResultFormatter(mode=CliMode.AGENT)
    concrete_formatter = JsonResultFormatter(mode=CliMode.AGENT)

    assert SCHEMA_VERSION == "1.0"

    context = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
        task_dir="tasks/11_cli_models_e_formatter",
    )
    ok_result = ExecutionResultFactory.ok(
        action="status",
        data=_SamplePayload(
            title="Resumo",
            root_path=Path("/tmp/repo"),
            status=ResultStatus.OK,
        ),
        warnings=(WarningItem(code="W_INFO", message="Aviso leve", target="cli"),),
        context=context,
    )
    blocked_result = ExecutionResultFactory.blocked(
        action="gate",
        error=ExecutionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message="Entrada inválida",
            violations=(
                ErrorViolation(rule="required", target="spec", detail="campo obrigatório"),
            ),
        ),
    )
    corrupted_result = ExecutionResultFactory.corrupted(
        action="doctor",
        error=ExecutionError(
            code=ErrorCode.INVARIANT_VIOLATION,
            message="Invariante quebrada",
        ),
        state=_SampleSpecState().to_snapshot(),
    )
    error_result = ExecutionResultFactory.failed(
        action="init",
        error=ExecutionError(
            code=ErrorCode.INTERNAL_ERROR,
            message="Falha interna",
            log_path="/tmp/err.log",
        ),
    )

    cases: list[tuple[ResultProtocol[Any], str, int]] = [
        (ok_result, "ok", 0),
        (blocked_result, "blocked", 1),
        (corrupted_result, "corrupted", 2),
        (error_result, "error", 3),
    ]
    for result, expected_status, expected_exit_code in cases:
        parsed = json.loads(formatter(result))
        assert set(parsed.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert parsed["schema_version"] == "1.0"
        assert parsed["status"] == expected_status
        assert parsed["exit_code"] == expected_exit_code
        assert parsed["command"] == result.action

    ok_parsed = json.loads(formatter(ok_result))
    assert ok_parsed["data"] == {
        "title": "Resumo",
        "root_path": "/tmp/repo",
        "status": "ok",
    }
    assert ok_parsed["warnings"] == [
        {"code": "W_INFO", "message": "Aviso leve", "target": "cli"}
    ]
    assert ok_parsed["context"]["branch"] == "proj_bootstrap"

    corrupted_parsed = json.loads(formatter(corrupted_result))
    assert corrupted_parsed["state"] == {
        "name": "SPEC_APPROVED",
        "is_neutral": False,
        "spec_state": "SPEC_APPROVED",
        "task_state": None,
    }

    blocked_parsed = json.loads(formatter(blocked_result))
    assert blocked_parsed["error"]["code"] == "INVALID_ARGUMENT"
    assert blocked_parsed["error"]["violations"] == [
        {"rule": "required", "target": "spec", "detail": "campo obrigatório"}
    ]

    envelope = concrete_formatter.build_envelope(ok_result)
    assert isinstance(envelope, JsonEnvelope)
    assert envelope.schema_version == "1.0"
    mutable_envelope: Any = envelope
    with pytest.raises(ValidationError):
        mutable_envelope.exit_code = 99


def test_json_result_formatter_adapts_next_action_by_mode_and_handles_none() -> None:
    skill = SkillDescriptor(name="sdd-tdd", description="Etapa TDD.")
    with_next = ExecutionResultFactory.ok(
        action="status",
        next_action=NextAction(
            actor=ActionActor.AGENT,
            action="gate",
            params={"task_id": "11"},
            skill=skill,
        ),
    )
    without_next = ExecutionResultFactory.ok(action="status")

    human_formatter = JsonResultFormatter(mode=CliMode.HUMAN)
    agent_formatter = JsonResultFormatter(mode=CliMode.AGENT)

    assert json.loads(human_formatter(with_next))["next_action"] == {
        "actor": "agent",
        "command": "sdd gate --task-id 11",
        "skill": "sdd-tdd",
    }
    assert json.loads(agent_formatter(with_next))["next_action"] == {
        "actor": "agent",
        "command": 'sdd_agent gate --input \'{"task_id": "11"}\'',
        "skill": "sdd-tdd",
    }
    assert agent_formatter.solve_next_action(without_next) is None
    assert json.loads(agent_formatter(without_next))["next_action"] is None


def test_json_result_formatter_accepts_custom_result_protocol_and_next_action_formatter() -> None:
    next_action = NextAction(actor=ActionActor.AGENT, action="gate")
    protocol_result: ResultProtocol[dict[str, str]] = _FakeProtocolResult(
        action="custom",
        next_action=next_action,
    )
    spy = _SpyNextActionFormatter(
        FormattedNextAction(
            actor="agent",
            command="custom-command",
            skill="custom-skill",
        )
    )
    formatter = JsonResultFormatter(mode=CliMode.AGENT, next_action_formatter=spy)

    parsed = json.loads(formatter(protocol_result))
    assert spy.calls == [(next_action, CliMode.AGENT)]
    assert set(parsed.keys()) == _EXPECTED_ENVELOPE_KEYS
    assert parsed["command"] == "custom"
    assert parsed["data"] == {"origem": "protocolo"}
    assert parsed["next_action"] == {
        "actor": "agent",
        "command": "custom-command",
        "skill": "custom-skill",
    }


def test_human_result_formatter_renders_minimal_and_complete_results() -> None:
    formatter: ResultFormatterProtocol = HumanResultFormatter()

    minimal = ExecutionResultFactory.ok(action="status")
    assert formatter(minimal) == "[OK] status"

    skill = SkillDescriptor(name="sdd-tdd", description="Etapa TDD.")
    complete = ExecutionResult[dict[str, str]](
        status=ResultStatus.BLOCKED,
        action="gate",
        data={"etapa": "revisão"},
        warnings=(
            WarningItem(code="W_TARGET", message="Falta marcador", target="cli.py"),
            WarningItem(code="W_GLOBAL", message="Aviso geral"),
        ),
        error=ExecutionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Gate bloqueado",
            violations=(
                ErrorViolation(
                    rule="hash_match",
                    target="tests/cli.py",
                    detail="hash divergente",
                ),
            ),
        ),
        next_action=NextAction(
            actor=ActionActor.HUMAN,
            action="status",
            params={"spec_id": "01"},
            skill=skill,
        ),
    )

    expected_output = "\n".join(
        [
            "[BLOCKED] gate",
            'Dados: {"etapa": "revisão"}',
            "Avisos:",
            "  - [W_TARGET] (cli.py): Falta marcador",
            "  - [W_GLOBAL]: Aviso geral",
            "Erro [GATE_PRECONDITION_FAILED]: Gate bloqueado",
            "  - hash_match (tests/cli.py): hash divergente",
            "Próxima ação (human): sdd status --spec-id 01 [skill: sdd-tdd]",
        ]
    )
    assert formatter(complete) == expected_output


def test_human_result_formatter_omits_skill_suffix_when_absent_and_uses_injected_formatter(
) -> None:
    next_action = NextAction(actor=ActionActor.AGENT, action="gate")
    spy = _SpyNextActionFormatter(
        FormattedNextAction(
            actor="agent",
            command="sdd gate --fast",
            skill=None,
        )
    )
    formatter = HumanResultFormatter(next_action_formatter=spy)
    result = ExecutionResultFactory.ok(action="plan", next_action=next_action)

    rendered = formatter(result)
    assert spy.calls == [(next_action, CliMode.HUMAN)]
    assert rendered == "[OK] plan\nPróxima ação (agent): sdd gate --fast"
    assert "[skill:" not in rendered


def test_cli_formatters_public_facade_exports_all_contracts() -> None:
    expected_formatters: dict[str, object] = {
        "SCHEMA_VERSION": SCHEMA_VERSION,
        "FormattedNextAction": FormattedNextAction,
        "HumanResultFormatter": HumanResultFormatter,
        "JsonEnvelope": JsonEnvelope,
        "JsonResultFormatter": JsonResultFormatter,
        "NextActionFormatter": NextActionFormatter,
        "ResultFormatterProtocol": ResultFormatterProtocol,
    }
    for pkg in (formatters_pkg, cli_pkg):
        assert set(expected_formatters.keys()).issubset(set(pkg.__all__))
        for name, expected_obj in expected_formatters.items():
            assert getattr(pkg, name, None) is expected_obj
