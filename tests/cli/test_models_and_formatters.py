import ast
import json
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import MappingProxyType
from typing import Any, ClassVar

import pytest
from pydantic import BaseModel, ValidationError

import py_sdd_toolkit.cli as cli_pkg
import py_sdd_toolkit.cli.formatters as formatters_pkg
import py_sdd_toolkit.cli.parser as parser_pkg
import py_sdd_toolkit.cli.utils as utils_pkg
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import AbstractSpecState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import (
    SCHEMA_VERSION,
    FormattedNextAction,
    JsonEnvelope,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE, CliMode
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.utils.exit_code import resolve_exit_code
from py_sdd_toolkit.cli.utils.flags import params_to_cli_flags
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


def test_cli_mode_and_status_to_exit_code_are_immutable_and_exhaustive() -> None:
    assert CliMode.HUMAN.value == "human"
    assert CliMode.AGENT.value == "agent"
    assert str(CliMode.HUMAN) == "human"
    assert str(CliMode.AGENT) == "agent"
    assert isinstance(STATUS_TO_EXIT_CODE, MappingProxyType)
    assert set(STATUS_TO_EXIT_CODE.keys()) == set(ResultStatus)
    assert STATUS_TO_EXIT_CODE[ResultStatus.OK] == 0
    assert STATUS_TO_EXIT_CODE[ResultStatus.BLOCKED] == 1
    assert STATUS_TO_EXIT_CODE[ResultStatus.CORRUPTED] == 2
    assert STATUS_TO_EXIT_CODE[ResultStatus.ERROR] == 3

    mutable_mapping: Any = STATUS_TO_EXIT_CODE
    with pytest.raises(TypeError):
        mutable_mapping[ResultStatus.OK] = 99


def test_resolve_exit_code_maps_all_result_statuses() -> None:
    assert resolve_exit_code(ResultStatus.OK) == 0
    assert resolve_exit_code(ResultStatus.BLOCKED) == 1
    assert resolve_exit_code(ResultStatus.CORRUPTED) == 2
    assert resolve_exit_code(ResultStatus.ERROR) == 3


def test_params_to_cli_flags_formats_sorted_flags_booleans_and_none() -> None:
    assert params_to_cli_flags({}) == ""

    formatted = params_to_cli_flags(
        {
            "task_count": 3,
            "dry_run": True,
            "skip_check": False,
            "empty_field": None,
            "action_name": "gate",
        }
    )
    assert formatted == "--action-name gate --dry-run --task-count 3"


def test_params_to_cli_flags_repeats_sequences_and_quotes_special_values() -> None:
    formatted = params_to_cli_flags(
        {
            "tag_list": ["alpha", "beta gamma"],
            "ids": (1, 2),
            "message": "olá 'mundo'",
            "raw_data": b"abc",
        }
    )

    assert shlex.quote("beta gamma") in formatted
    assert shlex.quote("olá 'mundo'") in formatted
    assert shlex.split(formatted) == [
        "--ids",
        "1",
        "--ids",
        "2",
        "--message",
        "olá 'mundo'",
        "--raw-data",
        "b'abc'",
        "--tag-list",
        "alpha",
        "--tag-list",
        "beta gamma",
    ]


def test_serialize_json_normalizes_pydantic_models_preserves_utf8_and_sorts_keys() -> None:
    payload = _SamplePayload(
        title="Especificação",
        root_path=Path("/tmp/sdd"),
        status=ResultStatus.OK,
    )
    serialized_model = serialize_json(payload)
    assert "Especificação" in serialized_model
    assert json.loads(serialized_model) == {
        "title": "Especificação",
        "root_path": "/tmp/sdd",
        "status": "ok",
    }

    raw_dict = {"z_campo": "ação", "a_campo": "revisão"}
    unsorted_json = serialize_json(raw_dict)
    sorted_json = serialize_json(raw_dict, sort_keys=True)

    assert "ação" in unsorted_json
    assert unsorted_json.index('"z_campo"') < unsorted_json.index('"a_campo"')
    assert "revisão" in sorted_json
    assert sorted_json.index('"a_campo"') < sorted_json.index('"z_campo"')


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


def test_cli_human_command_binding_defaults_custom_callables_and_immutability() -> None:
    binding_a: CliCommandBindingProtocol[Sequence[str]] = CliHumanCommandBinding(action="status")
    binding_b = CliHumanCommandBinding(action="status")

    assert binding_a.action == "status"
    assert binding_a.parse_args(["--qualquer", "valor"]) == {}
    assert isinstance(binding_a.render, HumanResultFormatter)
    assert binding_a.render is not binding_b.render
    assert binding_a.render(ExecutionResultFactory.ok(action="status")) == "[OK] status"

    def _custom_parse(args: Sequence[str]) -> Mapping[str, Any]:
        return {"args": list(args)}

    def _custom_render(result: ResultProtocol[Any]) -> str:
        return f"CUSTOM:{result.action}"

    custom_binding = CliHumanCommandBinding(
        action="init",
        parse_args=_custom_parse,
        render=_custom_render,
    )
    assert custom_binding.parse_args(["--force"]) == {"args": ["--force"]}
    assert custom_binding.render(ExecutionResultFactory.ok(action="init")) == "CUSTOM:init"

    mutable_binding: Any = binding_a
    with pytest.raises(FrozenInstanceError):
        mutable_binding.action = "mutado"


def test_cli_agent_command_binding_defaults_custom_callables_and_immutability() -> None:
    binding_a: CliCommandBindingProtocol[str] = CliAgentCommandBinding(action="status")
    binding_b = CliAgentCommandBinding(action="status")

    assert binding_a.action == "status"
    assert binding_a.parse_args('{"x": 1}') == '{"x": 1}'
    assert isinstance(binding_a.render, JsonResultFormatter)
    assert binding_a.render is not binding_b.render

    result = ExecutionResultFactory.ok(
        action="status",
        next_action=NextAction(actor=ActionActor.AGENT, action="gate"),
    )
    parsed = json.loads(binding_a.render(result))
    assert parsed["command"] == "status"
    assert parsed["next_action"]["command"] == "sdd_agent gate"

    def _custom_parse(raw: str) -> Mapping[str, Any]:
        return {"raw_len": len(raw)}

    def _custom_render(result: ResultProtocol[Any]) -> str:
        return f"AGENT_CUSTOM:{result.action}"

    custom_binding = CliAgentCommandBinding(
        action="init",
        parse_args=_custom_parse,
        render=_custom_render,
    )
    assert custom_binding.parse_args("{}") == {"raw_len": 2}
    assert custom_binding.render(ExecutionResultFactory.ok(action="init")) == "AGENT_CUSTOM:init"

    mutable_binding: Any = binding_a
    with pytest.raises(FrozenInstanceError):
        mutable_binding.action = "mutado"


def test_cli_public_facades_export_all_contracts_and_respect_layer_boundaries() -> None:
    expected_utils: dict[str, object] = {
        "params_to_cli_flags": params_to_cli_flags,
        "resolve_exit_code": resolve_exit_code,
        "serialize_json": serialize_json,
    }
    expected_formatters: dict[str, object] = {
        "SCHEMA_VERSION": SCHEMA_VERSION,
        "FormattedNextAction": FormattedNextAction,
        "HumanResultFormatter": HumanResultFormatter,
        "JsonEnvelope": JsonEnvelope,
        "JsonResultFormatter": JsonResultFormatter,
        "NextActionFormatter": NextActionFormatter,
        "ResultFormatterProtocol": ResultFormatterProtocol,
    }
    expected_parser: dict[str, object] = {
        "CliAgentCommandBinding": CliAgentCommandBinding,
        "CliCommandBindingProtocol": CliCommandBindingProtocol,
        "CliHumanCommandBinding": CliHumanCommandBinding,
    }
    expected_cli: dict[str, object] = {
        "CliMode": CliMode,
        "STATUS_TO_EXIT_CODE": STATUS_TO_EXIT_CODE,
        **expected_utils,
        **expected_formatters,
        **expected_parser,
    }

    facade_checks = [
        (utils_pkg, expected_utils),
        (formatters_pkg, expected_formatters),
        (parser_pkg, expected_parser),
        (cli_pkg, expected_cli),
    ]
    for pkg, expected_exports in facade_checks:
        assert set(expected_exports.keys()).issubset(set(pkg.__all__))
        for name, expected_obj in expected_exports.items():
            assert getattr(pkg, name, None) is expected_obj

    cli_dir = Path(cli_pkg.__file__ or "").parent
    py_files = sorted(cli_dir.rglob("*.py"))
    assert py_files
    for py_file in py_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("py_sdd_toolkit.services")
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                assert not node.module.startswith("py_sdd_toolkit.services")
