# Camada `app/` e Contratos Base de Execução

A razão de existir da camada `app/` é **orquestrar os serviços (`services/domain/` e `services/integrations/`) para compor os casos de uso completos da aplicação**, permanecendo totalmente desacoplada de frameworks de interface (CLI, HTTP, web, workers).

---

## 1. Componentes Base

- **`app/context.py` (`SharedContext`):** agrupa configurações tipadas (ver `@docs/references/code_conventions/config_and_globals.md`) e recursos/adapters compartilhados entre múltiplos casos de uso (instanciados no bootstrap/entrypoint da aplicação), evitando duplicação de infraestrutura pesada.
- **`app/base` (módulo `app/base.py` ou subpacote `app/base/`):** define as abstrações de composição e execução da camada `app/`:
  - **`BaseContainer`:** recebe `context: SharedContext` no `__init__` por injeção de dependência e define o contrato de montagem do caso de uso (ex.: `build() -> BaseOrchestrator`).
  - **`BaseOrchestrator`:** atua como **fábrica de `BaseUseCase`**, recebendo as dependências já montadas pelo container no `__init__` e instanciando um `BaseUseCase` limpo a cada execução (ex.: `create_use_case() -> BaseUseCase` acionado por `execute(input_dto)` ou `__call__(input_dto)`), garantindo ausência de estado residual entre chamadas.
  - **`BaseUseCase`:** instância limpa criada a cada execução que centraliza o ciclo de vida do caso de uso, pontos de extensão/pré-condições comuns (ex.: validação de estado, contexto, logging estruturado) e a captura/mapeamento uniforme de exceções de domínio para o contrato de saída da aplicação.

---

## 2. Estrutura de Cada Caso de Uso (`app/use_cases/<caso_de_uso>/`)

- **`__init__.py`:** fachada do caso de uso expondo container, orquestrador, caso de uso e DTOs públicos.
- **`container.py`:** herda de `BaseContainer`, recebe `SharedContext` no `__init__`, instancia os adapters específicos necessários (ou reutiliza os de `self.context`), injeta-os nas portas (`ports.py`) dos serviços de `services/domain/` e devolve o `Orchestrator` pronto.
- **`orchestrator.py`:** herda de `BaseOrchestrator`, recebe suas dependências já montadas pelo container no `__init__` e atua como fábrica instanciando um `UseCase` limpo a cada execução.
- **`use_case.py`:** herda de `BaseUseCase`, recebe suas dependências no `__init__` e **coordena a sequência de chamadas entre um ou mais submódulos de `services/`** para entregar o caso de uso completo — permitindo testar o caso de uso e o orquestrador diretamente com *doubles*/*fakes*, sem depender do container.

---

## 3. Fronteira de Exceções (`services/` vs. `app/`)

- **`services/`:** cada submódulo em `services/` (`domain/`, `integrations/`, `utils/`) define suas exceções locais em `exceptions.py` herdando de exceções semânticas da stdlib Python (`ValueError`, `FileNotFoundError`, `FileExistsError`, `PermissionError`, `RuntimeError`, etc.), sem jamais importar `app/` ou `<interface>/`.
- **`app/`:** a captura e o mapeamento uniforme de exceções de domínio provenientes de `services/` (assim como de falhas inesperadas) ficam centralizados na base de execução da camada `app/` (`BaseUseCase`, orquestrado via `BaseOrchestrator`), convertendo-as de forma previsível para o contrato de saída da aplicação antes de retornar à camada de interface.

---

## 4. Múltiplos Fronts

Se o projeto possuir mais de uma interface de entrada (ex.: `cli/` e `api/`), todas acionam os mesmos casos de uso de `app/use_cases/`, sem duplicar lógica de orquestração nos adaptadores de entrada.
