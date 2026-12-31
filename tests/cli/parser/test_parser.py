import json
from collections.abc import Mapping, Sequence
from dataclasses import FrozenInstanceError
from typing import Any

import pytest

import py_sdd_toolkit.cli as cli_pkg
import py_sdd_toolkit.cli.parser as parser_pkg
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.parser.argv import AgentArgvParser, parse_human_argv
from py_sdd_toolkit.cli.parser.models import (
    AgentInvocation,
    CliAgentCommandBinding,
    CliCommandBindingProtocol,
    CliHumanCommandBinding,
    HumanInvocation,
)
from py_sdd_toolkit.cli.parser.stdin import AgentPayloadReader


def test_cli_human_command_binding_defaults_custom_callables_and_immutability() -> None:
    binding_a: CliCommandBindingProtocol[Sequence[str]] = CliHumanCommandBinding(action="status")
    binding_b = CliHumanCommandBinding(action="status")

    assert binding_a.action == "status"
    assert binding_a.parse_args([]) == {}
    assert isinstance(binding_a.render, HumanResultFormatter)
    assert binding_a.render is not binding_b.render
    status_result = ExecutionResult[Any](status=ResultStatus.OK, action="status")
    assert binding_a.render(status_result) == "[OK] status"

    def _custom_parse(args: Sequence[str]) -> Mapping[str, Any]:
        return {"args": list(args)}

    def _custom_render(result: ExecutionResult[Any]) -> str:
        return f"CUSTOM:{result.action}"

    custom_binding = CliHumanCommandBinding(
        action="init",
        parse_args=_custom_parse,
        render=_custom_render,
    )
    assert custom_binding.parse_args(["--force"]) == {"args": ["--force"]}
    init_result = ExecutionResult[Any](status=ResultStatus.OK, action="init")
    assert custom_binding.render(init_result) == "CUSTOM:init"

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

    result = ExecutionResult[Any](
        status=ResultStatus.OK,
        action="status",
        next_action=NextAction(actor=ActionActor.AGENT, action="gate"),
    )
    parsed = json.loads(binding_a.render(result))
    assert parsed["command"] == "status"
    assert parsed["next_action"]["command"] == "sdd_agent gate"

    def _custom_parse(raw: str) -> Mapping[str, Any]:
        return {"raw_len": len(raw)}

    def _custom_render(result: ExecutionResult[Any]) -> str:
        return f"AGENT_CUSTOM:{result.action}"

    custom_binding = CliAgentCommandBinding(
        action="init",
        parse_args=_custom_parse,
        render=_custom_render,
    )
    assert custom_binding.parse_args("{}") == {"raw_len": 2}
    init_result = ExecutionResult[Any](status=ResultStatus.OK, action="init")
    assert custom_binding.render(init_result) == "AGENT_CUSTOM:init"

    mutable_binding: Any = binding_a
    with pytest.raises(FrozenInstanceError):
        mutable_binding.action = "mutado"


def test_cli_parser_public_facade_exports_all_contracts() -> None:
    expected_bindings: dict[str, object] = {
        "CliAgentCommandBinding": CliAgentCommandBinding,
        "CliCommandBindingProtocol": CliCommandBindingProtocol,
        "CliHumanCommandBinding": CliHumanCommandBinding,
    }
    expected_parser: dict[str, object] = {
        **expected_bindings,
        "AgentArgvParser": AgentArgvParser,
        "AgentInvocation": AgentInvocation,
        "AgentPayloadReader": AgentPayloadReader,
        "HumanInvocation": HumanInvocation,
        "parse_human_argv": parse_human_argv,
    }
    assert set(parser_pkg.__all__) == set(expected_parser)
    assert set(expected_bindings).issubset(set(cli_pkg.__all__))
    for pkg, expected in ((parser_pkg, expected_parser), (cli_pkg, expected_bindings)):
        for name, expected_obj in expected.items():
            assert getattr(pkg, name, None) is expected_obj
