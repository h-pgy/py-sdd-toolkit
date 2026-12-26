---
approved: true
implemented: false
needs_review: false
spec_version: 2
base_commit: "d6e4672132d8ec8722a2ea914001d84f0409e7e2c80d38fb52105fdb3b556ae0"
---

# Especificação: Calibração da Arquitetura Padrão e Regras Anti-Overengineering

> [!IMPORTANT]
> **RESTRIÇÃO ABSOLUTA DE ESCOPO — ZERO ALTERAÇÕES EM CÓDIGO:**
> Esta especificação altera **exclusivamente documentação/diretrizes, skills e estrutura de pastas/artefatos em `specs/`** (`guidelines/`, `AGENTS.md`, `.agents/skills/` e `specs/`). **NÃO é para criar, editar, renomear, mover ou refatorar NENHUM arquivo de código ou teste** (`src/`, `tests/`, `pyproject.toml` ou qualquer arquivo `.py`). Toda adequação do código Python do `py-sdd-toolkit` (inclusive atualização dos comentários `# sdd-task:` em `src/`) ocorrerá em uma spec dedicada posterior.
> A renomeação da branch Git (`git branch -m proj_bootstrap 00_proj_bootstrap`) é **ação exclusivamente humana** (a IA nunca executa comandos Git de escrita).

## 1. Objetivo e Escopo

### Problema
O padrão arquitetural e as skills SDD atuais do repositório (`docs/references/` e `.agents/skills/sdd-*`) protegem bem contra *God Classes* e acoplamento entre camadas, mas carregam dois vícios antes da distribuição pelo `sdd init` (`00_03_init_projeto`):
1. **Rigidez cerimonial e overengineering estrutural:** nomes ambíguos (`app/`, `BaseContainer`/`container.py`, `ports.py`), nível intermediário `services/`, camada redundante `BaseOrchestrator`, mistura conceitual entre `Protocol`, `DTO`, `Model` e `Constants`, limites literais por arquivo ("1 classe por arquivo", "4 a 5 DTOs"), operações simples forçadas em classes com `__call__`, exigência de DTOs/`Protocol` em `utils/`, `# sdd-task:` repetido em cada `class`/`def`, meta "alvo ~5 testes" induzindo testes inchados e ausência de critérios arquiteturais objetivos para fatiamento de specs e tasks.
2. **Mistura entre ativos do toolkit e do projeto + acoplamentos do bootstrap:** `docs/references/` mistura arquivos gerenciados pelo toolkit com arquivos autorais do projeto (além de ocupar a pasta `docs/`, reservada a documentação de produto/usuário), `testing.md` mistura padrão universal com contratos locais do toolkit (ACI/exit codes/`uv run`), 5 skills universais citam `sdd-notes-reference` e skills de etapa usam redação presa à Fase 0 do bootstrap.

### O que Entra
- Substituição completa de `docs/references/` (e remoção do diretório `docs/` vazio) pela estrutura canônica **`guidelines/`** com separação explícita entre o que pertence ao projeto e o que pertence ao toolkit:
  - **`guidelines/project/`** — especializações autorais do projeto (nunca sobrescritas pelo toolkit): `architecture.md`, `testing.md` (opcional) e `design_system.md` (opcional, quando houver UI);
  - **`guidelines/py_sdd_toolkit/`** — padrões 100% universais gerenciados pelo toolkit: `architecture_standard/` (4 arquivos, com renomeações `app_layer.md` → `application_layer.md` e `services_modules.md` → `modules_and_layers.md`), `code_conventions/` (8 arquivos) e `testing_standard.md` (novo).
- Separação do guia de testes em dois documentos: criação do padrão universal agnóstico `guidelines/py_sdd_toolkit/testing_standard.md` e enxugamento de `guidelines/project/testing.md` como especialização local do repositório.
- Formalização da hierarquia SDD ↔ arquitetura (Regra da Âncora Arquitetural Única por Spec, Regra da Unidade Arquitetural Natural Única por Task, Mapa Arquitetural e DI na `TASK.md`) e da numeração hierárquica `<EE>_<SS>_<TT>`, **incluindo a migração retroativa das pastas em `specs/` do épico atual com prefixo `00`** (`specs/proj_bootstrap/` → `specs/00_proj_bootstrap/`, specs `00_01_*`..`00_04_*` e tasks `00_01_01_*`..`00_01_20_*` + novas tasks `00_02_<TT>_*`), executada como **Task 01 bloqueante** seguida imediatamente do checkpoint humano obrigatório `git branch -m proj_bootstrap 00_proj_bootstrap` antes das demais tasks.
- Alinhamento e desacoplamento das 12 skills universais em `.agents/skills/sdd-*` (mantendo nesta primeira etapa a referência a `bootstrap-notes-reference` exclusivamente em `sdd-ideation/SKILL.md`, removendo-a de todas as demais skills, e removendo de `sdd-code-discovery/SKILL.md` a imposição de formato de nomeação de pastas no template), renomeação de `.agents/skills/sdd-notes-reference/` → `.agents/skills/bootstrap-notes-reference/` (perdendo o prefixo `sdd-` por não compor o bundle exportável) e atualização completa de `AGENTS.md` (estrutura de pastas/branch `specs/`, ponteiros `guidelines/`, descrição das camadas na tabela e `bootstrap-notes-reference`, preservando os symlinks `CLAUDE.md` e `.claude/skills`).
- Calibração completa da especialização arquitetural local **`guidelines/project/architecture.md`** (migrada de `docs/references/architecture.md`) e da skill interna **`.agents/skills/toolkit-create-command/SKILL.md`** para refletir a nova topologia alvo do `py-sdd-toolkit` (`application/`, `domain/`, `integrations/`, `utils/`, `dtos.py`, `composer.py`, `BaseComposer`/`BaseUseCase` *stateless* sem `BaseContainer`/`BaseOrchestrator`, `StateValidatorProtocol` e `allowed_wiring_files` atualizados), servindo como referência-alvo consistente para a futura spec de refatoração de `src/` e `tests/`.

### O que Fica Explicitamente Fora
- **Qualquer alteração de código-fonte ou teste:** proibido tocar em qualquer arquivo em `src/py_sdd_toolkit/`, `tests/`, `pyproject.toml` ou criar/editar arquivos `.py` (a refatoração do código Python do toolkit e a migração dos marcadores `# sdd-task:` em `src/` serão executadas em spec dedicada imediatamente após esta, usando `guidelines/project/architecture.md` já calibrado como alvo).
- Execução automatizada de `git branch -m` (ou qualquer escrita Git) pela IA — a troca de nome da branch `proj_bootstrap` → `00_proj_bootstrap` é executada exclusivamente pelo humano.
- Alterações no conteúdo das 20 notas históricas dentro de `bootstrap-notes-reference/references/`.
- Empacotamento de `src/py_sdd_toolkit/resources/` e implementação do comando `sdd init` (escopo de `00_03_init_projeto`).

---

## 2. Código Existente Relacionado

