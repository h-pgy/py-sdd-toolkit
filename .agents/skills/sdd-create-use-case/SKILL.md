---
name: sdd-create-use-case
description: >-
  Skill utilitária transversal e agnóstica de domínio para criar novos casos de
  uso em application/use_cases/<caso_de_uso>/ seguindo
  guidelines/py_sdd_toolkit/architecture_standard/. Acionada sob demanda
  durante sdd-breakdown, sdd-tdd ou sdd-implementation. Não possui gate próprio.
---

# Criação de Caso de Uso na Camada `application/` (sdd-create-use-case)

## 1. Natureza e Limites Estritos
- Esta skill é utilitária, transversal e **100% agnóstica de domínio** (não é etapa da máquina de estados nem possui gate próprio).
- Respeite rigorosamente o escopo da task ativa e nunca altere flags YAML de governança (`approved`, `implemented`) fora da etapa correspondente.
- Não duplique lógica de negócio na camada `application/`: regras de negócio vivem em `domain/` e comunicação com recursos externos vive em `integrations/`.

## 2. Leitura Prévia Obrigatória
Antes de desenhar ou criar arquivos de um novo caso de uso:
1. Leia `guidelines/py_sdd_toolkit/architecture_standard/application_layer.md` e a Seção 3 de `guidelines/py_sdd_toolkit/architecture_standard/checklist.md`.
2. Leia `guidelines/project/architecture.md` para conhecer a especialização local do projeto (classes base `BaseComposer` e `BaseUseCase`, contrato de retorno, tratamento de erros e `allowed_wiring_files`).
3. Verifique se o projeto possui skill ou guia complementar específico para registrar comandos, rotas, endpoints ou eventos sobre casos de uso.

## 3. Anatomia Padrão (`application/use_cases/<caso_de_uso>/`)
Crie o pacote do caso de uso em `src/<pacote>/application/use_cases/<caso_de_uso>/`:

```text
src/<pacote>/application/use_cases/<caso_de_uso>/
├── __init__.py       # Fachada pública em 1 nível (__all__) expondo composer, caso de uso e DTOs
├── dtos.py           # (Opcional) Input e Output do caso de uso, tipados e imutáveis
├── composer.py       # Composer do caso de uso (herda de BaseComposer -> build() -> BaseUseCase)
└── use_case.py       # Caso de uso concreto (herda de BaseUseCase, stateless entre execuções)
```

## 4. Responsabilidade de Cada Arquivo
1. **`__init__.py` (Fachada em 1 Nível):**
   - Reexporta via `__all__` apenas os símbolos públicos do caso de uso (composer, caso de uso e DTOs públicos).
   - Nunca usa `import *`, não exporta instâncias em `snake_case` nem executa I/O ou efeitos colaterais em tempo de importação.
2. **`dtos.py` (opcional quando o caso de uso reutilizar diretamente DTOs de fronteira já existentes):**
   - Define `Input` e `Output` tipados e imutáveis (`pydantic.BaseModel(frozen=True)`), evitando `dict` genérico ou vazamento de modelos internos de integrações.
3. **`composer.py` (`BaseComposer`):**
   - Recebe `SharedContext` no `__init__` por injeção de dependência.
   - Reutiliza configurações e recursos compartilhados de `SharedContext` e instancia os clients necessários de `integrations/`.
   - Injeta os clients nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve diretamente o `BaseUseCase` pronto no método `build()`.
4. **`use_case.py` (`BaseUseCase` — *Stateless* entre Execuções):**
   - Recebe suas dependências prontas no `__init__` (serviços de domínio, clients/protocolos e colaboradores necessários).
   - Mantém-se **estritamente *stateless* entre chamadas**: qualquer estado transitório de execução nasce e morre localmente no escopo de `run()`, garantindo ausência de estado residual entre chamadas consecutivas.
   - Coordena a sequência de chamadas entre módulos de `domain/` e `integrations/` usando DTOs tipados de fronteira.
   - Traduz exceções locais provenientes de `domain/` e `integrations/` (herdadas de exceções semânticas da stdlib Python) para o contrato de erro/saída centralizado da camada `application/`, sem deixar exceções de infraestrutura vazarem sem tratamento.
   - Nunca importa nada de `<interface>/` (`cli/`, `api/`, `web/`, `workers/`, etc.).

## 5. Fronteira com `<interface>/` e Testes
- **Camada de interface fina (`<interface>/`):** cada interface apenas interpreta a entrada externa, instancia ou recebe `SharedContext`, aciona `Composer(context).build()` na camada `application/` para executar o `UseCase` e formata a saída. Nunca importa `domain/` ou `integrations/` diretamente, nem duplica lógica de coordenação entre múltiplos fronts.
- **Testes espelhados (`tests/application/use_cases/<caso_de_uso>/`):**
  - Espelhe a estrutura de `src/<pacote>/application/use_cases/<caso_de_uso>/`.
  - Teste `use_case.py` diretamente injetando *doubles*/*fakes* em memória no `__init__`, sem depender de `composer.py` nem de recursos externos reais.
  - Quando necessário, teste `composer.py` isoladamente usando um `SharedContext` configurado com *doubles* de teste.
  - Valide fluxo principal, mapeamento uniforme de exceções vindas de `domain/` e `integrations/`, pré-condições comuns herdadas da base e comportamento *stateless* entre execuções consecutivas do caso de uso.

## 6. Gancho de Extensão do Projeto
Após estruturar o esqueleto universal de `application/use_cases/<caso_de_uso>/`:
1. Aplique obrigatoriamente as convenções e contratos especializados definidos em `guidelines/project/architecture.md` (contratos de entrada/saída, política de erros, validação de pré-condições, registro de ações/rotas e arquivos de *wiring* em `allowed_wiring_files`).
2. Se o projeto fornecer uma skill local complementar (por exemplo, para criação de comandos CLI, endpoints HTTP ou consumidores de fila sobre `BaseUseCase`), acione-a em seguida para concluir o *wiring* específico do projeto sem duplicar as regras desta skill.
