# Design de Classes e Anti-Overengineering

Regras ao criar ou refatorar classes de comportamento (serviços, clients, compositores, casos de uso, helpers):

- **Proibição estrita de God Objects:** é estritamente proibido criar classes monolíticas que acumulam múltiplas responsabilidades ou concentram lógica desconexa.
- **Responsabilidade única (SRP):** toda classe de comportamento (não aplicável a estruturas puras de dados como DTOs/modelos) deve ter **uma única razão para mudar** e realizar apenas uma responsabilidade coesa.
- **Priorizar composição sobre herança:**
  - **Composição para funcionalidades:** cada classe executa uma capacidade isolada; comportamentos complexos devem ser construídos compondo colaboradores via injeção de dependência (ex.: `BaseComposer` injetando clients e serviços de domínio em um `BaseUseCase`).
  - **Herança apenas para contratos/protocolos:** utilize herança/interfaces (`ABC`, `typing.Protocol`) somente quando o objetivo for impor um contrato comum para *duck typing* ou padronizar a estrutura base de execução/composição (ex.: `BaseUseCase`, `BaseComposer`), evitando hierarquias de herança para reaproveitar lógica.

---

## Proibições Anti-Overengineering

1. **Proibido criar wrappers sem comportamento próprio sobre tipos da stdlib:** não embrulhe `list`, `dict`, `TextIO`, `Path` ou outros tipos nativos em classes triviais que apenas repassam chamadas sem agregar invariante ou regra real.
2. **Proibido criar `Factory` ou `Null Object` com implementação única:** só se justificam com polimorfismo real (duas ou mais implementações). Para `Protocol`, ver [dtos_and_models.md](dtos_and_models.md); para `__call__` vs. função nomeada e micro-métodos, ver [functions_and_methods.md](functions_and_methods.md); para micro-arquivos, ver [granularity.md](granularity.md).
