# Padrão Arquitetural SDD (Universal)

Este documento define a **arquitetura padrão recomendada para qualquer projeto Python que utilize o `py-sdd-toolkit`**.

> [!IMPORTANT]
> **Regra de Adoção Obrigatória por Projeto:**
> Todo projeto que adota este padrão **deve implementar seu próprio `docs/references/architecture.md`**, referenciando e estendendo explicitamente este `architecture_standard.md` (definindo como os módulos e arquivos se organizam segundo a lógica e o domínio do projeto, suas interfaces de entrada, sua classe base de orquestrador e seus `allowed_wiring_files`), **sem entrar em conflito** com as fronteiras de dependência e contratos estruturais aqui estabelecidos.

---

## 1. Princípios Fundamentais

1. **Camada `app/` sempre presente — orquestração de serviços em casos de uso:** todo projeto deve possuir uma camada `app/` responsável por **orquestrar os serviços (`services/`) para compor os casos de uso** do sistema, independentemente do tipo de interface ("front") que os aciona. Como cada submódulo de domínio é isolado e não conhece irmãos nem adapters concretos, é na `app/` que os serviços são combinados e coordenados em fluxos completos. A `app/` é desacoplada de frameworks de interface (web/CLI), podendo usar normalmente bibliotecas externas de suporte sem reinventar a roda.
2. **Interface de entrada intercambiável ("front"):** a aplicação pode expor seus casos de uso via CLI (`cli/`), API HTTP (`api/`), aplicação web (`web/`), workers (`workers/`) ou qualquer outro ponto de entrada. Essa camada apenas interpreta a entrada, aciona um orquestrador de `app/` e formata a saída.
3. **Orquestrador Base e Container Base obrigatórios:** os casos de uso concretos em `app/use_cases/<caso_de_uso>/` devem herdar de uma classe base de orquestrador (ex.: `BaseOrchestrator` em `app/base.py`), padronizando o contrato de execução, hooks comuns e tratamento uniforme de falhas, e ter seu wiring isolado em um container herdado de `BaseContainer` com `SharedContext` injetado.
4. **Núcleo `services/` isolado e fronteiras por DTOs:** regras de negócio puras (`domain/`), integrações externas (`integrations/`) e funções puras (`utils/`) organizam-se em submódulos granulares e fachadas em dois níveis, usando **DTOs tipados de entrada e saída (`InputDTO` / `OutputDTO`) para definir explicitamente as fronteiras** entre camadas e operações.

---

## 2. Organização Lógica das Camadas

A disposição dos pacotes e arquivos segue o papel lógico de cada camada (ilustração conceitual, não um mapa literal de pastas):

```text
<projeto>/
├── docs/
│   └── references/
│       ├── architecture_standard.md   # Este padrão universal (referência base)
│       ├── architecture.md            # Obrigatório: especialização do projeto (estende o padrão)
│       └── testing.md                 # Convenções de testes e sandboxes
├── specs/                             # Especificações e tasks SDD (<epico>/<NN_nome_spec>/)
├── src/<pacote>/
│   ├── main.py                        # Ponto de entrada da aplicação
│   ├── <interface>/                   # Front intercambiável (ex.: cli/, api/, web/, workers/)
│   ├── app/                           # Obrigatório (desacoplado de front): casos de uso e DI
│   │   ├── context.py                 # SharedContext: configuração e adapters compartilhados
│   │   ├── base.py                    # BaseContainer e BaseOrchestrator
│   │   └── use_cases/
│   │       └── <caso_de_uso>/
│   │           ├── __init__.py        # Fachada do caso de uso
│   │           ├── container.py       # DI Container do caso de uso (herda de BaseContainer)
│   │           └── orchestrator.py    # Orquestrador concreto (herda de BaseOrchestrator)
│   └── services/                      # Núcleo técnico e de negócio
│       ├── domain/                    # Regras de negócio puras em submódulos granulares
│       ├── integrations/              # Driven adapters para recursos externos
│       └── utils/                     # Utilitários transversais puros e sem estado
└── tests/                             # Espelha a estrutura de src/<pacote>/
```

---

## 3. Camadas e Direção de Dependências

| Camada | Responsabilidade | Pode Importar | Proibido Importar |
|---|---|---|---|
| `<interface>/` (`cli/`, `api/`, `web/`, etc.) | Parse de entrada, chamada aos orquestradores de `app/` e formatação de saída. | `app/` | `services/domain/`, `services/integrations/` |
| `app/` | Contexto compartilhado (`SharedContext`), classes base (`BaseContainer`, `BaseOrchestrator`) e casos de uso em `use_cases/<caso_de_uso>/` (container específico + orquestrador). | `services/domain/`, `services/integrations/`, `services/utils/` | `<interface>/` |
| `services/domain/<grupo>/<operacao>/` | Regras de negócio puras em submódulos granulares autocontidos. | `services/utils/`, stdlib/tipos puros | Outros submódulos de `services/domain/`, `services/integrations/`, `app/`, `<interface>/` |
| `services/integrations/` | Adaptadores para recursos externos (banco, Git, filesystem, APIs, subprocessos). | `services/utils/`, bibliotecas externas | `services/domain/`, `app/`, `<interface>/` |
| `services/utils/` | Funções transversais puras e sem estado. | stdlib, libs utilitárias | `services/integrations/`, `services/domain/`, `app/`, `<interface>/` |

---

