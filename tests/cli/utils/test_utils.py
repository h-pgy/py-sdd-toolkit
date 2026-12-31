import json
import shlex
from pathlib import Path

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.cli.utils as utils_pkg
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.cli.utils.exit_code import resolve_exit_code
from py_sdd_toolkit.cli.utils.flags import params_to_cli_flags
from py_sdd_toolkit.cli.utils.json import escape_non_ascii, serialize_json


class _SamplePayload(BaseModel):
    title: str
    root_path: Path
    status: ResultStatus


def test_resolve_exit_code_maps_all_result_statuses() -> None:
    assert resolve_exit_code(ResultStatus.OK) == 0
    assert resolve_exit_code(ResultStatus.BLOCKED) == 1
    assert resolve_exit_code(ResultStatus.CORRUPTED) == 2
    assert resolve_exit_code(ResultStatus.ERROR) == 3


def test_params_to_cli_flags_formats_sorted_flags_booleans_and_none() -> None:
    assert params_to_cli_flags({}) == ""

    formatted = params_to_cli_flags(
        {
            "task_count": 3,
            "dry_run": True,
            "skip_check": False,
            "empty_field": None,
            "action_name": "gate",
        }
    )
    assert formatted == "--action-name gate --dry-run --task-count 3"


def test_params_to_cli_flags_repeats_sequences_and_quotes_special_values() -> None:
    formatted = params_to_cli_flags(
        {
            "tag_list": ["alpha", "beta gamma"],
            "ids": (1, 2),
            "message": "olá 'mundo'",
            "raw_data": b"abc",
        }
    )

    assert shlex.quote("beta gamma") in formatted
    assert shlex.quote("olá 'mundo'") in formatted
    assert shlex.split(formatted) == [
        "--ids",
        "1",
        "--ids",
        "2",
        "--message",
        "olá 'mundo'",
        "--raw-data",
        "b'abc'",
        "--tag-list",
        "alpha",
        "--tag-list",
        "beta gamma",
    ]


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("x; echo $(id)", id="valor"),
        pytest.param(["x; echo $(id)"], id="lista"),
    ],
)
def test_params_to_cli_flags_neutralizes_shell_metacharacters(value: str | list[str]) -> None:
    assert params_to_cli_flags({"name": value}) == "--name 'x; echo $(id)'"


def test_serialize_json_normalizes_pydantic_models_preserves_utf8_and_sorts_keys() -> None:
    payload = _SamplePayload(
        title="Especificação",
        root_path=Path("/tmp/sdd"),
        status=ResultStatus.OK,
    )
    serialized_model = serialize_json(payload)
    assert "Especificação" in serialized_model
    assert json.loads(serialized_model) == {
        "title": "Especificação",
        "root_path": "/tmp/sdd",
        "status": "ok",
    }

    raw_dict = {"z_campo": "ação", "a_campo": "revisão"}
    unsorted_json = serialize_json(raw_dict)
    sorted_json = serialize_json(raw_dict, sort_keys=True)

    assert "ação" in unsorted_json
    assert unsorted_json.index('"z_campo"') < unsorted_json.index('"a_campo"')
    assert "revisão" in sorted_json
    assert sorted_json.index('"a_campo"') < sorted_json.index('"z_campo"')


def test_escape_non_ascii_keeps_ascii_text() -> None:
    text = serialize_json('aspas " barra \\ quebra \n')

    assert escape_non_ascii(text) == text


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("ação", id="acento"),
        pytest.param("😀", id="emoji"),
        pytest.param("\udcff", id="byte_invalido"),
    ],
)
def test_escape_non_ascii_is_reversed_by_json(value: str) -> None:
    escaped = escape_non_ascii(serialize_json(value))

    assert escaped.isascii()
    assert json.loads(escaped) == value


def test_cli_utils_public_facade_exports_all_contracts() -> None:
    expected_utils: dict[str, object] = {
        "escape_non_ascii": escape_non_ascii,
        "params_to_cli_flags": params_to_cli_flags,
        "resolve_exit_code": resolve_exit_code,
        "serialize_json": serialize_json,
    }
    assert set(expected_utils.keys()).issubset(set(utils_pkg.__all__))
    for name, expected_obj in expected_utils.items():
        assert getattr(utils_pkg, name, None) is expected_obj
