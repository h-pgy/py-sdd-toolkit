---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_04_resources_e_wheel
allowed_existing_files: []
---

# Task 09: Leitura do bundle

## 1. Objetivo
Criar `integrations/bundle/`, que lê `resources/` por `importlib.resources`, igual na instalação editável e no wheel, e entrega só o que é distribuído.

Unidade: uma integração.

## 2. Código relacionado
- `src/py_sdd_toolkit/resources/`: criada na task 04.
- `guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md`, seção 4: client sem `protocols.py` próprio.

## 3. Arquivos
```text
src/py_sdd_toolkit/integrations/
├── __init__.py            # [C] vazio, se a pasta ainda não existir
└── bundle/
    ├── __init__.py        # [C] fachada: BundleClient e BundleIncompleteError
    ├── client.py          # [C]
    └── exceptions.py      # [C] BundleIncompleteError, que herda de FileNotFoundError
tests/integrations/bundle/test_bundle.py   # [C]
```

## 4. Snippets

**O client.** `read_files()` devolve o caminho dentro de `resources/` e os bytes. Em que pasta do projeto cada um entra é regra do SDD, e fica na conferência (task 13). Os tipos são básicos, então o client atende o `Protocol` do domínio sem adaptador. Na instalação editável, `skills/` leva à pasta inteira do repositório. Por isso o filtro `sdd-*` está aqui também, e não só no build. Sem nenhuma skill, levanta erro: seguir em frente deixaria o projeto incompleto sem aviso.

```python
# src/py_sdd_toolkit/integrations/bundle/client.py
class BundleClient:
    """Lê os originais que o pacote distribui."""

    def read_files(self) -> Mapping[str, bytes]:
        """Skills `sdd-*`, guidelines e hooks, pelo caminho dentro de `resources/`."""
        skills = [
            entry
            for entry in (self._root / "skills").iterdir()
            if entry.is_dir() and entry.name.startswith("sdd-")
        ]
        if not skills:
            raise BundleIncompleteError("O pacote não traz nenhuma skill sdd-*.")
        found: dict[str, bytes] = {}
        for skill in skills:
            found.update(self._walk(skill, f"skills/{skill.name}"))
        for folder in ("guidelines", "hooks"):
            found.update(self._walk(self._root / folder, folder))
        return dict(sorted(found.items()))

    def read_file(self, name: str) -> bytes:
        return (self._root / name).read_bytes()

    def _walk(self, folder: Traversable, prefix: str) -> Iterator[tuple[str, bytes]]:
        for entry in folder.iterdir():
            path = f"{prefix}/{entry.name}"
            if entry.is_file():
                yield path, entry.read_bytes()
            elif entry.name != "__pycache__":
                yield from self._walk(entry, path)
```

Para detalhar: o `__init__`, que aceita outra raiz para os testes e, sem ela, usa `files("py_sdd_toolkit") / "resources"`.

## 5. Critérios de conclusão
- [ ] Traz todos os arquivos das `sdd-*`, das guidelines e dos hooks, inclusive em subpastas, com os bytes originais e em ordem.
- [ ] Pasta de `skills/` que não começa por `sdd-` e `__pycache__` ficam de fora.
- [ ] Sem nenhuma `sdd-*`, levanta `BundleIncompleteError`.
- [ ] Com a raiz padrão, acha as 15 skills deste repositório e lê `AGENTS.md`, `hooks.json` e `architecture_skeleton.md`.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