## 4. Camada `app/` e Contrato do Orquestrador Base

A razão de existir da camada `app/` é **orquestrar os serviços (`services/domain/` e `services/integrations/`) para compor os casos de uso completos da aplicação**:

- **`app/context.py` (`SharedContext`):** agrupa configurações e recursos/adapters compartilhados entre múltiplos casos de uso (instanciados uma única vez no entrypoint da aplicação), evitando duplicação de infraestrutura pesada.
- **`app/base.py` (`BaseContainer` e `BaseOrchestrator`):**
  - `BaseContainer`: recebe `context: SharedContext` no `__init__` por injeção de dependência e define o contrato de montagem do caso de uso (ex.: `build() -> BaseOrchestrator`).
  - `BaseOrchestrator`: define a assinatura uniforme de execução (ex.: `__call__(self, input_dto: ...) -> ...` ou `execute(...)`) e pontos de extensão/pré-condições comuns (ex.: validação de estado, contexto, logging estruturado ou mapeamento de exceções de domínio).
- **`app/use_cases/<caso_de_uso>/`:**
  - `container.py`: herda de `BaseContainer`, recebe `SharedContext` no `__init__`, instancia os adapters específicos necessários (ou reutiliza os de `self.context`), injeta-os nas portas (`ports.py`) dos serviços de `services/domain/` e devolve o `Orchestrator` pronto.
  - `orchestrator.py`: herda de `BaseOrchestrator`, recebe suas dependências já montadas pelo container no `__init__` e **coordena a sequência de chamadas entre um ou mais submódulos de `services/`** para entregar o caso de uso completo (permitindo testar o orquestrador diretamente com *doubles*/*fakes*, sem depender do container).
- **Múltiplos fronts:** se o projeto possuir mais de uma interface (ex.: `cli/` e `api/`), ambas acionam os mesmos casos de uso de `app/use_cases/`, sem duplicar lógica de orquestração nos adaptadores de entrada.

---

## 5. Submódulos Granulares de Serviços e Contrato Callable (`__call__`)

Cada operação ou capacidade em `services/` (`domain/`, `integrations/` e `utils/`), organizada em `services/<subcamada>/<grupo>/<operacao>/` (ou `services/<subcamada>/<operacao>/`), é uma ilha autocontida com:
- `__init__.py`: define `__all__` expondo exclusivamente a classe callable, `InputDTO`, `OutputDTO` e exceções públicas do submódulo.
- `exceptions.py`: exceções específicas da operação (quando aplicável).
- `models.py`: DTOs tipados de entrada e saída (ex.: `@dataclass(frozen=True)`) e entidades locais.
- `ports.py`: contratos de dependência via `typing.Protocol` (quando houver I/O externo ou dependências injetadas).
- `service.py`: **uma única classe principal** de serviço.

Regras do `service.py`:
- `__init__` recebe exclusivamente dependências injetadas (via portas em `ports.py`, quando houver) e parâmetros puros com valores padrão.
- Execução exclusivamente via `__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output`.
- Métodos auxiliares internos devem ser privados (`_helper`); é proibido expor outros métodos públicos além de `__call__`.

---

## 6. Fachadas em Dois Níveis (`__init__.py` + `__all__`)

1. **Nível 1 (Submódulo granular):** `services/<subcamada>/<grupo>/<operacao>/__init__.py` (ou `services/<subcamada>/<operacao>/__init__.py`) declara `__all__` com `[Service, InputDTO, OutputDTO, ...Exceptions]`.
2. **Nível 2 (Agrupador de serviço):** `services/<subcamada>/<grupo>/__init__.py` (ou `services/<subcamada>/__init__.py`) atua como fachada curada com seu próprio `__all__`, selecionando o que fica visível para `app/` (e para as camadas autorizadas, no caso de `utils/`).
   - **Submódulos puros (sem portas externas):** o agrupador pode exportar tanto a classe (`MinhaOperacao`) quanto uma instância pronta em `snake_case` (`minha_operacao = MinhaOperacao()`).
   - **Submódulos com portas externas:** o agrupador exporta apenas classe, DTOs e exceções; o `container.py` do respectivo caso de uso em `app/use_cases/<caso_de_uso>/` instancia com os adapters reais e os injeta no orquestrador.
3. **Importação limpa:** é estritamente proibido usar `import *` ou executar I/O, comandos externos ou subprocessos no import ou dentro de `__init__`.

---

## 7. Isolamento Físico por Task e Rastreabilidade (`# sdd-task:`)

- **1 task = arquivos `.py` novos:** em `task_type: task`, toda nova lógica nasce em arquivos `.py` novos (status `A` no Git).
- **Exceções controladas:**
  - `task_type: bugfix` e `task_type: refactor` podem editar arquivos `.py` existentes.
  - Arquivos de composição/roteamento (`__init__.py` de agrupadores, `app/context.py` quando houver novo recurso compartilhado, roteadores da interface de entrada como `cli/router.py`, `urls.py`, `routes.py`) listados explicitamente em `allowed_wiring_files` no frontmatter da `TASK.md`. (O `container.py` e o `orchestrator.py` de um novo caso de uso nascem como arquivos novos em `app/use_cases/<caso_de_uso>/`.)
- **Marcador de rastreabilidade:** toda `class` ou `def` nova criada em uma task deve conter imediatamente acima da assinatura (ou dos decoradores):
  ```python
  # sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md
  ```
