---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_02_bloqueio_git_sem_claude
  - 00_05_03_secao_sdd_e_citacoes
allowed_existing_files:
  - pyproject.toml
  - guidelines/project/architecture.md
  - tests/conftest.py
---

# Task 04: `resources/` e wheel

## 1. Objetivo
Criar `src/py_sdd_toolkit/resources/` com symlinks para os originais e fazer o wheel levar os arquivos de verdade (seção 4.5 da [SPEC.md](../../SPEC.md)). Sem o hook, o build padrão gera um wheel sem skill nenhuma e não acusa erro.

Unidade do tipo 6: é empacotamento, fora das camadas.

## 2. Código relacionado
- `pyproject.toml:32`: `tool.hatch.build.targets.wheel`, hoje só com `packages`.
- `pyproject.toml:51`: `tool.mypy`, sem exceções.
- [CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md), seção 4: o que já foi medido no build com symlinks.
- [IDEACAO.md](../../IDEACAO.md), seção 3.8: o texto de `architecture_skeleton.md`.

## 3. Arquivos
```text
scripts/
└── hatch_build.py                                     # [C] hook de build
src/py_sdd_toolkit/resources/
├── skills     -> ../../../.agents/skills              # [C]
├── guidelines -> ../../../guidelines/py_sdd_toolkit   # [C]
├── hooks      -> ../../../.agents/hooks               # [C]
├── hooks.json -> ../../../.agents/hooks.json          # [C]
├── AGENTS.md  -> ../../../AGENTS.md                   # [C]
└── architecture_skeleton.md                           # [C] modelo; não é symlink, porque o daqui descreve o toolkit
pyproject.toml                                         # [A] exclusão dos symlinks, hook e exceções do mypy
guidelines/project/architecture.md                     # [A] seção 1: o papel de resources/ e de scripts/
tests/
├── conftest.py                                        # [A] fixtures de sessão dos dois wheels, também da task 20
└── resources/test_wheel.py                            # [C]
```
`tests/conftest.py` está travado em `00_04_refatoracao_application/tests.sha256`: regrave o hash lá também. Só entram fixtures novas.

## 4. Snippets

**Hook de build.** Troca cada symlink pelo original no wheel. As `sdd-*` são achadas pelo nome, então skill nova entra sozinha e `bootstrap-notes-reference` fica de fora. Sem nenhuma skill, o build falha em vez de gerar um pacote vazio. Na instalação editável não faz nada: valem os symlinks.

```python
# scripts/hatch_build.py
RESOURCES = Path("py_sdd_toolkit/resources")


class BundleBuildHook(BuildHookInterface):
    """No wheel, os symlinks de resources/ viram cópia dos originais."""

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        if version == "editable":
            return
        root = Path(self.root)
        skills = sorted((root / ".agents/skills").glob("sdd-*/"))
        if not skills:
            raise FileNotFoundError("Nenhuma skill sdd-* em .agents/skills.")
        originals = {
            **{skill: RESOURCES / "skills" / skill.name for skill in skills},
            root / "guidelines/py_sdd_toolkit": RESOURCES / "guidelines",
            root / ".agents/hooks": RESOURCES / "hooks",
            root / ".agents/hooks.json": RESOURCES / "hooks.json",
            root / "AGENTS.md": RESOURCES / "AGENTS.md",
        }
        for source, destination in originals.items():
            build_data["force_include"][str(source)] = str(destination)
```

**Configuração.** A exclusão evita o erro de caminho repetido e a cópia da `bootstrap-notes-reference`. As duas exceções do `mypy` existem porque o `hatchling` não está no ambiente de desenvolvimento.

```toml
# pyproject.toml
[tool.hatch.build.targets.wheel]
packages = ["src/py_sdd_toolkit"]
exclude = [  # symlinks só de desenvolvimento; scripts/hatch_build.py inclui os originais
    "src/py_sdd_toolkit/resources/skills",
    "src/py_sdd_toolkit/resources/guidelines",
    "src/py_sdd_toolkit/resources/hooks",
    "src/py_sdd_toolkit/resources/hooks.json",
    "src/py_sdd_toolkit/resources/AGENTS.md",
]

[tool.hatch.build.targets.wheel.hooks.custom]
path = "scripts/hatch_build.py"

[[tool.mypy.overrides]]
module = "hatchling.*"
ignore_missing_imports = true

[[tool.mypy.overrides]]
module = "hatch_build"
disallow_subclassing_any = false
```

Estes trechos ainda não foram executados nesta forma. O planning testou um hook em `scripts/hatch_build.py`, em cópia do repositório, com `uv build` e `uv build --wheel`.

Para detalhar: as fixtures que copiam o repositório para uma pasta temporária, rodam `uv build` e abrem o wheel.

## 5. Critérios de conclusão
- [ ] `uv build` e `uv build --wheel` levam a `resources/` os mesmos arquivos, com os bytes dos originais. Nada falta nem sobra.
- [ ] O wheel não tem `bootstrap-notes-reference`, `guidelines/project/`, `scripts/` nem `__pycache__`.
- [ ] Sem nenhuma `sdd-*`, o build falha com a mensagem do hook.
- [ ] Os builds dos testes rodam em cópia, fora do repositório, e não criam `dist/` nele.
- [ ] Os cinco symlinks são relativos e abrem na instalação editável.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `uv.lock` não muda.

## 6. A conferir
O teste usa `uv build`, que precisa do `hatchling` no cache do `uv` ou de rede. Sem os dois, ele falha com a mensagem do `uv`, e não é pulado: wheel sem conferência é o risco que esta task cobre.
