---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_09_leitura_do_bundle
  - 00_05_10_leitura_do_projeto
  - 00_05_11_consulta_ao_git
  - 00_05_12_conferencia_do_alvo
  - 00_05_16_conferencia_skills_e_git
  - 00_05_17_commands_de_escrita
allowed_existing_files:
  - src/py_sdd_toolkit/application/bootstrap.py
  - src/py_sdd_toolkit/application/error_handling/codes.py
  - tests/application/error_handling/test_error_handling.py
  - tests/application/test_bootstrap.py
---

# Task 18: Caso de uso `configure-project`

## 1. Objetivo
Juntar as peças: conferir o alvo e o projeto, bloquear se houver problema, escrever o que falta e montar a resposta da seção 4.1 da [SPEC.md](../../SPEC.md). A ação fica registrada e já funciona no `sdd_agent`; o `sdd` com argumentos é a task 19.

Unidade: um caso de uso.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/bootstrap.py:12`: onde a ação e a skill são registradas.
- `src/py_sdd_toolkit/application/base/use_case/base.py:31`: `BaseUseCase` e os ganchos.
- `src/py_sdd_toolkit/application/error_handling/exceptions.py:48`: `BlockedActionError`, com `violations`.
- `src/py_sdd_toolkit/application/registry/actions/input_validator.py:47`: já recusa chave desconhecida.
- `guidelines/project/architecture.md`, seção 5: como registrar uma ação.

## 3. Arquivos
```text
src/py_sdd_toolkit/application/
├── use_cases/
│   ├── __init__.py              # [C] vazio
│   └── configure_project/
│       ├── __init__.py          # [C] fachada
│       ├── dtos.py              # [C] entrada e saída
│       ├── constants.py         # [C] código de erro de cada regra do alvo, skill e prompt
│       ├── composer.py          # [C]
│       └── use_case.py          # [C]
├── bootstrap.py                 # [A] registra a ação e a skill sdd-architecture-doc-check
└── error_handling/codes.py      # [A] FILE_CONFLICT
tests/application/
├── use_cases/configure_project/
│   ├── test_use_case.py         # [C] conferências falsas e escrita em tmp_path
│   └── test_composer.py         # [C]
├── error_handling/test_error_handling.py   # [A] ver a seção 5
└── test_bootstrap.py            # [A] teste novo: ação e skill registradas
```

## 4. Composição
- **Entrada:** `ConfigureProjectInput`, com `path` opcional e `claude`.
- **Saída:** `ConfigureProjectOutput`, com os campos de `data` em 4.1.
- **Do `SharedContext`:** `config.project_root`, usado quando `path` não vem e como base de caminho relativo, e os dois registros.

| `Protocol` | Client |
|---|---|
| `TargetReader`, em `check_target` | `ProjectFilesClient` |
| `GitReader`, em `check_target` | `GitClient` |
| `BundleReader`, em `check_setup` | `BundleClient` |
| `ProjectReader`, em `check_setup` | `ProjectFilesClient`, o mesmo objeto |

O caso de uso não chama nenhum client direto, então não tem `protocols.py`.

## 5. Testes que mudam
`test_error_code_catalog_is_exact`, em `tests/application/error_handling/test_error_handling.py:20`: entra `FILE_CONFLICT`, e o total passa de 16 para 17. Os dois arquivos alterados estão travados na `00_04`: regrave o hash também lá.

## 6. Snippets

**Entrada e saída.** Caminho vazio é recusado: `--path "$PASTA"` com a variável vazia cairia, sem aviso, na pasta atual. `review_architecture_doc` existe só para o `next_action` e não sai em `data`.

```python
# src/py_sdd_toolkit/application/use_cases/configure_project/dtos.py
class ConfigureProjectInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: Path | None = None
    claude: bool = False

    @field_validator("path", mode="before")
    @classmethod
    def _refuse_blank(cls, value: Any) -> Any:
        """`--path "$VAR"` com a variável vazia cairia, sem aviso, na pasta atual."""
        if isinstance(value, str) and not value.strip():
            raise ValueError("O caminho está vazio.")
        return value


class ConfigureProjectOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    project_root: str
    info: tuple[SetupInfo, ...]
    created: tuple[str, ...]
    changed: tuple[ChangedFile, ...]
    skipped: tuple[str, ...]
    review_architecture_doc: bool = Field(exclude=True)  # só para o next_action
