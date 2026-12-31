# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Leitura do payload do `sdd_agent`."""

from typing import TextIO

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError


class AgentPayloadReader:
    """Lê o payload do `sdd_agent`: `--input`, depois pipe, depois `{}`."""

    def __init__(self, stdin: TextIO | None) -> None:
        self._stdin = stdin  # None: o processo começou com stdin fechado

    def read(self, raw_input: str | None) -> str:
        if raw_input is not None:
            return raw_input
        piped = self._read_pipe()
        return piped if piped.strip() else "{}"

    def _read_pipe(self) -> str:
        if self._stdin is None:
            return ""
        try:
            return "" if self._stdin.isatty() else self._read_valid_text(self._stdin)
        except (OSError, ValueError) as exc:
            raise _unreadable_stdin(str(exc)) from exc

    def _read_valid_text(self, stdin: TextIO) -> str:
        text = stdin.read()
        text.encode()  # em locale C, read() aceita byte inválido; encode() não
        return text


def _unreadable_stdin(reason: str) -> BlockedActionError:
    return BlockedActionError(
        code=ErrorCode.INVALID_ARGUMENT,
        message=f"Não foi possível ler a entrada em stdin: {reason}.",
    )
