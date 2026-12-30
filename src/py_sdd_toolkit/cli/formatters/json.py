# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Formatador de resultado para o envelope JSON ACI da CLI."""

from typing import Any

from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction, JsonEnvelope
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import resolve_exit_code, serialize_json


class JsonResultFormatter:
    """Serializa qualquer ExecutionResult no envelope JSON canônico da CLI."""

    def __init__(
        self,
        *,
        mode: CliMode,
        next_action_formatter: NextActionFormatter | None = None,
    ) -> None:
        self._mode = mode
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    def solve_next_action(self, result: ExecutionResult[Any]) -> FormattedNextAction | None:
        """Formata a próxima ação do resultado no modo configurado, quando presente."""
        if result.next_action is None:
            return None
        return self._next_action_formatter(result.next_action, self._mode)

    def build_envelope(self, result: ExecutionResult[Any]) -> JsonEnvelope:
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

    def __call__(self, result: ExecutionResult[Any]) -> str:
        """Renderiza o resultado em JSON UTF-8 válido."""
        return serialize_json(self.build_envelope(result))
