---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on:
  - 00_02_01_migracao_numeracao_specs
allowed_wiring_files:
  - docs/references/architecture_standard/README.md
  - docs/references/architecture_standard/app_layer.md
  - docs/references/architecture_standard/services_modules.md
  - docs/references/architecture_standard/checklist.md
allowed_existing_files: []
fast_track: false
---

# Task 02: Padrão Arquitetural Universal Calibrado (`guidelines/py_sdd_toolkit/architecture_standard/`)

## 1. Objetivo
Migrar e calibrar os 4 documentos do padrão arquitetural universal de `docs/references/architecture_standard/` para `guidelines/py_sdd_toolkit/architecture_standard/`, aplicando integralmente as Seções 4.1, 4.2, 4.3 e 4.7 da `SPEC.md`: nova topologia `application/` + `domain/` + `integrations/` + `utils/`, substituição de `BaseContainer`/`BaseOrchestrator` por `BaseComposer` + `BaseUseCase` *stateless*, `client.py`, fachada em 1 nível, separação conceitual `dtos.py`/`models.py`/`protocols.py`/`constants.py`/`exceptions.py`, regra de extensão obrigatória por projeto e nova Seção 7 (*Simplicidade e Anti-Overengineering*) no `checklist.md`.

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` migrada **e** branch renomeada pelo humano para `00_proj_bootstrap`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/architecture_standard/README.md:3,7,11-91` — documento raiz do padrão arquitetural universal.
- `docs/references/architecture_standard/app_layer.md:1-35` — subguia da camada de aplicação (a migrar e renomear para `application_layer.md`).
- `docs/references/architecture_standard/services_modules.md:1-35` — subguia das camadas de domínio/integrações/utilitários (a migrar e renomear para `modules_and_layers.md`).
- `docs/references/architecture_standard/checklist.md:9-53` — checklist objetivo de auditoria (Seções 1–6 a atualizar + Seção 7 nova).

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/
└── py_sdd_toolkit/
    └── architecture_standard/
        ├── README.md              # [C] Topologia canônica, matriz de dependências,
        │                          #     regra de extensão obrigatória e índice
        ├── application_layer.md   # [C] Substitui app_layer.md: SharedContext,
        │                          #     BaseComposer, BaseUseCase stateless e fronts
        ├── modules_and_layers.md  # [C] Substitui services_modules.md: domain/,
        │                          #     integrations/ (client.py), utils/ e papéis
        └── checklist.md           # [C] Seções 1–6 calibradas + nova Seção 7
                                   #     (Simplicidade e Anti-Overengineering)
```

Os 4 arquivos legados em `docs/references/architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`) devem ser removidos após a criação dos equivalentes em `guidelines/py_sdd_toolkit/architecture_standard/` (mantendo `docs/references/code_conventions/`, `testing.md` e `architecture.md` para as Tasks 03–05). Todo o conteúdo criado deve ser **100% universal e agnóstico de domínio**, sem mencionar contratos internos do `py-sdd-toolkit`.

## 5. Contratos e Snippets de Referência

### Matriz de Dependências (`guidelines/py_sdd_toolkit/architecture_standard/README.md`)
```markdown
| Camada | Pode Importar | Proibido Importar |
|---|---|---|
| `<interface>/` | `application/`, `utils/`, stdlib e bibliotecas da interface | `domain/`, `integrations/` |
| `application/` | `domain/`, `integrations/`, `utils/` | `<interface>/` |
| `domain/<grupo>/<operacao>/` | `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros | Outros serviços/operações de `domain/`, `integrations/`, `application/`, `<interface>/` |
| `integrations/` | `utils/`, bibliotecas externas | `domain/`, `application/`, `<interface>/` |
| `utils/` | stdlib, bibliotecas técnicas básicas | `integrations/`, `domain/`, `application/`, `<interface>/` |
```

### Anatomia da Camada `application/` (`application_layer.md`)
```text
application/
├── context.py                     # SharedContext (config tipada + recursos compartilhados)
├── base.py                        # (ou base/) BaseComposer e BaseUseCase (stateless)
└── use_cases/
    └── <caso_de_uso>/
        ├── __init__.py            # Fachada pública da unidade (__all__)
        ├── dtos.py                # Input e Output do caso de uso (opcional se reutilizar)
        ├── composer.py            # BaseComposer -> build() -> BaseUseCase
        └── use_case.py            # BaseUseCase (estado transitório apenas dentro de run())
```

