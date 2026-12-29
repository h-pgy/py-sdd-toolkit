from enum import StrEnum

from py_sdd_toolkit.application.enums import ActionActor, ResultStatus
from py_sdd_toolkit.application.results.models.next_action import (
    ActionActor as ReexportedActionActor,
)
from py_sdd_toolkit.application.results.status import ResultStatus as ReexportedResultStatus


def test_result_status_exposes_exact_canonical_members() -> None:
    assert issubclass(ResultStatus, StrEnum)

    expected_statuses = {
        ("OK", "ok"),
        ("BLOCKED", "blocked"),
        ("CORRUPTED", "corrupted"),
        ("ERROR", "error"),
    }
    assert {(member.name, member.value) for member in ResultStatus} == expected_statuses
    assert all(isinstance(member, str) for member in ResultStatus)
    assert ReexportedResultStatus is ResultStatus


def test_action_actor_exposes_exact_canonical_members() -> None:
    assert issubclass(ActionActor, StrEnum)
    assert {member.name: member.value for member in ActionActor} == {
        "AGENT": "agent",
        "HUMAN": "human",
    }
    agent_str: str = ActionActor.AGENT
    human_str: str = ActionActor.HUMAN
    assert agent_str == "agent"
    assert human_str == "human"
    assert ReexportedActionActor is ActionActor
