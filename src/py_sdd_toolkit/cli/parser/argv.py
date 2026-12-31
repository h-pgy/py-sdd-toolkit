# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Leitura do `argv` do `sdd` e do `sdd_agent`."""

from collections.abc import Sequence

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.parser.models import AgentInvocation, HumanInvocation


def parse_human_argv(argv: Sequence[str]) -> HumanInvocation:
    """Lê o `argv` do `sdd`: `--json` em qualquer posição, a ação e os argumentos dela."""
    as_json = "--json" in argv
    tokens = [token for token in argv if token != "--json"]
    if not tokens:
        return HumanInvocation(action=None, args=(), as_json=as_json)
    action, *args = tokens
    return HumanInvocation(action=action, args=tuple(args), as_json=as_json)


class AgentArgvParser:
    """Lê o `argv` do `sdd_agent`: um pedido de schema ou um pedido de ação."""

    def parse(self, argv: Sequence[str]) -> AgentInvocation:
        if not argv:
            raise _invalid("Subcomando obrigatório não informado.")
        if self._is_schema_request(argv):
            return self._parse_schema_request(argv)
        return self._parse_action_request(argv)

    def _is_schema_request(self, argv: Sequence[str]) -> bool:
        """`schema <acao>` ou `<acao> --schema`."""
        first, *rest = argv
        return first == "schema" or rest == ["--schema"]

    def _parse_schema_request(self, argv: Sequence[str]) -> AgentInvocation:
        first, *rest = argv
        if first == "schema" and len(rest) != 1:
            raise _invalid("Uso esperado: schema <acao>.")
        action = rest[0] if first == "schema" else first
        self._check_action_name(action)
        return AgentInvocation(action=action, wants_schema=True)

    def _parse_action_request(self, argv: Sequence[str]) -> AgentInvocation:
        """`<acao>` ou `<acao> --input <json>`."""
        action, *options = argv
        self._check_action_name(action)
        if not options:
            return AgentInvocation(action=action)
        flag, *values = options
        if flag == "--input" and len(values) == 1:
            return AgentInvocation(action=action, raw_input=values[0])
        raise _invalid(f"Argumentos inválidos para ação '{action}'.")

    def _check_action_name(self, action: str) -> None:
        if not action or action.startswith("-"):
            raise _invalid(f"Subcomando inválido: {action!r}.")


def _invalid(message: str) -> BlockedActionError:
    return BlockedActionError(code=ErrorCode.INVALID_ARGUMENT, message=message)
