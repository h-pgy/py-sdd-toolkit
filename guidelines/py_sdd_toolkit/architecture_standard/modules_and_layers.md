# Módulos e Camadas: `domain/`, `integrations/` e `utils/`

Guia detalhado dos papéis canônicos de arquivo, fachada em 1 nível e rigor graduado entre `domain/`, `integrations/` e `utils/`.

---

## 1. Papéis Canônicos de Arquivo (Opcionais, Exceto `dtos.py` em `domain/`)

Crie cada arquivo somente quando houver conteúdo conceitual real — nunca crie arquivos vazios ou fragmentados por mera simetria:

- **`dtos.py`:** envelopes tipados e imutáveis de fronteira (`<Operacao>Input`, `<Operacao>Output`, `pydantic.BaseModel(frozen=True)`).
- **`models.py`:** entidades, *value objects* e estruturas de dados do negócio (`BaseModel(frozen=True)` quando valida/serializa; `@dataclass(frozen=True)` para estruturas internas leves).
- **`protocols.py`:** contratos de comportamento via `typing.Protocol` para fronteiras de I/O em `domain/` ou no caso de uso (ou polimorfismo real com múltiplas implementações).
- **`constants.py`:** enums (`Enum`/`StrEnum`) e constantes globais estritamente imutáveis (`Final`, `tuple`, `frozenset`, `MappingProxyType`, literais).
- **`exceptions.py`:** exceções locais herdando da stdlib Python (em `domain/` e `integrations/`) ou da hierarquia de `application/`.

Consulte [../code_conventions/dtos_and_models.md](../code_conventions/dtos_and_models.md), [../code_conventions/config_and_globals.md](../code_conventions/config_and_globals.md) e [../code_conventions/exceptions.md](../code_conventions/exceptions.md) para detalhes de escrita.

---

## 2. Fachada em 1 Nível Apenas (`__init__.py` + `__all__`)

- Apenas a **própria unidade** (com os subpacotes internos dela) mantém fachada pública via `__init__.py` com `__all__` explícito (ex.: `application/use_cases/<caso_de_uso>/__init__.py`, `domain/<grupo>/<operacao>/__init__.py`, `integrations/<recurso>/__init__.py`).
- **Pacotes agrupadores ficam vazios por padrão** (`application/`, `domain/`, `domain/<grupo>/`, `domain/<grupo>/shared/`, `integrations/`, `<interface>/`), evitando fachadas em cascata (2º nível).
- **Importação estritamente limpa:** proibido `import *`, proibido exportar instâncias pré-criadas em `snake_case` e proibido executar I/O ou subprocessos em tempo de importação.

---

## 3. Camada `domain/` (Rigor Alto)

Regras de negócio puras, isoladas de infraestrutura e organizadas por `<grupo>/<operacao>/`:

- **Compartilhamento em `domain/<grupo>/`:** só dados imutáveis, em `models.py` e `constants.py`, e comportamento, em `shared/<nome>/`.
- **`domain/<grupo>/shared/<nome>/`:** regra usada por duas ou mais operações do grupo, com o nome do que faz (nunca `helpers`, `common` ou `utils`).
  - Segue a anatomia e as regras de uma operação, com testes próprios.
  - Pode importar outros itens de `shared/` do grupo, sem ciclo, mas nunca uma operação.
  - Só o próprio grupo o importa, além do `composer.py`, que o monta quando ele depende de I/O. Seus DTOs não aparecem na saída da operação.
- **Isolamento da operação (`domain/<grupo>/<operacao>/`):**
  - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca outras operações de `domain/`, nem `integrations/`, `application/` ou `<interface>/`.
  - Usa `dtos.py` (`frozen=True`) na fronteira (`<Operacao>Input` e `<Operacao>Output`), evitando `dict` genérico, múltiplos argumentos soltos ou vazamento de modelos externos.
  - Declara toda dependência externa ou de I/O por meio de `typing.Protocol` em `protocols.py`.
- **`service.py` — Classe Callable vs. Função Nomeada:**
  - Operações compostas ou com dependências injetadas no `__init__` usam uma classe callable em `service.py`: recebe dependências no `__init__`, executa via `__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output` como roteiro semântico e mantém auxiliares privados (`_helper`, sem expor outros métodos públicos além de `__call__`).
  - Operações puras, *stateless* (sem DI no `__init__`) e curtas (~10–15 linhas) **devem** ser funções nomeadas em vez de classes cerimoniais com `__call__` (ver [../code_conventions/classes.md](../code_conventions/classes.md) e [../code_conventions/functions_and_methods.md](../code_conventions/functions_and_methods.md)).
- Qualquer arquivo pode ser promovido a subpacote com `__init__.py` seguindo SRP + OCP (ver [../code_conventions/granularity.md](../code_conventions/granularity.md)).

---

## 4. Camada `integrations/` (Fronteira Tipada, Sem Cerimônia de DI)

Adaptadores para recursos externos (banco de dados, Git, filesystem, APIs HTTP, filas, subprocessos) organizados em `integrations/<recurso>/`:

- **Arquivo principal `client.py`:** admite classe com `__call__` ou métodos coesos do recurso, ou função simples quando a integração for direta.
- **DTOs pragmáticos:** mantém `dtos.py` tipados (`frozen=True`) para integrações estruturadas ou complexas, dispensando DTO wrapper de 1 campo para métodos triviais sobre um tipo básico.
- **Sem cerimônia de DI interna:** dispensa `composer.py` próprio e dispensa `protocols.py` interno para embrulhar o próprio `client.py` (protocolos de abstração de I/O vivem no consumidor, em `domain/` ou no caso de uso, quando necessário).
- **Exceções e dependências:** lança exceções semânticas herdando da stdlib Python (`exceptions.py` opcional) e importa apenas `utils/` e bibliotecas externas — nunca `domain/`, `application/` ou `<interface>/`.

---

## 5. Camada `utils/` (Pragmática)

Utilitários técnicos transversais sem regra de negócio:

- Admite função nomeada ou classe com `__call__` conforme a necessidade técnica.
- Dispensa `dtos.py`, `protocols.py` e fachada em múltiplos níveis.
- Opera preferencialmente com tipos básicos do Python ou tipos técnicos consolidados da stack (`Path`, `datetime`, `pandas`, `geopandas`, etc.); `constants.py` opcional.
- Importa apenas stdlib e bibliotecas técnicas básicas — nunca `integrations/`, `domain/`, `application/` ou `<interface>/`.
