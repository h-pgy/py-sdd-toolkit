---
name: sdd-create-use-case
description: >-
  Skill utilitária transversal e agnóstica de domínio (distribuível em
  resources/skills/) para criar novos casos de uso em
  app/use_cases/<caso_de_uso>/ seguindo docs/references/architecture_standard/.
  Acionada sob demanda durante sdd-breakdown, sdd-tdd ou sdd-implementation.
  Não possui gate próprio.
---

# Criação de Caso de Uso na Camada `app/` (sdd-create-use-case)

## 1. Natureza e Limites Estritos
- Esta skill é utilitária, transversal e **100% agnóstica de domínio** (não é etapa da máquina de estados nem possui gate próprio).
- Respeite rigorosamente o escopo da task ativa e nunca altere flags YAML de governança (`approved`, `implemented`) fora da etapa correspondente.
- Não duplique lógica de negócio na camada `app/`: regras de negócio vivem em `services/domain/` e comunicação com recursos externos vive em `services/integrations/`.

## 2. Leitura Prévia Obrigatória
Antes de desenhar ou criar arquivos de um novo caso de uso:
1. Leia `docs/references/architecture_standard/app_layer.md` e a seção 3 de `docs/references/architecture_standard/checklist.md`.
2. Leia `docs/references/architecture.md` para conhecer a especialização local do projeto (classe base de orquestrador/caso de uso, contrato de retorno, tratamento de erros e `allowed_wiring_files`).
3. Verifique se o projeto possui skill ou guia complementar específico para registrar comandos, rotas, endpoints ou eventos sobre casos de uso.

## 3. Anatomia Padrão (`app/use_cases/<caso_de_uso>/`)
Crie o pacote do caso de uso em `src/<pacote>/app/use_cases/<caso_de_uso>/`:

```text
src/<pacote>/app/use_cases/<caso_de_uso>/
├── __init__.py       # Fachada pública (__all__) expondo container, orquestrador, caso de uso e DTOs
├── models.py         # (Opcional) InputDTO e OutputDTO próprios do caso de uso, tipados e imutáveis
├── container.py      # DI Container do caso de uso (herda de BaseContainer)
├── orchestrator.py   # Orquestrador/fábrica concreta (herda de BaseOrchestrator)
└── use_case.py       # Caso de uso concreto limpo por execução (herda de BaseUseCase)
```

## 4. Responsabilidade de Cada Arquivo
1. **`__init__.py` (Fachada):**
   - Reexporta via `__all__` apenas os símbolos públicos do caso de uso (container, orquestrador, caso de uso e DTOs públicos).
   - Nunca usa `import *` nem executa I/O ou efeitos colaterais em tempo de importação.
2. **`models.py` (quando o caso de uso tiver DTOs próprios):**
   - Define `InputDTO` e `OutputDTO` tipados e imutáveis (`frozen=True`), evitando `dict` genérico ou vazamento de modelos internos de integrações.
3. **`container.py` (`BaseContainer`):**
   - Recebe `SharedContext` no `__init__` por injeção de dependência.
   - Reutiliza configurações e recursos compartilhados de `SharedContext` e instancia os adapters necessários de `services/integrations/`.
   - Injeta os adapters nas portas (`ports.py`) dos serviços de `services/domain/` e devolve o orquestrador pronto no método `build()`.
4. **`orchestrator.py` (`BaseOrchestrator`):**
   - Recebe suas dependências já montadas pelo container no `__init__`.
   - Atua como **fábrica de `BaseUseCase`**: instancia um novo caso de uso limpo a cada execução (`create_use_case()` acionado por `execute(input_dto)` ou `__call__(input_dto)`), garantindo ausência de estado residual entre chamadas.
5. **`use_case.py` (`BaseUseCase`):**
   - Recebe suas dependências no `__init__` (serviços de domínio, adapters/portas e colaboradores necessários).
   - Coordena a sequência de chamadas entre um ou mais submódulos de `services/` usando DTOs tipados de fronteira.
   - Traduz exceções locais provenientes de `services/` (herdadas de exceções semânticas da stdlib Python) para o contrato de erro/saída centralizado da camada `app/`, sem deixar exceções de infraestrutura vazarem sem tratamento.
   - Nunca importa nada de `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.).

## 5. Fronteira com `<interface>/` e Testes
- **Camada de interface fina (`<interface>/`):** cada interface apenas interpreta a entrada externa, obtém/aciona o orquestrador na camada `app/` e formata a saída. Nunca importa `services/domain/` ou `services/integrations/` diretamente, nem duplica lógica de orquestração entre múltiplos fronts.
- **Testes espelhados (`tests/app/use_cases/<caso_de_uso>/`):**
  - Espelhe a estrutura de `src/<pacote>/app/use_cases/<caso_de_uso>/`.
  - Teste `use_case.py` e `orchestrator.py` diretamente injetando *doubles*/*fakes* em memória, sem depender do `container.py` nem de recursos externos reais.
  - Valide fluxo principal, mapeamento de exceções de `services/`, pré-condições comuns herdadas da base e ausência de estado residual entre execuções consecutivas do orquestrador.

## 6. Gancho de Extensão do Projeto
Após estruturar o esqueleto universal de `app/use_cases/<caso_de_uso>/`:
1. Aplique obrigatoriamente as convenções e contratos especializados definidos em `docs/references/architecture.md` (contratos de entrada/saída, política de erros, validação de pré-condições, registro de ações/rotas e arquivos de *wiring* em `allowed_wiring_files`).
2. Se o projeto fornecer uma skill local complementar (por exemplo, para criação de comandos CLI, endpoints HTTP ou consumidores de fila sobre `BaseUseCase`), acione-a em seguida para concluir o *wiring* específico do projeto sem duplicar as regras desta skill.
