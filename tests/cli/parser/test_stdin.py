import pytest

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.parser.stdin import AgentPayloadReader


class _UntouchableStdin:
    """Falha se alguém o consultar."""

    def read(self, size: int = -1) -> str:
        raise AssertionError("stdin.read() não deveria ter sido chamado.")

    def isatty(self) -> bool:
        raise AssertionError("stdin.isatty() não deveria ter sido chamado.")


class _TerminalStdin(_UntouchableStdin):
    """Terminal: ler dele travaria o comando à espera do usuário."""

    def isatty(self) -> bool:
        return True


class _PipeStdin:
    """Pipe com um conteúdo fixo."""

    def __init__(self, content: str) -> None:
        self._content = content

    def read(self, size: int = -1) -> str:
        return self._content if size < 0 else self._content[:size]

    def isatty(self) -> bool:
        return False


class _BrokenStdin:
    """Pipe cuja leitura falha no sistema."""

    def read(self, size: int = -1) -> str:
        raise OSError("falha de leitura")

    def isatty(self) -> bool:
        return False


@pytest.mark.parametrize(
    ("raw_input", "stdin", "payload"),
    [
        pytest.param('{"k": 1}', _UntouchableStdin(), '{"k": 1}', id="input"),
        pytest.param("", _UntouchableStdin(), "", id="input_vazio"),
        pytest.param('{"k": 1}', None, '{"k": 1}', id="input_com_stdin_fechado"),
        pytest.param(None, _PipeStdin('{"origem": "pipe"}'), '{"origem": "pipe"}', id="pipe"),
        pytest.param(None, _PipeStdin("   \n\t "), "{}", id="pipe_em_branco"),
        pytest.param(None, _TerminalStdin(), "{}", id="terminal"),
        pytest.param(None, None, "{}", id="stdin_fechado"),
    ],
)
def test_payload_follows_precedence(
    raw_input: str | None,
    stdin: _UntouchableStdin | _PipeStdin | None,
    payload: str,
) -> None:
    assert AgentPayloadReader(stdin).read(raw_input) == payload


def test_read_failure_is_blocked() -> None:
    with pytest.raises(BlockedActionError) as exc_info:
        AgentPayloadReader(_BrokenStdin()).read(None)

    assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT
