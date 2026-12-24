---
approved: true
implemented: false
requires_ui_mock: false
---

# Ideação: Calibração da Arquitetura Padrão e Regras Anti-Overengineering

## 1. Épico e Identificador
- Épico: `proj_bootstrap`
- Spec: `specs/proj_bootstrap/02_calibracao_arquitetura_padrao/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Revisar e calibrar o **padrão arquitetural universal, a nomenclatura das camadas e artefatos, as convenções de código/testes e as skills SDD exportáveis** (padronizados em `docs/sdd_references/` e `.agents/skills/sdd-*`) **antes** do empacotamento e distribuição pelo `sdd init` (`03_init_projeto`).

O modelo atual protege bem contra *God Classes* e acoplamento entre camadas, mas apresenta dois problemas principais: (a) impõe regras literais e cerimoniais (ex.: `BaseOrchestrator` obrigatório, nomes ambíguos como `app/`, `container` e `ports.py`, pasta intermediária `services/`, mistura conceitual entre `Protocol`, `DTO` e `Model`, "1 classe por arquivo" confundido com SRP, operações triviais forçadas em classes com `__call__`, `utils/` obrigado a usar DTOs e `Protocol`, `# sdd-task:` repetido em toda `class`/`def`, "alvo ~5 testes" induzindo testes inchados, e falta de critérios objetivos na hierarquia SDD ↔ código para fatiamento de specs e tasks); e (b) mantém acoplamentos específicos do bootstrap do `py-sdd-toolkit` em ativos que precisam ser **100% agnósticos** (`testing.md` misturando padrão universal com contratos ACI/exit codes, 5 skills citando `sdd-notes-reference`, e divergência de caminho `docs/references/` vs `docs/sdd_references/`).

**Objetivo:** consolidar um padrão **opinativo, fortemente tipado, raso, 100% agnóstico de domínio e com fronteiras rígidas** (`<interface>/` → `application/` → `domain/` / `integrations/` → `utils/`), fundamentado em **SRP e OCP** com contrapesos explícitos de simplicidade e **anti-overengineering**, separação clara entre `protocols.py`, `dtos.py`, `models.py` e `constants.py`, testes atômicos, alinhamento objetivo 1:1 entre a hierarquia SDD e a arquitetura do código e caminho canônico `docs/sdd_references/`.

## 3. Decisões Fechadas e Escopo (O que Entra)

### 3.1 Topologia e Nomenclatura das Camadas (`architecture_standard/README.md`)
Reorganizar a árvore padrão para eliminar aninhamento e ambiguidade de nomes:

```text
src/<pacote>/
├── main.py
├── <interface>/                  # Front intercambiável (cli/, api/, web/, workers/)
├── application/                  # Substitui app/ (evita confusão com FastAPI/Django)
│   ├── context.py                # SharedContext
│   ├── base.py                   # (ou base/) BaseComposer e BaseUseCase
│   └── use_cases/
│       └── <caso_de_uso>/
│           ├── __init__.py       # Fachada pública (__all__)
│           ├── dtos.py           # Input e Output do caso de uso (opcional se reutilizar)
│           ├── composer.py       # Substitui container.py (BaseComposer -> build() -> UseCase)
│           └── use_case.py       # BaseUseCase (stateless entre execuções)
├── domain/                       # Regras de negócio puras (<grupo>/<operacao>/)
├── integrations/                 # Clients para recursos externos (<recurso>/client.py)
└── utils/                        # Utilitários com tipos básicos do Python/stack
```

- **Subir `domain/`, `integrations/` e `utils/` para a raiz de `src/<pacote>/`:** elimina o nível intermediário `services/` (imports mais curtos e nomenclatura fiel ao papel de cada camada).
- **Renomear `app/` → `application/`:** elimina confusão recorrente de humanos e LLMs com instâncias de frameworks web/interface.
- **Renomear `container.py` / `BaseContainer` → `composer.py` / `BaseComposer`:** comunica composição de dependências sem remeter a Docker ou IoC containers pesados.
- **Manter `SharedContext`** em `application/context.py`.
- **Arquivo principal em `integrations/<recurso>/`:** nomeado **`client.py`** (em vez de `service.py`), distinguindo claramente clientes externos de serviços de negócio (`domain/.../service.py`).
- **Convenção de arquivos por papel conceitual (sempre opcionais — criar apenas quando houver conteúdo real):**
  - `dtos.py` (envelopes de entrada/saída de fronteira: `<Operacao>Input`, `<Operacao>Output`);
  - `models.py` (entidades, *value objects* e estruturas de dados do negócio);
  - `protocols.py` (substitui `ports.py` — contratos de comportamento via `typing.Protocol`);
  - `constants.py` (enums e constantes globais estritamente **imutáveis**);
  - `exceptions.py` (exceções locais herdando da stdlib Python ou da hierarquia de `application/`).
