---
status: done
task_type: chore
spec_version: 3
depends_on:
  - 00_03_01_fluxo_e_estado
allowed_existing_files:
  - guidelines/py_sdd_toolkit/testing_standard.md
  - guidelines/py_sdd_toolkit/architecture_standard/README.md
  - guidelines/py_sdd_toolkit/architecture_standard/application_layer.md
  - guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md
  - guidelines/py_sdd_toolkit/architecture_standard/checklist.md
  - guidelines/py_sdd_toolkit/code_conventions/classes.md
  - guidelines/py_sdd_toolkit/code_conventions/dtos_and_models.md
  - guidelines/py_sdd_toolkit/code_conventions/exceptions.md
  - guidelines/py_sdd_toolkit/code_conventions/functions_and_methods.md
---

# Task 03: Padrão de Código sem Contradição

## 1. Objetivo
Deixar uma regra só onde hoje os guias dizem duas coisas. É contra este padrão que o código será refeito.

**Unidade:** o padrão universal em `guidelines/py_sdd_toolkit/`.

## 2. Arquivos

```text
guidelines/py_sdd_toolkit/
├── testing_standard.md            # [A] C1, C5 e C10
├── architecture_standard/
│   ├── README.md                  # [A] C1, C4, C5, C9 e C13
│   ├── application_layer.md       # [A] C1 e C4
│   ├── modules_and_layers.md      # [A] C3, C4, C5 e C9
│   └── checklist.md               # [A] C1, C3, C4, C5 e C9
└── code_conventions/
    ├── classes.md                 # [A] C4
    ├── dtos_and_models.md         # [A] C3 e C4
    ├── exceptions.md              # [A] C1
    └── functions_and_methods.md   # [A] C3
```

## 3. Regras

Cada bloco mostra o trecho exato que sai (`-`) e o que entra (`+`). Caminhos a partir de `guidelines/py_sdd_toolkit/`.

### C1. Quem converte e quem captura exceção
O caso de uso converte a exceção que tem significado no projeto. O resto de `application/` também pode lançar erro semântico. A interface captura e padroniza todas. O formato da resposta é de cada projeto.

```diff
@@ architecture_standard/README.md:21
- herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`; a captura e o mapeamento uniforme ficam centralizados em `BaseUseCase`.
+ herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`. O caso de uso converte as que têm significado no projeto; a `<interface>/` captura e padroniza todas.

@@ architecture_standard/README.md:23
- aciona um caso de uso de `application/` e formata a saída, sem que
+ aciona um caso de uso de `application/` e formata a saída e os erros, sem que

@@ architecture_standard/application_layer.md:12
- template central de execução, pré-condições comuns (ex.: validação de estado, contexto, logging estruturado) e captura/mapeamento uniforme de exceções vindas de `domain/` e `integrations/`.
+ template central de execução e pré-condições comuns (ex.: validação de estado, contexto, logging estruturado).

@@ architecture_standard/application_layer.md:40
- - **`application/`:** a captura e o mapeamento uniforme das exceções provenientes de `domain/` e `integrations/` (bem como falhas inesperadas) ficam centralizados no `BaseUseCase`, convertendo-as de forma previsível para o contrato de saída da aplicação antes de retornar à interface (ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).
+ - **`application/` e `<interface>/`:** o caso de uso converte as que têm significado no projeto, e a interface captura todas (ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).

@@ code_conventions/exceptions.md:9
- - **Captura e mapeamento centralizados em `BaseUseCase`:** operações de `domain/` e `integrations/` lançam exceções explícitas; a captura uniforme, o logging estruturado e o mapeamento para o contrato de saída da aplicação ficam centralizados em `BaseUseCase` (ver [../architecture_standard/application_layer.md](../architecture_standard/application_layer.md)).
+ - **Conversão no caso de uso:** `use_case.py` converte a exceção padrão em uma de `application/`, com `raise ... from exc`, só quando ela tem significado no projeto (ex.: `FileNotFoundError` vira "pedido não encontrado"). As outras sobem como estão.
+ - **Erro semântico no resto de `application/`:** também é permitido, sobre o que é dele (ex.: na montagem da configuração, `KeyError` vira "variável de ambiente não definida").
+ - **Captura na `<interface>/`:** em um ponto só, ela captura todas e decide a resposta (ex.: status HTTP, exit code), o log e o destino do stacktrace.

@@ architecture_standard/checklist.md:18
- chamada ao caso de uso em `application/` e formatação de saída)
+ chamada ao caso de uso em `application/` e formatação de saída e de erros)

@@ architecture_standard/checklist.md:47
- - [ ] A captura e o mapeamento uniforme de exceções vindas de `domain/` e `integrations/` (bem como falhas inesperadas) ficam centralizados em `BaseUseCase`.
+ - [ ] `use_case.py` só converte exceção com significado no projeto, com `raise ... from exc`; a `<interface>/` captura e padroniza todas em um ponto só.

@@ testing_standard.md:52
- validando coordenação, mapeamento uniforme de exceções e
+ validando coordenação, conversão de exceções e
```

