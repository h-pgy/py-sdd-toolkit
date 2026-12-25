# Camada `application/` e Contratos Base de Execução

A razão de existir da camada `application/` é **compor e executar os casos de uso completos da aplicação** coordenando operações de `domain/`, `integrations/` e `utils/`, mantendo-se 100% agnóstica de framework ou transporte (`cli/`, `api/`, `web/`, `workers/`).

---

## 1. Componentes Base

- **`application/context.py` (`SharedContext`):** concentra configuração tipada (ver [../code_conventions/config_and_globals.md](../code_conventions/config_and_globals.md)) e recursos/clients compartilhados entre múltiplos casos de uso, instanciados no bootstrap da aplicação, sem estado global mutável.
- **`application/base.py` (ou subpacote `application/base/`):** define os contratos base de composição e execução da camada:
  - **`BaseComposer`:** recebe `context: SharedContext` no `__init__`, instancia ou reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve diretamente o caso de uso pronto em `build() -> BaseUseCase`.
  - **`BaseUseCase`:** template central de execução, pré-condições comuns (ex.: validação de estado, contexto, logging estruturado) e captura/mapeamento uniforme de exceções vindas de `domain/` e `integrations/`. Deve ser **estritamente *stateless* entre chamadas** — qualquer estado transitório de execução nasce e morre localmente no escopo de `run()`.

---

## 2. Anatomia da Camada `application/` e de Cada Caso de Uso

```text
application/
├── context.py                     # SharedContext (config tipada + recursos compartilhados)
├── base.py                        # (ou base/) BaseComposer e BaseUseCase (stateless)
└── use_cases/
    └── <caso_de_uso>/
        ├── __init__.py            # Fachada pública da unidade (__all__)
        ├── dtos.py                # Input e Output do caso de uso (opcional se reutilizar)
        ├── composer.py            # BaseComposer -> build() -> BaseUseCase
        └── use_case.py            # BaseUseCase (estado transitório apenas dentro de run())
```

- **`__init__.py`:** fachada pública em 1 nível (`__all__`) expondo composer, caso de uso e DTOs públicos da unidade (sem `import *` e sem I/O no import).
- **`dtos.py`:** envelopes imutáveis (`BaseModel(frozen=True)`) de entrada e saída do caso de uso (opcional quando o caso de uso reutilizar diretamente DTOs de fronteira já existentes).
- **`composer.py`:** herda de `BaseComposer`, recebe `SharedContext` no `__init__`, instancia clients específicos (ou reutiliza os de `self.context`), injeta-os nos contratos `protocols.py` dos serviços de `domain/` e devolve o `UseCase` pronto via `build()`.
- **`use_case.py`:** herda de `BaseUseCase`, recebe suas dependências prontas no `__init__` (permitindo testar diretamente com *doubles*/*fakes*, sem depender de `composer.py`) e coordena a sequência de chamadas entre `domain/` e `integrations/` dentro de `run()`, mantendo `self` livre de estado mutável entre execuções.

---

## 3. Fronteira de Exceções (`domain/` e `integrations/` vs. `application/`)

- **`domain/` e `integrations/`:** definem exceções locais opcionais em `exceptions.py` herdando de exceções semânticas da stdlib Python (`ValueError`, `FileNotFoundError`, `FileExistsError`, `PermissionError`, `RuntimeError`, etc.), sem jamais importar `application/` ou `<interface>/`.
- **`application/`:** a captura e o mapeamento uniforme das exceções provenientes de `domain/` e `integrations/` (bem como falhas inesperadas) ficam centralizados no `BaseUseCase`, convertendo-as de forma previsível para o contrato de saída da aplicação antes de retornar à interface (ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).

---

## 4. Múltiplos Fronts

Quando o projeto possui mais de uma interface de entrada (ex.: `cli/`, `api/`, `web/`, `workers/`), cada front instancia ou recebe `SharedContext`, aciona `Composer(context).build()` e executa o `UseCase` — reutilizando integralmente os casos de uso de `application/use_cases/` sem duplicar lógica de coordenação nos adaptadores de entrada.
