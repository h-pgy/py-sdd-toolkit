# Módulos e Camadas: `domain/`, `integrations/` e `utils/`

Guia detalhado dos papéis canônicos de arquivo, fachada em 1 nível e rigor graduado entre `domain/`, `integrations/` e `utils/`.

---

## 1. Papéis Canônicos de Arquivo (Opcionais, Exceto `dtos.py` em `domain/`)

Os arquivos canônicos (`dtos.py`, `models.py`, `protocols.py`, `constants.py`, `exceptions.py`) são opcionais — exceto `dtos.py` em `domain/` — e criados apenas com conteúdo real (criação e promoção a subpacote: [../code_conventions/granularity.md](../code_conventions/granularity.md)). Detalhes de escrita: [../code_conventions/dtos_and_models.md](../code_conventions/dtos_and_models.md), [../code_conventions/config_and_globals.md](../code_conventions/config_and_globals.md) e [../code_conventions/exceptions.md](../code_conventions/exceptions.md).

---

## 2. Fachada em 1 Nível Apenas (`__init__.py` + `__all__`)

- Apenas a **própria unidade** (com os subpacotes internos dela) mantém fachada pública via `__init__.py` com `__all__` explícito (ex.: `application/use_cases/<caso_de_uso>/__init__.py`, `domain/<grupo>/<operacao>/__init__.py`, `integrations/<recurso>/__init__.py`).
- **Pacotes agrupadores ficam vazios por padrão** (`application/`, `domain/`, `domain/<grupo>/`, `domain/<grupo>/shared/`, `integrations/`, `<interface>/`), evitando fachadas em cascata (2º nível).
- **Importação estritamente limpa:** proibido `import *`, proibido exportar instâncias pré-criadas em `snake_case` e proibido executar I/O ou subprocessos em tempo de importação.

---

## 3. Camada `domain/` (Rigor Alto)

Regras de negócio puras, isoladas de infraestrutura e organizadas por `<grupo>/<operacao>/`:

- **Compartilhamento em `domain/<grupo>/`:** só dados imutáveis, em `models.py` e `constants.py`, e comportamento, em `shared/<nome>/`.
- **`domain/<grupo>/shared/<nome>/`:** regra usada por duas ou mais operações do grupo, com o nome do que faz (nunca `helpers`, `common` ou `utils`).
  - Segue a anatomia e as regras de uma operação, com testes próprios.
  - Pode importar outros itens de `shared/` do grupo, sem ciclo, mas nunca uma operação.
  - Só o próprio grupo o importa, além do `composer.py`, que o monta quando ele depende de I/O. Seus DTOs não aparecem na saída da operação.
- **Isolamento da operação (`domain/<grupo>/<operacao>/`):**
  - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros — nunca outras operações de `domain/`, nem `integrations/`, `application/` ou `<interface>/`.
  - Fronteira obrigatória em `dtos.py` e toda dependência externa ou de I/O declarada via `typing.Protocol` em `protocols.py` (ver [../code_conventions/dtos_and_models.md](../code_conventions/dtos_and_models.md)).
- **`service.py`:** classe callable com `__call__` ou função nomeada conforme complexidade e DI (ver [../code_conventions/functions_and_methods.md](../code_conventions/functions_and_methods.md)).

---

## 4. Camada `integrations/` (Fronteira Tipada, Sem Cerimônia de DI)

Adaptadores para recursos externos (banco de dados, Git, filesystem, APIs HTTP, filas, subprocessos) organizados em `integrations/<recurso>/`:

- **Arquivo principal `client.py`:** admite classe com `__call__` ou métodos coesos do recurso, ou função simples quando a integração for direta.
- **DTOs pragmáticos:** mantém `dtos.py` tipados (`frozen=True`) para integrações estruturadas ou complexas, dispensando DTO wrapper de 1 campo para métodos triviais sobre um tipo básico.
- **Sem cerimônia de DI interna:** dispensa `composer.py` próprio e dispensa `protocols.py` interno para embrulhar o próprio `client.py` (protocolos de abstração de I/O vivem no consumidor, em `domain/` ou no caso de uso que chama o client direto).
- **Dependências:** importa apenas `utils/` e bibliotecas externas — nunca `domain/`, `application/` ou `<interface>/` (exceções locais: ver [../code_conventions/exceptions.md](../code_conventions/exceptions.md)).

---

## 5. Camada `utils/` (Pragmática)

Utilitários técnicos transversais sem regra de negócio:

- Admite função nomeada ou classe com `__call__` conforme a necessidade técnica.
- Dispensa `dtos.py`, `protocols.py` e fachada em múltiplos níveis.
- Opera preferencialmente com tipos básicos do Python ou tipos técnicos consolidados da stack (`Path`, `datetime`, `pandas`, `geopandas`, etc.); `constants.py` opcional.
- Importa apenas stdlib e bibliotecas técnicas básicas — nunca `integrations/`, `domain/`, `application/` ou `<interface>/`.