- **Direção de dependências preservada:**
  - `<interface>/` → importa apenas `application/` (nunca `domain/` ou `integrations/`).
  - `application/` → importa `domain/`, `integrations/` e `utils/` (nunca `<interface>/`).
  - `domain/<grupo>/<operacao>/` → importa apenas `utils/`, `domain/<grupo>/{models,constants}.py` (dados/constantes puros do próprio grupo), stdlib e tipos puros — nunca outro serviço de `domain/`, `integrations/`, `application/` ou `<interface>/`.
  - `integrations/` → importa apenas `utils/` e bibliotecas externas (nunca `domain/`, `application/` ou `<interface>/`).
  - `utils/` → importa stdlib e libs técnicas básicas (nunca `integrations/`, `domain/`, `application/` ou `<interface>/`).

### 3.2 Camada `application/` (`architecture_standard/application_layer.md`)
- Manter `SharedContext` (`application/context.py`) para configuração tipada e recursos compartilhados.
- Manter `BaseUseCase` como template central de execução, pré-condições e captura/mapeamento uniforme de exceções, definindo que **`BaseUseCase` deve ser *stateless* entre chamadas** (qualquer estado transitório nasce e morre localmente no escopo de `run()`).
- **Remover `BaseOrchestrator` do padrão universal**, eliminando a camada intermediária redundante.
- **`BaseComposer` (`composer.py`):** recebe `SharedContext` no `__init__`, instancia/reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve diretamente o `UseCase` montado em `build() -> BaseUseCase`.

### 3.3 Camadas `domain/`, `integrations/` e `utils/` (`architecture_standard/domain_and_modules.md` / equivalente)
Calibrar o rigor de acordo com o papel real de cada camada:
- **`domain/<grupo>/` e `domain/<grupo>/<operacao>/` (rigor alto):**
  - No nível do grupo (`domain/<grupo>/`): pode abrigar `models.py` e `constants.py` (apenas dados/invariantes/enums/constantes imutáveis compartilhados entre operações do mesmo grupo, sem serviços nem I/O), evitando duplicação artificial de entidades.
  - Em cada operação (`domain/<grupo>/<operacao>/`): mantém fronteira explícita por DTOs (`dtos.py` com `<Operacao>Input` / `<Operacao>Output` `frozen=True`), `protocols.py` (`typing.Protocol`) para qualquer dependência externa/I/O e isolamento estrito contra outros serviços de `domain/`, `integrations/`, `application/` e `<interface>/`.
  - Operações compostas ou com dependências injetadas no `__init__` usam classe callable em `service.py` (`__call__` como roteiro semântico); operações puras muito simples e curtas podem ser funções nomeadas (evitando classes artificiais de ~10 linhas).
  - Arquivos opcionais (`models.py`, `protocols.py`, `constants.py`, `exceptions.py`) só são criados quando houver conteúdo real.
  - **Fachada em 1 nível apenas:** manter `__init__.py` com `__all__` apenas na própria unidade (`<caso_de_uso>/__init__.py`, `<operacao>/__init__.py`, `<recurso>/__init__.py`), sem `import *` nem I/O no import; eliminar a obrigação de fachadas de Nível 2 em cascata nos pacotes agrupadores (`domain/`, `domain/<grupo>/`, `integrations/`, `application/`, `<interface>/`), que ficam vazios por padrão e sem instâncias em `snake_case` no import.
