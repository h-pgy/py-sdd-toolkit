---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on:
  - 00_03_01_fluxo_e_estado
allowed_wiring_files:
  - guidelines/py_sdd_toolkit/testing_standard.md
  - guidelines/py_sdd_toolkit/architecture_standard/README.md
  - guidelines/py_sdd_toolkit/architecture_standard/application_layer.md
  - guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md
  - guidelines/py_sdd_toolkit/architecture_standard/checklist.md
  - guidelines/py_sdd_toolkit/code_conventions/classes.md
  - guidelines/py_sdd_toolkit/code_conventions/dtos_and_models.md
  - guidelines/py_sdd_toolkit/code_conventions/exceptions.md
  - guidelines/py_sdd_toolkit/code_conventions/functions_and_methods.md
allowed_existing_files: []
fast_track: false
---

# Task 03: Padrão de Código sem Contradição

## 1. Objetivo
Deixar uma regra só onde hoje os guias dizem duas coisas. É contra este padrão que o código será refeito.

**Unidade:** o padrão universal em `guidelines/py_sdd_toolkit/`.

## 2. Dependências Prévias
- `00_03_01_fluxo_e_estado`: edita alguns dos mesmos arquivos.

## 3. Código Existente Relacionado
Os arquivos e linhas estão em cada bloco da seção 5. Contexto em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md).

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/py_sdd_toolkit/
├── testing_standard.md            # [A] C1, C5 e C10
├── architecture_standard/
│   ├── README.md                  # [A] C1, C5 e C13
│   ├── application_layer.md       # [A] C1 e C4
│   ├── modules_and_layers.md      # [A] C3, C4, C5 e C9
│   └── checklist.md               # [A] C1, C3, C5 e C9
└── code_conventions/
    ├── classes.md                 # [A] C4
    ├── dtos_and_models.md         # [A] C3 e C4
    ├── exceptions.md              # [A] C1
    └── functions_and_methods.md   # [A] C3
```

## 5. Contratos e Snippets

Cada bloco mostra o trecho exato que sai (`-`) e o que entra (`+`). Caminhos a partir de `guidelines/py_sdd_toolkit/`.

### C1. Quem traduz exceção
Hoje os guias centralizam tudo em `BaseUseCase`, e as skills mandam cada caso de uso traduzir. Fica assim: o caso de uso traduz só o que tem significado de negócio; a base converte em resultado e captura o inesperado.

```diff
@@ architecture_standard/README.md:21
- herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`; a captura e o mapeamento uniforme ficam centralizados em `BaseUseCase`.
+ herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`. O caso de uso traduz a que tem significado de negócio para uma exceção de `application/`; `BaseUseCase` converte exceções de `application/` em resultado e captura as inesperadas.

@@ architecture_standard/application_layer.md:12
- logging estruturado) e captura/mapeamento uniforme de exceções vindas de `domain/` e `integrations/`.
+ logging estruturado), conversão das exceções de `application/` em resultado e captura das inesperadas.

@@ architecture_standard/application_layer.md:40
- - **`application/`:** a captura e o mapeamento uniforme das exceções provenientes de `domain/` e `integrations/` (bem como falhas inesperadas) ficam centralizados no `BaseUseCase`, convertendo-as de forma previsível para o contrato de saída da aplicação antes de retornar à interface (ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).
+ - **`use_case.py`:** traduz para uma exceção de `application/` só a que tem significado de negócio (ex.: `FileNotFoundError` vira "spec não encontrada"). As outras sobem sem `try/except`.
+ - **`BaseUseCase`:** converte exceções de `application/` no contrato de saída e captura as inesperadas como erro interno (ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).

@@ code_conventions/exceptions.md:9
- - **Captura e mapeamento centralizados em `BaseUseCase`:** operações de `domain/` e `integrations/` lançam exceções explícitas; a captura uniforme, o logging estruturado e o mapeamento para o contrato de saída da aplicação ficam centralizados em `BaseUseCase` (ver [../architecture_standard/application_layer.md](../architecture_standard/application_layer.md)).
+ - **Tradução no caso de uso, captura na base:** `domain/` e `integrations/` lançam; `use_case.py` traduz só a exceção com significado de negócio; `BaseUseCase` converte em resultado, registra o log e captura o inesperado (ver [../architecture_standard/application_layer.md](../architecture_standard/application_layer.md)).

@@ architecture_standard/checklist.md:47
- - [ ] A captura e o mapeamento uniforme de exceções vindas de `domain/` e `integrations/` (bem como falhas inesperadas) ficam centralizados em `BaseUseCase`.
+ - [ ] `use_case.py` traduz só as exceções com significado de negócio; a conversão em resultado e a captura do inesperado ficam em `BaseUseCase`.

