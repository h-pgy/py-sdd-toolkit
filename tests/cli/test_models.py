import ast
from pathlib import Path
from types import MappingProxyType
from typing import Any

import pytest

import py_sdd_toolkit.cli as cli_pkg
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE, CliMode


def test_cli_mode_and_status_to_exit_code_are_immutable_and_exhaustive() -> None:
    assert CliMode.HUMAN.value == "human"
    assert CliMode.AGENT.value == "agent"
    assert str(CliMode.HUMAN) == "human"
    assert str(CliMode.AGENT) == "agent"
    assert isinstance(STATUS_TO_EXIT_CODE, MappingProxyType)
    assert set(STATUS_TO_EXIT_CODE.keys()) == set(ResultStatus)
    assert STATUS_TO_EXIT_CODE[ResultStatus.OK] == 0
    assert STATUS_TO_EXIT_CODE[ResultStatus.BLOCKED] == 1
    assert STATUS_TO_EXIT_CODE[ResultStatus.CORRUPTED] == 2
    assert STATUS_TO_EXIT_CODE[ResultStatus.ERROR] == 3

    mutable_mapping: Any = STATUS_TO_EXIT_CODE
    with pytest.raises(TypeError):
        mutable_mapping[ResultStatus.OK] = 99


def test_cli_models_facade_exports_and_cli_layer_boundaries() -> None:
    expected_cli_models: dict[str, object] = {
        "CliMode": CliMode,
        "STATUS_TO_EXIT_CODE": STATUS_TO_EXIT_CODE,
    }
    assert set(expected_cli_models.keys()).issubset(set(cli_pkg.__all__))
    for name, expected_obj in expected_cli_models.items():
        assert getattr(cli_pkg, name, None) is expected_obj

    cli_dir = Path(cli_pkg.__file__ or "").parent
    py_files = sorted(cli_dir.rglob("*.py"))
    assert py_files
    for py_file in py_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("py_sdd_toolkit.services")
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                assert not node.module.startswith("py_sdd_toolkit.services")
