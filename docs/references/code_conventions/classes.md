# Design de Classes

Regras ao criar ou refatorar classes de comportamento (serviços, adapters, orquestradores, helpers):

- **Proibição estrita de God Objects:** é estritamente proibido criar classes monolíticas que acumulam múltiplas responsabilidades ou concentram lógica desconexa.
- **Responsabilidade única (SRP):** toda classe de comportamento (não aplicável a estruturas puras de dados como DTOs/dataclasses) deve ter **uma única razão para mudar** e realizar apenas uma responsabilidade coesa.
- **Priorizar composição sobre herança:**
  - **Composição para funcionalidades:** cada classe executa uma capacidade isolada; comportamentos complexos devem ser construídos compondo classes diferentes via injeção de dependência — idealmente seguindo um padrão de composição como um orquestrador.
  - **Herança apenas para contratos/protocolos:** utilize herança/interfaces (`ABC`, `typing.Protocol`) somente quando o objetivo for impor um contrato comum para *duck typing* ou padronizar a estrutura de execução (ex.: `BaseOrchestrator`, `BaseContainer`), evitando hierarquias de herança para reaproveitar lógica.