Exemplo, que não entra nos guias:

```python
# application/use_cases/<caso_de_uso>/use_case.py: converte a que tem significado
try:
    order = self._reader.read(input_dto.order_id)
except FileNotFoundError as exc:
    raise OrderNotFoundError(input_dto.order_id) from exc

# <interface>/: ponto único, padroniza todas
try:
    output = use_case.run(input_dto)
except ApplicationError as exc:  # tem significado: mensagem clara para quem chamou
    return self._respond_known_error(exc)
except Exception as exc:  # o resto: log com stacktrace e resposta de erro interno
    return self._respond_internal_error(exc)
```

### C3. DTO sempre em `domain/`
Os guias dizem que `dtos.py` é opcional e, em outro ponto, obrigatório em `domain/`. Vale o obrigatório para tudo o que a operação expõe. Auxiliar interno dispensa DTO e começa com `_`.

```diff
@@ architecture_standard/modules_and_layers.md:7
- ## 1. Papéis Canônicos de Arquivo (Sempre Opcionais)
+ ## 1. Papéis Canônicos de Arquivo (Opcionais, Exceto `dtos.py` em `domain/`)

@@ code_conventions/dtos_and_models.md:3
- (todos opcionais — crie cada arquivo apenas quando houver conteúdo real)
+ (opcionais, exceto `dtos.py` em `domain/`; crie os demais apenas quando houver conteúdo real)

@@ code_conventions/functions_and_methods.md:8
- **devem** ser funções nomeadas, nunca classes cerimoniais com `__call__`.
+ **devem** ser funções nomeadas, nunca classes cerimoniais com `__call__`. Em `domain/`, a função exposta recebe e devolve DTO, mesmo com um campo só; auxiliar interno dispensa DTO e sempre começa com `_`.

@@ architecture_standard/checklist.md:35
- Os papéis canônicos opcionais (`dtos.py`, `models.py`, `protocols.py`, `constants.py`, `exceptions.py`) são criados
+ Os papéis canônicos opcionais (`models.py`, `protocols.py`, `constants.py`, `exceptions.py` e, fora de `domain/`, `dtos.py`) são criados

@@ architecture_standard/checklist.md:39
- (~10–15 linhas, sem DI) são funções nomeadas.
+ (~10–15 linhas, sem DI) são funções nomeadas. Todo auxiliar interno começa com `_`.
```

### C4. `Protocol` em quem consome, montagem no composer
O contrato mora em quem consome, nunca em `integrations/`, e o `composer.py` injeta o client. Isso vale também para o caso de uso que chama um client direto: sem `Protocol`, o fake do teste teria de herdar do client real. Se o client devolve um tipo próprio, um adaptador na pasta do caso de uso converte.

