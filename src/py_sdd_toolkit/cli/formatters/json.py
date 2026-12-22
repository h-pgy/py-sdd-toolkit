"""Formatador de resultado para o envelope JSON ACI da CLI."""

from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction, JsonEnvelope
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import resolve_exit_code, serialize_json


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class JsonResultFormatter:
    """Serializa qualquer ResultProtocol no envelope JSON canônico da CLI."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def __init__(
        self,
        *,
        mode: CliMode,
        next_action_formatter: NextActionFormatter | None = None,
    ) -> None:
        self._mode = mode
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def solve_next_action(self, result: ResultProtocol[Any]) -> FormattedNextAction | None:
        """Formata a próxima ação do resultado no modo configurado, quando presente."""
        if result.next_action is None:
            return None
        return self._next_action_formatter(result.next_action, self._mode)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def build_envelope(self, result: ResultProtocol[Any]) -> JsonEnvelope:
        """Constrói o DTO JsonEnvelope imutável a partir do resultado."""
        return JsonEnvelope(
            status=result.status.value,
            exit_code=resolve_exit_code(result.status),
            command=result.action,
            context=result.context,
            state=result.state,
            data=result.data,
            warnings=result.warnings,
            error=result.error,
            next_action=self.solve_next_action(result),
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def __call__(self, result: ResultProtocol[Any]) -> str:
        """Renderiza o resultado em JSON UTF-8 válido."""
        return serialize_json(self.build_envelope(result))
