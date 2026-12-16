# Camada `app/` e Contrato do Orquestrador Base

A razão de existir da camada `app/` é **orquestrar os serviços (`services/domain/` e `services/integrations/`) para compor os casos de uso completos da aplicação**, permanecendo totalmente desacoplada de frameworks de interface (CLI, HTTP, web, workers).

---

## 1. Componentes Base

- **`app/context.py` (`SharedContext`):** agrupa configurações tipadas (ver `@docs/references/code_conventions/config_and_globals.md`) e recursos/adapters compartilhados entre múltiplos casos de uso (instanciados uma única vez no entrypoint da aplicação), evitando duplicação de infraestrutura pesada.
- **`app/base.py` (`BaseContainer` e `BaseOrchestrator`):**
  - `BaseContainer`: recebe `context: SharedContext` no `__init__` por injeção de dependência e define o contrato de montagem do caso de uso (ex.: `build() -> BaseOrchestrator`).
  - `BaseOrchestrator`: define a assinatura uniforme de execução (ex.: `__call__(self, input_dto: ...) -> ...` ou `execute(...)`) e pontos de extensão/pré-condições comuns (ex.: validação de estado, contexto, logging estruturado e captura/mapeamento uniforme de exceções de domínio).

---

## 2. Estrutura de Cada Caso de Uso (`app/use_cases/<caso_de_uso>/`)

- **`__init__.py`:** fachada do caso de uso expondo container, orquestrador e DTOs públicos.
- **`container.py`:** herda de `BaseContainer`, recebe `SharedContext` no `__init__`, instancia os adapters específicos necessários (ou reutiliza os de `self.context`), injeta-os nas portas (`ports.py`) dos serviços de `services/domain/` e devolve o `Orchestrator` pronto.
- **`orchestrator.py`:** herda de `BaseOrchestrator`, recebe suas dependências já montadas pelo container no `__init__` e **coordena a sequência de chamadas entre um ou mais submódulos de `services/`** para entregar o caso de uso completo — permitindo testar o orquestrador diretamente com *doubles*/*fakes*, sem depender do container.

---

## 3. Múltiplos Fronts

Se o projeto possuir mais de uma interface de entrada (ex.: `cli/` e `api/`), todas acionam os mesmos casos de uso de `app/use_cases/`, sem duplicar lógica de orquestração nos adaptadores de entrada.
