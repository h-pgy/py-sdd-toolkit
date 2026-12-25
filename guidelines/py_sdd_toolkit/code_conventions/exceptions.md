# Exceções e Tratamento de Erros (`exceptions.py`)

Regras ao criar, lançar ou capturar exceções:

- **Erros explícitos sempre:** nunca engula exceções (`except Exception: pass`) nem retorne valores silenciosos (`None`, `False`, códigos mágicos) para mascarar falhas.
- **`exceptions.py` opcional e semântico:** crie `exceptions.py` apenas quando o módulo realmente precisar declarar exceções próprias com contexto de diagnóstico (nunca crie arquivos vazios por simetria):
  - Em `domain/` e `integrations/`, as exceções locais herdam de exceções semânticas da stdlib Python (`ValueError`, `FileNotFoundError`, `FileExistsError`, `PermissionError`, `RuntimeError`, etc.), sem jamais importar `application/` ou `<interface>/`;
  - Em `application/`, as exceções seguem a hierarquia de erros da camada de aplicação definida no `guidelines/project/architecture.md` do projeto.
- **Captura e mapeamento centralizados em `BaseUseCase`:** operações de `domain/` e `integrations/` lançam exceções explícitas; a captura uniforme, o logging estruturado e o mapeamento para o contrato de saída da aplicação ficam centralizados em `BaseUseCase` (ver [../architecture_standard/application_layer.md](../architecture_standard/application_layer.md)).