@@ testing_standard.md:52
- validando coordenação, mapeamento uniforme de exceções e
+ validando coordenação, tradução de exceções e
```

### C3. DTO sempre em `domain/`
Os guias tratam `dtos.py` como opcional e, em outro ponto, como obrigatório na fronteira de `domain/`. Vale o obrigatório, também para função curta.

```diff
@@ architecture_standard/modules_and_layers.md:7
- ## 1. Papéis Canônicos de Arquivo (Sempre Opcionais)
+ ## 1. Papéis Canônicos de Arquivo (Opcionais, Exceto `dtos.py` em `domain/`)

@@ code_conventions/dtos_and_models.md:3
- (todos opcionais — crie cada arquivo apenas quando houver conteúdo real)
+ (opcionais, exceto `dtos.py` em `domain/`; crie os demais apenas quando houver conteúdo real)

@@ architecture_standard/modules_and_layers.md:40
- **devem** ser funções nomeadas em vez de classes cerimoniais com `__call__` (ver
+ **devem** ser funções nomeadas em vez de classes cerimoniais com `__call__`. A fronteira é a mesma da classe: `def <operacao>(input_dto: <Operacao>Input) -> <Operacao>Output` (ver

@@ code_conventions/functions_and_methods.md:8
- **devem** ser funções nomeadas, nunca classes cerimoniais com `__call__`.
+ **devem** ser funções nomeadas, nunca classes cerimoniais com `__call__`. Em `domain/`, a função também recebe e devolve DTO, mesmo com um campo só.

@@ architecture_standard/checklist.md:35
- Os papéis canônicos opcionais (`dtos.py`, `models.py`, `protocols.py`, `constants.py`, `exceptions.py`) são criados
+ Os papéis canônicos opcionais (`models.py`, `protocols.py`, `constants.py`, `exceptions.py` e, fora de `domain/`, `dtos.py`) são criados

@@ architecture_standard/checklist.md:39
- (~10–15 linhas, sem DI) são funções nomeadas.
+ (~10–15 linhas, sem DI) são funções nomeadas; as duas formas recebem e devolvem DTO.
```

### C4. `Protocol` em caso de uso
O caso de uso que chama um client direto é testado com fake. Sem `Protocol`, o fake só passa no mypy se herdar do client real. Por isso ele passa a poder ter `protocols.py`.

```diff
@@ architecture_standard/modules_and_layers.md:13
- para fronteiras de I/O no `domain/` (ou polimorfismo real com múltiplas implementações).
+ para fronteiras de I/O em `domain/` ou em caso de uso que chama um client direto (ou polimorfismo real com múltiplas implementações).

@@ code_conventions/dtos_and_models.md:5
- exclusivamente para **fronteiras de I/O testáveis no `domain/`** ou para
+ exclusivamente para **fronteiras de I/O testáveis** (em `domain/` ou em caso de uso que chama um client direto) ou para

@@ code_conventions/classes.md:17
- para isolar I/O/dependências externas testáveis no `domain/` ou quando
+ para isolar I/O testável (em `domain/` ou em caso de uso que chama um client direto) ou quando

@@ architecture_standard/application_layer.md:33
- mantendo `self` livre de estado mutável entre execuções.
+ mantendo `self` livre de estado mutável entre execuções. Se chama um client direto, declara o contrato em `protocols.py`, para o *fake* do teste não herdar do client.

@@ architecture_standard/application_layer.md:26
-         ├── composer.py            # BaseComposer -> build() -> BaseUseCase
+         ├── protocols.py           # Opcional: contrato do client que o caso de uso chama direto
+         ├── composer.py            # BaseComposer -> build() -> BaseUseCase

@@ architecture_standard/checklist.md:28
- `use_case.py` (herda de `BaseUseCase`) e `dtos.py` (opcional quando reutilizar DTOs existentes).
+ `use_case.py` (herda de `BaseUseCase`), `dtos.py` (opcional quando reutilizar DTOs existentes) e `protocols.py` (opcional, para client chamado direto).

@@ architecture_standard/modules_and_layers.md:51
- (protocolos de abstração de I/O vivem no consumidor em `domain/`, quando necessário)
+ (protocolos de abstração de I/O vivem no consumidor, em `domain/` ou no caso de uso, quando necessário)
```

### C5. Regra comum a duas operações
Uma operação não importa outra, o grupo só guarda dados e `utils/` não aceita regra de negócio. Regra usada por duas operações não tinha lugar. Passa a ter: `domain/<grupo>/shared/<nome>/`.

```diff
@@ architecture_standard/modules_and_layers.md:33
- - **Compartilhamento controlado em `domain/<grupo>/`:** o pacote do grupo pode conter exclusivamente `models.py` e `constants.py` compartilhados entre operações daquele mesmo grupo (somente dados, invariantes, enums e constantes imutáveis; proibido colocar serviços ou I/O).
+ - **Compartilhamento controlado em `domain/<grupo>/`:** o grupo compartilha dados em `models.py` e `constants.py` (somente dados, invariantes, enums e constantes imutáveis) e comportamento em `shared/<nome>/`. Nada além disso.
+ - **Comportamento comum (`domain/<grupo>/shared/<nome>/`):** regra usada por duas ou mais operações do mesmo grupo.
+   - Tem a anatomia e a qualidade de uma operação: fachada com `__all__`, `dtos.py` obrigatório, `service.py` (função nomeada ou classe callable, pelo mesmo critério) e testes próprios. O `shared/__init__.py` fica vazio.
+   - Só as operações do próprio grupo importam. Outro grupo, `application/` e `<interface>/`, nunca. Os DTOs dele também não aparecem no DTO de saída da operação.
+   - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros. Nunca uma operação nem outro item de `shared/`.
+   - Não faz I/O nem tem `protocols.py`: a operação lê os dados pelo Protocol dela e os passa no DTO.
+   - Nasce quando a segunda operação precisa, com o nome do que faz (nunca `helpers`, `common` ou `utils`).

@@ architecture_standard/modules_and_layers.md:35
-   - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros — nunca
+   - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca

@@ architecture_standard/README.md:19
- podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib
+ podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib

@@ architecture_standard/README.md:70
- | `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros |
+ | `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros |

@@ architecture_standard/checklist.md:20
- importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros — nunca
+ importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca

@@ architecture_standard/checklist.md:37
- - [ ] `domain/<grupo>/` compartilha exclusivamente `models.py` e/ou `constants.py` (dados, invariantes, enums e constantes imutáveis; proibido serviços ou I/O).
+ - [ ] `domain/<grupo>/` compartilha só dados (`models.py`, `constants.py`) e comportamento em `shared/<nome>/`, que tem DTOs, não faz I/O e só é importado por operações do próprio grupo.

@@ testing_standard.md:28
- - Cada operação de `domain/<grupo>/<operacao>/`, caso de uso
+ - Cada operação de `domain/<grupo>/<operacao>/`, item de `domain/<grupo>/shared/<nome>/`, caso de uso
```

Exemplo de uso, já conferido com ruff e mypy na configuração do projeto. A operação faz o I/O, e o item de `shared/` decide:

```python
# domain/gates/shared/check_test_hashes/service.py
def check_test_hashes(input_dto: CheckTestHashesInput) -> CheckTestHashesOutput:
    current = {item.path: item.sha256 for item in input_dto.current}
    changed = tuple(
        item.path for item in input_dto.expected if current.get(item.path) != item.sha256
    )
    return CheckTestHashesOutput(changed=changed)


# domain/gates/allow_implementation/service.py
class AllowImplementation:
    def __init__(self, *, reader: TestHashReaderProtocol) -> None:
        self._reader = reader

    def __call__(self, input_dto: AllowImplementationInput) -> AllowImplementationOutput:
        current = self._reader.read(tuple(item.path for item in input_dto.expected))
        check = check_test_hashes(
            CheckTestHashesInput(expected=input_dto.expected, current=current)
        )
        return AllowImplementationOutput(allowed=not check.changed, changed_tests=check.changed)
```

O exemplo explica a regra aqui. Não entra nos guias, para não aumentar a leitura.

### C9, C10 e C13. Redação
Subpacote interno faz parte da unidade; o teste de uma operação fica na pasta dela; a arquitetura é obrigatória, e não recomendada.

```diff
@@ architecture_standard/modules_and_layers.md:23
- - Apenas a **própria unidade** mantém fachada pública
+ - Apenas a **própria unidade** (com os subpacotes internos dela) mantém fachada pública

@@ architecture_standard/checklist.md:36
- somente a própria unidade mantém `__init__.py`
+ somente a própria unidade (com os subpacotes internos dela) mantém `__init__.py`

@@ testing_standard.md:22
- # Testes unitários puros (<grupo>/test_<operacao>.py)
+ # Testes unitários puros (<grupo>/<operacao>/test_<operacao>.py)

@@ architecture_standard/README.md:3
- **arquitetura padrão recomendada para projetos Python que adotam o fluxo SDD**
+ **arquitetura padrão obrigatória para projetos Python que adotam o fluxo SDD**
```

## 6. Critérios Objetivos de Conclusão

1. Todos os blocos foram aplicados, cada um no único lugar em que o trecho aparece.
2. Uma busca por `ficam centralizad`, `Sempre Opcionais`, `todos opcionais`, `<grupo>/test_<operacao>` e `recomendada para projetos` em `guidelines/py_sdd_toolkit/` não encontra as regras antigas.
3. Nenhum link relativo em `guidelines/` está quebrado.
4. `git diff --stat -- src tests pyproject.toml` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera documentação.
