from pathlib import Path
from typing import Any

import pytest

import py_sdd_toolkit.application.base as base_pkg
from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext


class _ProjectRootUseCase(BaseUseCase[None, Path]):
    """Devolve o `project_root` com que foi montado."""

    def __init__(self, project_root: Path) -> None:
        super().__init__(
            state_validator=None,
            action_registry=None,
            skill_registry=None,
            initial_state=None,
        )
        self._project_root = project_root

    @property
    def action(self) -> str:
        return "project_root"

    def _execute(self, input_dto: None, execution: UseCaseExecution) -> Path:
        return self._project_root


class _ProjectRootComposer(BaseComposer[None, Path]):
    use_case = _ProjectRootUseCase

    def build(self) -> _ProjectRootUseCase:
        return _ProjectRootUseCase(self._context.config.project_root)


class _ComposerWithoutBuild(BaseComposer[None, Path]):
    use_case = _ProjectRootUseCase


@pytest.fixture
def context() -> SharedContext:
    return SharedContext(config=AppConfig(project_root=Path("projeto-composer")))


@pytest.mark.parametrize("composer", [BaseComposer, _ComposerWithoutBuild])
def test_composer_without_build_cannot_be_instantiated(
    context: SharedContext, composer: Any
) -> None:
    with pytest.raises(TypeError):
        composer(context)


def test_composer_delivers_shared_context_to_use_case(context: SharedContext) -> None:
    use_case = _ProjectRootComposer(context).build()

    assert use_case.run(None).data == Path("projeto-composer")


def test_base_facade_exports_composer() -> None:
    assert set(base_pkg.__all__) == {
        "BaseComposer",
        "BaseUseCase",
        "NextActionValidator",
        "StatePreconditionValidator",
        "UseCaseExecution",
    }
    assert getattr(base_pkg, "BaseComposer", None) is BaseComposer
