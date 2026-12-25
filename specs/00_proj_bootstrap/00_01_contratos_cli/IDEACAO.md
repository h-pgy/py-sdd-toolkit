---
approved: true
implemented: true
requires_ui_mock: false
---

# Ideação: Contratos Basilar de Aplicação (`app/`) e Borda CLI (`sdd` / `sdd_agent`)

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_01_contratos_cli/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Definir e implementar a fundação de contratos do `py-sdd-toolkit` — **de dentro para fora**, começando pelas abstrações basilares da camada `app/` até a borda `cli/` (`sdd` para humanos e `sdd_agent` para agentes de IA) — antes da implementação do primeiro comando funcional (`02_init_projeto`). O objetivo é garantir que todos os futuros casos de uso, comandos reutilizáveis, tratamentos de erro, resultados tipados e interfaces CLI nasçam sobre um único padrão coeso, tipado e extensível, atualizando também a documentação arquitetural (`docs/references/architecture_standard/app_layer.md` e `docs/references/architecture.md`) para refletir essa clareza semântica.

## 3. Escopo e Decisões Macro (De Dentro para Fora)

### 3.1 Contratos de Exceções (Separação `services/` vs. `app/`)
- **Camada `services/` (`domain/`, `integrations/`, `utils/`):** cada submódulo define suas próprias exceções especializadas em `exceptions.py`, sempre herdando de exceções semânticas da stdlib Python (ex.: `ValueError`, `FileExistsError`, `RuntimeError`) — nunca retornando erro genérico difícil de capturar. `services/` não conhece `app/` nem CLI.
- **Camada `app/`:** concentra a hierarquia de **exceções tratadas** de aplicação, capturadas dentro do protocolo de execução de `app/`. Os comandos/casos de uso capturam as exceções específicas de domínio e as traduzem em exceções tratadas de `app/`; qualquer exceção não tratada vira erro interno inesperado.

### 3.2 Protocolo de Resultado Tipado (`app/` — Agnóstico de Interface)
- Em vez de um JSON/dicionário chapado em `app/`, o resultado segue um **`ResultProtocol`** com implementação base extensível (**`ExecutionResult[TOutput]`**), completamente desacoplado de serialização CLI (`schema_version` e `exit_code` não pertencem a `app/`).
- Um único objeto de resultado (extensível para futuros subtipos seguindo o mesmo protocolo) carrega:
  - **`status`:** enum semântico (`OK`, `BLOCKED`, `CORRUPTED`, `ERROR`);
  - **`action`:** identificador canônico da ação executada;
  - **`data: TOutput | None`:** o próprio `OutputDTO` tipado do caso de uso;
  - **Erros estruturados:** detalhes de erro (`code`, `message`, `violations`, `log_path`) + utilitário/helper para inspeção de erros;
  - **`warnings`:** avisos tipados emitidos durante a execução;
  - **`next_action`:** orientação determinística de próximo passo com **`actor: "agent" | "human"`** (formalizando o *human-in-the-loop* como contrato de primeira classe), ação alvo, parâmetros tipados e `skill` opcional;
  - **`context`:** contexto tipado do workflow quando aplicável (`branch`, `epic`, `spec_dir`, `task_dir`);
  - **`state`:** snapshot tipado do estado da máquina de estados em que a execução ocorreu (via contrato abstrato de estado, ex.: `NeutralState` para comandos utilitários ou o estado avaliado na pré-condição para comandos de domínio — sem acoplar ainda aos estados concretos de `D01`).

### 3.3 Gancho Abstrato de Estado (`app/`)
- Definir o contrato mínimo de pré-condição e representação de estado (`AbstractState`, `NeutralState` como padrão utilitário e o snapshot tipado de estado retornado no resultado) + o gancho de validação em duas fases (Fase 1: invariantes -> `CORRUPTED`; Fase 2: pré-condição -> `BLOCKED`), plugado no ciclo de execução do `BaseUseCase` sem acoplar a implementação completa da máquina de estados (`D01`).

