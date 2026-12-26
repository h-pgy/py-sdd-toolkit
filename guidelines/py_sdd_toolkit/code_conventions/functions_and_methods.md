# Funções e Métodos

Regras ao escrever funções e métodos em qualquer camada:

- **Métodos curtos e coesos:** evite funções/métodos longos; decomponha passos complexos em auxiliares privados (`_helper`) com nomes descritivos — evitando micro-métodos triviais de 1–2 linhas que apenas embrulham atribuições ou chamadas simples (ver [classes.md](classes.md)).
- ***Early return* e *guard clauses*:** valide pré-condições no topo da função e retorne/falhe cedo, evitando blocos `if`/`else` profundamente aninhados.
- **Tipagem estrita:** todas as assinaturas (públicas e privadas) devem possuir *type hints* completos, compatíveis com verificação estática (`mypy`); evite `Any` e `dict` genérico nas fronteiras.
- **Função nomeada para operações simples sem DI:** operações puras, *stateless* (sem injeção de dependência no `__init__`) e curtas (~10–15 linhas) **devem** ser funções nomeadas, nunca classes cerimoniais com `__call__`. Em `domain/`, a função exposta recebe e devolve DTO, mesmo com um campo só; auxiliar interno dispensa DTO e sempre começa com `_`.
- **Encapsulamento em serviços compostos (`service.py`):** quando uma operação em `domain/` for composta ou exigir dependências injetadas no `__init__`, use uma classe callable expondo apenas `__call__` como método público; todos os métodos auxiliares devem ser privados (`_helper`).
- **`__call__` como roteiro semântico (sem lógica bruta):** nunca implemente lógica de negócio bruta diretamente dentro de `__call__` — por não possuir nome semântico, o corpo de `__call__` deve atuar exclusivamente como roteiro legível chamando métodos privados com nomes descritivos (permitindo no máximo *early return*, *guard clauses* ou `if`/`else` simples para decidir quais passos executar).
