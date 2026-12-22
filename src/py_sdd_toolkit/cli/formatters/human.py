"""Formatador de resultado para leitura humana no terminal."""

from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import serialize_json


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class HumanResultFormatter:
    """Renderiza qualquer ResultProtocol em saída textual legível para humanos."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def __init__(self, *, next_action_formatter: NextActionFormatter | None = None) -> None:
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def __call__(self, result: ResultProtocol[Any]) -> str:
        """Renderiza o resultado em seções legíveis de terminal."""
        return self._render(result)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _render(self, result: ResultProtocol[Any]) -> str:
        sections = [
            self._format_header(result),
            self._format_data(result),
            self._format_warnings(result),
            self._format_error(result),
            self._format_next_action(result),
        ]
        return "\n".join(section for section in sections if section)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _format_header(self, result: ResultProtocol[Any]) -> str:
        return f"[{result.status.value.upper()}] {result.action}"

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _format_data(self, result: ResultProtocol[Any]) -> str:
        if result.data is None:
            return ""
        return f"Dados: {serialize_json(result.data)}"

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _format_warnings(self, result: ResultProtocol[Any]) -> str:
        if not result.has_warnings:
            return ""
        lines = ["Avisos:"]
        for warning in result.warnings:
            target = f" ({warning.target})" if warning.target else ""
            lines.append(f"  - [{warning.code}]{target}: {warning.message}")
        return "\n".join(lines)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _format_error(self, result: ResultProtocol[Any]) -> str:
        if result.error is None:
            return ""
        lines = [f"Erro [{result.error.code.value}]: {result.error.message}"]
        for violation in result.error.violations:
            lines.append(f"  - {violation.rule} ({violation.target}): {violation.detail}")
        return "\n".join(lines)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def _format_next_action(self, result: ResultProtocol[Any]) -> str:
        if result.next_action is None:
            return ""
        formatted = self._next_action_formatter(result.next_action, CliMode.HUMAN)
        skill_suffix = f" [skill: {formatted.skill}]" if formatted.skill else ""
        return f"Próxima ação ({formatted.actor}): {formatted.command}{skill_suffix}"
