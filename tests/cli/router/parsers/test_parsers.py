from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentSchemaRequest,
    HumanInvocation,
)
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.parsers.human import HumanArgvParser


def test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position() -> None:
    parser = HumanArgvParser()

    assert parser([]) == HumanInvocation(action=None, args=(), as_json=False)
    assert parser(["--json"]) == HumanInvocation(action=None, args=(), as_json=True)
    assert parser(["--json", "status", "--all"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parser(["status", "--all", "--json"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parser(["status", "--json", "--all", "extra"]) == HumanInvocation(
        action="status",
        args=("--all", "extra"),
        as_json=True,
    )
    invocation = parser(["status", "--all"])
    assert invocation == HumanInvocation(action="status", args=("--all",), as_json=False)

    mutable_invocation: Any = invocation
    with pytest.raises(FrozenInstanceError):
        mutable_invocation.as_json = True


def test_agent_argv_parser_parses_schema_and_action_invocations() -> None:
    parser = AgentArgvParser()

    schema_prefix = parser(["schema", "demo"])
    schema_flag = parser(["demo", "--schema"])
    action_without_input = parser(["demo"])
    action_with_input = parser(["demo", "--input", '{"name": "ok"}'])

    assert schema_prefix == AgentSchemaRequest(action="demo")
    assert schema_flag == AgentSchemaRequest(action="demo")
    assert action_without_input == AgentActionInvocation(action="demo", raw_input=None)
    assert action_with_input == AgentActionInvocation(
        action="demo",
        raw_input='{"name": "ok"}',
    )

    mutable_schema: Any = schema_prefix
    with pytest.raises(FrozenInstanceError):
        mutable_schema.action = "outro"

    mutable_action: Any = action_with_input
    with pytest.raises(FrozenInstanceError):
        mutable_action.raw_input = None


def test_agent_argv_parser_rejects_invalid_invocations_and_flags() -> None:
    parser = AgentArgvParser()
    invalid_cases: list[list[str]] = [
        [],
        ["schema"],
        ["schema", "demo", "extra"],
        ["--schema"],
        ["demo", "--schema", "--input", "{}"],
        ["demo", "--input"],
        ["demo", "--input", "{}", "--input", "{}"],
        ["demo", "--desconhecida"],
        ["demo", "posicional_extra"],
        ["--flag", "demo"],
    ]

    for argv in invalid_cases:
        with pytest.raises(BlockedActionError) as exc_info:
            parser(argv)
        assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT
        assert exc_info.value.status == ResultStatus.BLOCKED