### 3.4 Fundação de Contratos da Camada `app/`
Fluxo com responsabilidades únicas e sem estado residual entre execuções:
- **`SharedContext` (`app/context.py`):** configuração tipada e recursos/adapters compartilhados (instanciados 1x no entrypoint).
- **`BaseCommand[TInput, TOutput]` e `ReversibleCommand[TInput, TOutput](BaseCommand[TInput, TOutput])`:** `BaseCommand` é o contrato abstrato raiz que envelopa os serviços *callable* de `services/` como passos atômicos reutilizáveis em múltiplos casos de uso e ordens diferentes. `ReversibleCommand` **herda explicitamente de `BaseCommand`** adicionando o contrato de `undo()` / `rollback()`, mantendo a hierarquia aberta para futuras especializações abstratas (como `IrreversibleCommand` ou outros tipos de comando) sem obrigar comandos somente leitura a implementar `undo()`.
- **`BaseContainer`:** container de DI que recebe `SharedContext`, instancia adapters/serviços de `services/` e monta os `Commands`.
- **`BaseOrchestrator`:** atua como **fábrica de `UseCase`**, instanciando uma instância nova e tipada de `UseCase` a cada execução solicitada.
- **`BaseUseCase`:** instância executável do caso de uso, seguindo protocolo de **`run(input_dto) -> ExecutionResult[TOutput]`** e **`rollback()`** (quando aplicável, revertendo os `ReversibleCommand` já executados em caso de falha), coordenando a sequência de `Commands`, a validação de estado e a captura centralizada de exceções tratadas.
- **`ActionRegistry`:** registro central em `app/` de todas as ações públicas executáveis (ID canônico, `InputDTO` + schema, fábrica/orquestrador e metadados). Atua como fonte única de verdade para:
  - validar que toda ação SDD apontada em `next_action` existe no registro (ações externas fora do toolkit — como comandos Git manuais — só são permitidas explicitamente quando `actor == "human"`);
  - alimentar o despacho da borda `cli/` sem duplicação.

### 3.5 Borda CLI (`cli/` e `main.py` — Modo Dual `sdd` vs. `sdd_agent`)
- **Serialização e Exit Codes isolados em `cli/`:** apenas a camada `cli/` (`cli/formatter.py`) conhece `schema_version`, mapeia `ResultStatus -> exit_code` (`0=ok`, `1=blocked`, `2=corrupted`, `3=error`), formata `next_action` para a sintaxe do entrypoint (`sdd ...` vs. `sdd_agent ...`) e serializa a saída.
- **Modo `sdd_agent` (JSON + JSON Schema):**
  - Recebe entrada em **JSON** (ex.: `--input` / `stdin`), validada imediatamente contra o `InputDTO` (Pydantic) registrado no `ActionRegistry`, retornando erro fail-fast estruturado em caso de uso incorreto.
  - Expõe consulta de **JSON Schema** por ação (gerado deterministicamente a partir do `InputDTO` no `ActionRegistry`) para que o agente consulte o contrato exato antes de montar o JSON.
  - Emite apenas JSON válido no `stdout` (rastreamento técnico no `stderr`) e nunca bloqueia em prompts interativos.
- **Modo `sdd` (Humano):**
  - Recebe subcomando e flags ergonômicas de terminal, exibe saída legível para humanos, suporta flag global `--json` (mesma serialização JSON do `sdd_agent`) e pode interagir com o usuário quando necessário.
- **Contrato plugável de comando CLI (`cli/router.py`):**
  - Protocolo padronizado na `cli/` para registrar cada ação do `ActionRegistry` com seu adaptador de argumentos humanos e renderizador humano, mantendo validação JSON, exposição de schema, serialização JSON e `exit_code` 100% genéricos.

### 3.6 Alinhamento Documental do Padrão
- Atualizar `docs/references/architecture_standard/app_layer.md` e `docs/references/architecture.md` para documentar formalmente a arquitetura de contratos `SharedContext -> BaseContainer -> BaseOrchestrator (factory) -> BaseUseCase (run/rollback) -> BaseCommand / ReversibleCommand`, `ResultProtocol` e `ActionRegistry`.

## 4. Fora de Escopo
- Implementação de comandos funcionais específicos (`init` em `02_init_projeto`, `update`, `doctor`, `gate`, `status`, etc.).
- Implementação completa da máquina de estados (`services/domain/state_machine/` — estados concretos, `validate_invariants`, `evaluate_current_state`, `assert_command_state` e `BranchContextLoader`).
- Implementação de comandos concretos de rollback de filesystem (responsabilidade dos casos de uso concretos, como `02_init_projeto`, usando o contrato `ReversibleCommand` definido aqui).

## 5. Restrições e Riscos
- **Isolamento estrito de camadas:** `services/` nunca importa `app/` ou `cli/`; `app/` nunca importa `cli/` (validado por `ruff`, `mypy` estrito e futuro `check-arch`).
- **Acoplamento prematuro com a máquina de estados:** mitigado definindo apenas os protocolos/contratos mínimos (`AbstractState`, `NeutralState`, gancho em duas fases) sem antecipar regras de negócio de `D01`.
- **Alinhamento com `02_init_projeto`:** como `specs/proj_bootstrap/02_init_projeto/SPEC.md` já existe como rascunho/planejamento anterior, deverá ser revisado após o fechamento desta spec para consumir exatamente os contratos aqui definidos.