```diff
@@ architecture_standard/modules_and_layers.md:13
- para fronteiras de I/O no `domain/` (ou polimorfismo real com múltiplas implementações).
+ para fronteiras de I/O em `domain/` ou no caso de uso (ou polimorfismo real com múltiplas implementações).

@@ code_conventions/dtos_and_models.md:5
- exclusivamente para **fronteiras de I/O testáveis no `domain/`** ou para
+ exclusivamente para **fronteiras de I/O testáveis** (em `domain/` ou em caso de uso que chama um client direto) ou para

@@ code_conventions/classes.md:17
- para isolar I/O/dependências externas testáveis no `domain/` ou quando
+ para isolar I/O testável ou quando

@@ architecture_standard/application_layer.md:26
-         ├── composer.py            # BaseComposer -> build() -> BaseUseCase
+         ├── protocols.py           # Só se chama um client direto: contrato desse client
+         ├── adapters.py            # Só se o tipo do client difere do Protocol
+         ├── composer.py            # BaseComposer -> build() -> BaseUseCase

@@ architecture_standard/checklist.md:28
- `use_case.py` (herda de `BaseUseCase`) e `dtos.py` (opcional quando reutilizar DTOs existentes).
+ `use_case.py` (herda de `BaseUseCase`), `dtos.py` (opcional quando reutilizar DTOs existentes), `protocols.py` (obrigatório se chama um client direto) e `adapters.py` (só se os tipos diferem).

@@ architecture_standard/application_layer.md:32
- injeta-os nos contratos `protocols.py` dos serviços de `domain/` e devolve o `UseCase` pronto via `build()`.
+ injeta-os nos contratos `protocols.py`, com o adaptador de `adapters.py` se os tipos diferem, e devolve o `UseCase` pronto via `build()`.

@@ architecture_standard/README.md:20
- - **Composição e execução *stateless* na camada `application/`:**
+ - **Portas e adaptadores:** `domain/` e `integrations/` não se conhecem. Quem consome declara o `Protocol` com os próprios tipos, e o `composer.py` injeta o client. Se o client devolve outro tipo, um adaptador em `adapters.py`, na pasta do caso de uso, só converte um no outro. Assim, trocar a integração não muda `domain/`.
+ - **Composição e execução *stateless* na camada `application/`:**

@@ architecture_standard/README.md:53
- │   │           ├── dtos.py            # Input e Output do caso de uso (opcional se reutilizar)
+ │   │           ├── dtos.py            # Input e Output do caso de uso (opcional se reutilizar)
+ │   │           ├── protocols.py       # Só se chama um client direto: contrato desse client
+ │   │           ├── adapters.py        # Só se o tipo do client difere do Protocol

@@ architecture_standard/modules_and_layers.md:51
- (protocolos de abstração de I/O vivem no consumidor em `domain/`, quando necessário)
+ (protocolos de abstração de I/O vivem no consumidor, em `domain/` ou no caso de uso, quando necessário)
```

### C5. Regra comum a duas operações
Regra usada por duas operações do mesmo grupo não tinha lugar, porque uma não importa a outra. Passa a morar em `domain/<grupo>/shared/<nome>/`.

