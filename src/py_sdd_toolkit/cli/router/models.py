"""Modelos de invocação parseados pelo roteador CLI."""

from dataclasses import dataclass


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
@dataclass(frozen=True)
class HumanInvocation:
    """Invocação parseada de argv no modo humano."""

    action: str | None
    args: tuple[str, ...]
    as_json: bool


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
@dataclass(frozen=True)
class AgentSchemaRequest:
    """Requisição de consulta de JSON Schema no modo agente."""

    action: str


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
@dataclass(frozen=True)
class AgentActionInvocation:
    """Invocação de ação no modo agente com payload opcional."""

    action: str
    raw_input: str | None


AgentInvocation = AgentSchemaRequest | AgentActionInvocation
