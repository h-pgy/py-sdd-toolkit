# Padrão Arquitetural SDD (Universal)

Este documento define a **arquitetura padrão recomendada para projetos Python que adotam o fluxo SDD**.

> [!IMPORTANT]
> **Regra de Extensão Obrigatória por Projeto:**
> - Todo projeto **deve** implementar seu próprio `guidelines/project/architecture.md`, **referenciando e estendendo obrigatoriamente** `guidelines/py_sdd_toolkit/architecture_standard/README.md` e `guidelines/py_sdd_toolkit/code_conventions/README.md` — definindo a organização dos módulos segundo o domínio do projeto, suas interfaces de entrada, suas classes base de aplicação e seus `allowed_wiring_files` — **sem conflitar** com as fronteiras de dependência e contratos estruturais abaixo.
> - Quando o projeto definir `guidelines/project/testing.md`, ele **deve obrigatoriamente referenciar e estender** `guidelines/py_sdd_toolkit/testing_standard.md` sem conflitar com as regras de testes atômicos e isolamento.

---

## 1. Princípios Fundamentais

- **Camadas explícitas na raiz do pacote:** o código separa responsabilidades em `<interface>/`, `application/`, `domain/`, `integrations/` e `utils/`.
- **Rigor graduado por camada:**
  - `domain/`: concentra regras de negócio puras com fronteiras tipadas (`dtos.py`) e contratos de comportamento (`protocols.py`) para qualquer dependência externa ou de I/O;
  - `integrations/`: isola a comunicação com recursos externos via clients tipados (`client.py`), sem cerimônia de composição interna;
  - `utils/`: reúne utilitários técnicos pragmáticos operando com tipos básicos ou tipos técnicos consolidados da stack.
- **Isolamento de domínio e injeção de dependência:** uma operação em `domain/<grupo>/<operacao>/` nunca importa outra operação de `domain/` nem `integrations/`, podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e abstrações em `protocols.py`.
- **Composição e execução *stateless* na camada `application/`:** `SharedContext` concentra configuração tipada e recursos compartilhados; `BaseComposer` (`composer.py`) monta e injeta dependências concretas devolvendo diretamente um `BaseUseCase` (`use_case.py`) estritamente *stateless* entre execuções.
- **Fronteira de exceções:** `domain/` e `integrations/` definem exceções locais opcionais herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`; a captura e o mapeamento uniforme ficam centralizados em `BaseUseCase`.
- **Fachada em 1 nível apenas:** apenas a própria unidade mantém `__init__.py` com `__all__` explícito; pacotes agrupadores ficam vazios por padrão, evitando reexportações em cascata.
- **Interface de entrada intercambiável:** `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.) atua como camada fina que interpreta a entrada, aciona um caso de uso de `application/` e formata a saída, sem que `application/` dependa da interface.
- **Testes unitários espelhando o código:** `tests/` espelha diretamente a estrutura de diretórios e módulos de `src/<pacote>/` (ver [../testing_standard.md](../testing_standard.md)).

---

## 2. Topologia Canônica das Camadas

Estrutura canônica de qualquer projeto Python que adota o padrão SDD:

```text
<projeto>/
├── guidelines/
│   ├── project/                       # Especializações autorais do projeto (nunca sobrescritas)
│   │   ├── architecture.md            # Obrigatório: especialização arquitetural do projeto
│   │   ├── testing.md                 # Opcional: especialização local de testes do projeto
│   │   └── design_system.md           # Opcional: Design System do projeto (se houver UI)
│   └── py_sdd_toolkit/                # Padrões universais gerenciados pelo toolkit
│       ├── architecture_standard/     # Padrão arquitetural universal (4 arquivos)
│       ├── code_conventions/          # Convenções de código e isolamento por task (8 arquivos)
│       └── testing_standard.md        # Padrão universal de testes e TDD
├── specs/                             # Especificações e tasks SDD (<EE>_<epico>/<EE>_<SS>_<spec>/)
├── src/<pacote>/
│   ├── main.py                        # Entrypoint mínimo da aplicação
│   ├── <interface>/                   # Front intercambiável (cli/, api/, web/, workers/)
│   ├── application/                   # Casos de uso, contexto compartilhado e composição DI
│   │   ├── context.py                 # SharedContext
│   │   ├── base.py                    # (ou base/) BaseComposer e BaseUseCase
│   │   └── use_cases/
│   │       └── <caso_de_uso>/
│   │           ├── __init__.py        # Fachada pública da unidade (__all__)
│   │           ├── dtos.py            # Input e Output do caso de uso (opcional se reutilizar)
│   │           ├── composer.py        # BaseComposer -> build() -> UseCase
│   │           └── use_case.py        # BaseUseCase (stateless entre execuções)
│   ├── domain/                        # Regras de negócio puras (<grupo>/<operacao>/)
│   ├── integrations/                  # Clients externos (<recurso>/client.py)
│   └── utils/                         # Utilitários técnicos com tipos básicos
└── tests/                             # Espelha src/<pacote>/ (tests/<interface>/, application/, domain/, integrations/, utils/)
```

---

## 3. Matriz de Dependências

| Camada | Pode Importar | Proibido Importar |
|---|---|---|
| `<interface>/` | `application/`, `utils/`, stdlib e bibliotecas da interface | `domain/`, `integrations/` |
| `application/` | `domain/`, `integrations/`, `utils/` | `<interface>/` |
| `domain/<grupo>/<operacao>/` | `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros | Outros serviços/operações de `domain/`, `integrations/`, `application/`, `<interface>/` |
| `integrations/` | `utils/`, bibliotecas externas | `domain/`, `application/`, `<interface>/` |
| `utils/` | stdlib, bibliotecas técnicas básicas | `integrations/`, `domain/`, `application/`, `<interface>/` |

---

## 4. Guias Detalhados (Leitura Sob Demanda)

Consulte apenas o guia correspondente ao que você está desenhando, implementando ou auditando:

| O que você está fazendo | Leia |
|---|---|
| Criando ou revisando `SharedContext`, `BaseComposer`, `BaseUseCase` ou casos de uso em `application/use_cases/` | [application_layer.md](application_layer.md) |
| Criando ou revisando módulos em `domain/`, `integrations/` (`client.py`), `utils/`, fachadas ou papéis de arquivo | [modules_and_layers.md](modules_and_layers.md) |
| Auditando conformidade arquitetural e simplicidade/anti-overengineering de um diff ou módulo | [checklist.md](checklist.md) |
| Escrevendo classes, funções, DTOs, modelos, constantes, exceções, configuração ou validando isolamento por task | [../code_conventions/README.md](../code_conventions/README.md) |
| Planejando ou escrevendo testes atômicos, stubs, *doubles* e hashes TDD | [../testing_standard.md](../testing_standard.md) |
