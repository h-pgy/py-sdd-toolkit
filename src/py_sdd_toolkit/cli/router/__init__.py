# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
"""Fachada pública do subpacote composicional de roteamento CLI."""

from py_sdd_toolkit.cli.router.dispatchers import (
    AgentModeDispatcher,
    HumanModeDispatcher,
)
from py_sdd_toolkit.cli.router.emitters import CliResultEmitter
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.factory import CliRouterFactory
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentInvocation,
    AgentSchemaRequest,
    HumanInvocation,
)
from py_sdd_toolkit.cli.router.parsers import (
    AgentArgvParser,
    HumanArgvParser,
)
from py_sdd_toolkit.cli.router.ports import (
    CliModeDispatcherProtocol,
    CliResultEmitterProtocol,
)
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams import (
    AgentStdinResolver,
    CliIO,
    NoOpOutputWriter,
    NullOutputStream,
    NullStdin,
    OutputStreamPort,
    PassthroughStdinResolver,
    StderrWriter,
    StdinPort,
    StdinResolverProtocol,
    StdoutWriter,
    StreamWriterProtocol,
)

__all__ = [
    "AgentActionInvocation",
    "AgentArgvParser",
    "AgentInvocation",
    "AgentModeDispatcher",
    "AgentSchemaRequest",
    "AgentStdinResolver",
    "CliActionExecutor",
    "CliIO",
    "CliModeDispatcherProtocol",
    "CliResultEmitter",
    "CliResultEmitterProtocol",
    "CliRouter",
    "CliRouterFactory",
    "HumanArgvParser",
    "HumanInvocation",
    "HumanModeDispatcher",
    "NoOpOutputWriter",
    "NullOutputStream",
    "NullStdin",
    "OutputStreamPort",
    "PassthroughStdinResolver",
    "StderrWriter",
    "StdinPort",
    "StdinResolverProtocol",
    "StdoutWriter",
    "StreamWriterProtocol",
]