- **`integrations/<recurso>/` (fronteira tipada por DTO, sem cerimônia de DI/composer):**
  - Mantém **DTOs tipados de entrada e saída** (`dtos.py`) para suportar integrações complexas/estruturadas com contratos claros (dispensando DTO de 1 campo para métodos triviais sobre um tipo básico).
  - Arquivo principal nomeado **`client.py`**, permitindo tanto **classe com `__call__`** quanto **função simples** quando a integração for direta; não exige composer/DI próprio nem `protocols.py` internos.
  - Mantém isolamento estrito contra `domain/`, `application/` e `<interface>/`, lançando exceções semânticas herdando da stdlib Python (`exceptions.py` quando necessário).
- **`utils/` (pragmático, sem DTOs nem `Protocol`):**
  - Não restringe exclusivamente a funções puras (permite função ou classe com `__call__`), mas dispensa `protocols.py`, `dtos.py` e fachada dupla.
  - Deve utilizar ao máximo **tipos básicos do Python** (ou tipos técnicos consolidados da stack do projeto, como `Path`, `pandas`, `geopandas`, etc.) diretamente nos argumentos e retornos; `constants.py` opcional para constantes imutáveis/enums.

### 3.4 Convenções de Código (`docs/references/code_conventions/`)
- **Distinção explícita entre `Protocol`, `DTO`, `Model` e `Constants`:**
  - **`protocols.py` (`Protocol`):** contrato de **comportamento** — usado *apenas* em fronteira de I/O do `domain/` ou quando existem ≥ 2 implementações concretas reais (polimorfismo genuíno). Nunca em `utils/`, nunca em `integrations/` para embrulhar o próprio `client.py`, nunca para classe interna com implementação única sem I/O.
  - **`dtos.py` (`DTO`):** envelope de **fronteira** (`Input` / `Output`, `pydantic.BaseModel(frozen=True)`) nas bordas de `application/`, `domain/` e `integrations/`.
  - **`models.py` (`Model`):** conceito/entidade/*value object* de **dados** usado no miolo da lógica ou composto dentro de DTOs (`BaseModel(frozen=True)` quando valida/serializa; `@dataclass(frozen=True)` para estruturas internas leves). Pode ser compartilhado no nível de `domain/<grupo>/models.py`.
  - **`constants.py` (`Constants`):** enums (`Enum`/`StrEnum`) e constantes globais **estritamente imutáveis** (`Final`, `tuple`, `frozenset`, `MappingProxyType`, literais — nunca coleções mutáveis).
- **`granularity.md` (SRP + OCP como critério primário):**
  - Substituir regras puramente literais ("1 classe por arquivo", "4–5 DTOs") por **Responsabilidade Única (SRP) e Aberto/Fechado (OCP)**: cada arquivo deve ter uma responsabilidade coesa e uma única razão para mudar.
  - Usar tamanho apenas como **sinal de alerta** (não regra rígida): arquivos muito grandes (> ~250 linhas) sinalizam revisão de múltiplas responsabilidades misturadas; micro-arquivos de ~10–15 linhas isolando detalhes internos de uma mesma responsabilidade sinalizam fragmentação artificial.
  - **Desambiguação importante:** a restrição contra micro-arquivos mira a **fragmentação artificial de uma mesma responsabilidade** (ex.: múltiplos arquivos curtos de writers de stream), e **não** impede arquivos canônicos curtos de papel conceitual distinto (`exceptions.py`, `constants.py`, `protocols.py`, `dtos.py`) quando o conceito realmente existir no submódulo.
- **`functions_and_methods.md` (`__call__` como roteiro semântico vs função nomeada):**
  - Preservar a regra de que **`__call__` nunca contém lógica bruta** — atua como despachante/roteiro semântico chamando métodos privados descritivos (para não perder a legibilidade do nome da operação).
  - **Regra complementar decisiva:** se uma operação for simples, *stateless* (sem injeção de dependências no `__init__`) e curta (~10–15 linhas), **deve ser uma função nomeada**, e **não** uma classe com `__call__`.
- **`classes.md` (Bloco explícito de Proibições Anti-Overengineering):**
  - Proibido criar classe com `__call__` sem estado/dependências injetadas apenas para encapsular lógica curta (usar função nomeada).
  - Proibido criar wrappers sem comportamento próprio sobre tipos da stdlib (`list`, `dict`, `TextIO`, `Path`).
  - Proibido criar `Protocol`, `Factory` ou `Null Object` com implementação única fora de fronteira de I/O testável.
  - Proibido fragmentar uma mesma responsabilidade em micro-arquivos só por simetria ou criar micro-métodos `_build_*` triviais de 1–2 linhas para cada atributo no `__init__`.
- **`dtos_and_models.md`:** reescrever com a distinção clara entre `dtos.py`, `models.py` e `protocols.py`, mantendo Pydantic `frozen=True` nas bordas de `application/`, `domain/` e `integrations/`, permitindo `domain/<grupo>/models.py` compartilhado e dispensando DTOs em `utils/`.
- **`config_and_globals.md`:** recomendar `pydantic-settings` quando houver `.env`/env vars e permitir `pydantic.BaseModel(frozen=True)` injetado via `SharedContext` quando a configuração for simples; **flexibilizar explicitamente constantes globais imutáveis e enums em `constants.py`**, mantendo proibição estrita apenas para **estado global mutável**.
- **`exceptions.md`:** atualizar referência de `BaseOrchestrator` para `BaseUseCase` em `application/` e tornar `exceptions.py` explicitamente opcional (criar apenas quando houver exceções locais reais).
- **`task_isolation.md`:**
  - **Rastreabilidade empilhada no topo do arquivo:** remover `# sdd-task:` acima de cada `class`/`def`, mantendo-o apenas no **cabeçalho do arquivo** como lista cumulativa (uma linha `# sdd-task: <caminho>` por task que contribuiu para o arquivo).
  - **Isolamento por escopo explícito (mais sensato):** suavizar *"1 task = arquivos `.py` novos"* para controle por escopo explícito declarado na `TASK.md`, mantendo a distinção clara entre `allowed_wiring_files` (edições rotineiras de composição/contexto/rotas/docs) e `allowed_existing_files` (edições em lógica existente destacadas para aprovação humana), e preservando o *fail-safe* de nunca alterar silenciosamente arquivos fora do escopo aprovado sem autorização do usuário.

### 3.5 Convenções de Testes (`testing_standard.md` + `testing.md` e `sdd-tdd`)
- **Separação Universal vs. Especialização (mesmo modelo de `architecture_standard/` vs. `architecture.md`):**
  - Criar **`docs/sdd_references/testing_standard.md`** 100% agnóstico e pronto para exportação (sem qualquer menção a `py-sdd-toolkit`, `state_machine`, `BlockedActionError`, ACI ou `uv run` hardcoded).
  - Enxugar **`docs/sdd_references/testing.md`** para atuar apenas como especialização local deste repositório estendendo `testing_standard.md` (guardando apenas os contratos específicos do toolkit, como sandboxes Git em `tmp_path` e contratos ACI/exit codes).
- **Espelhamento atualizado:** `tests/` espelha `src/<pacote>/` (`tests/<interface>/`, `tests/application/`, `tests/domain/`, `tests/integrations/`, `tests/utils/`).
- **Testes atômicos (1 comportamento / 1 `assert` por teste):** cada teste valida um único comportamento observável, usando **1 `assert` por teste** como regra padrão — admitindo mais de 1 `assert` apenas quando estritamente relacionados à verificação do mesmo estado/contrato resultante (ou preferindo comparação direta do DTO/objeto esperado).
- **Substituir o "alvo ~5 testes" por anti-bloat real:**
  - Remover o "alvo ~5 testes" (que induzia a IA a comprimir vários cenários em testes inchados).
  - Combater bloat proibindo testes de baixo valor (getters triviais, validações nativas de Pydantic/dataclass sem regra customizada, testes de métodos privados `_helper`) e incentivando `@pytest.mark.parametrize` para variações de entrada do mesmo comportamento.
  - Manter **~15 testes atômicos** apenas como **sinal de alerta de escopo da task** (indica que a task pode estar grande demais e merece revisão ou liberação explícita — **nunca** motivo para fundir comportamentos distintos no mesmo teste).

### 3.6 Hierarquia SDD ↔ Arquitetura, Âncoras de Spec, Unidades de Task e Nomenclatura
- **Numeração hierárquica nas pastas (Épico → Spec → Task):** adotar prefixo numérico progressivo de 2 dígitos nas pastas — mantendo os nomes canônicos dos arquivos `.md` (`IDEACAO.md`, `MOCK.md`, `SPEC.md`, `REVIEW.md`, `TASK.md`, `TESTS.md`) — para facilitar menções diretas com `@` e busca única sem colisão:
  - **Épico:** `specs/<EE>_<nome_epico>/` (com a branch Git seguindo o mesmo identificador `<EE>_<nome_epico>`, ex.: `01_meu_epico/`);
  - **Spec:** `specs/<EE>_<nome_epico>/<EE>_<SS>_<nome_spec>/` (ex.: `01_01_minha_spec/`);
  - **Task:** `specs/<EE>_<nome_epico>/<EE>_<SS>_<nome_spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/` (ex.: `01_01_01_minha_task/TASK.md` e `TESTS.md`).
  - Aplicável a novos épicos, specs e tasks (sem renomear retroativamente o épico/branch atual `proj_bootstrap` nem o histórico fechado de `01_contratos_cli`).
- **Mapeamento 1:1 da hierarquia SDD com a arquitetura (critérios puramente conceituais, sem contagem de linhas):**
  - **Épico (`specs/<EE>_<nome_epico>/`):** 1 iniciativa / módulo amplo do produto (1 branch Git de mesmo nome `<EE>_<nome_epico>`).
  - **Spec (`<EE>_<SS>_<nome_spec>/`) — Regra da Âncora Arquitetural Única (`sdd-ideation` / `sdd-planning`):** toda Spec deve ter **exatamente 1 Âncora Arquitetural**, escolhida entre **4 tipos objetivos** refletidos diretamente no código (nunca misturando > 1 âncora na mesma Spec):
    1. **Vertical (Feature):** ancorada em **exatamente 1 `application/use_cases/<caso_de_uso>/`** (+ exposição em `<interface>/` e apenas os módulos novos de `domain/`/`integrations/`/`utils/` exclusivos dela).
    2. **Interface / Front-end:** ancorada em **exatamente 1 página, tela ou fluxo visual complexo** (tipicamente com `requires_ui_mock: true`), isolando a complexidade de UI/estado visual sem empilhar novos casos de uso pesados de backend na mesma Spec.
    3. **Fundação (Base / Motor / Integração Compartilhada):** ancorada em **exatamente 1 subsistema compartilhado** (ex.: 1 integração complexa `integrations/<recurso>/`, 1 motor de domínio reutilizável `domain/<grupo>/`, 1 camada base como `application/base/` **ou** `<interface>/` base, ou 1 pacote de ativos compartilhados como `resources/`), sem empilhar casos de uso consumidores nem misturar 2 subsistemas de fundação distintos.
    4. **Transversal (Governança / Docs / Design System / Infra):** ancorada em **1 ativo transversal coeso** (ex.: padrão arquitetural + skills, Design System base, CI/deploy).
  - **Task (`<EE>_<SS>_<TT>_<nome_task>/`) — Regra da Unidade Arquitetural Natural Única (`sdd-breakdown`):**
    - Toda `task_type: task` corresponde a **no máximo 1 das 5 unidades naturais** da arquitetura:
      1. `1` operação de domínio (`domain/<grupo>/<operacao>/` inteira: `dtos` + `models` + `protocols` + `constants` + `exceptions` + `service`);
      2. `1` integração coesa (`integrations/<recurso>/` inteira: `dtos` + `models` + `constants` + `exceptions` + `client`);
      3. `1` módulo coeso de utilitários (`utils/<tema>.py`);
      4. `1` caso de uso (`application/use_cases/<caso_de_uso>/` inteiro: `dtos` + `composer` + `use_case`) — **teto rígido: nunca > 1 caso de uso por task**;
      5. `1` borda/unidade de interface (`<interface>/`: comando/endpoint/handler com lógica própria de parsing/formatação, ou 1 seção/organismo/página de UI em Specs de Front-end).
    - **Anti-Micro-Task (quando fundir):** proibido criar task exclusiva para artefatos passivos sem comportamento próprio (ex.: só `constants.py`, só `exceptions.py` ou só `dtos.py` sem quem os use — nascem junto da unidade que os define, salvo contratos fundacionais compartilhados em Spec de Fundação); wiring trivial de interface sem lógica própria entra na própria task do caso de uso.
    - **Anti-Macro-Task (quando quebrar):** nunca > 1 unidade natural por task, nunca > 1 caso de uso por task, e nunca empilhar múltiplas camadas complexas na mesma task (seguir DAG de dentro para fora); se uma unidade demandar > ~15 testes atômicos, revisar se ela deve ser dividida.
- **Mapa Arquitetural e DI explícito na `TASK.md`:** tasks de código (`task_type: task`) passam a declarar um bloco enxuto e adaptado à camada alvo — explicitando, quando for caso de uso, qual é o `UseCase` (`Input` → `Output`), o que o `Composer` consome de `SharedContext`, quais clients/serviços instancia e qual o mapa de DI (`Protocol` ← `Client` → `DomainService` → `UseCase`); e nas demais camadas, os contratos de entrada/saída, protocolos e consumidor/recurso correspondente.
- **Mapa de componentes por camada na `SPEC.md` (`sdd-planning`):** a seção de *Arquitetura e Componentes* da `SPEC.md` declara explicitamente o tipo de Âncora da Spec e lista os Casos de Uso (`application/use_cases/`), Serviços de Domínio (`domain/`), Clients de Integração (`integrations/`), Utilitários (`utils/`) ou Páginas/Componentes (`<interface>/`) envolvidos, permitindo que o `sdd-breakdown` traduza o desenho diretamente em um DAG limpo de unidades naturais.

### 3.7 Agnosticismo do Bundle, Caminho Canônico `docs/sdd_references/` e Alinhamento das Skills
- **Agnosticismo total de todos os ativos exportáveis:**
  - Remover todas as menções a `sdd-notes-reference`, `py-sdd-toolkit`, `py_sdd_toolkit` e ao bootstrap específico deste repositório de todas as skills universais (`sdd-*`) e documentos universais (`architecture_standard/`, `code_conventions/`, `testing_standard.md`). A orientação para consultar `sdd-notes-reference` permanece exclusivamente no `AGENTS.md` local deste repositório.
  - Adotar redação neutra para o modo manual nas skills de etapa (evitando frases presas ao bootstrap como *"a CLI determinística sdd ainda não existe"*).
- **Padronização do caminho canônico `docs/sdd_references/` (já neste repositório):**
  - Migrar `docs/references/` → `docs/sdd_references/` neste repositório, padronizando todas as referências internas entre os documentos universais e nas skills `.agents/skills/sdd-*` para `docs/sdd_references/` (ou consulta via `AGENTS.md` / `CLAUDE.md`), eliminando a necessidade de reescrita cirúrgica de paths durante o empacotamento em `03_init_projeto`.
  - Atualizar os ponteiros de caminho em `AGENTS.md` (e `CLAUDE.md`) e apenas o ponteiro de caminho em `toolkit-create-command/SKILL.md` (sem alterar o conteúdo técnico da `01_contratos_cli`).
- **Checklist de Auditoria:** atualizar `docs/sdd_references/architecture_standard/checklist.md` refletindo a nova topologia (`application/`, `domain/`, `integrations/`, `utils/`), `BaseComposer`/`BaseUseCase`, `client.py`, separação `dtos.py`/`models.py`/`protocols.py`/`constants.py`, fachada em 1 nível, SRP/OCP, função vs `__call__` e incluindo uma seção objetiva de **"Simplicidade e Anti-Overengineering"** para equilibrar a auditoria do `sdd-architecture-check` / `sdd-review`.

### 3.8 Inventário Explícito de Documentos e Skills Impactados

#### Documentos em `docs/sdd_references/` (migrados de `docs/references/`) e Raiz
- **`docs/sdd_references/architecture_standard/` (4 arquivos — todos 100% agnósticos):**
  - `README.md` — nova topologia (`<interface>/`, `application/`, `domain/`, `integrations/`, `utils/`), direção de dependências, tabela de arquivos por papel e remoção de menção a `py-sdd-toolkit`.
  - `app_layer.md` → **renomear para `application_layer.md`** — `SharedContext`, `BaseComposer` (`composer.py`), `BaseUseCase` *stateless* (remoção de `BaseOrchestrator`), fluxo de exceções e múltiplos fronts.
  - `services_modules.md` → **renomear para `modules_and_layers.md`** — regras calibradas por camada (`domain/` com `models.py`/`constants.py` de grupo, `integrations/` com `client.py`/`dtos.py`, `utils/` com tipos básicos), fachada em 1 nível e arquivos canônicos por papel.
  - `checklist.md` — atualizar seções 1–6 para a nova topologia/nomenclatura + adicionar seção **"Simplicidade e Anti-Overengineering"**.
- **`docs/sdd_references/code_conventions/` (8 arquivos — todos 100% agnósticos):**
  - `README.md` — atualizar índice de Progressive Disclosure (`dtos.py`, `models.py`, `protocols.py`, `constants.py`) e ponteiros `docs/sdd_references/`.
  - `granularity.md` — SRP + OCP como critério primário, tamanho apenas como alerta, desambiguação entre micro-fragmentação proibida e arquivos canônicos curtos por papel.
  - `classes.md` — adicionar bloco de **Proibições Anti-Overengineering**.
  - `functions_and_methods.md` — regra **`__call__` como roteiro semântico vs função nomeada** para operações simples e curtas.
  - `dtos_and_models.md` — distinção objetiva entre `dtos.py`, `models.py` (incluindo compartilhado em `domain/<grupo>/models.py`) e `protocols.py`; dispensa de DTOs em `utils/`.
  - `config_and_globals.md` — `pydantic-settings` recomendado (com `BaseModel(frozen=True)` aceito quando simples) + liberação explícita de **`constants.py`** (enums e constantes globais estritamente imutáveis).
  - `exceptions.md` — atualizar `BaseOrchestrator` → `BaseUseCase` (`application/`) e reforçar `exceptions.py` opcional.
  - `task_isolation.md` — `# sdd-task:` empilhado no topo do arquivo, formato `specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/`, e isolamento por escopo explícito mantendo `allowed_wiring_files` + `allowed_existing_files`.
- **Testes (2 arquivos):**
  - **`docs/sdd_references/testing_standard.md` (novo, 100% agnóstico):** espelhamento genérico (`application/`, `domain/`, `integrations/`, `utils/`), testes atômicos (1 comportamento / 1 `assert`), remoção do "alvo ~5 testes", anti-bloat real + `@pytest.mark.parametrize`, alerta de escopo em ~15 testes, isolamento por camada e ciclo TDD com SHA-256.
  - **`docs/sdd_references/testing.md` (especialização enxuta do repo):** referencia e estende `testing_standard.md` mantendo apenas especificidades locais do `py-sdd-toolkit` (sandboxes `tmp_path` com Git e contratos ACI/exit codes).
- **Apenas realocação/ponteiro de caminho (sem alteração de regras da `01_contratos_cli`):**
  - `docs/references/architecture.md` → `docs/sdd_references/architecture.md` (conteúdo técnico da `01_contratos_cli` preservado intacto).
  - `AGENTS.md` (e `CLAUDE.md`) — atualizar apenas os links `docs/references/` → `docs/sdd_references/` e incluir referência a `testing_standard.md`.

#### Skills em `.agents/skills/` (11 skills universais alteradas + 1 ponteiro em skill interna; 2 intocadas)
- **Skills universais alteradas e desacopladas (11 skills):**
  1. `sdd-workflow/SKILL.md` — estrutura hierárquica `specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/`, `docs/sdd_references/`, redação neutra do modo manual e remoção de `sdd-notes-reference`/`py-sdd-toolkit`.
  2. `sdd-ideation/SKILL.md` — estrutura `specs/<EE>_<epico>/<EE>_<SS>_<spec>/`, **Regra da Âncora Arquitetural Única** (4 tipos objetivos: Vertical, Interface/Front-end, Fundação, Transversal), `docs/sdd_references/` e remoção de `sdd-notes-reference`.
  3. `sdd-ui-mock/SKILL.md` — atualizar caminho `docs/references/design-system.md` → `docs/sdd_references/` (via `AGENTS.md`) e redação neutra do modo manual.
  4. `sdd-planning/SKILL.md` — estrutura `specs/<EE>_<epico>/<EE>_<SS>_<spec>/`, atualizar termos (`application/`, `BaseUseCase`/`BaseComposer`), declarar **Âncora Arquitetural** e mapa de componentes por camada na seção 3 da `SPEC.md`, `docs/sdd_references/` e remoção de `sdd-notes-reference`.
  5. `sdd-breakdown/SKILL.md` — `tasks/<EE>_<SS>_<TT>_<nome_task>/`, **Regra da Unidade Arquitetural Natural Única** (no máximo 1 das 5 unidades; teto rígido de 1 caso de uso; anti-micro-task / anti-macro-task), bloco **"Mapa Arquitetural e DI"** na `TASK.md`, remoção de "5 a 10 testes", `docs/sdd_references/` e remoção de `sdd-notes-reference`.
  6. `sdd-create-use-case/SKILL.md` — nova anatomia `application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`; sem `orchestrator.py`), referências a `docs/sdd_references/architecture_standard/application_layer.md`, `domain/`, `integrations/` e `protocols.py`.
  7. `sdd-tdd/SKILL.md` — testes atômicos (1 comportamento / 1 `assert`), remoção do "alvo 5", anti-bloat real + `@pytest.mark.parametrize`, alerta em ~15 testes, `# sdd-task:` no topo do arquivo, escopo explícito e `docs/sdd_references/`.
  8. `sdd-implementation/SKILL.md` — `# sdd-task:` empilhado no cabeçalho, `tasks/<EE>_<SS>_<TT>_<nome_task>/`, `protocols` no lugar de `ports`, escopo explícito (`allowed_wiring_files` / `allowed_existing_files`), `docs/sdd_references/` e remoção de `sdd-notes-reference`.
  9. `sdd-architecture-check/SKILL.md` — novos nomes dos subguias (`application_layer.md`, `modules_and_layers.md`), `BaseUseCase`/`BaseComposer` (remover `BaseOrchestrator`), `docs/sdd_references/` e auditoria da nova seção **"Simplicidade e Anti-Overengineering"** do `checklist.md`.
  10. `sdd-review/SKILL.md` — alinhar consolidação de achados anti-overengineering vindos do `sdd-architecture-check`, `docs/sdd_references/` e redação neutra.
  11. `sdd-refactor/SKILL.md` — alinhar terminologia (`protocol` no lugar de `port`), `docs/sdd_references/` e redação neutra.
- **Apenas atualização de ponteiro de caminho (1 skill interna):**
  - `toolkit-create-command/SKILL.md` — atualizar somente links `docs/references/` → `docs/sdd_references/` sem alterar o conteúdo técnico da `01_contratos_cli`.
- **Intocadas nesta spec (2 skills):**
  - `sdd-code-discovery/SKILL.md` (já 100% agnóstica e sem paths fixos de `docs/references/`);
  - `sdd-notes-reference/SKILL.md` (temporária/histórica do bootstrap deste repositório).

## 4. Fora de Escopo
- Refatoração do código Python concreto atual do `py-sdd-toolkit` em `src/` e `tests/` (será tratada em spec/refactor posterior dedicado, que alinhará o toolkit ao padrão calibrado aqui).
- Alterações na especificação interna do código atual do toolkit em `docs/references/architecture.md` que entrem em conflito com o código já implementado na `01_contratos_cli`.
- Renomeação retroativa do épico/branch atual (`proj_bootstrap`), das specs já criadas nele e das tasks já fechadas em `specs/proj_bootstrap/01_contratos_cli/tasks/`.
- Empacotamento do bundle `src/py_sdd_toolkit/resources/` e implementação do comando `sdd init` (escopo de `03_init_projeto`, que já passará a empacotar o padrão calibrado por esta spec).

## 5. Restrições e Riscos
- **Risco de afrouxar demais e voltar a gerar God Classes:** mitigado mantendo intactas as fronteiras entre camadas (`<interface>` / `application` / `domain` / `integrations` / `utils`), `mypy --strict`, DTOs `frozen=True` nas bordas de `application`/`domain`/`integrations`, SRP/OCP explícito e alertas objetivos no `checklist.md`.
- **Risco de dessincronia temporária entre o padrão universal e o código atual do `py-sdd-toolkit`:** explícito e controlado — o código atual do toolkit segue a `01_contratos_cli` (com `app/`, `BaseContainer`, `BaseOrchestrator`) e será alinhado em uma spec de refactor dedicada depois desta.
- **Impacto nas specs seguintes:** `03_init_projeto` e `04_autodocumentacao_readme_dominio` já possuem `needs_review: true` e absorverão o padrão calibrado (inclusive a avaliação de quebra por Âncora Arquitetural) quando passarem por `sdd-planning`.