```

**Roteiro.** As duas conferências terminam antes da primeira escrita. Por isso, bloqueio nunca deixa nada para desfazer.

```python
# src/py_sdd_toolkit/application/use_cases/configure_project/use_case.py
class ConfigureProjectUseCase(BaseUseCase[ConfigureProjectInput, ConfigureProjectOutput]):
    def _execute(
        self, input_dto: ConfigureProjectInput, execution: UseCaseExecution
    ) -> ConfigureProjectOutput:
        target = self._require_valid_target(input_dto.path)
        root = target.project_root
        setup = self._check_setup(CheckSetupInput(project_root=root, claude=input_dto.claude))
        self._block_on_conflicts(setup.items)
        if not target.exists:
            execution.run_command(CreateProjectDirectory(), root)
        for item in setup.items:
            self._apply(root, item, execution)
        return self._build_output(target, setup)

    def _block_on_conflicts(self, items: tuple[SetupItem, ...]) -> None:
        violations = tuple(
            ErrorViolation(rule=str(item.rule), target=item.path, detail=item.detail or "")
            for item in items
            if item.status is SetupStatus.CONFLICT
        )
        if violations:
            raise BlockedActionError(
                code=ErrorCode.FILE_CONFLICT,
                message=f"{len(violations)} conflito(s). Nada foi escrito.",
                violations=violations,
            )
```

**Escrever.** Cada mudança tem um command, criado na hora porque guarda o que precisa para se desfazer. Item sem mudança só repassa os avisos. Se um command falha, o erro sobe como está, e a base desfaz os anteriores.

```python
# src/py_sdd_toolkit/application/use_cases/configure_project/use_case.py
class ConfigureProjectUseCase(BaseUseCase[ConfigureProjectInput, ConfigureProjectOutput]):
    def _apply(self, root: Path, item: SetupItem, execution: UseCaseExecution) -> None:
        path = root / item.path
        match item.change:
            case CreateFile(content=content):
                execution.run_command(InstallSddFile(), FileContent(path, content))
            case UpdateFile(content=content):
                execution.run_command(UpdateProjectFile(), FileContent(path, content))
            case CreateLink(target=target):
                execution.run_command(LinkClaudeToAgents(), SymlinkTarget(path, Path(target)))
        for warning in item.warnings:
            execution.add_warning(
                WarningItem(code=warning.code, message=warning.message, target=item.path)
            )
```

**Responder.** A lista em que o item entra depende só da mudança dele. O `next_action` é o prompt pronto: ação externa, feita por uma pessoa, com o nome da skill.

```python
# src/py_sdd_toolkit/application/use_cases/configure_project/use_case.py
class ConfigureProjectUseCase(BaseUseCase[ConfigureProjectInput, ConfigureProjectOutput]):
    def _build_output(
        self, target: CheckTargetOutput, setup: CheckSetupOutput
    ) -> ConfigureProjectOutput:
        created, changed, skipped = [], [], []
        for item in setup.items:
            match item.change:
                case None:
                    skipped.append(item.path)
                case UpdateFile(reason=reason):
                    changed.append(ChangedFile(path=item.path, reason=reason))
                case _:
                    created.append(item.path)
        root = str(target.project_root)
        new_folder = SetupInfo(code="PROJECT_DIR_CREATED", message=f"A pasta {root} foi criada.")
        return ConfigureProjectOutput(
            project_root=root,
            info=setup.info if target.exists else (new_folder, *setup.info),
            created=tuple(created),
            changed=tuple(changed),
            skipped=tuple(skipped),
            review_architecture_doc=any(item.differs_from_model for item in setup.items),
        )

    def _build_next_action(self, output: ConfigureProjectOutput) -> NextAction | None:
        if not output.review_architecture_doc:
            return None
        return NextAction(
            actor=ActionActor.HUMAN,
            action=REVIEW_PROMPT,
            skill=ARCHITECTURE_DOC_CHECK,
            is_external=True,
        )
```

Para detalhar: `_require_valid_target()`, que transforma o problema do alvo em `BlockedActionError`; o composer; o registro em `bootstrap.py`; e os textos.

## 7. Critérios de conclusão
- [ ] Cada regra do alvo responde `BLOCKED` com o código e a mensagem de 4.1, e a conferência do projeto não roda.
- [ ] Com conflitos, a resposta é `FILE_CONFLICT`, com todos em `violations`, e nada é escrito.
- [ ] Cada tipo de mudança vai para a lista certa e é escrito no lugar certo.
- [ ] Pasta do projeto que não existe é criada antes do resto e sai em `info` como `PROJECT_DIR_CREATED`. Com falha depois, ela some.
- [ ] Falha no meio desfaz os passos anteriores.
- [ ] Os avisos dos itens saem em `warnings`, com o caminho em `target`.
- [ ] `next_action` só sai com o `architecture.md` diferente do modelo, e a skill está registrada.
- [ ] Sem `path`, vale a pasta do contexto; `path` relativo parte dela; `path` vazio é `INVALID_ARGUMENT`.
- [ ] `sdd_agent configure-project` e `sdd_agent schema configure-project` respondem como em 4.1, e `data` não tem `review_architecture_doc`.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
