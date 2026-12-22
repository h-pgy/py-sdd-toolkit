---
approved: false
implemented: false
needs_review: true
spec_version: 1
base_commit: ""
---

# Especificação Macro: Inicialização de Projeto (`sdd init`) e Bundle de Resources

## 1. Objetivo e Escopo

### Objetivo
Entregar a primeira funcionalidade executável do `py-sdd-toolkit` (`sdd init` e `sdd_agent init`), inaugurando a arquitetura padrão do projeto (`main.py`, `cli/`, `app/`, `services/` e `resources/`). A funcionalidade empacota em `src/py_sdd_toolkit/resources/` todos os ativos **universais** do fluxo SDD e os materializa com segurança em qualquer projeto Python alvo, junto com o esqueleto inicial da arquitetura padrão (`src/<pacote>/` e `tests/` espelhado).

### O que Entra
1. **Bundle de ativos universais em `src/py_sdd_toolkit/resources/`** (arquivos soltos, versionados no Git, lidos via `importlib.resources` e incluídos no wheel pelo `hatchling`):
   - As 11 skills SDD gerais (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-review`, `sdd-refactor`, `sdd-architecture-check`), normalizadas para apontar para `docs/sdd_references/` e sem menções à skill temporária `sdd-notes-reference`.
   - Documentação universal destinada a `docs/sdd_references/`:
     - `sdd_agents.md` (regras do fluxo SDD, política Git, bloco `<!-- SDD-CONFIG-START -->` com `SDD_TEST_CMD`/`SDD_CHECK_CMD` e tabela de Progressive Disclosure).
     - `architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`) com referências internas normalizadas para `docs/sdd_references/`.
     - `code_conventions/` (`README.md`, `granularity.md`, `classes.md`, `functions_and_methods.md`, `dtos_and_models.md`, `exceptions.md`, `config_and_globals.md`, `task_isolation.md`) com referências internas normalizadas para `docs/sdd_references/`.
     - `testing_standard.md` (extraído apenas o núcleo universal de `docs/references/testing.md`, sem acoplamentos do `py-sdd-toolkit`).
     - Templates iniciais do projeto alvo: `architecture.md` (estendendo `architecture_standard/README.md`) e `testing.md` (estendendo `testing_standard.md`).
2. **Checagem Fail-Fast de colisão por lista explícita de arquivos literais do bundle + Rollback transacional**:
   - Validação pre-flight exclusivamente contra os caminhos literais dos arquivos do bundle no destino — nunca por prefixo `sdd-*` nem pela existência genérica da pasta pai.
   - Em caso de colisão ou falha de I/O durante a escrita, nenhuma alteração parcial permanece no disco (rollback integral do que foi criado/modificado na execução).
3. **Extensão não-destrutiva de arquivos do usuário**:
   - `AGENTS.md` e `CLAUDE.md` (criação, append idempotente com bloco delimitado ou symlinks relativos conforme o estado prévio do projeto).
   - `.agents/skills/` e `.claude/skills/` (symlink de diretório quando `.claude/skills` não existe; symlinks individuais apenas para as skills do bundle quando `.claude/skills/` já é diretório real).
   - `specs/.gitkeep` (criação idempotente) e `.gitignore` (append idempotente da entrada `.sdd/`).
4. **Esqueleto inicial da arquitetura padrão (`src/<pacote>/` e `tests/`)**:
   - Criação idempotente (sem sobrescrever arquivos existentes) de `src/<pacote>/app/`, `src/<pacote>/services/{domain,integrations,utils}/` e `tests/` espelhado.
   - Inferência automática de `<pacote>`, override via `--package <nome>` e desativação via `--no-scaffold`.
   - Quando não for possível identificar um `<pacote>` único automaticamente (ausente ou ambíguo), a CLI **não falha silenciosamente nem escreve nada no disco**: no modo humano (`sdd init`) solicita interativamente que o usuário digite o nome do pacote; no modo agente (`sdd_agent init`) retorna resposta JSON estruturada (`needs_input`) instruindo a IA a perguntar o nome ao usuário e reexecutar com `--package <nome>` (ou `--no-scaffold`).
5. **CLI dual e relatório estruturado**:
   - Entrypoints `sdd init` (saída humana legível) e `sdd_agent init` (JSON estruturado simples), reportando `created`, `skipped` e `warnings`.

### O que Fica Explicitamente Fora
- Ativos exclusivos do dogfooding deste repositório (`sdd-notes-reference/`, `AGENTS.md` atual, `docs/references/architecture.md` específico do toolkit e `specs/proj_bootstrap/`).
- Templates de artefatos SDD (`IDEACAO.md`, `MOCK.md`, `CODIGO_RELACIONADO.md`, `SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`) — previstos para specs futuras de `lifecycle` (`F07`/`F08`).
- Comando `sdd update` (atualização cirúrgica de skills — spec futura `F04`).
- Envelope JSON ACI completo de 8 chaves e máquina de estados completa (specs dedicadas).
- Remoção ou migração da skill temporária `sdd-notes-reference` deste repositório.

---

## 2. Código Existente Relacionado

Levantamento completo registrado em [CODIGO_RELACIONADO.md](file:///home/hpougy/projects/py-sdd-toolkit/specs/proj_bootstrap/02_init_projeto/CODIGO_RELACIONADO.md). Principais ponteiros existentes que esta spec considera:

- `pyproject.toml:1-3`, `pyproject.toml:31-32`: build via `hatchling` empacotando `src/py_sdd_toolkit` (garantirá inclusão dos arquivos em `src/py_sdd_toolkit/resources/` no wheel).
- `pyproject.toml:15-17`: Python `>=3.11` e apenas `pyyaml>=6.0` como dependência externa de runtime (stdlib fornece `importlib.resources`, `tomllib`, `argparse`, `dataclasses`, `json`, `pathlib`).
- `pyproject.toml:19-21`: entrypoints já declarados `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"` (módulo `main.py` ainda inexistente).
- `pyproject.toml:34-50`: configurações de `pytest`, `ruff` (100 chars, py311) e `mypy` (`strict = true`).
- `src/py_sdd_toolkit/__init__.py:1-5`: único arquivo Python atual em `src/` (`__version__`).
- `tests/conftest.py:1`: único arquivo em `tests/` (repositório em bootstrap/greenfield).
- `.agents/skills/sdd-*/SKILL.md` (11 skills) e `docs/references/{architecture_standard,code_conventions,testing.md}`: fontes de conteúdo existentes que precisam ter referências internas ajustadas para `docs/sdd_references/` e desacopladas de `sdd-notes-reference` / detalhes específicos do toolkit ao compor `src/py_sdd_toolkit/resources/`.

---

## 3. Arquitetura e Componentes

A solução inaugura e segue estritamente a arquitetura definida em [docs/references/architecture.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/architecture.md) e [docs/references/architecture_standard/README.md](file:///home/hpougy/projects/py-sdd-toolkit/docs/references/architecture_standard/README.md):

```text
src/py_sdd_toolkit/
├── __init__.py
├── main.py                                    # Entrypoints main() e main_agent()
├── resources/                                 # Bundle universal empacotado no wheel
│   ├── __init__.py
│   ├── docs/
│   │   └── sdd_references/
│   │       ├── sdd_agents.md
│   │       ├── architecture.md                # Template de especialização do projeto
│   │       ├── testing.md                     # Template de especialização do projeto
│   │       ├── testing_standard.md            # Padrão universal de testes
│   │       ├── architecture_standard/         # 4 arquivos .md
│   │       └── code_conventions/              # 8 arquivos .md
│   └── skills/                                # 11 diretórios sdd-*/SKILL.md
├── cli/                                       # Driving adapter (depende apenas de app/)
│   ├── __init__.py
│   ├── router.py                              # Parse de argumentos (argparse) e despacho
│   ├── formatter.py                           # Formatação humana (sdd) e JSON (sdd_agent)
│   └── commands/
│       ├── __init__.py
│       └── setup_cmds.py                      # Handler fino do comando `init`
├── app/                                       # Camada de aplicação (desacoplada de cli/)
│   ├── __init__.py
│   ├── context.py                             # SharedContext (config e adapters compartilhados)
│   ├── base.py                                # BaseContainer e BaseOrchestrator
│   └── use_cases/
│       ├── __init__.py
│       └── init_project/
│           ├── __init__.py                    # Fachada do caso de uso
│           ├── container.py                   # InitProjectContainer (DI)
│           └── orchestrator.py                # InitProjectOrchestrator
└── services/
    ├── domain/
    │   └── scaffold/
    │       ├── __init__.py                    # Fachada Nível 2
    │       └── init_project/                  # Ilha autocontida (sem imports de integrations/)
    │           ├── __init__.py                # Fachada Nível 1 (__all__)
    │           ├── exceptions.py              # Exceções de domínio
    │           ├── models.py                  # DTOs imutáveis de entrada/saída e bundle
    │           ├── ports.py                   # ResourceBundlePort e FileSystemPort
    │           └── service.py                 # InitProjectService (callable via __call__)
    └── integrations/
        ├── resources/                         # Adapter concreto usando importlib.resources
        └── filesystem/                        # Adapter concreto de disco/symlinks/tomllib
```

### Fluxo de Execução e Fronteiras de Dependência
1. **`main.py` -> `cli/`**: `main()` e `main_agent()` delegam ao `cli.router`, diferindo apenas no modo de interação/formatação (`human` vs. `agent_json`). `cli/` nunca importa `services/domain/` ou `services/integrations/`. Quando o orquestrador sinaliza que o nome do pacote não pôde ser inferido (`PACKAGE_NAME_REQUIRED`):
   - Em `sdd init` (modo humano interativo): exibe o motivo (e eventuais candidatos encontrados em `src/`) e solicita via prompt no terminal que o usuário digite o nome do pacote (revalidando se o nome for inválido) para então reexecutar o caso de uso com `package_name` preenchido. Em ambiente não-interativo (`not isatty`), orienta a passar `--package <nome>` ou `--no-scaffold` e encerra com exit code `1`.
   - Em `sdd_agent init` (modo agente): nunca abre prompt interativo; emite JSON estruturado (`status: "needs_input"`, `error.code: "PACKAGE_NAME_REQUIRED"`) instruindo explicitamente a IA a perguntar ao usuário o nome do pacote e reexecutar `sdd_agent init --package <nome>` (ou `--no-scaffold`).
2. **`cli/commands/setup_cmds.py` -> `app/use_cases/init_project/`**: constrói `SharedContext`, instancia `InitProjectContainer(context).build()` e invoca o `InitProjectOrchestrator` com o DTO de entrada.
3. **`app/base.py`**: `BaseOrchestrator` padroniza a assinatura `__call__` e a captura/mapeamento uniforme de exceções de domínio para um resultado estruturado (sem acoplamento à CLI e já estruturado para acoplar a máquina de estados em specs futuras).
4. **`services/domain/scaffold/init_project/service.py`**:
   - **Fase 1 — Pre-flight (Validação de entrada, inferência de pacote e colisões — Fail-Fast):**
     - Quando `no_scaffold=False`: valida `--package` (se informado) ou tenta inferir `<pacote>` via `pyproject.toml` (seção de pacotes ou nome do projeto normalizado para identificador Python) ou diretório único de pacote em `src/`. Se não conseguir identificar um pacote único (ausente ou múltiplos candidatos em `src/`), lança `PackageNameRequiredError` imediatamente **antes de qualquer escrita no disco**.
     - Carrega o manifesto literal do bundle via `ResourceBundlePort` e verifica todos os destinos literais no filesystem via `FileSystemPort` (`docs/sdd_references/<arquivo>`, `.agents/skills/<skill>/SKILL.md` e conflitos literais em `.claude/skills/<skill>`). Qualquer colisão aborta imediatamente com `BundleCollisionError` antes de qualquer escrita.
   - **Fase 2 — Execução com rastreamento transacional (Rollback):** toda criação (arquivo, diretório, symlink) e toda modificação de arquivo existente (`AGENTS.md`, `CLAUDE.md`, `.gitignore`) é registrada em uma pilha de reversão. Qualquer erro inesperado de I/O dispara rollback em ordem inversa (restaurando conteúdo original de arquivos modificados e removendo caminhos criados) antes de lançar `InitExecutionError`.
   - **Fase 3 — Regras de materialização e extensão não-destrutiva:**
     - Copia todos os arquivos literais do bundle para `docs/sdd_references/` e `.agents/skills/`.
     - Configura `.claude/skills`: se ausente, cria symlink relativo `.claude/skills -> ../.agents/skills`; se já for diretório real, preserva skills do usuário e cria symlinks individuais `.claude/skills/<skill> -> ../../.agents/skills/<skill>` apenas para as 11 skills do bundle.
     - Configura `AGENTS.md` / `CLAUDE.md` com bloco delimitado idempotente (`<!-- SDD-AGENTS-START -->` / `<!-- SDD-AGENTS-END -->`) referenciando `docs/sdd_references/sdd_agents.md`:
       - Nenhum existe: cria `AGENTS.md` enxuto + symlink `CLAUDE.md -> AGENTS.md`.
       - Apenas `AGENTS.md` existe: append idempotente no final + symlink `CLAUDE.md -> AGENTS.md`.
       - Apenas `CLAUDE.md` existe (arquivo real): cria `AGENTS.md` a partir do conteúdo de `CLAUDE.md` + bloco de referência, e faz append idempotente do bloco no final de `CLAUDE.md`.
       - Ambos existem como arquivos reais: append idempotente do bloco no final de ambos + emite `warning`.
     - Garante `specs/.gitkeep` (cria se ausente; `skipped` se existir) e entrada `.sdd/` no `.gitignore` via append idempotente.
   - **Fase 4 — Scaffold de arquitetura padrão (`src/<pacote>/` e `tests/`):**
     - Ignorado quando `no_scaffold=True`.
     - Utiliza o `<pacote>` validado/inferido na Fase 1 e cria de forma idempotente (nunca sobrescreve arquivos existentes, registrando-os em `skipped`):
       - `src/<pacote>/app/{__init__.py,context.py,base.py,use_cases/__init__.py}`
       - `src/<pacote>/services/{__init__.py,domain/__init__.py,integrations/__init__.py,utils/__init__.py}`
       - `tests/{conftest.py,app/__init__.py,services/{__init__.py,domain/__init__.py,integrations/__init__.py,utils/__init__.py}}`
   - **Fase 5 — Relatório:** retorna `InitProjectOutput` contendo `created`, `skipped` e `warnings` (incluindo lembrete para configurar `SDD_TEST_CMD`/`SDD_CHECK_CMD` em `docs/sdd_references/sdd_agents.md`).

---

## 4. Contratos e Modelo de Dados

Para manter o pacote leve (zero dependências extras além de `pyyaml>=6.0` e stdlib Python 3.11+ para execução rápida via `uvx`), os DTOs desta spec utilizam `@dataclass(frozen=True)` com coleções imutáveis (`tuple`) e validação fail-fast em `__post_init__`.

### DTOs de Domínio (`services/domain/scaffold/init_project/models.py`)
```python
@dataclass(frozen=True)
class BundleFile:
    relative_path: str  # ex.: "docs/sdd_references/sdd_agents.md" ou ".agents/skills/sdd-workflow/SKILL.md"
    content: bytes

@dataclass(frozen=True)
class InitProjectInput:
    target_dir: Path
    package_name: str | None = None
    no_scaffold: bool = False

@dataclass(frozen=True)
class InitProjectOutput:
    package_name: str | None
    created: tuple[str, ...]
    skipped: tuple[str, ...]
    warnings: tuple[str, ...]
```

### Portas (`services/domain/scaffold/init_project/ports.py`)
- `ResourceBundlePort` (`typing.Protocol`):
  - `load_bundle_files() -> tuple[BundleFile, ...]`: retorna todos os arquivos literais empacotados (documentação em `docs/sdd_references/` e skills em `.agents/skills/sdd-*/`).
  - `load_agents_stub() -> str`: retorna o conteúdo enxuto do `AGENTS.md` raiz e do bloco de extensão `<!-- SDD-AGENTS-START -->`.
  - `load_scaffold_templates() -> Mapping[str, str]`: retorna templates mínimos para `context.py`, `base.py` e `__init__.py` do esqueleto padrão.
- `FileSystemPort` (`typing.Protocol`):
  - Operações explícitas de consulta (`exists`, `is_dir`, `is_file`, `is_symlink`, `list_dir`), leitura (`read_text`, `read_bytes`), escrita (`mkdir`, `write_text`, `write_bytes`, `create_symlink`) e reversão (`remove_file_or_symlink`, `remove_empty_dir`).

### Exceções de Domínio (`services/domain/scaffold/init_project/exceptions.py`)
- `ScaffoldError(Exception)`: classe base das exceções do subdomínio.
- `BundleCollisionError(ScaffoldError)`: lançada no pre-flight quando um ou mais arquivos literais do bundle já existem no destino; expõe `collisions: tuple[str, ...]`.
- `PackageNameRequiredError(ScaffoldError)`: lançada no pre-flight quando `no_scaffold=False`, `package_name` não foi informado e não foi possível inferir um nome único de pacote; expõe `reason: str` e `candidates: tuple[str, ...]`.
- `InvalidPackageNameError(ScaffoldError)`: lançada quando o nome de pacote informado não é um identificador Python válido (`str.isidentifier()` / não-keyword).
- `InitExecutionError(ScaffoldError)`: lançada em falha de I/O durante a materialização, após tentativa de rollback, expondo `rolled_back: bool` e causa original.

### Contrato da CLI (`sdd init` e `sdd_agent init`)
- **Assinatura:**
  ```bash
  sdd init [--package <nome>] [--no-scaffold] [--path <diretorio>]
  sdd_agent init [--package <nome>] [--no-scaffold] [--path <diretorio>]
  ```
- **Códigos de saída:** `0` em sucesso; `1` em colisão de bundle, erro de validação ou erro de execução.
- **Saída `sdd_agent init` (JSON no `stdout`):**
  ```json
  {
    "status": "ok",
    "command": "init",
    "data": {
      "package_name": "meu_pacote",
      "created": ["AGENTS.md", "CLAUDE.md", "docs/sdd_references/sdd_agents.md"],
      "skipped": [],
      "warnings": ["Revise SDD_TEST_CMD e SDD_CHECK_CMD em docs/sdd_references/sdd_agents.md."]
    },
    "error": null
  }
  ```
  Quando o nome do pacote não puder ser identificado automaticamente:
  ```json
  {
    "status": "needs_input",
    "command": "init",
    "data": null,
    "error": {
      "code": "PACKAGE_NAME_REQUIRED",
      "message": "Não foi possível identificar o nome do projeto/pacote automaticamente. Pergunte ao usuário o nome do pacote Python e reexecute `sdd_agent init --package <nome>` (ou `--no-scaffold` para pular o esqueleto de código).",
      "candidates": []
    }
  }
  ```
  Em caso de erro (ex.: colisão):
  ```json
  {
    "status": "error",
    "command": "init",
    "data": null,
    "error": {
      "code": "BUNDLE_COLLISION",
      "message": "Conflito com arquivos literais do bundle.",
      "collisions": ["docs/sdd_references/sdd_agents.md"]
    }
  }
  ```

---

## 5. Integração de Interface

Não aplicável (`requires_ui_mock: false`).

---

## 6. Restrições Não-Funcionais

- **Segurança e integridade de arquivos do usuário:** nunca sobrescrever `AGENTS.md`, `CLAUDE.md`, `.gitignore`, skills próprias do usuário ou módulos Python já existentes em `src/`/`tests/`.
- **Atomicidade e Rollback:** nenhuma alteração parcial deve permanecer em disco após falha de colisão (pre-flight) ou erro de I/O no meio da execução.
- **Empacotamento portável:** toda leitura de ativos do bundle ocorre exclusivamente via `importlib.resources` (proibido usar caminhos relativos baseados em `__file__` ou depender da árvore do repositório Git), funcionando de forma idêntica em instalação editável e em wheel construído pelo `hatchling`.
- **Symlinks relativos:** todos os symlinks criados (`CLAUDE.md -> AGENTS.md`, `.claude/skills -> ../.agents/skills`, `.claude/skills/<skill> -> ../../.agents/skills/<skill>`) devem usar caminhos estritamente relativos.
- **Tipagem e qualidade:** 100% compatível com `uv run ruff check .`, `uv run mypy .` (`strict = true`) e `uv run pytest -q --tb=short --no-header`.
- **Consistência do bundle:** nenhum arquivo em `src/py_sdd_toolkit/resources/` pode referenciar `sdd-notes-reference` ou caminhos antigos `docs/references/` (todos os ponteiros internos do bundle devem usar `docs/sdd_references/`).

---

## 7. Critérios de Aceite Macro

- [ ] `src/py_sdd_toolkit/resources/` contém as 11 skills SDD universais e todos os arquivos previstos de `docs/sdd_references/` (incluindo `sdd_agents.md`, `architecture_standard/`, `code_conventions/`, `testing_standard.md`, `architecture.md` e `testing.md`), sem arquivos específicos do dogfooding deste repo e sem referências residuais a `sdd-notes-reference` ou `docs/references/`.
- [ ] O build do pacote (`hatchling`) empacota todos os arquivos de `resources/` e o adapter de leitura os carrega via `importlib.resources`.
- [ ] `sdd init` em um projeto vazio cria `AGENTS.md`, symlink `CLAUDE.md -> AGENTS.md`, `.agents/skills/sdd-*`, symlink `.claude/skills -> ../.agents/skills`, `docs/sdd_references/...`, `specs/.gitkeep`, entrada `.sdd/` no `.gitignore` e o esqueleto `src/<pacote>/` + `tests/` espelhado.
- [ ] Colisão com qualquer arquivo literal do bundle dispara fail-fast antes de qualquer escrita; erro simulado durante escrita dispara rollback completo preservando intactos os arquivos pré-existentes.
- [ ] Arquivos ou skills próprias do usuário com prefixo `sdd` (ex.: `.agents/skills/sdd-minha-skill/` ou `docs/sdd_references/sdd_custom.md`) **não** causam erro e são preservados intactos.
- [ ] Os 4 cenários de `AGENTS.md`/`CLAUDE.md` (nenhum, só `AGENTS.md`, só `CLAUDE.md` real, ambos reais) e os 2 cenários de `.claude/skills` (ausente vs. diretório real com skills próprias) funcionam de forma não-destrutiva e idempotente.
- [ ] Inferência automática de pacote (`pyproject.toml` / `src/`), `--package <nome>` e `--no-scaffold` funcionam conforme especificado; quando o nome do pacote não puder ser identificado automaticamente, nenhuma escrita ocorre no disco, `sdd init` solicita interativamente o nome ao usuário e completa a inicialização, e `sdd_agent init` retorna JSON `status: "needs_input"` (`code: "PACKAGE_NAME_REQUIRED"`) instruindo a IA a perguntar ao usuário.
- [ ] `sdd init` exibe relatório humano legível (`created`, `skipped`, `warnings`) e `sdd_agent init` emite JSON válido e estruturado no `stdout` com exit code determinístico.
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
| `1` | `2026-12-17` | Versão inicial da especificação. |
<!-- SDD-VERSIONS-END -->
