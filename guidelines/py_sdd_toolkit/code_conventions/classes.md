# Design de Classes e Anti-Overengineering

Regras ao criar ou refatorar classes de comportamento (serviços, clients, compositores, casos de uso, helpers):

- **Proibição estrita de God Objects:** é estritamente proibido criar classes monolíticas que acumulam múltiplas responsabilidades ou concentram lógica desconexa.
- **Responsabilidade única (SRP):** toda classe de comportamento (não aplicável a estruturas puras de dados como DTOs/modelos) deve ter **uma única razão para mudar** e realizar apenas uma responsabilidade coesa.
- **Priorizar composição sobre herança:**
  - **Composição para funcionalidades:** cada classe executa uma capacidade isolada; comportamentos complexos devem ser construídos compondo colaboradores via injeção de dependência (ex.: `BaseComposer` injetando clients e serviços de domínio em um `BaseUseCase`).
  - **Herança apenas para contratos/protocolos:** utilize herança/interfaces (`ABC`, `typing.Protocol`) somente quando o objetivo for impor um contrato comum para *duck typing* ou padronizar a estrutura base de execução/composição (ex.: `BaseUseCase`, `BaseComposer`), evitando hierarquias de herança para reaproveitar lógica.

---

## Proibições Anti-Overengineering

1. **Proibido criar classe com `__call__` sem estado/DI apenas para encapsular lógica curta (~10–15 linhas):** quando a operação não recebe dependências no `__init__` nem mantém colaboração composta, use uma **função nomeada** (ver [functions_and_methods.md](functions_and_methods.md)).
2. **Proibido criar wrappers sem comportamento próprio sobre tipos da stdlib:** não embrulhe `list`, `dict`, `TextIO`, `Path` ou outros tipos nativos em classes triviais que apenas repassam chamadas sem agregar invariante ou regra real.
3. **Proibido criar `Protocol`, `Factory` ou `Null Object` com implementação única fora de fronteira de I/O testável:** abstrações só se justificam para isolar I/O/dependências externas testáveis no `domain/` ou quando existir polimorfismo real com duas ou mais implementações.
4. **Proibido fragmentar uma mesma responsabilidade em micro-arquivos por simetria ou criar micro-métodos `_build_*` triviais de 1–2 linhas:** não quebre um fluxo coeso em arquivos artificiais nem crie métodos privados triviais apenas para atribuir cada campo do `__init__`.
