# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Formatador de resultado para leitura humana no terminal."""

from typing import Any

from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import serialize_json


class HumanResultFormatter:
    """Renderiza qualquer ExecutionResult em saída textual legível para humanos."""

    def __init__(self, *, next_action_formatter: NextActionFormatter | None = None) -> None:
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    def __call__(self, result: ExecutionResult[Any]) -> str:
        """Renderiza o resultado em seções legíveis de terminal."""
        return self._render(result)

    def _render(self, result: ExecutionResult[Any]) -> str:
        sections = [
            self._format_header(result),
            self._format_data(result),
            self._format_warnings(result),
            self._format_error(result),
            self._format_next_action(result),
        ]
        return "\n".join(section for section in sections if section)

    def _format_header(self, result: ExecutionResult[Any]) -> str:
        return f"[{result.status.value.upper()}] {result.action}"

    def _format_data(self, result: ExecutionResult[Any]) -> str:
        if result.data is None:
            return ""
        return f"Dados: {serialize_json(result.data)}"

    def _format_warnings(self, result: ExecutionResult[Any]) -> str:
        if not result.has_warnings:
            return ""
        lines = ["Avisos:"]
        for warning in result.warnings:
            target = f" ({warning.target})" if warning.target else ""
            lines.append(f"  - [{warning.code}]{target}: {warning.message}")
        return "\n".join(lines)

    def _format_error(self, result: ExecutionResult[Any]) -> str:
        if result.error is None:
            return ""
        lines = [f"Erro [{result.error.code.value}]: {result.error.message}"]
        for violation in result.error.violations:
            lines.append(f"  - {violation.rule} ({violation.target}): {violation.detail}")
        return "\n".join(lines)

    def _format_next_action(self, result: ExecutionResult[Any]) -> str:
        if result.next_action is None:
            return ""
        formatted = self._next_action_formatter(result.next_action, CliMode.HUMAN)
        skill_suffix = f" [skill: {formatted.skill}]" if formatted.skill else ""
        return f"Próxima ação ({formatted.actor}): {formatted.command}{skill_suffix}"
