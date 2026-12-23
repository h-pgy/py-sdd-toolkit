# Padrão Arquitetural SDD (Universal)

Este documento define a **arquitetura padrão recomendada para qualquer projeto Python que utilize o `py-sdd-toolkit`**.

> [!IMPORTANT]
> **Regra de Adoção Obrigatória por Projeto:**
> Todo projeto que adota este padrão **deve implementar seu próprio `docs/references/architecture.md`**, referenciando e estendendo explicitamente este padrão (`docs/references/architecture_standard/README.md`) — definindo como os módulos e arquivos se organizam segundo a lógica e o domínio do projeto, suas interfaces de entrada, sua classe base de orquestrador e seus `allowed_wiring_files` — **sem entrar em conflito** com as fronteiras de dependência e contratos estruturais aqui estabelecidos.

---

## 1. Princípios Fundamentais

- **Divisão por domínios em duas camadas centrais (`services/` e `app/`):** o código é organizado pela separação entre o núcleo técnico/de negócio (`services/`) e a orquestração de casos de uso (`app/`).
- **Subdivisão da camada `services/`:**
  - `domain/`: concentra a lógica de negócio propriamente dita;
  - `utils/`: reúne funções utilitárias comuns compartilhadas pelos serviços;
  - `integrations/`: isola toda comunicação externa para leitura ou escrita de dados e recursos.
- **Fronteiras explícitas por DTOs:** todo módulo define obrigatoriamente suas entradas e saídas por meio de DTOs tipados.
- **Isolamento de domínio e injeção de dependência:** um serviço de domínio nunca conhece outro serviço de domínio, podendo depender apenas de `utils/` e de abstrações (portas/interfaces) que representam integrações externas — permitindo trocar a implementação concreta sem impactar o domínio.
- **Orquestração e DI na camada `app/`:** os casos de uso são compostos na camada `app/` por meio de um container (`BaseContainer`, responsável por gerenciar e injetar as dependências concretas), um orquestrador (`BaseOrchestrator`, atuando como fábrica que instancia um caso de uso limpo a cada execução) e um caso de uso base (`BaseUseCase`, que padroniza o ciclo de execução e centraliza a captura e o mapeamento uniforme de exceções em todo o projeto).
- **Fronteira de exceções (`services/` vs. `app/`):** submódulos em `services/` definem suas exceções locais herdando de exceções semânticas da stdlib Python sem jamais importar `app/` ou `<interface>/`; a captura e o mapeamento uniforme dessas exceções ficam centralizados na base de execução da camada `app/` (`BaseUseCase`, orquestrado via `BaseOrchestrator`).
- **Interface de entrada ("front") intercambiável e desacoplada de `app/`:** CLI (`cli/`), API HTTP (`api/`), web (`web/`), workers (`workers/`) ou qualquer outro ponto de entrada atuam apenas como camadas finas que interpretam a entrada, acionam um orquestrador de `app/` e formatam a saída, sem que `app/` dependa da interface.
- **Testes unitários espelhando o código:** todo código deve possuir testes unitários que espelham diretamente a estrutura de diretórios e módulos do código-fonte (detalhes e convenções em `@docs/references/testing.md`).

---

## 2. Organização Lógica das Camadas

A disposição dos pacotes e arquivos segue o papel lógico de cada camada (ilustração conceitual, não um mapa literal de pastas):

