import ast
from pathlib import Path

import py_sdd_toolkit.application as app_pkg
from py_sdd_toolkit.application.bootstrap import SharedContextFactory
from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry


def test_shared_context_factory_creates_isolated_context_per_invocation(
    tmp_path: Path,
) -> None:
    ctx_a = SharedContextFactory.create()
    ctx_b = SharedContextFactory.create()

    assert isinstance(ctx_a, SharedContext)
    assert ctx_a.config.project_root == Path.cwd()
    assert ctx_a.config.debug is False
    assert ctx_a.state_validator is None
    assert isinstance(ctx_a.action_registry, ActionRegistry)
    assert isinstance(ctx_a.skill_registry, SkillRegistry)
    assert ctx_a is not ctx_b
    assert ctx_a.action_registry is not ctx_b.action_registry
    assert ctx_a.skill_registry is not ctx_b.skill_registry

    ctx_a.skill_registry.register(SkillDescriptor(name="sdd-demo", description="Skill demo"))
    assert ctx_b.skill_registry is not None
    assert not ctx_b.skill_registry.has("sdd-demo")

    ctx_custom = SharedContextFactory.create(project_root=tmp_path, debug=True)
    assert ctx_custom.config.project_root == tmp_path
    assert ctx_custom.config.debug is True


def test_bootstrap_facade_and_layer_boundaries() -> None:
    assert "SharedContextFactory" in app_pkg.__all__
    assert getattr(app_pkg, "SharedContextFactory", None) is SharedContextFactory

    bootstrap_path = Path(app_pkg.__file__ or "").parent / "bootstrap.py"
    tree = ast.parse(bootstrap_path.read_text(encoding="utf-8"), filename=str(bootstrap_path))
    bootstrap_imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bootstrap_imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            bootstrap_imports.add(node.module)

    assert not any(
        mod.startswith(("py_sdd_toolkit.cli", "py_sdd_toolkit.services"))
        for mod in bootstrap_imports
    )
