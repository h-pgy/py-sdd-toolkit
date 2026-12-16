# Submódulos Granulares de Serviços (`services/`)

Guia detalhado da estrutura, fronteiras por DTOs, contrato callable (`__call__`) e fachadas em dois níveis para qualquer operação em `services/domain/`, `services/integrations/` ou `services/utils/`.

---

## 1. Organização e Fachadas em Dois Níveis (`__init__.py` + `__all__`)

Cada operação em `services/` (`domain/`, `integrations/` e `utils/`) é organizada como uma ilha autocontida em `services/<subcamada>/<grupo>/<operacao>/` (ou `services/<subcamada>/<operacao>/`) e exposta via **fachadas em dois níveis (`__init__.py` + `__all__`)**, sempre com importação limpa (proibido `import *` ou executar I/O/subprocessos no import):

- **Nível 1 (submódulo):** `__init__.py` expõe exclusivamente `[Service, InputDTO, OutputDTO, ...Exceptions]`.
- **Nível 2 (agrupador):** `services/<subcamada>/<grupo>/__init__.py` (ou `services/<subcamada>/__init__.py`) seleciona o que fica visível para fora:
  - **Submódulos puros (sem portas externas):** o agrupador pode exportar tanto a classe (`MinhaOperacao`) quanto uma instância pronta em `snake_case` (`minha_operacao = MinhaOperacao()`).
  - **Submódulos com portas externas:** o agrupador exporta apenas classe, DTOs e exceções; o `container.py` do respectivo caso de uso em `app/use_cases/<caso_de_uso>/` instancia com os adapters reais e os injeta no orquestrador.

---

## 2. Anatomia do Submódulo

Qualquer arquivo abaixo pode ser promovido a subpacote com `__init__.py` para evitar arquivos grandes (ver `@docs/references/code_conventions/granularity.md`):

- `__init__.py`: fachada de Nível 1 com `__all__`.
- `exceptions.py`: exceções específicas da operação (quando aplicável — ver `@docs/references/code_conventions/exceptions.md`).
- `models.py`: DTOs tipados e imutáveis de entrada e saída (`<Operacao>Input` e `<Operacao>Output`) e entidades locais (ver `@docs/references/code_conventions/dtos_and_models.md`).
- `ports.py`: contratos de dependência via `typing.Protocol` (quando houver I/O externo ou dependências injetadas).
- `service.py`: **uma única classe principal** de serviço.

---

## 3. Regras de Fronteiras (DTOs) e de `service.py`

- **Fronteira explícita por DTOs:** toda operação recebe um único `InputDTO` tipado e retorna um único `OutputDTO` tipado, evitando `dict` genérico, múltiplos argumentos soltos ou vazamento de modelos internos/de integrações externas. Cada submódulo é dono dos seus próprios DTOs de fronteira, preferencialmente imutáveis (`frozen=True`).
- **Injeção de dependência no `__init__`:** recebe exclusivamente dependências injetadas (via portas em `ports.py`, quando houver) e parâmetros puros com valores padrão.
- **Contrato callable único:** execução exclusivamente via `__call__(self, input_dto: <Operacao>Input) -> <Operacao>Output`.
- **Encapsulamento interno:** métodos auxiliares internos devem ser privados (`_helper`); é proibido expor outros métodos públicos além de `__call__`.