O levantamento completo dos ativos existentes está em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Principais ponteiros existentes que esta especificação consolida e transforma:
- Raiz e skill interna do toolkit: `AGENTS.md:16,21-30` (espelhado via symlink `CLAUDE.md -> AGENTS.md`) e `.agents/skills/toolkit-create-command/SKILL.md:1-92`.
- Padrão arquitetural atual: `docs/references/architecture_standard/README.md:3-91`, `app_layer.md:1-35`, `services_modules.md:1-35`, `checklist.md:9-53` e especialização local `docs/references/architecture.md:1-71`.
- Convenções de código atuais: `docs/references/code_conventions/README.md:3-15`, `granularity.md:5-7`, `classes.md:5-9`, `functions_and_methods.md:5-9`, `dtos_and_models.md:1-8`, `config_and_globals.md:5-8`, `exceptions.md:5-7` e `task_isolation.md:5-17`.
- Convenções de testes atuais: `docs/references/testing.md:1-64`.
- Skills em `.agents/skills/` (espelhadas via symlink `.claude/skills -> ../.agents/skills`): 12 skills universais (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-create-use-case`, `sdd-tdd`, `sdd-implementation`, `sdd-architecture-check`, `sdd-review`, `sdd-refactor`) e a skill temporária interna `sdd-notes-reference/SKILL.md:2,12,16`.
- Estrutura atual de especificações: `specs/proj_bootstrap/` contendo `01_contratos_cli/` (20 pastas de tasks `01_*`..`20_*`), `02_calibracao_arquitetura_padrao/`, `03_init_projeto/` e `04_autodocumentacao_readme_dominio/`.

---

## 3. Arquitetura e Componentes

- **Tipo de Âncora Arquitetural:** **Transversal (Governança, Padrão Arquitetural, Convenções e Skills SDD)** — atua exclusivamente sobre `guidelines/`, `AGENTS.md`, `.agents/skills/` e estrutura de `specs/` (zero alterações em `src/`, `tests/` ou `pyproject.toml`).

### Mapa de Ativos Impactados por Bloco
1. **Padrão Arquitetural Universal (`guidelines/py_sdd_toolkit/architecture_standard/` — 4 arquivos):**
   - `README.md` (reescrito para a nova topologia, agnóstico de domínio);
   - `application_layer.md` (renomeado de `app_layer.md`);
   - `modules_and_layers.md` (renomeado de `services_modules.md`);
   - `checklist.md` (seções 1–6 atualizadas + nova Seção 7 *Simplicidade e Anti-Overengineering*).
2. **Convenções de Código Universais (`guidelines/py_sdd_toolkit/code_conventions/` — 8 arquivos):**
   - `README.md`, `granularity.md`, `classes.md`, `functions_and_methods.md`, `dtos_and_models.md`, `config_and_globals.md`, `exceptions.md`, `task_isolation.md`.
3. **Padrão Universal de Testes (`guidelines/py_sdd_toolkit/testing_standard.md` — 1 arquivo novo):**
   - Guia universal agnóstico de domínio, exportável para projetos usuários.
4. **Diretrizes do Projeto (`guidelines/project/` — 2 arquivos) + Raiz e Skills Internas (3 ativos):**
   - `guidelines/project/architecture.md` (movido de `docs/references/architecture.md` e **calibrado para a arquitetura-alvo do `py-sdd-toolkit`** alinhada a `../py_sdd_toolkit/architecture_standard/README.md`, sem conflito com as novas fronteiras e contratos);
   - `guidelines/project/testing.md` (enxugado a partir de `docs/references/testing.md` como especialização local do `py-sdd-toolkit` estendendo `../py_sdd_toolkit/testing_standard.md`);
   - `AGENTS.md` (atualização da seção 2 para `specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/` e branch `<EE>_<epico>`, ponteiros `docs/references/` → `guidelines/project/` e `guidelines/py_sdd_toolkit/`, atualização da descrição de `architecture.md` de `app/`/`services/` para `application/`/`domain/`/`integrations/`/`utils/`, inclusão de `testing_standard.md`, atualização do nome `sdd-notes-reference` → `bootstrap-notes-reference` e preservação do symlink `CLAUDE.md`);
   - `.agents/skills/toolkit-create-command/SKILL.md` (alinhada integralmente ao novo `guidelines/project/architecture.md` e `sdd-create-use-case`: `guidelines/`, `application/`, `domain/`/`integrations/`, `dtos.py`, `composer.py`, `BaseComposer`/`BaseUseCase` *stateless* sem `BaseContainer`/`BaseOrchestrator`, `StateValidatorProtocol`, `use_case_factory` no `ActionDescriptor` e testes espelhados em `tests/application/`);
   - `.agents/skills/sdd-notes-reference/` → **`.agents/skills/bootstrap-notes-reference/`** (renomeação da pasta e dos metadados internos `name: bootstrap-notes-reference`, título e caminho em `SKILL.md:2,12,16`, preservando intactas as 20 notas em `references/`).
5. **Skills SDD Universais (`.agents/skills/sdd-*/SKILL.md` — 12 skills alteradas):**
   - `sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-create-use-case`, `sdd-tdd`, `sdd-implementation`, `sdd-architecture-check`, `sdd-review`, `sdd-refactor`.
6. **Migração Retroativa da Árvore `specs/proj_bootstrap/` → `specs/00_proj_bootstrap/` (Task 01 bloqueante):**
   - Executada obrigatoriamente como **Task 01 (`00_02_01_*`)** da qual todas as demais tasks dependem (`depends_on`), renomeando a pasta do épico (`00_proj_bootstrap`), as 4 specs (`00_01_contratos_cli`, `00_02_calibracao_arquitetura_padrao`, `00_03_init_projeto`, `00_04_autodocumentacao_readme_dominio`) e as 20 pastas de tasks de `00_01_contratos_cli/tasks/` (`00_01_01_*`..`00_01_20_*`), atualizando referências internas e `depends_on` nos arquivos `.md` sem alterar hashes SHA-256 em `TESTS.md` nem flags de aprovação/implementação, seguida imediatamente pelo checkpoint humano obrigatório `git branch -m proj_bootstrap 00_proj_bootstrap` **antes** de iniciar qualquer outra task da spec.

### Convivência Transitória com o Código da `01_contratos_cli`
Como `guidelines/project/architecture.md` é a fonte de verdade consultada pelas etapas de `sdd-planning`, `sdd-breakdown`, `sdd-refactor` e `sdd-architecture-check`, ele já passa nesta spec a descrever a **arquitetura-alvo calibrada** do `py-sdd-toolkit` (`application/`, `domain/`, `integrations/`, `utils/`, `BaseComposer`/`BaseUseCase` *stateless*). Durante o breve intervalo até a execução da spec dedicada de refatoração, o código Python atual em `src/py_sdd_toolkit/` e `tests/` (implementado na `01_contratos_cli`) permanece temporariamente na topologia anterior e será refatorado diretamente contra `guidelines/project/architecture.md` sem conflito documental.

---

## 4. Contratos Normativos e Especificação Técnica

### 4.1 Topologia das Camadas e Direção de Dependências (`guidelines/py_sdd_toolkit/architecture_standard/README.md`)

Estrutura canônica de qualquer projeto Python que adota o padrão SDD:

```text
<projeto>/
├── guidelines/
│   ├── project/                       # Especializações autorais do projeto (nunca sobrescritas)
│   │   ├── architecture.md            # Obrigatório: especialização arquitetural do projeto
│   │   ├── testing.md                 # Opcional: especialização local de testes do projeto
│   │   └── design_system.md           # Opcional: Design System do projeto (se houver UI)
│   └── py_sdd_toolkit/                # Padrões universais gerenciados pelo py-sdd-toolkit
│       ├── architecture_standard/     # Padrão arquitetural universal (4 arquivos)
│       ├── code_conventions/          # Convenções de código e isolamento por task (8 arquivos)
│       └── testing_standard.md        # Padrão universal de testes e TDD
├── specs/                             # Especificações e tasks SDD (<EE>_<epico>/<EE>_<SS>_<spec>/)
├── src/<pacote>/
│   ├── main.py                        # Entrypoint mínimo da aplicação
│   ├── <interface>/                   # Front intercambiável (cli/, api/, web/, workers/)
│   ├── application/                   # Casos de uso, contexto compartilhado e composição DI
│   │   ├── context.py                 # SharedContext
│   │   ├── base.py                    # (ou base/) BaseComposer e BaseUseCase
│   │   └── use_cases/
│   │       └── <caso_de_uso>/
│   │           ├── __init__.py        # Fachada pública da unidade (__all__)
│   │           ├── dtos.py            # Input e Output do caso de uso (opcional se reutilizar)
│   │           ├── composer.py        # BaseComposer -> build() -> UseCase
│   │           └── use_case.py        # BaseUseCase (stateless entre execuções)
│   ├── domain/                        # Regras de negócio puras (<grupo>/<operacao>/)
│   ├── integrations/                  # Clients externos (<recurso>/client.py)
│   └── utils/                         # Utilitários técnicos com tipos básicos
└── tests/                             # Espelha src/<pacote>/ (tests/<interface>/, application/, domain/, integrations/, utils/)
```

Matriz rígida de dependências permitidas e proibidas:

| Camada | Pode Importar | Proibido Importar |
|---|---|---|
| `<interface>/` | `application/`, `utils/`, stdlib e bibliotecas da interface | `domain/`, `integrations/` |
| `application/` | `domain/`, `integrations/`, `utils/` | `<interface>/` |
| `domain/<grupo>/<operacao>/` | `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros | Outros serviços/operações de `domain/`, `integrations/`, `application/`, `<interface>/` |
| `integrations/` | `utils/`, bibliotecas externas | `domain/`, `application/`, `<interface>/` |
| `utils/` | stdlib, bibliotecas técnicas básicas | `integrations/`, `domain/`, `application/`, `<interface>/` |

- **Regra de extensão obrigatória por projeto:**
  - Todo projeto **deve** implementar seu `guidelines/project/architecture.md` **referenciando e estendendo obrigatoriamente** `guidelines/py_sdd_toolkit/architecture_standard/README.md` (e `guidelines/py_sdd_toolkit/code_conventions/README.md`) sem conflitar com as fronteiras acima.
  - Quando o projeto definir `guidelines/project/testing.md`, ele **deve obrigatoriamente referenciar e estender** `guidelines/py_sdd_toolkit/testing_standard.md` sem conflitar com as regras de testes atômicos e isolamento.

### 4.2 Contrato da Camada `application/` (`guidelines/py_sdd_toolkit/architecture_standard/application_layer.md`)
- **`SharedContext` (`application/context.py`):** concentra configuração tipada e recursos compartilhados injetados nas execuções (sem estado global mutável).
- **`BaseComposer` (`composer.py`):** substitui `BaseContainer`/`container.py`; recebe `SharedContext` no `__init__`, instancia ou reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve diretamente o `UseCase` pronto em `build() -> BaseUseCase`.
- **`BaseUseCase` (`use_case.py`):** template central de execução, pré-condições e captura/mapeamento uniforme de exceções vindas de `domain/` e `integrations/`. Deve ser **estritamente *stateless* entre chamadas** — qualquer estado transitório de execução nasce e morre localmente no escopo de `run()`.
- **Remoção definitiva de `BaseOrchestrator` / `orchestrator.py`:** eliminados do padrão universal.
- **Múltiplos fronts:** `<interface>/` instancia ou recebe `SharedContext`, aciona `Composer(context).build()` e executa o `UseCase`, mantendo `application/` 100% agnóstica de framework/transporte.

### 4.3 Contratos Calibrados de `domain/`, `integrations/` e `utils/` (`guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md`)
- **Arquivos canônicos por papel conceitual (sempre opcionais — criar somente quando houver conteúdo real):**
  - `dtos.py`: envelopes de fronteira (`<Operacao>Input`, `<Operacao>Output`, `pydantic.BaseModel(frozen=True)`).
  - `models.py`: entidades, *value objects* e estruturas de dados do negócio (`BaseModel(frozen=True)` quando valida/serializa; `@dataclass(frozen=True)` para estruturas internas leves).
  - `protocols.py`: substitui `ports.py` — contratos de comportamento via `typing.Protocol`.
  - `constants.py`: enums (`Enum`/`StrEnum`) e constantes globais estritamente imutáveis (`Final`, `tuple`, `frozenset`, `MappingProxyType`, literais).
  - `exceptions.py`: exceções locais herdando da stdlib Python (em `domain/` e `integrations/`) ou da hierarquia de `application/`.
- **Fachada em 1 nível apenas:** `__init__.py` com `__all__` explícito existe apenas na própria unidade (`<caso_de_uso>/__init__.py`, `<operacao>/__init__.py`, `<recurso>/__init__.py`), sem `import *`, sem instâncias em `snake_case` e sem I/O no import. Pacotes agrupadores (`domain/`, `domain/<grupo>/`, `integrations/`, `application/`, `<interface>/`) ficam vazios por padrão (sem fachadas Nível 2 em cascata).
- **`domain/<grupo>/` e `domain/<grupo>/<operacao>/` (rigor alto):**
  - `domain/<grupo>/` pode conter `models.py` e `constants.py` compartilhados entre operações do mesmo grupo (somente dados, invariantes, enums e constantes imutáveis; proibido serviços ou I/O).
  - `domain/<grupo>/<operacao>/` usa `dtos.py` (`frozen=True`) na fronteira e `protocols.py` para toda dependência externa/I/O.
  - Operações compostas ou com dependências injetadas no `__init__` usam classe callable em `service.py` (`__call__` como roteiro semântico); operações puras curtas (~10–15 linhas, sem DI) devem ser funções nomeadas.
- **`integrations/<recurso>/` (fronteira tipada, sem cerimônia de DI/composer):**
  - Arquivo principal nomeado **`client.py`** (em vez de `service.py`), admitindo classe com `__call__`/métodos coesos ou função simples quando a integração for direta.
  - Mantém `dtos.py` tipados para integrações estruturadas/complexas (dispensando DTO wrapper de 1 campo para métodos triviais sobre um tipo básico).
  - Dispensa `composer.py` próprio e dispensa `protocols.py` interno para embrulhar o próprio `client.py`.
  - Lança exceções semânticas herdando da stdlib (`exceptions.py` opcional) e nunca importa `domain/`, `application/` ou `<interface>/`.
- **`utils/` (pragmático):**
  - Admite função ou classe com `__call__` conforme a necessidade técnica; dispensa `dtos.py`, `protocols.py` e fachada dupla.
  - Opera preferencialmente com tipos básicos do Python ou tipos técnicos consolidados da stack (`Path`, `pandas`, `geopandas`, etc.); `constants.py` opcional.

### 4.4 Convenções de Código e Proibições Anti-Overengineering (`guidelines/py_sdd_toolkit/code_conventions/*.md`)
- **`README.md`:** atualiza links para `guidelines/py_sdd_toolkit/` e indexa claramente `dtos.py`, `models.py`, `protocols.py` e `constants.py`.
- **`granularity.md`:** substitui regras literais ("1 classe por arquivo", "4 a 5 definições") por **SRP + OCP** como critério primário (1 responsabilidade coesa e 1 razão para mudar por arquivo). Tamanho atua apenas como **sinal de alerta**: > ~250 linhas sugere revisão de responsabilidades misturadas; micro-arquivos de ~10–15 linhas fragmentando detalhes internos de uma mesma responsabilidade são sinal de sobre-fragmentação — explicitando que essa restrição **não** proíbe arquivos canônicos curtos de papel distinto (`exceptions.py`, `constants.py`, `protocols.py`, `dtos.py`) quando o conceito realmente existir.
- **`classes.md`:** atualiza exemplos para `BaseUseCase`/`BaseComposer` e inclui bloco explícito de **Proibições Anti-Overengineering**:
  1. Proibido classe com `__call__` sem estado/DI apenas para encapsular lógica curta (~10–15 linhas) → usar função nomeada.
  2. Proibido wrappers sem comportamento próprio sobre tipos da stdlib (`list`, `dict`, `TextIO`, `Path`).
  3. Proibido criar `Protocol`, `Factory` ou `Null Object` com implementação única fora de fronteira de I/O testável.
  4. Proibido fragmentar uma mesma responsabilidade em micro-arquivos por simetria ou criar micro-métodos `_build_*` triviais de 1–2 linhas para cada atributo do `__init__`.
- **`functions_and_methods.md`:** preserva `__call__` exclusivamente como roteiro semântico chamando métodos privados descritivos (sem lógica bruta) e adiciona a regra complementar: operações simples, *stateless* (sem DI no `__init__`) e curtas (~10–15 linhas) **devem** ser funções nomeadas.
- **`dtos_and_models.md`:** formaliza a distinção objetiva entre `protocols.py` (comportamento — apenas fronteira de I/O no `domain/` ou polimorfismo real com ≥ 2 implementações), `dtos.py` (envelope `Input`/`Output` `frozen=True` nas bordas de `application/`, `domain/` e `integrations/`), `models.py` (entidades/*value objects*, inclusive compartilhados em `domain/<grupo>/models.py`) e dispensa de DTOs em `utils/`.
- **`config_and_globals.md`:** recomenda `pydantic-settings` quando houver `.env`/env vars, aceita `pydantic.BaseModel(frozen=True)` injetado via `SharedContext` quando a configuração for simples, atualiza caminhos para `domain/` e `application/context.py`, e **libera explicitamente `constants.py`** (enums e constantes globais estritamente imutáveis), mantendo vedação estrita a **estado global mutável**.
- **`exceptions.md`:** atualiza `BaseOrchestrator` → `BaseUseCase`, `app_layer.md` → `application_layer.md`, caminho `guidelines/py_sdd_toolkit/` e explicita `exceptions.py` como opcional.
- **`task_isolation.md`:**
  - Rastreabilidade `# sdd-task:` **empilhada exclusivamente no topo do arquivo** (uma linha `# sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md` por task contribuinte), removendo `# sdd-task:` acima de cada `class`/`def`.
  - Isolamento por **escopo explícito declarado na `TASK.md`**: mantém a separação entre `allowed_wiring_files` (edições rotineiras de composição/contexto/rotas/docs, atualizando exemplos para `application/context.py`, `composer.py`, `guidelines/project/architecture.md`) e `allowed_existing_files` (alterações em lógica existente destacadas para aprovação humana), preservando o *fail-safe* de nunca editar silenciosamente arquivos fora do escopo aprovado.

### 4.5 Convenções de Testes: Padrão Universal vs. Especialização do Projeto
- **`guidelines/py_sdd_toolkit/testing_standard.md` (novo, universal e agnóstico de domínio):**
  - Espelhamento canônico: `tests/<interface>/`, `tests/application/`, `tests/domain/`, `tests/integrations/`, `tests/utils/`.
  - **Testes atômicos (1 comportamento / 1 `assert` por teste):** regra padrão de 1 `assert` por teste, admitindo múltiplos `assert` apenas quando estritamente ligados à verificação do mesmo estado/contrato resultante (ou comparação direta do DTO/objeto esperado).
  - **Anti-bloat real (sem "alvo ~5 testes"):** remove a meta de ~5 testes; proíbe testes de baixo valor (getters triviais, validações nativas de Pydantic/dataclass sem regra customizada, testes diretos de métodos privados `_helper`) e incentiva `@pytest.mark.parametrize` para variações de entrada do mesmo comportamento.
  - **Alerta de escopo em ~15 testes atômicos:** serve exclusivamente como sinal para revisar se a task está grande demais (ou liberar explicitamente), **nunca** como justificativa para fundir comportamentos distintos no mesmo teste.
  - Isolamento por camada (`domain/` com doubles de `protocols.py`, `application/` com `SharedContext`/doubles, `integrations/` com recursos isolados/`tmp_path` ou transporte mockado), ciclo TDD Red → Green com stubs mínimos (`NotImplementedError` + `# sdd-task:` no topo do arquivo) e integridade por hash SHA-256 em `TESTS.md`, referenciando `SDD_TEST_CMD` e `SDD_CHECK_CMD` do `AGENTS.md` (sem comandos hardcoded).
- **`guidelines/project/testing.md` (especialização local do `py-sdd-toolkit`):**
  - **Referencia e estende obrigatoriamente** `../py_sdd_toolkit/testing_standard.md` (regra também registrada no próprio `testing_standard.md` para qualquer projeto que crie `guidelines/project/testing.md`), contendo exclusivamente as regras locais deste repositório: sandboxes Git em `tmp_path`, contratos JSON ACI (envelope de 10 chaves, `schema_version`, mapeamento `ResultStatus -> exit_code`), testes de `BlockedActionError`/`CorruptedStateError` e uso de `SDD_TEST_CMD`/`SDD_CHECK_CMD` declarados no `AGENTS.md`.

### 4.6 Hierarquia SDD ↔ Arquitetura, Âncoras, Unidades Naturais e Numeração
- **Numeração hierárquica nas pastas (mantendo nomes canônicos `IDEACAO.md`, `MOCK.md`, `SPEC.md`, `REVIEW.md`, `TASK.md`, `TESTS.md`):**
  - Épico: `specs/<EE>_<nome_epico>/` (branch Git de mesmo nome `<EE>_<nome_epico>`).
  - Spec: `specs/<EE>_<nome_epico>/<EE>_<SS>_<nome_spec>/`.
  - Task: `specs/<EE>_<nome_epico>/<EE>_<SS>_<nome_spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/`.
  - **Migração retroativa do épico atual (`proj_bootstrap` → `00_proj_bootstrap`) e ordenação obrigatória:**
    - **Ordem de execução (Task 01 bloqueante — evita quebra do gate `branch == <epico>`):**
      1. No `sdd-breakdown` (executado ainda sob `specs/proj_bootstrap/02_calibracao_arquitetura_padrao/` na branch `proj_bootstrap`), todas as tasks desta spec já nascem nomeadas no padrão `00_02_<TT>_<nome_task>/`, sendo a **Task 01 (`00_02_01_*`)** dedicada à migração retroativa (`depends_on: []`) e todas as demais tasks declarando dependência direta nela (`depends_on: [00_02_01_*]`).
      2. A execução da Task 01 renomeia a árvore `specs/proj_bootstrap/` → `specs/00_proj_bootstrap/`:
         - `specs/proj_bootstrap/` → `specs/00_proj_bootstrap/`
         - `01_contratos_cli/` → `00_01_contratos_cli/` (e suas 20 tasks `01_*`..`20_*` → `00_01_01_*`..`00_01_20_*`)
         - `02_calibracao_arquitetura_padrao/` → `00_02_calibracao_arquitetura_padrao/` (com suas tasks `00_02_<TT>_<nome_task>/`)
         - `03_init_projeto/` → `00_03_init_projeto/` (preservando `needs_review: true`)
         - `04_autodocumentacao_readme_dominio/` → `00_04_autodocumentacao_readme_dominio/` (preservando `needs_review: true`)
      3. Na mesma Task 01, atualizam-se caminhos internos e `depends_on` nos arquivos `.md` afetados (incluindo o Painel de Tasks de `00_01_contratos_cli/SPEC.md`, o frontmatter `spec:` nos 4 `CODIGO_RELACIONADO.md`, cabeçalhos/caminhos em `IDEACAO.md` e `00_01_contratos_cli/REVIEW.md`, caminhos em `TASK.md` e o link absoluto em `00_03_init_projeto/SPEC.md:53`), preservando intactos os hashes `test_files` em `TESTS.md` e as flags `approved`/`implemented`/`needs_review`, e marcando `00_02_01_*/TASK.md` como `implemented: true`.
      4. **Checkpoint humano obrigatório de branch (barreira antes da Task 02):** ao concluir a Task 01, o fluxo **pausa obrigatoriamente** para que o usuário humano execute `git branch -m proj_bootstrap 00_proj_bootstrap` (a IA nunca executa comandos Git de escrita). Somente após a branch estar sincronizada com `specs/00_proj_bootstrap/` iniciam-se as demais tasks (`00_02_02_*` em diante), preservando o pre-flight gate `git branch --show-current == <epico>` em todas as etapas.
    - Comentários `# sdd-task:` legados dentro de `src/py_sdd_toolkit/` não são alterados nesta spec (serão consolidados para cabeçalho de arquivo já com os novos caminhos na spec posterior de refatoração de código).
- **Regra da Âncora Arquitetural Única por Spec (`sdd-ideation` e `sdd-planning`):** toda Spec escolhe exatamente **1** entre 4 tipos objetivos (nunca misturando > 1 âncora):
  1. **Vertical (Feature):** exatamente `1` `application/use_cases/<caso_de_uso>/` (+ exposição em `<interface>/` e apenas módulos exclusivos dela em `domain/`/`integrations/`/`utils/`).
  2. **Interface / Front-end:** exatamente `1` página, tela ou fluxo visual complexo (tipicamente `requires_ui_mock: true`), sem empilhar novos casos de uso pesados de backend.
  3. **Fundação (Base / Motor / Integração Compartilhada):** exatamente `1` subsistema compartilhado (ex.: `integrations/<recurso>/`, `domain/<grupo>/`, `application/base/` **ou** `<interface>/` base, ou `resources/`), sem empilhar casos de uso consumidores nem misturar 2 subsistemas de fundação.
  4. **Transversal (Governança / Docs / Design System / Infra):** `1` ativo transversal coeso (ex.: padrão arquitetural + skills, Design System base, CI/deploy).
- **Regra da Unidade Arquitetural Natural Única por Task (`sdd-breakdown`):**
  - Toda `task_type: task` cobre **no máximo 1** unidade natural:
    1. `1` operação de domínio (`domain/<grupo>/<operacao>/` completa);
    2. `1` integração coesa (`integrations/<recurso>/` completa);
    3. `1` módulo coeso de utilitários (`utils/<tema>.py`);
    4. `1` caso de uso (`application/use_cases/<caso_de_uso>/` completo — **teto rígido: nunca > 1 caso de uso por task**);
    5. `1` borda/unidade de interface (`<interface>/` com lógica própria, ou `1` seção/organismo/página de UI em Specs de Front-end);
    6. `1` **outra unidade coesa *(exceção justificada)***: apenas quando nenhuma das 5 unidades acima se aplicar, com justificativa breve na `TASK.md` destacada na aprovação humana (mantendo Anti-Micro-Task e Anti-Macro-Task).
  - **Anti-Micro-Task:** proibido criar task só para artefatos passivos sem comportamento próprio (`constants.py`, `exceptions.py`, `dtos.py` avulsos — nascem na unidade que os usa, salvo contratos fundacionais compartilhados em Spec de Fundação); wiring trivial de interface sem lógica própria integra a task do caso de uso.
  - **Anti-Macro-Task:** nunca > 1 unidade natural ou > 1 caso de uso por task; não empilhar múltiplas camadas complexas na mesma task (DAG de dentro para fora); alerta de revisão se a unidade exigir > ~15 testes atômicos.
- **Mapa Arquitetural e DI na `TASK.md`:** bloco enxuto adaptado à camada alvo — para casos de uso, explicita `UseCase` (`Input` → `Output`), dependências consumidas de `SharedContext`, clients/serviços instanciados no `Composer` e mapa de DI (`Protocol` ← `Client` → `DomainService` → `UseCase`); para demais camadas, explicita contratos `Input`/`Output`, `Protocol` (quando aplicável) e recurso/consumidor; quando não se aplicar, registrar `"Não se aplica"` com justificativa breve em 1 linha.
- **Mapa de componentes na `SPEC.md` (`sdd-planning`):** Seção 3 da `SPEC.md` passa a declarar obrigatoriamente o **Tipo de Âncora Arquitetural** e os componentes por camada envolvidos (`application/use_cases/`, `domain/`, `integrations/`, `utils/`, `<interface>/`).

### 4.7 Agnosticismo, Caminho Canônico `guidelines/`, Checklist e Alinhamento das Skills
- **Separação de diretórios e fronteira de prefixo `sdd-*`:**
  - Diretórios canônicos usados em todos os documentos e skills universais: **`guidelines/project/`** (ativos autorais do projeto: `architecture.md`, `testing.md`, `design_system.md`) e **`guidelines/py_sdd_toolkit/`** (ativos universais gerenciados pelo toolkit: `architecture_standard/`, `code_conventions/`, `testing_standard.md`).
  - Apenas skills destinadas ao bundle mantêm o prefixo `sdd-*`; a skill temporária de notas perde o prefixo `sdd-` e passa a se chamar **`.agents/skills/bootstrap-notes-reference/`** (`name: bootstrap-notes-reference`), ficando naturalmente fora do bundle exportável (assim como `toolkit-*`).
  - Zero ocorrências de `sdd-notes-reference` em todo o repositório ativo (`AGENTS.md`, `guidelines/`, `.agents/skills/`).
  - **Agnosticismo de domínio e foco em regras universais:** `guidelines/py_sdd_toolkit/` e `.agents/skills/sdd-*` devem focar exclusivamente em **regras universais e agnósticas de domínio/projeto** (referenciando `guidelines/py_sdd_toolkit/` apenas como pasta canônica de diretrizes universais), sem acoplar-se ao que já está implementado especificamente neste repositório (contratos internos do toolkit, comandos de stack hardcoded ou linguagem presa à fase de bootstrap). Adotar redação neutra para o modo manual (ex.: *"em modo manual (sem CLI)"* / *"via inspeção direta de `specs/`"*).
  - **Exceção temporária controlada:** nesta primeira etapa, **apenas** `.agents/skills/sdd-ideation/SKILL.md` permanece referenciando `bootstrap-notes-reference` (com redação neutra, junto ao `AGENTS.md` local); todas as demais skills universais (`sdd-workflow`, `sdd-planning`, `sdd-breakdown`, `sdd-implementation`, etc.) removem completamente qualquer menção à skill de notas. (Ao empacotar o bundle na `00_03_init_projeto`, essa menção residual em `sdd-ideation` será avaliada/removida para distribuição externa.)
- **Checklist de Auditoria (`guidelines/py_sdd_toolkit/architecture_standard/checklist.md`):**
  - Seções 1–6 atualizadas para a nova topologia, nomenclatura, `BaseComposer`/`BaseUseCase` *stateless*, `client.py`, fachada em 1 nível, separação `dtos.py`/`models.py`/`protocols.py`/`constants.py`, caminhos `guidelines/project/` e `guidelines/py_sdd_toolkit/`, **validação obrigatória de que `guidelines/project/architecture.md` referencia/estende `architecture_standard/README.md` e `guidelines/project/testing.md` (quando existir) referencia/estende `testing_standard.md`** e espelhamento de testes.
  - Nova **Seção 7 — Simplicidade e Anti-Overengineering** com critérios objetivos auditáveis (detecção de classe `__call__` curta sem DI, wrappers vazios de stdlib, `Protocol`/`Factory`/`Null Object` de implementação única fora de fronteira de I/O, micro-arquivos fragmentando a mesma responsabilidade, micro-métodos `_build_*` triviais, DTOs desnecessários em `utils/`).
- **Matriz de alterações das 12 skills universais + 2 skills internas:**
  1. `sdd-workflow`: numeração `<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/`, `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/`, redação neutra do modo manual, remoção de `sdd-notes-reference` e menções ao bootstrap do toolkit.
  2. `sdd-ideation`: estrutura hierárquica, Regra da Âncora Arquitetural Única (4 tipos), `guidelines/project/` e `guidelines/py_sdd_toolkit/`, redação neutra e atualização da referência de `sdd-notes-reference` → **`bootstrap-notes-reference`** (única skill `sdd-*` que mantém essa referência nesta etapa).
  3. `sdd-ui-mock`: `guidelines/project/design_system.md` (via `AGENTS.md`), redação neutra.
  4. `sdd-planning`: estrutura hierárquica, termos `application/`/`BaseUseCase`/`BaseComposer`/`protocols`, obrigatoriedade de Âncora Arquitetural + mapa de componentes na Seção 3 da `SPEC.md`, `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/README.md`, redação neutra, remoção de `sdd-notes-reference`.
  5. `sdd-code-discovery`: remover do template de `CODIGO_RELACIONADO.md` (linha 37) a imposição do formato de nomeação de pastas (`<epico>/<NN_nome_spec>`), pois governança de nomenclatura de pastas não é da alçada dessa skill.
  6. `sdd-breakdown`: `tasks/<EE>_<SS>_<TT>_<nome_task>/`, Regra da Unidade Arquitetural Natural Única (5 unidades padrão + 6ª opção de outra unidade coesa mediante justificativa breve + anti-micro/macro-task), bloco Mapa Arquitetural e DI na `TASK.md` (com opção `"Não se aplica"` justificada em 1 linha), remoção de "5 a 10 testes", `application/context.py`, `guidelines/project/` e `guidelines/py_sdd_toolkit/`, redação neutra, remoção de `sdd-notes-reference`.
  7. `sdd-create-use-case`: nova anatomia `application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`; sem `orchestrator.py`), `BaseComposer`/`BaseUseCase` *stateless*, `domain/`/`integrations/`/`protocols.py`, `guidelines/py_sdd_toolkit/architecture_standard/application_layer.md` e `guidelines/project/architecture.md`.
  8. `sdd-tdd`: testes atômicos (1 comportamento / 1 `assert`), remoção de "alvo 5" e "Agrupe asserções", anti-bloat real + `@pytest.mark.parametrize`, alerta em ~15 testes, `# sdd-task:` no topo do arquivo, escopo explícito, `guidelines/py_sdd_toolkit/testing_standard.md` (+ `guidelines/project/testing.md` quando existir), redação neutra.
  9. `sdd-implementation`: `# sdd-task:` empilhado no cabeçalho, formato `<EE>_<SS>_<TT>`, `protocols`, escopo explícito (`allowed_wiring_files`/`allowed_existing_files`), `guidelines/project/` e `guidelines/py_sdd_toolkit/`, redação neutra, remoção de `sdd-notes-reference`.
  10. `sdd-architecture-check`: `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/{checklist.md,application_layer.md,modules_and_layers.md}`, `BaseUseCase`/`BaseComposer`, auditoria das seções 1–7 incluindo **Simplicidade e Anti-Overengineering**.
  11. `sdd-review`: `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/checklist.md`, formato `<EE>_<SS>_<nome_spec>`, consolidação de achados anti-overengineering vindos de `sdd-architecture-check`, redação neutra.
  12. `sdd-refactor`: `guidelines/project/` e `guidelines/py_sdd_toolkit/`, termo `protocol` em vez de `port`, redação neutra.
  13. `toolkit-create-command` *(interna)*: alinhamento completo ao novo `guidelines/project/architecture.md` e `sdd-create-use-case` — ponteiros `guidelines/project/{architecture.md,testing.md}` e `guidelines/py_sdd_toolkit/testing_standard.md`, camada `application/` (em vez de `app/`), `domain/`/`integrations/` (sem `services/`), anatomia `dtos.py`/`composer.py`/`use_case.py` (sem `container.py`/`orchestrator.py`), `BaseComposer`/`BaseUseCase` *stateless* (sem `BaseContainer`/`BaseOrchestrator`), `StateValidatorProtocol`, fábrica de caso de uso (`use_case_factory`) no `ActionDescriptor` e checklist de testes espelhado em `tests/application/`.
  14. `bootstrap-notes-reference` *(interna, renomeada de `sdd-notes-reference`)*: renomeação da pasta e atualização de `name: bootstrap-notes-reference`, título e caminho em `SKILL.md:2,12,16`, sem alterar `references/`.

### 4.8 Especialização Arquitetural Alvo do Toolkit (`guidelines/project/architecture.md`)
`guidelines/project/architecture.md` é atualizado nesta mesma spec **estritamente como documento-alvo** (sem alterar nenhuma linha de código em `src/` ou `tests/`) para estender sem conflito `../py_sdd_toolkit/architecture_standard/README.md`, servindo como referência para a refatoração subsequente do `py-sdd-toolkit`:
- **Borda Dual (`cli/` + `main.py`):** preserva os contratos ACI (`schema_version`, envelope JSON de 10 chaves, `ResultStatus -> exit_code`, `stdout` puro vs. `stderr`), atualizando as fronteiras para `main.py` sem imports de `application/` e `cli/` importando apenas `application/`, `utils/` e stdlib (nunca `domain/` ou `integrations/`), além de eliminar menções a padrões super-fragmentados (ex.: `streams/` com Null Objects artificiais quando revisados).
- **Camada `application/` (substituindo `app/`):**
  - `application/context.py` e `application/bootstrap.py`: `AppConfig`, `SharedContext` e `SharedContextFactory`.
  - `application/error_handling/`: `ErrorCode` (16 códigos), `ErrorViolation`, `ExecutionError` e hierarquia `ApplicationError` (`BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`); exceções locais de `domain/` e `integrations/` herdam da stdlib Python.
  - `application/results/`: `ResultStatus`, `WarningItem`, `ActionActor`, `NextAction`, `ResultProtocol`, `ExecutionResult` e `ExecutionResultFactory` (sem `schema_version` nem `exit_code`).
  - `application/state/`: `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext`, `StateSnapshot` e `StateValidatorProtocol` (validação em 2 fases: Fase 1 invariantes → `CORRUPTED`, Fase 2 pré-condições → `BLOCKED`).
  - `application/commands/`: `BaseCommand`, `ReversibleCommand` e `IrreversibleCommand` envelopando operações de `domain/`/`integrations/`.
  - `application/base/`: **`BaseComposer`** (substituindo `BaseContainer`, monta diretamente o `BaseUseCase` em `build()`) e **`BaseUseCase`** *stateless* entre execuções (**removendo `BaseOrchestrator`**), mantendo `run()` / `__call__()` `@final` com pilha LIFO local por execução, `rollback()` idempotente, validação de `NextAction` e tradução centralizada de erros.
  - `application/registry/` (`actions/` com `ActionDescriptor.use_case_factory` substituindo `orchestrator_factory`, e `skills/`) e `application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`).
