# Checklist de Arquitetura (SDD — Padrão Universal)

Checklist objetivo e verificável para auditar a conformidade arquitetural de módulos novos ou alterados em qualquer projeto que adote [README.md](README.md).

Cada item deve ser avaliado de forma binária (**OK** / **Violação** / **N/A**). Apenas violações reais e objetivas com evidência (`arquivo:linha`) devem ser reportadas.

---

## 1. Alinhamento com as Diretrizes do Projeto

- [ ] Existe `guidelines/project/architecture.md` no projeto, referenciando e estendendo obrigatoriamente `guidelines/py_sdd_toolkit/architecture_standard/README.md` (e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md`) sem entrar em conflito com as fronteiras de dependência e contratos estruturais do padrão.
- [ ] Quando o projeto definir `guidelines/project/testing.md`, ele referencia e estende obrigatoriamente `guidelines/py_sdd_toolkit/testing_standard.md` sem entrar em conflito com as regras de testes atômicos e isolamento.
- [ ] O código criado/alterado respeita todas as especializações definidas em `guidelines/project/architecture.md` e o isolamento por task (só arquivos novos ou listados em `allowed_existing_files`, com `# sdd-task:` no topo dos de código em `src/`).

## 2. Fronteiras de Camadas e Direção de Dependências

- [ ] `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.) importa apenas `application/`, `utils/`, stdlib e bibliotecas da interface — nunca `domain/` ou `integrations/`.
- [ ] `<interface>/` atua exclusivamente como camada fina (parse de entrada, chamada ao caso de uso em `application/` e formatação de saída e de erros), sem regra de negócio ou lógica de coordenação duplicada.
- [ ] `application/` importa apenas `domain/`, `integrations/` e `utils/` — nunca importa `<interface>/`.
- [ ] `domain/<grupo>/<operacao>/` importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca importa outras operações de `domain/`, `integrations/`, `application/` ou `<interface>/`.
- [ ] `integrations/` importa apenas `utils/` e bibliotecas externas — nunca importa `domain/`, `application/` ou `<interface>/`.
- [ ] `utils/` importa apenas stdlib e bibliotecas técnicas básicas — nunca importa `integrations/`, `domain/`, `application/` ou `<interface>/`.

## 3. Camada `application/` (Composição e Execução *Stateless*)

- [ ] `application/context.py` (`SharedContext`) centraliza configuração tipada e recursos compartilhados sem estado global mutável.
- [ ] `application/base.py` (ou `application/base/`) define `BaseComposer` e `BaseUseCase`.
- [ ] Todo caso de uso em `application/use_cases/<caso_de_uso>/` segue a estrutura `__init__.py` (fachada em 1 nível), `composer.py` (herda de `BaseComposer`), `use_case.py` (herda de `BaseUseCase`), `dtos.py` (opcional quando reutilizar DTOs existentes), `protocols.py` (obrigatório se chama um client direto) e `adapters.py` (só se os tipos diferem).
- [ ] `composer.py` recebe `SharedContext` no `__init__`, instancia/reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) de quem os consome e devolve o `UseCase` pronto em `build()`.
- [ ] `use_case.py` recebe suas dependências já montadas no `__init__` (testável diretamente com *doubles*/*fakes* sem depender de `composer.py`) e é estritamente *stateless* entre chamadas (todo estado transitório nasce e morre localmente dentro de `run()`).
- [ ] Quando há múltiplas interfaces de entrada (ex.: `cli/` e `api/`), todas acionam os mesmos casos de uso de `application/use_cases/` sem duplicar lógica de coordenação.

## 4. Módulos de `domain/`, `integrations/` e `utils/`

- [ ] Os papéis canônicos opcionais (`models.py`, `protocols.py`, `constants.py`, `exceptions.py` e, fora de `domain/`, `dtos.py`) são criados apenas quando há conteúdo conceitual real e respeitam a separação de responsabilidades entre eles.
- [ ] Fachada em 1 nível apenas: somente a própria unidade (com os subpacotes internos dela) mantém `__init__.py` com `__all__` explícito; pacotes agrupadores ficam vazios por padrão; sem `import *`, sem instâncias em `snake_case` e sem I/O ou subprocessos no import.
- [ ] `domain/<grupo>/` compartilha só dados (`models.py`, `constants.py`) e comportamento em `shared/<nome>/`, que segue as regras de uma operação, não importa operação e só é importado pelo próprio grupo (sem ciclo) e pelo `composer.py`.
- [ ] Toda dependência externa ou de I/O em `domain/<grupo>/<operacao>/` é declarada via `typing.Protocol` em `protocols.py`.
- [ ] Em `domain/`, operações compostas ou com DI usam classe callable em `service.py` com `__call__` como único método público (roteiro semântico delegando para `_helper`); operações puras curtas (~10–15 linhas, sem DI) são funções nomeadas. Todo auxiliar interno começa com `_`.
- [ ] Em `integrations/<recurso>/`, o arquivo principal é `client.py`, sem `composer.py` próprio nem `protocols.py` interno para embrulhar o próprio client.
- [ ] Em `utils/`, não há `dtos.py`, `protocols.py` ou fachada em múltiplos níveis.

## 5. Fronteiras por DTOs e Tratamento de Erros

- [ ] Operações em `application/` e `domain/` usam DTOs imutáveis (`frozen=True`) em `dtos.py` na fronteira; integrações estruturadas usam DTOs tipados (dispensando DTO wrapper de 1 campo para métodos triviais).
- [ ] `domain/` e `integrations/` definem exceções locais opcionais herdando de exceções semânticas da stdlib Python e nunca importam `application/` ou `<interface>/`.
- [ ] `use_case.py` só converte exceção com significado no projeto, com `raise ... from exc`; a `<interface>/` captura e padroniza todas em um ponto só.

## 6. Testes Espelhando a Arquitetura

- [ ] A estrutura de `tests/` espelha diretamente a estrutura de `src/<pacote>/` (`tests/<interface>/`, `tests/application/`, `tests/domain/`, `tests/integrations/`, `tests/utils/`).
- [ ] Testes de `domain/` são unitários puros: isolam dependências externas por meio de *doubles*/*fakes* dos contratos em `protocols.py`, sem depender de recursos externos reais.

## 7. Simplicidade e Anti-Overengineering

- [ ] Nenhuma classe com `__call__` sem estado/DI encapsula apenas lógica curta (~10–15 linhas) que deveria ser função nomeada.
- [ ] Nenhum wrapper sem comportamento próprio embrulha tipos nativos da stdlib (`list`, `dict`, `TextIO`, `Path`).
- [ ] Nenhum `Factory` ou `Null Object` existe com implementação única, nem `Protocol` com implementação única fora de fronteira de I/O testável.
- [ ] Nenhuma responsabilidade coesa foi fragmentada em micro-arquivos (~10–15 linhas) por simetria nem em micro-métodos `_build_*` triviais de 1–2 linhas.
- [ ] `utils/` não carrega DTOs ou protocolos cerimoniais desnecessários.
