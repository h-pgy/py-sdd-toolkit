# Exceções e Tratamento de Erros (`exceptions.py`)

Regras ao criar, lançar ou capturar exceções:

- **Erros explícitos sempre:** nunca engula exceções (`except Exception: pass`) nem retorne valores silenciosos (`None`, `False`, códigos mágicos) para mascarar falhas.
- **`exceptions.py` opcional e semântico:** crie `exceptions.py` apenas quando o módulo realmente precisar declarar exceções próprias com contexto de diagnóstico (nunca crie arquivos vazios por simetria):
  - Em `domain/` e `integrations/`, as exceções locais herdam de exceções semânticas da stdlib Python (`ValueError`, `FileNotFoundError`, `FileExistsError`, `PermissionError`, `RuntimeError`, etc.), sem jamais importar `application/` ou `<interface>/`;
  - Em `application/`, as exceções seguem a hierarquia de erros da camada de aplicação definida no `guidelines/project/architecture.md` do projeto.
- **Conversão no caso de uso:** `use_case.py` converte a exceção padrão em uma de `application/`, com `raise ... from exc`, só quando ela tem significado no projeto (ex.: `FileNotFoundError` vira "pedido não encontrado"). As outras sobem como estão.
- **Erro semântico no resto de `application/`:** também é permitido, sobre o que é dele (ex.: na montagem da configuração, `KeyError` vira "variável de ambiente não definida").
- **Captura na `<interface>/`:** em um ponto só, ela captura todas e decide a resposta (ex.: status HTTP, exit code), o log e o destino do stacktrace.