- **Camadas `domain/`, `integrations/`, `utils/` e `resources/`:** refletem a nova topologia na raiz de `src/py_sdd_toolkit/` (eliminando `services/`).
- **`allowed_wiring_files` calibrado:** restrito a arquivos de composição/contexto em `application/context.py`, `application/bootstrap.py` e `application/registry/` e roteamento/runner/bindings em `cli/router/`, `cli/runner/` e `cli/parser/` (sem listar `__init__.py`, já que pacotes agrupadores ficam vazios e cada unidade cria seu próprio `__init__.py` novo).

---

## 5. Restrições Não-Funcionais e Guardrails

- **Integridade de links e caminhos:** após a migração, `docs/` deixa de existir e nenhum arquivo em `guidelines/`, `.agents/skills/` ou `AGENTS.md` pode conter links quebrados nem referências residuais a `docs/references/`, `docs/sdd_references/`, `app_layer.md`, `services_modules.md` ou `sdd-notes-reference` (excluindo notas históricas em `bootstrap-notes-reference/references/`).
- **Agnosticismo de domínio nos ativos universais:** todo conteúdo em `guidelines/py_sdd_toolkit/` e nas skills universais `.agents/skills/sdd-*` deve focar estritamente nas regras universais do padrão SDD, sem depender nem descrever implementações específicas deste projeto ou redação presa à fase de bootstrap — com a única exceção temporária controlada da referência a `bootstrap-notes-reference` em `.agents/skills/sdd-ideation/SKILL.md`.
- **Preservação de symlinks e compatibilidade:** `CLAUDE.md -> AGENTS.md` e `.claude/skills -> ../.agents/skills` devem permanecer symlinks válidos (não substituídos por cópias).
- **Proibição absoluta de alteração em código (`src/` e `tests/`):** somente arquivos de diretrizes (`guidelines/`, `AGENTS.md`), skills (`.agents/skills/`) e pastas/artefatos em `specs/` podem ser tocados nesta spec; `git diff` sobre `src/`, `tests/` e `pyproject.toml` deve ser **estritamente vazio**, e `SDD_TEST_CMD` (`uv run pytest -q --tb=short --no-header`) + `SDD_CHECK_CMD` (`uv run ruff check . && uv run mypy .`) devem permanecer 100% verdes e limpos.
- **Diretriz de tamanho e legibilidade documental:** manter os documentos de referência e skills enxutos, objetivos e em *Progressive Disclosure*, sem repetir regras longas entre arquivos que apenas se referenciam.

