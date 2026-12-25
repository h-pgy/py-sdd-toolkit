# Configuração, Constantes e Estado Global (`config`, `constants.py`)

Regras ao lidar com variáveis de ambiente, configurações, constantes imutáveis e estado compartilhado:

- **Configuração centralizada e tipada:**
  - Recomenda-se **`pydantic-settings` (`BaseSettings`)** com `frozen=True` e validação *fail-fast* na inicialização quando o projeto carregar configurações a partir de `.env` ou variáveis de ambiente;
  - Quando a configuração for simples e não depender de variáveis de ambiente, **`pydantic.BaseModel` (`frozen=True`)** injetado via `SharedContext` (`application/context.py`) é igualmente aceito.
- **Valores padrão sempre que possível:** defina *defaults* seguros e explícitos para configurações opcionais, exigindo como obrigatórias apenas entradas realmente indispensáveis (ex.: credenciais ou endpoints sem padrão seguro).
- **Proibido `os.environ` / `os.getenv` espalhado pelo código:** nenhum módulo de `domain/` (nem regras de negócio em geral) deve ler variáveis de ambiente diretamente. A instância de configuração é montada uma única vez no bootstrap / `SharedContext` (`application/context.py`) e repassada via injeção de dependência.
- **Constantes imutáveis liberadas (`constants.py`):** enums (`Enum`, `StrEnum`) e constantes globais estritamente imutáveis (`Final`, literais, `tuple`, `frozenset`, `MappingProxyType`) são explicitamente permitidos em `constants.py` — inclusive em `domain/<grupo>/constants.py` para constantes compartilhadas de um mesmo grupo (ver [../architecture_standard/modules_and_layers.md](../architecture_standard/modules_and_layers.md)).
- **Vedação estrita a estado global mutável:** é estritamente proibido manter variáveis globais mutáveis (`list`, `dict`, `set`, caches ou instâncias mutáveis) no nível de módulo. Todo estado compartilhado deve ser explicitamente injetado (ex.: via `SharedContext` e `__init__`); o padrão *singleton* só é permitido quando fizer sentido explícito para o domínio/negócio, nunca como atalho para evitar injeção de dependência.
