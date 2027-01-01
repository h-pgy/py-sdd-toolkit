---
status: needs_review
spec_version: 1
base_commit: ""
---

# Especificação Macro: Inicialização de Projeto (`sdd init`) e Bundle de Resources

## 1. Objetivo e Escopo

### Objetivo
Entregar a primeira ação executável registrada na CLI dual do `py-sdd-toolkit` (`sdd init` e `sdd_agent init`), construída sobre os contratos de `app/` e `cli/` estabelecidos na Spec 01 (`00_01_contratos_cli`) e inaugurando as camadas `services/` (`domain/` e `integrations/`), `app/use_cases/` e `resources/`. A funcionalidade empacota em `src/py_sdd_toolkit/resources/` todos os ativos **universais** do fluxo SDD e os materializa com segurança, de forma determinística e transacional, em qualquer projeto Python alvo, criando também o esqueleto inicial da arquitetura padrão (`src/<pacote>/` e `tests/` espelhado).

### O que Entra
1. **Bundle de ativos universais em `src/py_sdd_toolkit/resources/`** (arquivos soltos, versionados no Git, lidos exclusivamente via `importlib.resources` e incluídos no wheel pelo `hatchling`):
   - **As 12 skills SDD universais** (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-review`, `sdd-refactor`, `sdd-architecture-check` e `sdd-create-use-case`), normalizadas em `resources/skills/` para apontar para `docs/sdd_references/` e sem menções à skill temporária `sdd-notes-reference`.
   - **Documentação universal destinada a `docs/sdd_references/`:**
     - `sdd_agents.md` (regras do fluxo SDD, política Git por épico, autorização obrigatória para novas dependências, bloco `<!-- SDD-CONFIG-START -->` com `SDD_TEST_CMD`/`SDD_CHECK_CMD` e tabela de Progressive Disclosure apontando para `docs/sdd_references/`).
     - `architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`) refletindo `BaseContainer`, `BaseOrchestrator` e `BaseUseCase`, com referências internas normalizadas para `docs/sdd_references/`.
     - `code_conventions/` (`README.md`, `granularity.md`, `classes.md`, `functions_and_methods.md`, `dtos_and_models.md`, `exceptions.md`, `config_and_globals.md`, `task_isolation.md`) com referências internas normalizadas para `docs/sdd_references/`.
     - `testing_standard.md` (núcleo universal extraído de `docs/references/testing.md`, com política anti-bloat alvo ~5 / teto padrão 15 testes por task, sem acoplamentos ao `py-sdd-toolkit`).
     - Templates iniciais de especialização do projeto alvo: `architecture.md` (estendendo `docs/sdd_references/architecture_standard/README.md`) e `testing.md` (estendendo `docs/sdd_references/testing_standard.md`).
   - **Templates de bootstrap e scaffold:** conteúdo enxuto do `AGENTS.md` raiz, bloco delimitado de extensão `<!-- SDD-AGENTS-START -->` / `<!-- SDD-AGENTS-END -->`, e templates mínimos do esqueleto arquitetural (`app/context.py`, `app/base.py` com `BaseContainer`/`BaseOrchestrator`/`BaseUseCase`, `__init__.py` e `tests/conftest.py`).
2. **Planejamento puro, Pre-flight Fail-Fast por lista literal do bundle e Rollback transacional via `ReversibleCommand`:**
   - Inferência e validação de `<pacote>` e checagem de colisão **exclusivamente** contra os caminhos literais dos arquivos do bundle no destino — nunca por prefixo `sdd-*` nem pela existência genérica da pasta pai.
   - Execução das mutações em disco por meio de comandos atômicos herdando de `ReversibleCommand` acionados via `BaseUseCase._run_command()`, aproveitando a pilha LIFO fixa e o `rollback()` idempotente automático de `BaseUseCase` em caso de falha de I/O.
3. **Extensão não-destrutiva de arquivos do usuário:**
   - `AGENTS.md` e `CLAUDE.md` (4 cenários: criação, append idempotente com bloco delimitado ou symlinks relativos conforme o estado prévio do projeto).
   - `.agents/skills/` e `.claude/skills/` (2 cenários: symlink de diretório `.claude/skills -> ../.agents/skills` quando ausente; symlinks individuais apenas para as 12 skills do bundle quando `.claude/skills/` já é diretório real).
   - `specs/.gitkeep` (criação idempotente) e `.gitignore` (append idempotente da entrada `.sdd/`).
4. **Esqueleto inicial da arquitetura padrão (`src/<pacote>/` e `tests/`):**
   - Criação idempotente (sem sobrescrever arquivos existentes) de `src/<pacote>/app/` (`__init__.py`, `context.py`, `base.py`, `use_cases/__init__.py`), `src/<pacote>/services/` (`__init__.py`, `domain/__init__.py`, `integrations/__init__.py`, `utils/__init__.py`) e `tests/` espelhado (`conftest.py`, `app/__init__.py`, `services/{__init__.py,domain/__init__.py,integrations/__init__.py,utils/__init__.py}`).
   - Inferência automática de `<pacote>` (via `pyproject.toml` ou pacote único em `src/`), override explícito via `package` (`--package <nome>`) e desativação via `no_scaffold` (`--no-scaffold`).
   - **Comportamento determinístico e não-interativo nos dois modos (`sdd` e `sdd_agent`):** quando não for possível identificar um `<pacote>` único automaticamente (ausente ou ambíguo), nenhuma escrita ocorre no disco e a ação retorna `ResultStatus.BLOCKED` com `ErrorCode.PACKAGE_NAME_REQUIRED`, lista de candidatos em `error.violations` e `next_action` orientando a reexecução com `--package <nome>` (ou `--no-scaffold`).
5. **Expansão de `ErrorCode` e Wiring Completo na Arquitetura Existente (`app/` e `cli/`):**
   - Adição de `BUNDLE_COLLISION` e `PACKAGE_NAME_REQUIRED` em `src/py_sdd_toolkit/app/error_handling/codes.py` (com alinhamento em `docs/references/architecture.md`).
   - Registro da ação `"init"` em `ActionRegistry` (`app/bootstrap.py`) e do `CliHumanCommandBinding` correspondente no wiring da CLI (`cli/parser/` e `cli/runner/factory.py`), mantendo `main.py` intocado e herdando automaticamente o envelope JSON ACI de 10 chaves, `sdd init --json`, `sdd_agent init --input '<json>'`, `sdd_agent schema init` e `sdd_agent init --schema`.

### O que Fica Explicitamente Fora
- Ativos exclusivos do desenvolvimento interno deste repositório (`sdd-notes-reference/`, `toolkit-create-command/`, `AGENTS.md` atual do repo, `docs/references/architecture.md` específico do toolkit e `specs/00_proj_bootstrap/`).
- Templates de artefatos SDD (`IDEACAO.md`, `MOCK.md`, `CODIGO_RELACIONADO.md`, `SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`) — previstos para specs futuras de `lifecycle` (`F07`/`F08`).
- Comando `sdd update` (atualização cirúrgica de skills — spec futura `F04`).
- Implementação concreta da máquina de estados (`services/domain/state_machine/` — `init` opera em `NeutralState`).
- Remoção ou migração da skill temporária `sdd-notes-reference` deste repositório.
- Prompts interativos de terminal (`input()`).

---

## 2. Código Existente Relacionado

Levantamento completo registrado em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Principais ponteiros reutilizados ou impactados:

- `pyproject.toml:1-3`, `pyproject.toml:15-22`, `pyproject.toml:32-51`: `hatchling`, Python `>=3.11`, `pydantic>=2.0`, `pyyaml>=6.0`, entrypoints `sdd`/`sdd_agent` e qualidade (`pytest`, `ruff`, `mypy --strict`).
- `src/py_sdd_toolkit/main.py:10-18`: entrypoint mínimo imutável delegando para `CliRunnerFactory`.
- `src/py_sdd_toolkit/app/context.py:14-31` e `src/py_sdd_toolkit/app/bootstrap.py:11-30`: `AppConfig`, `SharedContext` e `SharedContextFactory.create` (ponto de registro de `"init"` no `ActionRegistry`).
- `src/py_sdd_toolkit/app/error_handling/codes.py:5-23`, `exceptions.py:14-90`, `models.py:7-22`: `ErrorCode` (a ser expandido), `BlockedActionError`, `ErrorViolation` e `ExecutionError`.
- `src/py_sdd_toolkit/app/results/execution.py:30-82`, `models/warning.py:7-14`, `models/next_action.py:27-57`: `ExecutionResult`, `WarningItem` e `NextAction`.
- `src/py_sdd_toolkit/app/commands/base.py:11-33`: `BaseCommand` e `ReversibleCommand`.
- `src/py_sdd_toolkit/app/base/container.py:17-27`, `orchestrator.py:14-35`, `use_case/base.py:34-223`, `use_case/command_executor.py:16-93`: `BaseContainer`, `BaseOrchestrator`, `BaseUseCase` e pilha LIFO com `rollback()`.
- `src/py_sdd_toolkit/app/registry/actions/models.py:19-27` e `input_validator.py:16-68`: `ActionDescriptor` e validação fail-fast via Pydantic.
- `src/py_sdd_toolkit/cli/parser/human.py:18-23`, `cli/parser/agent.py:24-29`, `cli/formatters/next_action.py:12-46`, `cli/utils/flags.py:9-24`, `cli/router/factory.py:26-115`, `cli/runner/factory.py:26-73`: bindings, formatação de `NextAction` e composição do router/runner.
- `.agents/skills/sdd-*/SKILL.md` (12 skills universais) e `docs/references/{architecture_standard,code_conventions,testing.md}`: fontes de conteúdo a normalizar em `src/py_sdd_toolkit/resources/`.

---

## 3. Arquitetura e Componentes

A solução estende a fundação já existente seguindo rigorosamente [docs/references/architecture.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/architecture.md), [docs/references/architecture_standard/README.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/architecture_standard/README.md) e as skills `sdd-create-use-case` e `toolkit-create-command`:

```text
src/py_sdd_toolkit/
├── resources/                                 # Bundle universal empacotado no wheel
│   ├── __init__.py
│   ├── docs/
│   │   └── sdd_references/
│   │       ├── sdd_agents.md
│   │       ├── architecture.md                # Template de especialização do projeto
│   │       ├── testing.md                     # Template de especialização do projeto
│   │       ├── testing_standard.md            # Padrão universal de testes (5-15)
│   │       ├── architecture_standard/         # 4 arquivos .md (com BaseUseCase)
│   │       └── code_conventions/              # 8 arquivos .md
│   ├── skills/                                # 12 diretórios sdd-*/SKILL.md
│   └── templates/                             # Stub AGENTS.md, bloco SDD-AGENTS e esqueleto src/tests
├── cli/
│   ├── parser/
│   │   └── init_binding.py                    # CliHumanCommandBinding de `init` (parser de flags + render opcional)
│   └── runner/factory.py                      # [wiring] Plug dos human_bindings padrão no CliRouterFactory
├── app/
│   ├── error_handling/codes.py                # [expansão] + BUNDLE_COLLISION, PACKAGE_NAME_REQUIRED
│   ├── bootstrap.py                           # [wiring] Registro de ActionDescriptor("init") no ActionRegistry
│   ├── commands/
│   │   └── filesystem/                        # Comandos atômicos ReversibleCommand sobre FileSystemWriterPort
│   │       ├── __init__.py
│   │       ├── models.py                      # DTOs dos comandos atômicos de filesystem
│   │       ├── ports.py                       # FileSystemWriterPort (ou reutilização via DI)
│   │       ├── create_dir.py                  # CreateDirectoryCommand(ReversibleCommand)
│   │       ├── write_file.py                  # WriteFileCommand(ReversibleCommand)
│   │       ├── update_file.py                 # UpdateFileCommand(ReversibleCommand)
│   │       └── create_symlink.py              # CreateSymlinkCommand(ReversibleCommand)
│   └── use_cases/
│       ├── __init__.py
│       └── init_project/                      # Anatomia padrão de 5 arquivos (sdd-create-use-case)
│           ├── __init__.py                    # Fachada (__all__)
│           ├── models.py                      # InitProjectInput e InitProjectOutput (Pydantic frozen)
│           ├── container.py                   # InitProjectContainer(BaseContainer)
│           ├── orchestrator.py                # InitProjectOrchestrator(BaseOrchestrator)
│           └── use_case.py                    # InitProjectUseCase(BaseUseCase)
└── services/
    ├── __init__.py
    ├── domain/
    │   ├── __init__.py
    │   └── scaffold/
    │       ├── __init__.py                    # Fachada Nível 2 (__all__)
    │       └── init_project/                  # Submódulo puro de planejamento/validação (sem escrita em disco)
    │           ├── __init__.py                # Fachada Nível 1 (__all__)
    │           ├── exceptions.py              # Exceções locais herdando da stdlib
    │           ├── models.py                  # DTOs de plano, operações declarativas e avisos
    │           ├── ports.py                   # ResourceBundlePort e ProjectInspectorPort (somente leitura)
    │           └── service.py                 # PlanInitProjectService (callable via __call__)
    └── integrations/
        ├── __init__.py
        ├── resources/                         # Driven adapter via importlib.resources
        └── filesystem/                        # Driven adapters de inspeção (leitura/tomllib) e escrita/reversão em disco
```

### Fluxo de Execução e Fronteiras de Dependência
1. **Borda CLI dual (`main.py` -> `cli/`):**
   - `main.py` permanece inalterado.
   - **Modo humano (`sdd init`):** `CliHumanCommandBinding` específico de `init` parseia `--package <nome>`, `--no-scaffold` e `--path <diretorio>` em um dicionário com chaves `package`, `no_scaffold`, `path` (rejeitando flags desconhecidas com `BlockedActionError(ErrorCode.INVALID_ARGUMENT)`). O `CliActionExecutor` valida esse dicionário via `ActionInputValidator` contra `InitProjectInput` e executa o orquestrador. Com `--json`, emite automaticamente o envelope JSON ACI de 10 chaves.
   - **Modo agente (`sdd_agent init`):** utiliza o `CliAgentCommandBinding` padrão; recebe payload JSON via `--input '<json>'`, `stdin` não-TTY ou fallback `"{}"`, valida contra `InitProjectInput` e emite exclusivamente o envelope JSON ACI de 10 chaves em `stdout`. `sdd_agent schema init` e `sdd_agent init --schema` retornam o JSON Schema de `InitProjectInput` automaticamente.
2. **Camada de Domínio Pura (`services/domain/scaffold/init_project/`):**
   - Totalmente desacoplada de escrita em disco, `app/` e `cli/`. Recebe apenas portas de leitura (`ResourceBundlePort` e `ProjectInspectorPort`) e produz um plano determinístico e imutável (`InitProjectPlan`) contendo a sequência ordenada de operações declarativas (`FsOperation`), caminhos pulados (`skipped`), avisos (`InitPlanWarning`) e o `<pacote>` resolvido.
   - **Etapa A — Validação e inferência de `<pacote>` (quando `no_scaffold=False`):**
     - Se `package` foi informado: valida que é um identificador Python válido (`str.isidentifier()` e não-keyword); caso contrário, lança `InvalidPackageNameError(ValueError)`.
     - Se `package` foi omitido: tenta inferir via `pyproject.toml` (seção de pacotes ou `[project].name` normalizado para `snake_case` válido) ou diretório único de pacote em `src/`. Se não encontrar nenhum pacote ou encontrar múltiplos candidatos ambíguos em `src/`, lança `PackageNameRequiredError(ValueError)` com `reason` e `candidates`.
   - **Etapa B — Pre-flight de colisão literal (Fail-Fast):**
     - Carrega o manifesto literal do bundle via `ResourceBundlePort` e inspeciona via `ProjectInspectorPort` exclusivamente os caminhos literais de destino: cada arquivo literal de `docs/sdd_references/<arquivo>`, cada skill literal `.agents/skills/<skill>/SKILL.md` e cada destino literal em `.claude/skills/<skill>` (além de verificar se `.claude/skills` existe como arquivo regular/symlink inválido quando precisa ser diretório ou symlink).
     - Arquivos ou skills próprias do usuário com prefixo `sdd` que **não** coincidam com os nomes literais do bundle (ex.: `.agents/skills/sdd-minha-skill/` ou `docs/sdd_references/sdd_custom.md`) **não** geram colisão e são preservados.
     - Havendo 1 ou mais colisões literais, lança `BundleCollisionError(FileExistsError)` com `collisions: tuple[str, ...]` antes de qualquer escrita.
   - **Etapa C — Planejamento de extensão não-destrutiva e scaffold idempotente:**
     - **Bundle (`docs/sdd_references/` e `.agents/skills/`):** planeja criação de diretórios necessários e escrita de cada arquivo literal do bundle.
     - **`.claude/skills`:** se ausente, planeja symlink relativo `.claude/skills -> ../.agents/skills`; se já for diretório real, preserva skills do usuário e planeja symlinks individuais `.claude/skills/<skill> -> ../../.agents/skills/<skill>` apenas para as 12 skills do bundle (se já for symlink apontando corretamente para `../.agents/skills`, registra em `skipped`).
     - **`AGENTS.md` e `CLAUDE.md` (bloco delimitado idempotente `<!-- SDD-AGENTS-START -->` / `<!-- SDD-AGENTS-END -->` referenciando `docs/sdd_references/sdd_agents.md`):**
       - Nenhum existe: cria `AGENTS.md` enxuto + symlink relativo `CLAUDE.md -> AGENTS.md`.
       - Apenas `AGENTS.md` existe: append idempotente do bloco no final (ou `skipped` se bloco já presente) + symlink `CLAUDE.md -> AGENTS.md`.
       - Apenas `CLAUDE.md` existe como arquivo real: cria `AGENTS.md` a partir do conteúdo de `CLAUDE.md` + bloco de referência, e faz append idempotente do bloco no final de `CLAUDE.md`.
       - Ambos existem como arquivos reais: append idempotente do bloco no final de ambos + registra aviso `SEPARATE_AGENTS_CLAUDE_FILES`.
     - **`specs/.gitkeep` e `.gitignore`:** cria `specs/.gitkeep` se ausente (`skipped` se existir); garante entrada `.sdd/` no `.gitignore` via append idempotente (cria `.gitignore` se ausente; `skipped` se `.sdd/` já constar).
     - **Scaffold de arquitetura padrão (quando `no_scaffold=False`):** planeja criação idempotente (nunca sobrescrevendo arquivos existentes, registrando-os em `skipped`) de:
       - `src/<pacote>/app/{__init__.py,context.py,base.py,use_cases/__init__.py}`
       - `src/<pacote>/services/{__init__.py,domain/__init__.py,integrations/__init__.py,utils/__init__.py}`
       - `tests/{conftest.py,app/__init__.py,services/{__init__.py,domain/__init__.py,integrations/__init__.py,utils/__init__.py}}`
     - **Aviso padrão de configuração:** inclui aviso `CONFIGURE_SDD_COMMANDS` lembrando de revisar `SDD_TEST_CMD` e `SDD_CHECK_CMD` em `docs/sdd_references/sdd_agents.md`.
3. **Execução Transacional na Camada `app/` (`InitProjectUseCase` + `ReversibleCommand`):**
   - `InitProjectUseCase` declara `action = "init"` e `required_states = (NeutralState,)`.
   - Resolve o diretório alvo como `input_dto.path or self._default_project_root` (injetado a partir de `SharedContext.config.project_root`).
   - Invoca `PlanInitProjectService` traduzindo exceções locais de domínio para `BlockedActionError`:
     - `InvalidPackageNameError` -> `ErrorCode.INVALID_ARGUMENT` com `ErrorViolation(rule="INVALID_PACKAGE_NAME", target="package", detail=...)`.
     - `PackageNameRequiredError` -> `ErrorCode.PACKAGE_NAME_REQUIRED` com `ErrorViolation` listando motivo e candidatos encontrados, e `next_action = NextAction(actor=ActionActor.AGENT, action="init", params={"package": "<nome>"})`.
     - `BundleCollisionError` -> `ErrorCode.BUNDLE_COLLISION` com um `ErrorViolation(rule="BUNDLE_COLLISION", target=rel_path, detail=...)` para cada arquivo literal em conflito.
   - Percorre `plan.operations` e executa cada passo por meio de `self._run_command(command, cmd_input)` usando subclasses concretas de `ReversibleCommand`:
     - `CreateDirectoryCommand`: cria diretório (e registra em `undo()` a remoção apenas dos diretórios criados por esta instância, em ordem inversa).
     - `WriteFileCommand`: cria arquivo novo (`bytes` ou `str`); `undo()` remove o arquivo criado.
     - `UpdateFileCommand`: lê/preserva snapshot do conteúdo anterior antes de sobrescrever com o conteúdo estendido; `undo()` restaura o conteúdo original exato.
     - `CreateSymlinkCommand`: cria symlink relativo; `undo()` remove o symlink criado.
   - Se qualquer comando falhar no meio da escrita (ex.: erro de I/O ou permissão), `BaseUseCase._handle_error()` executa automaticamente `self.rollback()` em ordem LIFO sobre todos os comandos já executados, restaurando arquivos modificados e removendo tudo que foi criado nesta execução antes de retornar `ExecutionResult` com `ResultStatus.ERROR` (`ErrorCode.INTERNAL_ERROR`).
   - Converte `plan.warnings` em `WarningItem` registrados em `self._warnings` (expostos em `ExecutionResult.warnings`, sem duplicação em `data`) e retorna `InitProjectOutput`.

---

## 4. Contratos e Modelo de Dados

Todos os DTOs de fronteira de `app/` e `services/` adotam `pydantic.BaseModel` com `model_config = ConfigDict(frozen=True)` e coleções imutáveis (`tuple`), em conformidade com [docs/references/architecture.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/architecture.md) e [docs/references/code_conventions/dtos_and_models.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/code_conventions/dtos_and_models.md).

### DTOs da Camada `app/` (`app/use_cases/init_project/models.py`)
```python
class InitProjectInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    package: str | None = None
    no_scaffold: bool = False
    path: Path | None = None

class InitProjectOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    target_dir: str
    package: str | None
    created: tuple[str, ...]
    updated: tuple[str, ...]
    skipped: tuple[str, ...]
```
*(Os nomes de campo `package`, `no_scaffold` e `path` mantêm simetria 1:1 com `params_to_cli_flags` -> `--package`, `--no-scaffold`, `--path`.)*

### DTOs e Operações do Domínio (`services/domain/scaffold/init_project/models.py`)
```python
class BundleFile(BaseModel):
    model_config = ConfigDict(frozen=True)

    relative_path: str  # ex.: "docs/sdd_references/sdd_agents.md" ou ".agents/skills/sdd-workflow/SKILL.md"
    content: bytes

class PlanInitInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    target_dir: Path
    package: str | None = None
    no_scaffold: bool = False

class InitPlanWarning(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: str
    message: str
    target: str | None = None

# Operações declarativas imutáveis (CreateDirOp, WriteFileOp, UpdateFileOp, CreateSymlinkOp)
# compostas em InitProjectPlan:
class InitProjectPlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    package: str | None
    operations: tuple[FsOperation, ...]
    created: tuple[str, ...]
    updated: tuple[str, ...]
    skipped: tuple[str, ...]
    warnings: tuple[InitPlanWarning, ...]
```

### Portas (`services/domain/scaffold/init_project/ports.py` e `app/commands/filesystem/ports.py`)
- **`ResourceBundlePort` (`typing.Protocol`, leitura pura):**
  - `load_bundle_files() -> tuple[BundleFile, ...]`: retorna todos os arquivos literais empacotados (documentação de `docs/sdd_references/` e as 12 skills em `.agents/skills/sdd-*/`).
  - `load_skill_names() -> tuple[str, ...]`: retorna os 12 nomes literais das skills do bundle (`sdd-*`).
  - `load_agents_template() -> str`: retorna o conteúdo enxuto inicial de `AGENTS.md`.
  - `load_agents_extension_block() -> str`: retorna o bloco delimitado `<!-- SDD-AGENTS-START -->` ... `<!-- SDD-AGENTS-END -->`.
  - `load_scaffold_templates() -> Mapping[str, str]`: retorna templates mínimos para `context.py`, `base.py` (com `BaseContainer`, `BaseOrchestrator` e `BaseUseCase`), `__init__.py` e `conftest.py`.
- **`ProjectInspectorPort` (`typing.Protocol`, leitura pura no domínio):**
  - Consultas de estado do projeto alvo: `exists`, `is_dir`, `is_file`, `is_symlink`, `read_symlink_target`, `list_dir`, `read_text`, `read_toml`.
- **`FileSystemWriterPort` (`typing.Protocol`, usada pelos `ReversibleCommand` em `app/commands/filesystem/`):**
  - Operações atômicas de mutação e reversão: `exists`, `mkdir`, `write_bytes`, `write_text`, `read_bytes`, `create_symlink`, `remove_file_or_symlink`, `remove_empty_dir`.

### Exceções
- **Exceções locais do domínio (`services/domain/scaffold/init_project/exceptions.py`, herdando da stdlib Python — sem importar `app/`):**
  - `InvalidPackageNameError(ValueError)`: nome de pacote não é identificador Python válido ou é keyword.
  - `PackageNameRequiredError(ValueError)`: `no_scaffold=False`, `package` omitido e inferência retornou 0 ou múltiplos candidatos; expõe `reason: str` e `candidates: tuple[str, ...]`.
  - `BundleCollisionError(FileExistsError)`: 1 ou mais arquivos literais do bundle já existem no destino; expõe `collisions: tuple[str, ...]`.
- **Expansão de `ErrorCode` (`src/py_sdd_toolkit/app/error_handling/codes.py`):**
  - `BUNDLE_COLLISION = "BUNDLE_COLLISION"` (mapeado via `BlockedActionError` -> `ResultStatus.BLOCKED`, exit code `1`).
  - `PACKAGE_NAME_REQUIRED = "PACKAGE_NAME_REQUIRED"` (mapeado via `BlockedActionError` -> `ResultStatus.BLOCKED`, exit code `1`).

### Contrato da CLI (`sdd init` e `sdd_agent init`)
- **Assinaturas:**
  ```bash
  sdd init [--package <nome>] [--no-scaffold] [--path <diretorio>] [--json]
  sdd_agent init [--input '<json>']
  sdd_agent schema init
  sdd_agent init --schema
  ```
- **Códigos de saída canônicos (`cli/models.py`):** `0` (`ok`), `1` (`blocked` — colisão literal, pacote não inferido ou argumento inválido), `2` (`corrupted`), `3` (`error` — falha inesperada de I/O após rollback).
- **Saída JSON canônica (`sdd_agent init` e `sdd init --json` — envelope ACI de 10 chaves já fornecido por `JsonResultFormatter`):**
  - Sucesso (`status: "ok"`, `exit_code: 0`):
    ```json
    {
      "schema_version": "1.0",
      "status": "ok",
      "exit_code": 0,
      "command": "init",
      "context": {"epic": null, "spec": null, "task": null},
      "state": {"spec": null, "task": null},
      "data": {
        "target_dir": "/caminho/projeto",
        "package": "meu_pacote",
        "created": ["AGENTS.md", "CLAUDE.md", "docs/sdd_references/sdd_agents.md"],
        "updated": [".gitignore"],
        "skipped": []
      },
      "warnings": [
        {
          "code": "CONFIGURE_SDD_COMMANDS",
          "message": "Revise SDD_TEST_CMD e SDD_CHECK_CMD em docs/sdd_references/sdd_agents.md.",
          "target": "docs/sdd_references/sdd_agents.md"
        }
      ],
      "error": null,
      "next_action": null
    }
    ```
  - Pacote não inferido (`status: "blocked"`, `exit_code: 1`, `error.code: "PACKAGE_NAME_REQUIRED"`):
    ```json
    {
      "schema_version": "1.0",
      "status": "blocked",
      "exit_code": 1,
      "command": "init",
      "context": {"epic": null, "spec": null, "task": null},
      "state": {"spec": null, "task": null},
      "data": null,
      "warnings": [],
      "error": {
        "code": "PACKAGE_NAME_REQUIRED",
        "message": "Não foi possível identificar um único pacote Python automaticamente.",
        "violations": [
          {
            "rule": "PACKAGE_NAME_REQUIRED",
            "target": "package",
            "detail": "Candidatos encontrados em src/: pkg_a, pkg_b. Informe --package <nome> ou --no-scaffold."
          }
        ],
        "log_path": null
      },
      "next_action": {
        "actor": "agent",
        "command": "sdd_agent init --input '{\"package\": \"<nome>\"}'",
        "skill": null
      }
    }
    ```
  - Colisão com arquivo literal do bundle (`status: "blocked"`, `exit_code: 1`, `error.code: "BUNDLE_COLLISION"`):
    ```json
    {
      "schema_version": "1.0",
      "status": "blocked",
      "exit_code": 1,
      "command": "init",
      "context": {"epic": null, "spec": null, "task": null},
      "state": {"spec": null, "task": null},
      "data": null,
      "warnings": [],
      "error": {
        "code": "BUNDLE_COLLISION",
        "message": "Conflito com arquivos literais do bundle.",
        "violations": [
          {
            "rule": "BUNDLE_COLLISION",
            "target": "docs/sdd_references/sdd_agents.md",
            "detail": "Arquivo literal do bundle já existe no destino."
          }
        ],
        "log_path": null
      },
      "next_action": null
    }
    ```

---

## 5. Integração de Interface

Não aplicável (`requires_ui_mock: false`).

---

## 6. Restrições Não-Funcionais

- **Segurança e integridade de arquivos do usuário:** nunca sobrescrever `AGENTS.md`, `CLAUDE.md`, `.gitignore`, skills próprias do usuário ou módulos Python já existentes em `src/`/`tests/`.
- **Atomicidade e Rollback via `BaseUseCase`:** nenhuma alteração parcial deve permanecer em disco após falha de pre-flight (colisão ou pacote não inferido) ou falha de I/O durante a execução dos `ReversibleCommand` (pilha LIFO revertendo criações e restaurando conteúdo original de arquivos atualizados).
- **Empacotamento portável:** toda leitura de ativos do bundle ocorre exclusivamente via `importlib.resources` (proibido usar caminhos relativos baseados em `__file__` ou depender da árvore do repositório Git), funcionando de forma idêntica em instalação editável e em wheel construído pelo `hatchling`.
- **Symlinks relativos:** todos os symlinks criados (`CLAUDE.md -> AGENTS.md`, `.claude/skills -> ../.agents/skills`, `.claude/skills/<skill> -> ../../.agents/skills/<skill>`) usam caminhos estritamente relativos.
- **Não-interatividade:** a CLI nunca invoca `input()` nem bloqueia aguardando entrada interativa de terminal.
- **Qualidade e arquitetura:** 100% compatível com `uv run pytest -q --tb=short --no-header`, `uv run ruff check . && uv run mypy .` (`strict = true`), fronteiras de `docs/references/architecture.md` e limites de granularidade de `docs/references/code_conventions/granularity.md`.
- **Consistência do bundle:** nenhum arquivo em `src/py_sdd_toolkit/resources/` pode referenciar `sdd-notes-reference`, `toolkit-create-command` ou caminhos antigos `docs/references/` (todos os ponteiros internos do bundle usam `docs/sdd_references/`).

---

## 7. Critérios de Aceite Macro

- [ ] `src/py_sdd_toolkit/resources/` contém as 12 skills SDD universais (incluindo `sdd-create-use-case`), toda a documentação prevista em `docs/sdd_references/` (`sdd_agents.md`, `architecture_standard/`, `code_conventions/`, `testing_standard.md` com teto 5–15, `architecture.md` e `testing.md`) e os templates de scaffold (com `BaseContainer`, `BaseOrchestrator` e `BaseUseCase`), sem ativos internos deste repo (`sdd-notes-reference`, `toolkit-create-command`) e sem referências residuais a `sdd-notes-reference` ou `docs/references/`.
- [ ] O build do pacote (`hatchling`) empacota todos os arquivos de `resources/` e o adapter em `services/integrations/resources/` os carrega exclusivamente via `importlib.resources`.
- [ ] `ErrorCode` expõe `BUNDLE_COLLISION` e `PACKAGE_NAME_REQUIRED`, com `docs/references/architecture.md` alinhado.
- [ ] `sdd init` e `sdd_agent init` em um projeto vazio criam `AGENTS.md`, symlink `CLAUDE.md -> AGENTS.md`, `.agents/skills/sdd-*` (12 skills), symlink `.claude/skills -> ../.agents/skills`, `docs/sdd_references/...`, `specs/.gitkeep`, entrada `.sdd/` no `.gitignore` e o esqueleto `src/<pacote>/` + `tests/` espelhado.
- [ ] Colisão com qualquer arquivo literal do bundle retorna `BLOCKED` (`BUNDLE_COLLISION`, exit code `1`) antes de qualquer escrita; erro simulado durante a escrita aciona rollback LIFO via `BaseUseCase`/`ReversibleCommand`, removendo tudo o que foi criado e restaurando intactos os arquivos pré-existentes.
- [ ] Arquivos ou skills próprias do usuário com prefixo `sdd` (ex.: `.agents/skills/sdd-minha-skill/` ou `docs/sdd_references/sdd_custom.md`) **não** causam colisão e são preservados intactos.
- [ ] Os 4 cenários de `AGENTS.md`/`CLAUDE.md` e os 2 cenários de `.claude/skills` funcionam de forma não-destrutiva e idempotente.
- [ ] Inferência automática de pacote (`pyproject.toml` / `src/`), `--package <nome>` e `--no-scaffold` funcionam conforme especificado; quando o nome do pacote não puder ser identificado automaticamente, nenhuma escrita ocorre no disco e ambos os modos retornam `BLOCKED` (`PACKAGE_NAME_REQUIRED`, exit code `1`) com candidatos em `error.violations` e `next_action` formatado para o modo ativo.
- [ ] `sdd init` exibe saída humana legível, `sdd init --json` e `sdd_agent init` emitem o envelope JSON ACI canônico de 10 chaves em `stdout`, e `sdd_agent schema init` / `sdd_agent init --schema` retornam o JSON Schema de `InitProjectInput`.
- [ ] Toda a implementação respeita as fronteiras de dependência de `docs/references/architecture.md`, passa em `uv run pytest -q --tb=short --no-header` e em `uv run ruff check . && uv run mypy .`.

---

## 8. Painel de Tasks

<!-- SDD-TASKS-START -->
<!-- SDD-TASKS-END -->

---

## 9. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-17` | Versão inicial da especificação (revisada e conciliada em `2026-12-23` com os contratos da Spec `00_01_contratos_cli` antes da aprovação/breakdown). |
| `1` | `2026-12-29` | Revisão pedida pela `00_04_refatoracao_application` (versões `1` a `6`): `app/` vira `application/`; `BaseContainer` e `BaseOrchestrator` dão lugar a `BaseComposer`; `ReversibleCommand` sai (usar `BaseCommand`); `self._run_command` e `self._warnings` viram `execution.run_command()` e `execution.add_warning()`; o caso de uso levanta o erro em vez de devolver resultado de erro; `cli/router/` e as factories saem, e o binding entra em `build_cli_runner()`. Na versão `2`, `ActionDescriptor` recebe a classe do composer em `composer`, e cada composer declara `use_case`; na `3`, o registro declara o tipo da entrada, `ActionDescriptor[<Input>](...)`; na `4`, de `2026-12-30`, chave que a entrada da ação não tem é recusada com `INVALID_ARGUMENT`, sem a ação declarar nada; na `5`, do mesmo dia, `stdin` fechado no `sdd_agent` vale como `{}`; na `6`, de `2026-12-31`, os quatro parâmetros de `BaseUseCase.__init__` são obrigatórios, e o composer passa todos, com `None` no que não tiver. Contratos na `SPEC.md` dela, seção 4. |
<!-- SDD-VERSIONS-END -->