```text
<projeto>/
├── docs/
│   └── references/
│       ├── architecture_standard/     # Este padrão universal (índice + guias sob demanda)
│       ├── architecture.md            # Obrigatório: especialização do projeto (estende o padrão)
│       ├── code_conventions/          # Convenções de código, granularidade e isolamento por task
│       └── testing.md                 # Convenções de testes e sandboxes
├── specs/                             # Especificações e tasks SDD (<epico>/<NN_nome_spec>/)
├── src/<pacote>/
│   ├── main.py                        # Ponto de entrada da aplicação
│   ├── <interface>/                   # Front intercambiável (ex.: cli/, api/, web/, workers/)
│   ├── app/                           # Obrigatório (desacoplado de front): casos de uso e DI
│   │   ├── context.py                 # SharedContext: configuração e adapters compartilhados
│   │   ├── base/                      # (ou base.py) BaseContainer, BaseOrchestrator e BaseUseCase
│   │   └── use_cases/
│   │       └── <caso_de_uso>/
│   │           ├── __init__.py        # Fachada do caso de uso
│   │           ├── container.py       # DI Container do caso de uso (herda de BaseContainer)
│   │           ├── orchestrator.py    # Orquestrador/fábrica concreta (herda de BaseOrchestrator)
│   │           └── use_case.py        # Caso de uso concreto limpo por execução (herda de BaseUseCase)
│   └── services/                      # Núcleo técnico e de negócio
│       ├── domain/                    # Regras de negócio puras em submódulos granulares
│       │   └── <grupo>/
│       │       ├── __init__.py        # Fachada de Nível 2 (__all__)
│       │       └── <operacao>/
│       │           ├── __init__.py    # Fachada de Nível 1 (__all__)
│       │           ├── exceptions.py  # Exceções locais herdando da stdlib (opcional)
│       │           ├── models.py      # InputDTO, OutputDTO e entidades locais
│       │           ├── ports.py       # Contratos/interfaces (typing.Protocol) (opcional)
│       │           └── service.py     # Classe principal callable (__call__)
│       ├── integrations/              # Driven adapters para recursos externos (mesmo padrão)
│       └── utils/                     # Utilitários transversais puros e sem estado (mesmo padrão)
└── tests/                             # Espelha a estrutura de src/<pacote>/
```

---

## 3. Camadas e Direção de Dependências

| Camada | Responsabilidade | Pode Importar | Proibido Importar |
|---|---|---|---|
| `<interface>/` (`cli/`, `api/`, `web/`, etc.) | Parse de entrada, chamada aos orquestradores de `app/` e formatação de saída. | `app/` | `services/domain/`, `services/integrations/` |
| `app/` | Contexto compartilhado (`SharedContext`), classes base em `app/base` (`BaseContainer`, `BaseOrchestrator`, `BaseUseCase`) e casos de uso em `use_cases/<caso_de_uso>/` (container, orquestrador/fábrica e caso de uso limpo por execução). | `services/domain/`, `services/integrations/`, `services/utils/` | `<interface>/` |
| `services/domain/<grupo>/<operacao>/` | Regras de negócio puras em submódulos granulares autocontidos. | `services/utils/`, stdlib/tipos puros | Outros submódulos de `services/domain/`, `services/integrations/`, `app/`, `<interface>/` |
| `services/integrations/` | Adaptadores para recursos externos (banco, Git, filesystem, APIs, subprocessos). | `services/utils/`, bibliotecas externas | `services/domain/`, `app/`, `<interface>/` |
| `services/utils/` | Funções transversais puras e sem estado. | stdlib, libs utilitárias | `services/integrations/`, `services/domain/`, `app/`, `<interface>/` |

---

## 4. Guias Detalhados (Leitura Sob Demanda)

Consulte apenas o guia correspondente ao que você está desenhando ou implementando:

| O que você está fazendo | Leia |
|---|---|
| Criando ou revisando submódulos em `services/` (`domain/`, `integrations/`, `utils/`), fachadas, DTOs ou portas | [services_modules.md](services_modules.md) |
| Criando ou revisando `SharedContext`, `BaseContainer`, `BaseOrchestrator`, `BaseUseCase` ou casos de uso em `app/use_cases/` | [app_layer.md](app_layer.md) |
| Auditando conformidade arquitetural de um diff ou módulo (usado por `sdd-architecture-check` / `sdd-review`) | [checklist.md](checklist.md) |
| Escrevendo classes, métodos, DTOs, exceções, configurações ou validando isolamento físico por task (`# sdd-task:`) | [../code_conventions/README.md](../code_conventions/README.md) |
| Planejando ou escrevendo testes unitários, stubs e fixtures | [../testing.md](../testing.md) |
