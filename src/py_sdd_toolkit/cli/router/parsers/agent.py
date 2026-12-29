# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Parser puro de argv para o modo agente da CLI."""

from collections.abc import Sequence
from typing import NoReturn

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentInvocation,
    AgentSchemaRequest,
)


class AgentArgvParser:
    """Interpreta comandos do modo agente (schema/--schema e <acao> [--input <json>])."""

    def __call__(self, argv: Sequence[str]) -> AgentInvocation:
        return self._parse(argv)

    def _parse(self, argv: Sequence[str]) -> AgentInvocation:
        if not argv:
            self._raise_invalid_argument("Subcomando obrigatório não informado.")

        first = argv[0]
        rest = argv[1:]
        if first == "schema":
            return self._parse_schema_prefix(rest)

        self._validate_action_token(first)
        if tuple(rest) == ("--schema",):
            return AgentSchemaRequest(action=first)
        return self._parse_action_invocation(first, rest)

    def _parse_schema_prefix(self, rest: Sequence[str]) -> AgentSchemaRequest:
        if len(rest) != 1:
            self._raise_invalid_argument("Uso esperado: schema <acao>.")
        action = rest[0]
        self._validate_action_token(action)
        return AgentSchemaRequest(action=action)

    def _parse_action_invocation(
        self,
        action: str,
        rest: Sequence[str],
    ) -> AgentActionInvocation:
        if not rest:
            return AgentActionInvocation(action=action, raw_input=None)
        if len(rest) == 2 and rest[0] == "--input":
            return AgentActionInvocation(action=action, raw_input=rest[1])
        self._raise_invalid_argument(f"Argumentos inválidos para ação '{action}'.")

    def _validate_action_token(self, token: str) -> None:
        if not token or token.startswith("-"):
            self._raise_invalid_argument(f"Subcomando inválido: {token!r}.")

    def _raise_invalid_argument(self, message: str) -> NoReturn:
        raise BlockedActionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message=message,
        )
