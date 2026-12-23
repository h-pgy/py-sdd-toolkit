"""Parser puro de argv para o modo agente da CLI."""

from collections.abc import Sequence
from typing import NoReturn

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentInvocation,
    AgentSchemaRequest,
)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentArgvParser:
    """Interpreta comandos do modo agente (schema/--schema e <acao> [--input <json>])."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str]) -> AgentInvocation:
        return self._parse(argv)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _parse_schema_prefix(self, rest: Sequence[str]) -> AgentSchemaRequest:
        if len(rest) != 1:
            self._raise_invalid_argument("Uso esperado: schema <acao>.")
        action = rest[0]
        self._validate_action_token(action)
        return AgentSchemaRequest(action=action)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _validate_action_token(self, token: str) -> None:
        if not token or token.startswith("-"):
            self._raise_invalid_argument(f"Subcomando inválido: {token!r}.")

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _raise_invalid_argument(self, message: str) -> NoReturn:
        raise BlockedActionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message=message,
        )
