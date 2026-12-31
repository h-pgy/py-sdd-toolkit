from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.parser.argv import AgentArgvParser, parse_human_argv
from py_sdd_toolkit.cli.parser.models import AgentInvocation, HumanInvocation


def test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position() -> None:
    assert parse_human_argv([]) == HumanInvocation(action=None, args=(), as_json=False)
    assert parse_human_argv(["--json"]) == HumanInvocation(action=None, args=(), as_json=True)
    assert parse_human_argv(["--json", "status", "--all"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parse_human_argv(["status", "--all", "--json"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parse_human_argv(["status", "--json", "--all", "extra"]) == HumanInvocation(
        action="status",
        args=("--all", "extra"),
        as_json=True,
    )
    invocation = parse_human_argv(["status", "--all"])
    assert invocation == HumanInvocation(action="status", args=("--all",), as_json=False)

    mutable_invocation: Any = invocation
    with pytest.raises(FrozenInstanceError):
        mutable_invocation.as_json = True


def test_agent_argv_parser_parses_schema_and_action_invocations() -> None:
    parser = AgentArgvParser()

    schema_prefix = parser.parse(["schema", "demo"])
    schema_flag = parser.parse(["demo", "--schema"])
    action_without_input = parser.parse(["demo"])
    action_with_input = parser.parse(["demo", "--input", '{"name": "ok"}'])

    schema_request = AgentInvocation(action="demo", raw_input=None, wants_schema=True)
    assert schema_prefix == schema_request
    assert schema_flag == schema_request
    assert action_without_input == AgentInvocation(
        action="demo", raw_input=None, wants_schema=False
    )
    assert action_with_input == AgentInvocation(
        action="demo", raw_input='{"name": "ok"}', wants_schema=False
    )

    mutable_invocation: Any = action_with_input
    with pytest.raises(FrozenInstanceError):
        mutable_invocation.raw_input = None


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        ([], "Subcomando obrigatório não informado."),
        (["schema"], "Uso esperado: schema <acao>."),
        (["schema", "demo", "extra"], "Uso esperado: schema <acao>."),
        (["schema", "--x"], "Subcomando inválido: '--x'."),
        (["--schema"], "Subcomando inválido: '--schema'."),
        (["--flag", "--schema"], "Subcomando inválido: '--flag'."),
        (["--flag", "demo"], "Subcomando inválido: '--flag'."),
        (["demo", "--schema", "--input", "{}"], "Argumentos inválidos para ação 'demo'."),
        (["demo", "--input"], "Argumentos inválidos para ação 'demo'."),
        (["demo", "--input", "{}", "--input", "{}"], "Argumentos inválidos para ação 'demo'."),
        (["demo", "--desconhecida"], "Argumentos inválidos para ação 'demo'."),
        (["demo", "posicional_extra"], "Argumentos inválidos para ação 'demo'."),
    ],
)
def test_agent_argv_parser_rejects_invalid_invocations_and_flags(
    argv: list[str], message: str
) -> None:
    with pytest.raises(BlockedActionError) as exc_info:
        AgentArgvParser().parse(argv)

    error = exc_info.value
    assert (error.code, error.status, error.message) == (
        ErrorCode.INVALID_ARGUMENT,
        ResultStatus.BLOCKED,
        message,
    )
