# Checklist de Arquitetura (SDD — Padrão Universal)

Checklist objetivo e verificável para auditar a conformidade arquitetural de módulos novos ou alterados em qualquer projeto que adote [README.md](README.md).

Cada item deve ser avaliado de forma binária (**OK** / **Violação** / **N/A**). Apenas violações reais e objetivas com evidência (`arquivo:linha`) devem ser reportadas.

---

## 1. Alinhamento com a Referência de Arquitetura do Projeto

- [ ] Existe o arquivo `docs/references/architecture.md` no projeto, referenciando e estendendo explicitamente `docs/references/architecture_standard/README.md` sem entrar em conflito com as fronteiras de dependência e contratos estruturais do padrão.
- [ ] O código criado/alterado respeita todas as diretrizes e especializações definidas no `docs/references/architecture.md` do projeto e o isolamento por task (incluindo `allowed_wiring_files` e eventuais `allowed_existing_files` explicitamente autorizados na `TASK.md`).

## 2. Fronteiras de Camadas e Direção de Dependências

- [ ] `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.) importa apenas `app/` (nunca `services/domain/` ou `services/integrations/` diretamente).
- [ ] `<interface>/` atua exclusivamente como camada fina (parse de entrada, chamada ao orquestrador de `app/` e formatação de saída), sem regra de negócio ou lógica de orquestração.
- [ ] `app/` não importa nada de `<interface>/` (desacoplamento total de framework/interface de entrada).
- [ ] `services/domain/<grupo>/<operacao>/` importa apenas `services/utils/`, stdlib e tipos puros — nunca importa outros submódulos de `services/domain/`, `services/integrations/`, `app/` ou `<interface>/`.
- [ ] `services/integrations/` importa apenas `services/utils/` e bibliotecas externas — nunca importa `services/domain/`, `app/` ou `<interface>/`.
- [ ] `services/utils/` contém apenas funções puras e sem estado — nunca importa `services/integrations/`, `services/domain/`, `app/` ou `<interface>/`.

## 3. Camada `app/` (Orquestração e Injeção de Dependência)

- [ ] `app/context.py` (`SharedContext`) centraliza configurações tipadas e recursos/adapters compartilhados, instanciados no bootstrap/entrypoint da aplicação.
- [ ] `app/base` (módulo `app/base.py` ou subpacote `app/base/`) define `BaseContainer`, `BaseOrchestrator` e `BaseUseCase`.
- [ ] `BaseOrchestrator` atua como fábrica de `BaseUseCase`, instanciando um `BaseUseCase` limpo a cada execução (sem estado residual entre chamadas).
- [ ] Todo caso de uso em `app/use_cases/<caso_de_uso>/` segue a estrutura `__init__.py` (fachada), `container.py` (herda de `BaseContainer`), `orchestrator.py` (herda de `BaseOrchestrator`) e `use_case.py` (herda de `BaseUseCase`).
- [ ] `container.py` recebe `SharedContext` no `__init__`, instancia/reutiliza adapters, injeta-os nas portas (`ports.py`) dos serviços de domínio e retorna o orquestrador pronto.
- [ ] `orchestrator.py` e `use_case.py` recebem suas dependências já montadas no `__init__` e coordenam chamadas de `services/`, podendo ser testados diretamente com *doubles*/*fakes* sem depender do `container.py`.
- [ ] Quando há múltiplas interfaces de entrada (ex.: `cli/` e `api/`), todas acionam os mesmos casos de uso de `app/use_cases/` sem duplicar lógica de orquestração.

## 4. Submódulos de Serviços (`services/`)

- [ ] Cada operação segue a anatomia padrão (`__init__.py`, `service.py`, `models.py`, e opcionais `ports.py`, `exceptions.py`) ou subpacotes equivalentes com `__init__.py` reexportando via `__all__` para evitar arquivos monolíticos.
- [ ] Fachadas em dois níveis (`__init__.py` + `__all__`) mantêm importação limpa: sem `import *` e sem executar I/O ou subprocessos em tempo de importação.
- [ ] Fachada de Nível 1 (`<operacao>/__init__.py`) expõe exclusivamente `[Service, InputDTO, OutputDTO, ...Exceptions]`.
- [ ] Fachada de Nível 2 (agrupador): submódulos com portas externas exportam apenas classe, DTOs e exceções (nunca instância pronta); submódulos puros exportam classe e, opcionalmente, instância em `snake_case`.
- [ ] `service.py` define uma única classe principal callable (`__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output`), recebendo dependências injetadas no `__init__`.
- [ ] `service.py` não expõe outros métodos públicos além de `__call__` (métodos auxiliares são privados `_helper`).
- [ ] Toda dependência externa de `services/domain/` é declarada via contrato `typing.Protocol` em `ports.py` local do submódulo.

## 5. Fronteiras por DTOs e Tratamento de Erros

- [ ] Toda operação recebe um único `InputDTO` tipado e retorna um único `OutputDTO` tipado, preferencialmente imutáveis (`frozen=True`), sem `dict` genérico, argumentos soltos ou vazamento de modelos de integrações/outros domínios.
- [ ] Cada submódulo é dono dos seus próprios DTOs de fronteira (`models.py`).
- [ ] `services/` define exceções locais herdando de exceções semânticas da stdlib Python e nunca importa `app/` ou `<interface>/`.
- [ ] A captura e o mapeamento uniforme de exceções de domínio ficam centralizados na base de execução da camada `app/` (`BaseUseCase`, orquestrado via `BaseOrchestrator`).

## 6. Testes Espelhando a Arquitetura

- [ ] A estrutura de `tests/` espelha diretamente a estrutura de diretórios e módulos de `src/<pacote>/`.
- [ ] Testes de `services/domain/` são unitários puros: isolam dependências externas por meio de *doubles*/*fakes* das portas (`ports.py`), sem depender de recursos externos reais.
