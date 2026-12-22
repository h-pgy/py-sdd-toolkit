# Funções e Métodos

Regras ao escrever funções e métodos em qualquer camada:

- **Métodos curtos e coesos:** evite funções/métodos longos; decomponha passos complexos em métodos privados (`_helper`) com nomes descritivos.
- ***Early return* e *guard clauses*:** valide pré-condições no topo da função e retorne/falhe cedo, evitando blocos `if`/`else` profundamente aninhados.
- **Tipagem estrita:** todas as assinaturas (públicas e privadas) devem possuir *type hints* completos, compatíveis com `mypy`; evite `Any` e `dict` genérico nas fronteiras.
- **Encapsulamento em serviços:** em `service.py`, exponha apenas `__call__` como método público; todos os métodos auxiliares devem ser privados (`_helper`).
- **`__call__` como despachante enxuto (sem lógica de domínio):** nunca implemente lógica de domínio diretamente dentro de `__call__` — por não possuir nome semântico, o corpo de `__call__` deve apenas delegar/orquestrar chamadas a métodos com nomes semânticos claros (permitindo no máximo *early return*, *guard clauses* ou `if`/`else` simples para decidir quais métodos chamar).
