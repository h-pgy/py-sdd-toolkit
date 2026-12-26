# DTOs, Modelos e Protocolos (`dtos.py`, `models.py`, `protocols.py`)

Regras de separação conceitual entre envelopes de fronteira, estruturas de dados do negócio e contratos de comportamento (opcionais, exceto `dtos.py` em `domain/`; crie os demais apenas quando houver conteúdo real):

- **`protocols.py` (contratos de comportamento):** declara interfaces via `typing.Protocol` exclusivamente para **fronteiras de I/O testáveis** (em `domain/` ou em caso de uso que chama um client direto) ou para **polimorfismo real com duas ou mais implementações**. Proibido criar `Protocol` com implementação única fora de fronteira de I/O (ver [classes.md](classes.md)).
- **`dtos.py` (envelopes de fronteira `Input`/`Output`):** define `<Operacao>Input` e `<Operacao>Output` com `pydantic.BaseModel` e imutabilidade (`model_config = ConfigDict(frozen=True)`), usando validadores (`@field_validator`, `@model_validator`) para garantir *fail-fast* na borda antes mesmo de a lógica executar:
  - Obrigatório na fronteira de `domain/` e na fronteira de `application/` (opcional quando o caso de uso reutilizar diretamente DTOs já existentes);
  - Recomendado em `integrations/` para integrações estruturadas ou complexas, **dispensando** DTO wrapper de 1 campo para métodos triviais sobre um tipo básico;
  - Evite `dict` genérico, múltiplos argumentos soltos ou acoplamento a modelos de outros domínios/integrações externas.
- **`models.py` (entidades e *value objects* do negócio):** define estruturas de dados do domínio:
  - Prefira `pydantic.BaseModel` (`frozen=True`) quando houver validação estrutural, coerção ou serialização; `@dataclass(frozen=True)` é aceitável para estruturas internas leves sem validação estrutural;
  - Entidades e *value objects* compartilhados entre operações do mesmo grupo podem viver em `domain/<grupo>/models.py` (somente dados e invariantes — proibido serviços ou I/O; ver [../architecture_standard/modules_and_layers.md](../architecture_standard/modules_and_layers.md)).
- **Imutabilidade por padrão:** prefira coleções imutáveis (`tuple`, `frozenset`) em vez de `list`/`set` mutáveis nos campos de DTOs e modelos.
- **Dispensa em `utils/`:** módulos em `utils/` não exigem `dtos.py` nem `protocols.py`; operam diretamente com tipos básicos do Python ou tipos técnicos consolidados da stack (`Path`, `datetime`, `pandas`, etc.).
- **Organização por responsabilidade:** agrupe definições relacionadas no mesmo arquivo seguindo SRP + OCP e promova a subpacote apenas quando conceitos distintos justificarem a separação (ver [granularity.md](granularity.md)).
