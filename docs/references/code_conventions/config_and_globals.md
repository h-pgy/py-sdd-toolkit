# Configuração, Variáveis de Ambiente e Estado Global

Regras ao lidar com variáveis de ambiente, configurações e estado compartilhado:

- **Configuração centralizada e tipada (`pydantic-settings`):** todas as variáveis de ambiente devem ser concentradas em uma classe (ou conjunto coeso de classes) baseada em `pydantic-settings` (`BaseSettings`), carregando de `.env` quando aplicável, com tipagem estrita, validação *fail-fast* na inicialização e imutabilidade (`frozen=True`).
- **Valores padrão sempre que possível:** defina *defaults* seguros e explícitos para configurações opcionais, exigindo como obrigatórias apenas variáveis realmente indispensáveis (ex.: credenciais ou endpoints sem padrão seguro).
- **Proibido `os.environ` / `os.getenv` espalhado pelo código:** nenhum submódulo de `services/domain/` (nem regras de negócio em geral) deve ler variáveis de ambiente diretamente. A instância de configuração é carregada uma única vez no *entrypoint* / `SharedContext` (`app/context.py`) e repassada via injeção de dependência.
- **Sem estado global mutável (e *singletons* apenas com justificativa de negócio):** evite variáveis globais mutáveis no nível de módulo; todo estado compartilhado deve ser explicitamente injetado (ex.: via `SharedContext` e `__init__`). O padrão *singleton* só é permitido quando fizer sentido explícito para o domínio/negócio, nunca como atalho para evitar injeção de dependência.
