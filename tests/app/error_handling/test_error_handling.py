from enum import StrEnum
from typing import Any

import pytest
from pydantic import ValidationError

import py_sdd_toolkit.app.error_handling as error_handling
import py_sdd_toolkit.app.results as results
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.app.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.app.results.status import ResultStatus


def test_result_status_and_error_code_catalog_are_exact() -> None:
    assert issubclass(ResultStatus, StrEnum)
    assert issubclass(ErrorCode, StrEnum)

    expected_statuses = {
        ("OK", "ok"),
        ("BLOCKED", "blocked"),
        ("CORRUPTED", "corrupted"),
        ("ERROR", "error"),
    }
    assert {(member.name, member.value) for member in ResultStatus} == expected_statuses
    assert all(isinstance(member, str) for member in ResultStatus)

    expected_error_codes = {
        "PROTECTED_BRANCH",
        "BRANCH_MISMATCH",
        "AMBIGUOUS_ACTIVE_SPEC",
        "GATE_PRECONDITION_FAILED",
        "SPEC_VERSION_OUTDATED",
        "TEST_COUNT_OUT_OF_BOUNDS",
        "TEST_HASH_MISMATCH",
        "TESTS_FAILED",
        "CHECK_FAILED",
        "ARCH_VIOLATION",
        "REFS_BROKEN",
        "CONFIG_MISSING",
        "INVALID_ARGUMENT",
        "INVARIANT_VIOLATION",
        "CYCLIC_TASK_DEPENDENCY",
        "INTERNAL_ERROR",
    }
    assert {member.name for member in ErrorCode} == expected_error_codes
    assert {member.value for member in ErrorCode} == expected_error_codes
    assert len(ErrorCode) == 16


def test_error_models_enforce_immutability_defaults_and_validation() -> None:
    violation = ErrorViolation(
        rule="R01",
        target="specs/epico/01_spec/SPEC.md",
        detail="Campo approved ausente.",
    )
    minimal_error = ExecutionError(
        code=ErrorCode.INVALID_ARGUMENT,
        message="Entrada invalida.",
    )

    assert minimal_error.violations == ()
    assert isinstance(minimal_error.violations, tuple)
    assert minimal_error.log_path is None

    populated_error = ExecutionError(
        code=ErrorCode.ARCH_VIOLATION,
        message="Violacao arquitetural.",
        violations=(violation,),
        log_path="/tmp/sdd.log",
    )
    assert isinstance(populated_error.violations, tuple)
    assert populated_error.violations == (violation,)
    assert populated_error.log_path == "/tmp/sdd.log"

    with pytest.raises(ValidationError):
        violation.rule = "R99"  # type: ignore[misc]

    with pytest.raises(ValidationError):
        populated_error.message = "Outro texto"  # type: ignore[misc]

    with pytest.raises(ValidationError):
        ExecutionError.model_validate({"code": "UNKNOWN_CODE", "message": "Invalido"})

    with pytest.raises(ValidationError):
        ExecutionError.model_validate({"code": ErrorCode.INVALID_ARGUMENT})


def test_execution_error_json_serialization_is_deterministic() -> None:
    first_violation = ErrorViolation(
        rule="FIELD_REQUIRED",
        target="payload.name",
        detail="Campo obrigatorio.",
    )
    second_violation = ErrorViolation(
        rule="INVALID_FORMAT",
        target="payload.epic",
        detail="Formato invalido.",
    )
    execution_error = ExecutionError(
        code=ErrorCode.INVALID_ARGUMENT,
        message="Falha de validacao de entrada.",
        violations=(first_violation, second_violation),
        log_path="/var/log/sdd-error.log",
    )

    dumped = execution_error.model_dump(mode="json")

    assert dumped == {
        "code": "INVALID_ARGUMENT",
        "message": "Falha de validacao de entrada.",
        "violations": [
            {
                "rule": "FIELD_REQUIRED",
                "target": "payload.name",
                "detail": "Campo obrigatorio.",
            },
            {
                "rule": "INVALID_FORMAT",
                "target": "payload.epic",
                "detail": "Formato invalido.",
            },
        ],
        "log_path": "/var/log/sdd-error.log",
    }


