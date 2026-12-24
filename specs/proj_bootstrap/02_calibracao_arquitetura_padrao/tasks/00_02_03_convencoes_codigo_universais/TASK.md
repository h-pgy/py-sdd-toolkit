---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on:
  - 00_02_01_migracao_numeracao_specs
  - 00_02_02_padrao_arquitetural_universal
allowed_wiring_files:
  - docs/references/code_conventions/README.md
  - docs/references/code_conventions/granularity.md
  - docs/references/code_conventions/classes.md
  - docs/references/code_conventions/functions_and_methods.md
  - docs/references/code_conventions/dtos_and_models.md
  - docs/references/code_conventions/config_and_globals.md
  - docs/references/code_conventions/exceptions.md
  - docs/references/code_conventions/task_isolation.md
allowed_existing_files: []
fast_track: false
---

# Task 03: Convenções de Código Universais e Anti-Overengineering (`guidelines/py_sdd_toolkit/code_conventions/`)

## 1. Objetivo
Migrar e calibrar os 8 arquivos de convenções de código de `docs/references/code_conventions/` para `guidelines/py_sdd_toolkit/code_conventions/`, aplicando integralmente a Seção 4.4 da `SPEC.md`: SRP + OCP como critério primário de granularidade, proibições explícitas anti-overengineering, função nomeada vs. `__call__`, separação `protocols.py`/`dtos.py`/`models.py`, liberação de `constants.py` imutáveis, alinhamento a `BaseUseCase`/`BaseComposer` e `# sdd-task:` empilhado exclusivamente no topo do arquivo.

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` e branch `00_proj_bootstrap`).
- `00_02_02_padrao_arquitetural_universal` (arquivos-alvo de `guidelines/py_sdd_toolkit/architecture_standard/` já criados para links cruzados válidos).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/code_conventions/README.md:3,7-15` — índice *Progressive Disclosure*.
- `docs/references/code_conventions/granularity.md:5-7` — limites literais antigos ("1 classe", "4 a 5 definições").
- `docs/references/code_conventions/classes.md:5-9` — design de classes citando `BaseOrchestrator`/`BaseContainer`.
- `docs/references/code_conventions/functions_and_methods.md:5-9` — uso de `__call__` e métodos privados.
- `docs/references/code_conventions/dtos_and_models.md:1-8` — mistura anterior de DTOs/modelos e exigência uniforme.
- `docs/references/code_conventions/config_and_globals.md:5-8` — `pydantic-settings`, `services/domain/` e estado global.
- `docs/references/code_conventions/exceptions.md:5-7` — exceções locais e referência a `BaseOrchestrator`/`app_layer.md`.
- `docs/references/code_conventions/task_isolation.md:5-17` — isolamento por task e `# sdd-task:` por `class`/`def`.

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/
└── py_sdd_toolkit/
    └── code_conventions/
        ├── README.md                 # [C] Índice Progressive Disclosure apontando para
        │                             #     guidelines/py_sdd_toolkit/ (dtos/models/protocols/constants)
        ├── granularity.md            # [C] SRP + OCP primário; alertas > ~250 linhas e
        │                             #     micro-arquivos ~10–15 linhas (sem proibir canônicos)
        ├── classes.md                # [C] BaseUseCase/BaseComposer + bloco explícito de
        │                             #     4 Proibições Anti-Overengineering
        ├── functions_and_methods.md  # [C] __call__ como roteiro semântico + regra de
        │                             #     função nomeada para operações curtas sem DI
        ├── dtos_and_models.md        # [C] Distinção protocols.py vs dtos.py vs models.py,
        │                             #     domain/<grupo>/models.py e dispensa em utils/
        ├── config_and_globals.md     # [C] pydantic-settings ou BaseModel(frozen=True) via
        │                             #     SharedContext + liberação explícita de constants.py
        ├── exceptions.md             # [C] BaseUseCase, application_layer.md e exceptions.py opcional
        └── task_isolation.md         # [C] # sdd-task: empilhado no topo do arquivo + escopo
                                      #     explícito (allowed_wiring_files/allowed_existing_files)
```

Os 8 arquivos legados em `docs/references/code_conventions/` devem ser removidos após a criação dos equivalentes em `guidelines/py_sdd_toolkit/code_conventions/`. Todos os 8 arquivos devem permanecer 100% agnósticos de domínio/projeto.

## 5. Contratos e Snippets de Referência

### Proibições Anti-Overengineering (`classes.md`)
1. Proibido criar classe com `__call__` sem estado/DI apenas para encapsular lógica curta (~10–15 linhas) → usar função nomeada.
2. Proibido criar wrappers sem comportamento próprio sobre tipos da stdlib (`list`, `dict`, `TextIO`, `Path`).
3. Proibido criar `Protocol`, `Factory` ou `Null Object` com implementação única fora de fronteira de I/O testável.
4. Proibido fragmentar uma mesma responsabilidade em micro-arquivos por simetria ou criar micro-métodos `_build_*` triviais de 1–2 linhas para cada atributo do `__init__`.

### Cabeçalho de Rastreabilidade (`task_isolation.md`)
```python
# sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md
# sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT2>_<outra_task>/TASK.md
```
- Empilhado **exclusivamente no topo do arquivo** (1 linha por task contribuinte), eliminando marcadores `# sdd-task:` acima de cada `class`/`def`.
- Preserva a separação entre `allowed_wiring_files` (atualizando exemplos para `application/context.py`, `composer.py`, `guidelines/project/architecture.md`) e `allowed_existing_files` (alterações fora do wiring exigindo justificativa e aprovação humana explícita) + *fail-safe* de nunca editar arquivos fora do escopo silenciosamente.

### Critério de Granularidade (`granularity.md`)
- Critério primário: **SRP + OCP** (1 responsabilidade coesa e 1 razão para mudar por arquivo).
- Sinais de alerta (não limites literais rígidos): > ~250 linhas sugere revisão de responsabilidades misturadas; micro-arquivos de ~10–15 linhas fragmentando detalhes internos de uma mesma responsabilidade indicam sobre-fragmentação — explicitando que arquivos canônicos curtos de papel distinto (`exceptions.py`, `constants.py`, `protocols.py`, `dtos.py`) são perfeitamente válidos quando o conceito existir.

## 6. Critérios Objetivos de Conclusão
1. Os 8 arquivos calibrados existem em `guidelines/py_sdd_toolkit/code_conventions/` e o diretório `docs/references/code_conventions/` foi removido.
2. Todos os links internos apontam para `guidelines/py_sdd_toolkit/` (ex.: `../architecture_standard/README.md`, `../architecture_standard/application_layer.md`) sem links quebrados.
3. Todas as regras da Seção 4.4 da `SPEC.md` estão refletidas com clareza e sem contradição: SRP+OCP, 4 Proibições Anti-Overengineering, `__call__` vs. função nomeada, `protocols.py`/`dtos.py`/`models.py`, `constants.py` imutáveis liberados (estado global mutável vedado), `BaseUseCase`/`BaseComposer`, `# sdd-task:` empilhado no topo do arquivo e escopo explícito.
4. Zero ocorrências de `docs/references/`, `app_layer.md`, `services_modules.md`, `BaseOrchestrator`, `BaseContainer`, `ports.py`, `services/domain/`, "1 classe por arquivo" ou "4 a 5 DTOs" em `guidelines/py_sdd_toolkit/code_conventions/`.
5. Zero alterações em `src/`, `tests/` e `pyproject.toml`; `SDD_TEST_CMD` e `SDD_CHECK_CMD` permanecem 100% verdes.