---

## 6. Critérios de Aceite Macro

- [ ] Diretório `docs/references/` (e `docs/` vazio) removido e substituído integralmente por `guidelines/` dividido em:
  - `guidelines/project/` contendo `architecture.md` e `testing.md`;
  - `guidelines/py_sdd_toolkit/` contendo `testing_standard.md`, `architecture_standard/` (`README.md`, `application_layer.md`, `modules_and_layers.md`, `checklist.md`) e `code_conventions/` (8 arquivos).
- [ ] `guidelines/py_sdd_toolkit/architecture_standard/` e `guidelines/py_sdd_toolkit/code_conventions/` refletem 100% das decisões fechadas (topologia `application/`/`domain/`/`integrations/`/`utils/`, `BaseComposer`/`BaseUseCase` *stateless* sem `BaseOrchestrator`, `client.py`, fachada em 1 nível, `dtos.py`/`models.py`/`protocols.py`/`constants.py`, SRP+OCP, `__call__` vs função nomeada, bloco Anti-Overengineering, `# sdd-task:` empilhado no topo e escopo explícito) e possuem Seção 7 *Simplicidade e Anti-Overengineering* no `checklist.md`.
- [ ] `guidelines/py_sdd_toolkit/testing_standard.md` existe como guia universal agnóstico de domínio (testes atômicos 1 comportamento / 1 `assert`, sem "alvo ~5", anti-bloat + `@pytest.mark.parametrize`, alerta em ~15 testes, declarando a regra de extensão obrigatória para `guidelines/project/testing.md`) e `guidelines/project/testing.md` **referencia e estende obrigatoriamente** `../py_sdd_toolkit/testing_standard.md` mantendo apenas especializações locais.
- [ ] Todas as 12 skills universais em `.agents/skills/sdd-*` estão alinhadas às regras calibradas (Âncora Arquitetural Única, Unidade Arquitetural Natural Única, Mapa Arquitetural e DI, numeração `<EE>_<SS>_<TT>`, testes atômicos, `# sdd-task:` no topo, auditoria Anti-Overengineering, caminhos `guidelines/project/` e `guidelines/py_sdd_toolkit/`, remoção da imposição de formato de pasta no template de `sdd-code-discovery/SKILL.md`) e com redação neutra focada nas regras universais; apenas `sdd-ideation/SKILL.md` mantém referência temporária a `bootstrap-notes-reference`.
- [ ] Skill `.agents/skills/sdd-notes-reference/` renomeada para `.agents/skills/bootstrap-notes-reference/` (`name: bootstrap-notes-reference`, título e caminho atualizados em `SKILL.md`, sem alterar `references/`).
- [ ] Ativos universais (`guidelines/py_sdd_toolkit/` e as 12 skills `.agents/skills/sdd-*`) estão focados estritamente em regras universais e agnósticas de domínio/projeto, sem acoplamentos a implementações locais do repositório ou linguagem de bootstrap (exceto a referência temporária a `bootstrap-notes-reference` em `sdd-ideation/SKILL.md`).
- [ ] Verificação de migração limpa: **0** ocorrências residuais de `docs/references/`, `docs/sdd_references/`, `app_layer.md`, `services_modules.md` ou `sdd-notes-reference` em `AGENTS.md`, `guidelines/` e `.agents/skills/` (excluindo notas históricas dentro de `bootstrap-notes-reference/references/`).
- [ ] `guidelines/project/architecture.md` **referencia e estende obrigatoriamente** `../py_sdd_toolkit/architecture_standard/README.md` (e `../py_sdd_toolkit/code_conventions/README.md`) sem conflito (`application/`, `domain/`, `integrations/`, `utils/`, `cli/` importando `application/`/`utils/`/stdlib, `BaseComposer`/`BaseUseCase` *stateless* sem `BaseContainer`/`BaseOrchestrator`, `StateValidatorProtocol`, `ActionDescriptor.use_case_factory` e `allowed_wiring_files` atualizados), preservando os contratos ACI da borda dual `cli/`.
- [ ] `.agents/skills/toolkit-create-command/SKILL.md` calibrada em total coerência com `guidelines/project/architecture.md` e `sdd-create-use-case` (`application/`, `domain/`/`integrations/`, `dtos.py`, `composer.py`, `BaseComposer`/`BaseUseCase` *stateless* sem `BaseContainer`/`BaseOrchestrator`, `StateValidatorProtocol`, `use_case_factory` e ponteiros `guidelines/`).
- [ ] Symlinks `CLAUDE.md -> AGENTS.md` e `.claude/skills -> ../.agents/skills` permanecem intactos; `AGENTS.md` atualiza a estrutura de pastas/branch (`specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/`), a descrição das camadas na tabela (`application/`, `domain/`, `integrations/`, `utils/`), aponta para `guidelines/project/` e `guidelines/py_sdd_toolkit/` (incluindo `testing_standard.md`) e referencia `bootstrap-notes-reference`.
- [ ] Árvore `specs/proj_bootstrap/` migrada retroativamente como **Task 01 bloqueante** para `specs/00_proj_bootstrap/` (`00_01_contratos_cli/` com tasks `00_01_01_*`..`00_01_20_*`, `00_02_calibracao_arquitetura_padrao/`, `00_03_init_projeto/`, `00_04_autodocumentacao_readme_dominio/`), com referências internas e `depends_on` atualizados nos `.md`, hashes `test_files` e flags preservados, e checkpoint humano de `git branch -m proj_bootstrap 00_proj_bootstrap` concluído antes da execução das demais tasks.
- [ ] **Zero alterações em código:** `git diff` sobre `src/`, `tests/` e `pyproject.toml` está estritamente vazio (apenas diretrizes em `guidelines/` / `AGENTS.md`, skills em `.agents/skills/` e estrutura/artefatos em `specs/` foram alterados), e `SDD_TEST_CMD` + `SDD_CHECK_CMD` seguem 100% verdes e limpos.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
| Task | Tipo | Spec Version | Depende de | Status |
|---|---|---|---|---|
| [00_02_01_migracao_numeracao_specs](tasks/00_02_01_migracao_numeracao_specs/TASK.md) | `docs` | `1` | `-` | `implemented` |
| [00_02_02_padrao_arquitetural_universal](tasks/00_02_02_padrao_arquitetural_universal/TASK.md) | `docs` | `1` | `00_02_01_migracao_numeracao_specs` | `implemented` |
| [00_02_03_convencoes_codigo_universais](tasks/00_02_03_convencoes_codigo_universais/TASK.md) | `docs` | `1` | `00_02_01_migracao_numeracao_specs`, `00_02_02_padrao_arquitetural_universal` | `implemented` |
| [00_02_04_padrao_testes_e_especializacao_local](tasks/00_02_04_padrao_testes_e_especializacao_local/TASK.md) | `docs` | `1` | `00_02_01_migracao_numeracao_specs`, `00_02_02_padrao_arquitetural_universal`, `00_02_03_convencoes_codigo_universais` | `implemented` |
| [00_02_05_arquitetura_projeto_agents_e_skills_internas](tasks/00_02_05_arquitetura_projeto_agents_e_skills_internas/TASK.md) | `docs` | `1` | `00_02_01_migracao_numeracao_specs`, `00_02_02_padrao_arquitetural_universal`, `00_02_03_convencoes_codigo_universais`, `00_02_04_padrao_testes_e_especializacao_local` | `implemented` |
| [00_02_06_skills_sdd_fluxo_e_planejamento](tasks/00_02_06_skills_sdd_fluxo_e_planejamento/TASK.md) | `docs` | `2` | `00_02_01_migracao_numeracao_specs`, `00_02_05_arquitetura_projeto_agents_e_skills_internas` | `implemented` |
| [00_02_07_skills_sdd_execucao_e_qualidade](tasks/00_02_07_skills_sdd_execucao_e_qualidade/TASK.md) | `docs` | `1` | `00_02_01_migracao_numeracao_specs`, `00_02_05_arquitetura_projeto_agents_e_skills_internas`, `00_02_06_skills_sdd_fluxo_e_planejamento` | `implemented` |
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-24` | Versão inicial da especificação. |
| `2` | `2026-12-25` | Adicionada a 6ª opção governada ("Outra unidade coesa — exceção justificada") na Regra da Unidade Arquitetural Natural Única e permitida a marcação `"Não se aplica"` com justificativa breve no bloco Mapa Arquitetural e DI em `sdd-breakdown` (Seções 4.6 e 4.7). |
<!-- SDD-VERSIONS-END -->
