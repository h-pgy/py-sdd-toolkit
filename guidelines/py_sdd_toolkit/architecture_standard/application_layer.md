# Camada `application/` e Contratos Base de Execução

A razão de existir da camada `application/` é **compor e executar os casos de uso completos da aplicação** coordenando operações de `domain/`, `integrations/` e `utils/`, mantendo-se 100% agnóstica de framework ou transporte (`cli/`, `api/`, `web/`, `workers/`).

---

## 1. Componentes Base

- **`application/context.py` (`SharedContext`):** concentra configuração tipada (ver [../code_conventions/config_and_globals.md](../code_conventions/config_and_globals.md)) e recursos/clients compartilhados entre múltiplos casos de uso, instanciados no bootstrap da aplicação, sem estado global mutável.
- **`application/base.py` (ou subpacote `application/base/`):** define os contratos base de composição e execução da camada:
  - **`BaseComposer`:** recebe `context: SharedContext` no `__init__`, instancia ou reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) de quem os consome e devolve diretamente o caso de uso pronto em `build() -> BaseUseCase`.
  - **`BaseUseCase`:** template central de execução e pré-condições comuns (ex.: validação de estado, contexto, logging estruturado). Recebe dependências prontas no `__init__` (testável com *doubles*/*fakes* sem `composer.py`), coordena `domain/` e `integrations/` em `run()` e é **estritamente *stateless* entre chamadas**.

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
        ├── protocols.py           # Só se chama um client direto: contrato desse client
        ├── adapters.py            # Só se o tipo do client difere do Protocol
        ├── composer.py            # BaseComposer -> build() -> BaseUseCase
        └── use_case.py            # BaseUseCase (estado transitório apenas dentro de run())
```

- **`__init__.py`:** fachada pública em 1 nível (`__all__`) expondo composer, caso de uso e DTOs públicos da unidade (ver [modules_and_layers.md](modules_and_layers.md)).
- **`dtos.py`:** envelopes `Input`/`Output` imutáveis; opcional se reutilizar DTOs existentes (ver [../code_conventions/dtos_and_models.md](../code_conventions/dtos_and_models.md)).
- **`protocols.py` e `adapters.py`:** `protocols.py` é obrigatório se o caso de uso chama um client direto; `adapters.py` converte tipos apenas se o client divergir do `Protocol`.

---

## 3. Fronteira de Exceções

Declaração, conversão no caso de uso e captura na interface seguem [../code_conventions/exceptions.md](../code_conventions/exceptions.md).

---

## 4. Múltiplos Fronts

Quando o projeto possui mais de uma interface de entrada (ex.: `cli/`, `api/`, `web/`, `workers/`), cada front instancia ou recebe `SharedContext`, aciona `Composer(context).build()` e executa o `UseCase` — reutilizando integralmente os casos de uso de `application/use_cases/` sem duplicar lógica de coordenação nos adaptadores de entrada.
