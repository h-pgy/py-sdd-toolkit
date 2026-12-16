# DTOs e Modelos de Dados (`models.py`)

Regras ao definir DTOs de entrada/saída e entidades locais:

- **Priorizar Pydantic (`BaseModel`) com validação na borda:** prefira `pydantic.BaseModel` com imutabilidade (`model_config = ConfigDict(frozen=True)`) sempre que houver validação de entrada, coerção ou invariantes de domínio — implementando validadores (`@field_validator`, `@model_validator`) para garantir *fail-fast* / *early return* antes mesmo de a lógica executar. Quando não houver necessidade de validação estrutural (modelos puramente internos/triviais), `@dataclass(frozen=True)` é aceitável.
- **Imutabilidade por padrão:** prefira coleções imutáveis (`tuple`, `frozenset`) em vez de `list`/`set` mutáveis nos campos de DTOs.
- **Fronteira explícita e isolada:** cada submódulo é dono dos seus próprios `<Operacao>Input` e `<Operacao>Output`; evite `dict` genérico, argumentos soltos ou reutilização acoplada de modelos de outros domínios ou integrações externas.
- **Limite por arquivo:** respeite o limite prático de 4 a 5 DTOs relacionados por arquivo (ver [granularity.md](granularity.md)).
