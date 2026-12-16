# Exceções e Tratamento de Erros (`exceptions.py`)

Regras ao criar, lançar ou capturar exceções:

- **Erros explícitos sempre:** nunca engula exceções (`except Exception: pass`) nem retorne valores silenciosos (`None`, `False`, códigos mágicos) para mascarar falhas.
- **Exceções específicas do domínio:** crie exceções nomeadas e semânticas em `exceptions.py` do respectivo submódulo, carregando contexto suficiente para diagnóstico.
- **Captura centralizada no orquestrador base:** serviços de domínio e integrações lançam exceções explícitas; a captura uniforme, logging estruturado e mapeamento para a saída da aplicação ficam centralizados no `BaseOrchestrator` (ver `@docs/references/architecture_standard/app_layer.md`).