```diff
@@ architecture_standard/modules_and_layers.md:33
- - **Compartilhamento controlado em `domain/<grupo>/`:** o pacote do grupo pode conter exclusivamente `models.py` e `constants.py` compartilhados entre operações daquele mesmo grupo (somente dados, invariantes, enums e constantes imutáveis; proibido colocar serviços ou I/O).
+ - **Compartilhamento em `domain/<grupo>/`:** só dados imutáveis, em `models.py` e `constants.py`, e comportamento, em `shared/<nome>/`.
+ - **`domain/<grupo>/shared/<nome>/`:** regra usada por duas ou mais operações do grupo, com o nome do que faz (nunca `helpers`, `common` ou `utils`).
+   - Segue a anatomia e as regras de uma operação, com testes próprios.
+   - Pode importar outros itens de `shared/` do grupo, sem ciclo, mas nunca uma operação.
+   - Só o próprio grupo o importa, além do `composer.py`, que o monta quando ele depende de I/O. Seus DTOs não aparecem na saída da operação.

@@ architecture_standard/modules_and_layers.md:35
-   - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros — nunca
+   - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca

@@ architecture_standard/README.md:19
- podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib
+ podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib

@@ architecture_standard/README.md:56
- # Regras de negócio puras (<grupo>/<operacao>/)
+ # Regras de negócio puras (<grupo>/<operacao>/ e <grupo>/shared/<nome>/)

@@ architecture_standard/README.md:70
- | `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros |
+ | `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros |

@@ architecture_standard/checklist.md:20
- importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros — nunca
+ importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca

@@ architecture_standard/checklist.md:37
- - [ ] `domain/<grupo>/` compartilha exclusivamente `models.py` e/ou `constants.py` (dados, invariantes, enums e constantes imutáveis; proibido serviços ou I/O).
+ - [ ] `domain/<grupo>/` compartilha só dados (`models.py`, `constants.py`) e comportamento em `shared/<nome>/`, que segue as regras de uma operação, não importa operação e só é importado pelo próprio grupo (sem ciclo) e pelo `composer.py`.

@@ testing_standard.md:28
- - Cada operação de `domain/<grupo>/<operacao>/`, caso de uso
+ - Cada operação de `domain/<grupo>/<operacao>/`, item de `domain/<grupo>/shared/<nome>/`, caso de uso
```

Exemplo, que não entra nos guias. O item de `shared/` decide, a operação lê pelo `Protocol` dela, o adaptador converte o tipo do client e o composer monta tudo:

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


# application/use_cases/start_implementation/adapters.py
class TestHashReaderAdapter:
    def __init__(self, *, client: FilesystemClient) -> None:
        self._client = client

    def read(self, paths: tuple[str, ...]) -> tuple[TestHash, ...]:
        return tuple(
            TestHash(path=item.path, sha256=item.digest) for item in self._client.hash_files(paths)
        )


# application/use_cases/start_implementation/composer.py
class StartImplementationComposer(BaseComposer):
    def build(self) -> StartImplementation:
        reader = TestHashReaderAdapter(client=self._context.filesystem)
        return StartImplementation(allow_implementation=AllowImplementation(reader=reader))
```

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

### Complemento da versão 3 (C4, C5 e C9)
Trechos que ainda diziam a regra antiga depois dos blocos acima. As linhas são as do arquivo já alterado por eles.

```diff
@@ architecture_standard/application_layer.md:11
- injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve
+ injeta-os nos protocolos (`protocols.py`) de quem os consome e devolve

@@ architecture_standard/checklist.md:29
- injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve
+ injeta-os nos protocolos (`protocols.py`) de quem os consome e devolve

@@ architecture_standard/README.md:23
- apenas a própria unidade mantém `__init__.py`
+ apenas a própria unidade (com os subpacotes internos dela) mantém `__init__.py`

@@ architecture_standard/modules_and_layers.md:24
- `domain/<grupo>/`, `integrations/`, `<interface>/`), evitando
+ `domain/<grupo>/`, `domain/<grupo>/shared/`, `integrations/`, `<interface>/`), evitando
```

## 4. Critérios de Conclusão

1. Todos os blocos foram aplicados, cada um no único lugar em que o trecho aparece.
2. Uma busca por `ficam centralizad`, `Sempre Opcionais`, `todos opcionais`, `<grupo>/test_<operacao>` e `recomendada para projetos` em `guidelines/py_sdd_toolkit/` não encontra as regras antigas.
3. Nenhum link relativo em `guidelines/` está quebrado.
4. `git diff --stat -- src tests pyproject.toml` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