### Papéis Canônicos Opcionais (`modules_and_layers.md`)
- `dtos.py`: envelopes de fronteira (`<Operacao>Input`, `<Operacao>Output`, `BaseModel(frozen=True)`).
- `models.py`: entidades e *value objects* (`domain/<grupo>/models.py` permitido para dados compartilhados).
- `protocols.py`: contratos de comportamento (`typing.Protocol`) para fronteiras de I/O no `domain/`.
- `constants.py`: enums (`Enum`/`StrEnum`) e constantes imutáveis (`Final`, `tuple`, `frozenset`, `MappingProxyType`).
- `exceptions.py`: exceções locais herdando da stdlib (`domain/` e `integrations/`) ou da hierarquia de `application/`.
- Fachada em **1 nível apenas** (`__init__.py` + `__all__` na própria unidade; pacotes agrupadores vazios por padrão; sem instâncias `snake_case`, sem `import *`, sem I/O no import).
- `integrations/<recurso>/client.py`: sem `composer.py` próprio nem `protocols.py` interno; dispensa DTO wrapper de 1 campo para métodos triviais.
- `utils/`: função ou classe com `__call__`; dispensa `dtos.py`, `protocols.py` e fachada dupla.

### Seção 7 do `checklist.md` (Simplicidade e Anti-Overengineering)
```markdown
## 7. Simplicidade e Anti-Overengineering
- [ ] Nenhuma classe com `__call__` sem estado/DI encapsula apenas lógica curta (~10–15 linhas) que deveria ser função nomeada.
- [ ] Nenhum wrapper sem comportamento próprio embrulha tipos nativos da stdlib (`list`, `dict`, `TextIO`, `Path`).
- [ ] Nenhum `Protocol`, `Factory` ou `Null Object` existe com implementação única fora de fronteira de I/O testável.
- [ ] Nenhuma responsabilidade coesa foi fragmentada em micro-arquivos (~10–15 linhas) por simetria nem em micro-métodos `_build_*` triviais de 1–2 linhas.
- [ ] `utils/` não carrega DTOs ou protocolos cerimoniais desnecessários.
```

## 6. Critérios Objetivos de Conclusão
1. Os 4 arquivos existem em `guidelines/py_sdd_toolkit/architecture_standard/` (`README.md`, `application_layer.md`, `modules_and_layers.md`, `checklist.md`) e o diretório `docs/references/architecture_standard/` foi removido.
2. `README.md` define a árvore `guidelines/{project,py_sdd_toolkit}/`, a topologia `application/`/`domain/`/`integrations/`/`utils/`, a matriz de dependências, a regra de extensão obrigatória para `guidelines/project/architecture.md` e `guidelines/project/testing.md`, e links relativos válidos para `application_layer.md`, `modules_and_layers.md`, `checklist.md`, `../code_conventions/README.md` e `../testing_standard.md`.
3. `application_layer.md` elimina `BaseContainer`/`BaseOrchestrator`/`orchestrator.py` e define `SharedContext`, `BaseComposer` (`composer.py`), `BaseUseCase` *stateless* (`use_case.py`), fronteira de exceções e múltiplos fronts.
4. `modules_and_layers.md` documenta os 5 arquivos canônicos opcionais, fachada em 1 nível, rigor graduado entre `domain/`, `integrations/` (`client.py`) e `utils/`, e compartilhamento controlado em `domain/<grupo>/{models,constants}.py`.
5. `checklist.md` atualiza as Seções 1–6 (incluindo verificação obrigatória de extensão de `guidelines/project/architecture.md` e `guidelines/project/testing.md`) e adiciona a Seção 7 (*Simplicidade e Anti-Overengineering*).
6. Zero ocorrências de `docs/references/`, `app_layer.md`, `services_modules.md`, `BaseContainer`, `BaseOrchestrator`, `ports.py` ou contratos específicos do `py-sdd-toolkit` dentro de `guidelines/py_sdd_toolkit/architecture_standard/`.
7. Zero alterações em `src/`, `tests/` e `pyproject.toml`; `SDD_TEST_CMD` e `SDD_CHECK_CMD` seguem 100% verdes.
