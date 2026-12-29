# DTOs, Modelos e Protocolos (`dtos.py`, `models.py`, `protocols.py`)

Regras de separação conceitual entre envelopes de fronteira, estruturas de dados do negócio e contratos de comportamento (opcionais, exceto `dtos.py` em `domain/`; criação e promoção a subpacote em [granularity.md](granularity.md)):

- **`protocols.py` (contratos de comportamento):** declara interfaces via `typing.Protocol` exclusivamente para **fronteiras de I/O testáveis** (em `domain/` ou em caso de uso que chama um client direto) ou para **polimorfismo real com duas ou mais implementações**. Proibido criar `Protocol` com implementação única fora de fronteira de I/O (ver [classes.md](classes.md)).
- **`dtos.py` (envelopes de fronteira `Input`/`Output`):** define `<Operacao>Input` e `<Operacao>Output` com `pydantic.BaseModel` e imutabilidade (`model_config = ConfigDict(frozen=True)`), usando validadores (`@field_validator`, `@model_validator`) para garantir *fail-fast* na borda antes mesmo de a lógica executar:
  - Obrigatório na fronteira de `domain/` e na fronteira de `application/` (opcional quando o caso de uso reutilizar diretamente DTOs já existentes);
  - Recomendado em `integrations/` para integrações estruturadas ou complexas, **dispensando** DTO wrapper de 1 campo para métodos triviais sobre um tipo básico;
  - Evite `dict` genérico, múltiplos argumentos soltos ou acoplamento a modelos de outros domínios/integrações externas.
- **`models.py` (entidades e *value objects* do negócio):** prefira `pydantic.BaseModel` (`frozen=True`) quando houver validação estrutural, coerção ou serialização; `@dataclass(frozen=True)` é aceitável para estruturas internas leves sem validação estrutural (compartilhamento por grupo e dispensa em `utils/`: ver [../architecture_standard/modules_and_layers.md](../architecture_standard/modules_and_layers.md)).
- **Imutabilidade por padrão:** prefira coleções imutáveis (`tuple`, `frozenset`) em vez de `list`/`set` mutáveis nos campos de DTOs e modelos.