def test_application_error_preserves_contract_attributes_and_exception_message() -> None:
    minimal_err = ApplicationError(
        code=ErrorCode.CONFIG_MISSING,
        message="Configuracao ausente.",
        status=ResultStatus.BLOCKED,
    )
    assert isinstance(minimal_err, Exception)
    assert str(minimal_err) == "Configuracao ausente."
    assert minimal_err.code is ErrorCode.CONFIG_MISSING
    assert minimal_err.message == "Configuracao ausente."
    assert minimal_err.status is ResultStatus.BLOCKED
    assert minimal_err.violations == ()
    assert minimal_err.log_path is None
    assert minimal_err.next_action is None

    violation = ErrorViolation(rule="R02", target="AGENTS.md", detail="SDD_TEST_CMD ausente.")
    placeholder_next_action: Any = object()
    full_err = ApplicationError(
        code=ErrorCode.CONFIG_MISSING,
        message="Configuracao incompleta.",
        status=ResultStatus.BLOCKED,
        violations=(violation,),
        log_path="/tmp/config.log",
        next_action=placeholder_next_action,
    )
    assert full_err.violations == (violation,)
    assert full_err.log_path == "/tmp/config.log"
    assert full_err.next_action is placeholder_next_action


def test_specialized_application_errors_fix_status_and_default_codes() -> None:
    violation = ErrorViolation(
        rule="GATE_PRECONDITION",
        target="tasks/01_task/TASK.md",
        detail="Dependencia nao implementada.",
    )
    blocked = BlockedActionError(
        code=ErrorCode.GATE_PRECONDITION_FAILED,
        message="Pre-condicao nao satisfeita.",
        violations=(violation,),
        log_path="/tmp/blocked.log",
    )
    assert isinstance(blocked, ApplicationError)
    assert blocked.status is ResultStatus.BLOCKED
    assert blocked.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked.violations == (violation,)
    assert blocked.log_path == "/tmp/blocked.log"
    assert str(blocked) == "Pre-condicao nao satisfeita."

    corrupted_default = CorruptedStateError(message="Invariante violada.")
    assert isinstance(corrupted_default, ApplicationError)
    assert corrupted_default.status is ResultStatus.CORRUPTED
    assert corrupted_default.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted_default.violations == ()
    assert corrupted_default.log_path is None

    corrupted_custom = CorruptedStateError(
        code=ErrorCode.CYCLIC_TASK_DEPENDENCY,
        message="Ciclo detectado entre tasks.",
        violations=(violation,),
    )
    assert corrupted_custom.status is ResultStatus.CORRUPTED
    assert corrupted_custom.code is ErrorCode.CYCLIC_TASK_DEPENDENCY
    assert corrupted_custom.violations == (violation,)

    internal = InternalApplicationError(
        "Falha interna inesperada.",
        log_path="/tmp/internal.log",
    )
    assert isinstance(internal, ApplicationError)
    assert internal.status is ResultStatus.ERROR
    assert internal.code is ErrorCode.INTERNAL_ERROR
    assert internal.log_path == "/tmp/internal.log"
    assert str(internal) == "Falha interna inesperada."


def test_error_handling_public_facade_excludes_domain_exceptions_and_circular_imports() -> None:
    expected_exports = {
        "ErrorCode",
        "ErrorViolation",
        "ExecutionError",
        "ApplicationError",
        "BlockedActionError",
        "CorruptedStateError",
        "InternalApplicationError",
    }
    assert set(error_handling.__all__) == expected_exports
    for symbol_name in expected_exports:
        assert hasattr(error_handling, symbol_name)

    assert "ResultStatus" in results.__all__
    assert getattr(results, "ResultStatus", None) is ResultStatus

    forbidden_domain_exceptions = (
        "ActionNotFoundError",
        "DuplicateActionError",
        "SkillNotFoundError",
        "DuplicateSkillError",
        "IrreversibleCommandError",
    )
    for forbidden_name in forbidden_domain_exceptions:
        assert forbidden_name not in error_handling.__all__
        assert not hasattr(error_handling, forbidden_name)
