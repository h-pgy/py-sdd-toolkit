# Padrão Arquitetural SDD (Universal)

Este documento define a **arquitetura padrão obrigatória para projetos Python que adotam o fluxo SDD**.

> [!IMPORTANT]
> **Regra de Extensão Obrigatória por Projeto:**
> - Todo projeto **deve** implementar seu próprio `guidelines/project/architecture.md`, **referenciando e estendendo obrigatoriamente** `guidelines/py_sdd_toolkit/architecture_standard/README.md` e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` — definindo a organização dos módulos segundo o domínio do projeto, suas interfaces de entrada, suas classes base de aplicação e seus arquivos de *wiring* — **sem conflitar** com as fronteiras de dependência e contratos estruturais abaixo.
> - Quando o projeto definir `guidelines/project/testing.md`, ele **deve obrigatoriamente referenciar e estender** `guidelines/py_sdd_toolkit/testing_standard.md` sem conflitar com as regras de testes atômicos e isolamento.

---

## 1. Princípios Fundamentais

- **Camadas explícitas na raiz do pacote:** o código separa responsabilidades em `<interface>/`, `application/`, `domain/`, `integrations/` e `utils/`.
- **Rigor graduado por camada:**
  - `domain/`: concentra regras de negócio puras com fronteiras tipadas (`dtos.py`) e contratos de comportamento (`protocols.py`) para qualquer dependência externa ou de I/O;
  - `integrations/`: isola a comunicação com recursos externos via clients tipados (`client.py`), sem cerimônia de composição interna;
  - `utils/`: reúne utilitários técnicos pragmáticos operando com tipos básicos ou tipos técnicos consolidados da stack.
- **Isolamento de domínio e injeção de dependência:** uma operação em `domain/<grupo>/<operacao>/` nunca importa outra operação de `domain/` nem `integrations/`, podendo depender apenas de `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e abstrações em `protocols.py`.
- **Portas e adaptadores:** `domain/` e `integrations/` não se conhecem. Quem consome declara o `Protocol` com os próprios tipos, e o `composer.py` injeta o client. Se o client devolve outro tipo, um adaptador em `adapters.py`, na pasta do caso de uso, só converte um no outro. Assim, trocar a integração não muda `domain/`.
- **Composição e execução *stateless* na camada `application/`:** `SharedContext` concentra configuração tipada e recursos compartilhados; `BaseComposer` (`composer.py`) monta e injeta dependências concretas devolvendo diretamente um `BaseUseCase` (`use_case.py`) estritamente *stateless* entre execuções.
- **Fronteira de exceções:** `domain/` e `integrations/` definem exceções locais opcionais herdando de exceções semânticas da stdlib Python sem jamais importar `application/` ou `<interface>/`. O caso de uso converte as que têm significado no projeto; a `<interface>/` captura e padroniza todas.
- **Fachada em 1 nível apenas:** apenas a própria unidade (com os subpacotes internos dela) mantém `__init__.py` com `__all__` explícito; pacotes agrupadores ficam vazios por padrão, evitando reexportações em cascata.
- **Interface de entrada intercambiável:** `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.) atua como camada fina que interpreta a entrada, aciona um caso de uso de `application/` e formata a saída e os erros, sem que `application/` dependa da interface.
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
│       ├── architecture_standard/     # Padrão arquitetural universal (5 arquivos)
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
│   │           ├── protocols.py       # Só se chama um client direto: contrato desse client
│   │           ├── adapters.py        # Só se o tipo do client difere do Protocol
│   │           ├── composer.py        # BaseComposer -> build() -> UseCase
│   │           └── use_case.py        # BaseUseCase (stateless entre execuções)
│   ├── domain/                        # Regras de negócio puras (<grupo>/<operacao>/ e <grupo>/shared/<nome>/)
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
| `domain/<grupo>/<operacao>/` | `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros | Outros serviços/operações de `domain/`, `integrations/`, `application/`, `<interface>/` |
| `integrations/` | `utils/`, bibliotecas externas | `domain/`, `application/`, `<interface>/` |
| `utils/` | stdlib, bibliotecas técnicas básicas | `integrations/`, `domain/`, `application/`, `<interface>/` |

---

## 4. Guias Detalhados

Quando ler cada guia: [reading_guide.md](reading_guide.md).
