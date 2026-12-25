---
approved: true
implemented: true
task_type: docs
requires_tests: false
spec_version: 9
depends_on:
  - 00_01_13_main_composition_root
allowed_wiring_files:
  - docs/references/architecture_standard/app_layer.md
  - docs/references/architecture.md
  - docs/references/architecture_standard/README.md
  - docs/references/architecture_standard/checklist.md
fast_track: false
---

# Task 14: Alinhamento Documental Normativo (`docs/references/`)

## 1. Objetivo
Alinhar a documentação arquitetural em `docs/references/` com os contratos implementados nas Tasks 01–13 respeitando rigorosamente a fronteira entre **padrão universal** e **especialização do projeto**:
1. Em `docs/references/architecture_standard/` (`README.md`, `app_layer.md` e `checklist.md`), promover apenas os aprimoramentos **universais e 100% agnósticos de domínio**:
   - adotar `app/base` (módulo `base.py` ou subpacote `base/`) com `BaseContainer`, `BaseOrchestrator` como **fábrica de `BaseUseCase`** (instanciando um `BaseUseCase` limpo a cada execução, sem estado residual entre chamadas) e `BaseUseCase` centralizando o ciclo de execução e a captura/mapeamento uniforme de exceções;
   - explicitar a fronteira genérica de exceções (`services/` define exceções locais herdando da stdlib Python sem importar `app/` ou `<interface>/`; `app/` centraliza captura e mapeamento na sua base de execução).
2. Em `docs/references/architecture.md`, registrar de forma **enxuta e normativa** o mapa arquitetural, os invariantes auditáveis pelo `sdd-architecture-check` e os `allowed_wiring_files` específicos do `py-sdd-toolkit` (sem incluir receitas passo a passo de implementação de novos comandos, que ficam para uma skill interna dedicada).

## 2. Dependências Prévias
- `00_01_13_main_composition_root` (garante que todos os módulos e contratos de `app/`, `cli/` e `main.py` já estão implementados e validados).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/architecture_standard/app_layer.md:1-26` — guia universal da camada `app/` (refinamento mínimo e agnóstico).
- `docs/references/architecture_standard/README.md:1-89` — índice e matriz universal de camadas (sincronização mínima de `app/base` e `BaseUseCase` opcional).
- `docs/references/architecture_standard/checklist.md:1-50` — critérios objetivos universais de auditoria (`sdd-architecture-check`).
- `docs/references/architecture.md:1-33` — especialização arquitetural normativa do `py-sdd-toolkit`.

## 4. Escopo de Criação/Alteração da Task

```text
docs/references/
├── architecture.md   # [A] Especialização normativa enxuta do py-sdd-toolkit
│                     #     (mapa de app/, cli/, main.py, invariantes e wiring)
└── architecture_standard/
    ├── README.md     # [A] Padrão universal atualizado: app/base (módulo ou
    │                 #     subpacote) e fluxo BaseOrchestrator -> BaseUseCase
    ├── app_layer.md  # [A] Padrão universal da camada app/: BaseContainer,
    │                 #     BaseOrchestrator (fábrica), BaseUseCase (limpo por
    │                 #     execução) e fronteira de exceções services/ vs. app/
    └── checklist.md  # [A] Critérios universais sincronizados (agnósticos de
                      #     domínio, sem termos específicos do py-sdd-toolkit)
```

Todos os arquivos acima constam em `allowed_wiring_files`. É expressamente **proibido** introduzir em `docs/references/architecture_standard/` qualquer nome ou contrato específico do `py-sdd-toolkit` (`SkillRegistry`, `ActionRegistry`, `ActionInputValidator`, `ErrorCode`, `BlockedActionError`, `CorruptedStateError`, `StateValidatorPort`, `ResultProtocol`, `ExecutionResult`, `sdd_agent`, `exit_code`, `schema_version`).

## 5. Contratos e Snippets de Referência

### Escopo Universal (`docs/references/architecture_standard/app_layer.md` e `checklist.md`)
```markdown
- [ ] `BaseOrchestrator` atua como fábrica de `BaseUseCase`, instanciando um `BaseUseCase` limpo a cada execução (sem estado residual entre chamadas).
- [ ] `services/` define exceções locais herdando de exceções semânticas da stdlib Python e nunca importa `app/` ou `<interface>/`.
- [ ] A captura e o mapeamento uniforme de exceções de domínio ficam centralizados na base de execução da camada `app/` (`BaseUseCase`, orquestrado via `BaseOrchestrator`).
```

### Escopo Específico do Projeto (`docs/references/architecture.md` — Enxuto e Normativo)
Deve cobrir em formato direto (sem tutorial passo a passo):
1. **Visão Geral e Borda Dual (`cli/` + `main.py`):** `main.py` mínimo delegando para `CliRunnerFactory`/`CliRunner` (`sdd` humano + `--json` e `sdd_agent` JSON + JSON Schema), isolando `schema_version`, envelope JSON ACI (10 chaves) e `exit_code` (`0/1/2/3`) exclusivamente em `cli/` (`app/` nunca conhece detalhes de CLI).
2. **Estrutura Normativa da Camada `app/`:**
   - `app/context.py` (`SharedContext`, `AppConfig`) e `app/bootstrap.py` (`SharedContextFactory`);
   - `app/error_handling/` (`ErrorCode`, `ErrorViolation`, `ExecutionError`, `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`), com exceções específicas de submódulo herdando dessas bases;
   - `app/results/` (`ResultProtocol`, `ExecutionResult`, `ExecutionResultFactory`, `ResultStatus`, `WarningItem`, `NextAction`);
   - `app/state/` (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext`, `StateSnapshot`, `StateValidatorPort` — validação em duas fases: Fase 1 invariantes -> `CORRUPTED`; Fase 2 pré-condições -> `BLOCKED`);
   - `app/commands/` (`BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`, `IrreversibleCommandError`);
   - `app/base/` (`BaseContainer`, `BaseOrchestrator` como fábrica, `BaseUseCase` com execução `@final`, pilha LIFO fixa e `rollback()` idempotente);
   - `app/registry/` (`ActionRegistry`, `ActionInputValidator`, `SkillRegistry`).
3. **Skills e Ativos (`resources/`):** preservado.
4. **Arquivos de Wiring Permitidos (`allowed_wiring_files`):** atualizado com fachadas `__init__.py`, composição/contexto em `app/` (`app/context.py`, `app/bootstrap.py`, registro de ações/skills) e roteamento/runner/bindings em `cli/`.

## 6. Critérios Objetivos de Conclusão
1. `docs/references/architecture_standard/app_layer.md`, `README.md` e `checklist.md` adotam como padrão universal e 100% agnóstico de domínio `app/base` (módulo ou subpacote), `BaseOrchestrator` como fábrica de `BaseUseCase` limpo por execução e a fronteira genérica de exceções (`services/` herdando da stdlib vs. captura centralizada em `app/`).
2. Nenhum arquivo em `docs/references/architecture_standard/` cita contratos ou identificadores específicos do `py-sdd-toolkit` (`SkillRegistry`, `ActionRegistry`, `ActionInputValidator`, `ErrorCode`, `BlockedActionError`, `CorruptedStateError`, `StateValidatorPort`, `ResultProtocol`, `ExecutionResult`, `sdd_agent`, `exit_code`, `schema_version`).
3. `docs/references/architecture.md` documenta de forma enxuta, normativa e sem contradições com o padrão universal a arquitetura concreta de `app/`, `cli/`, `main.py`, invariantes de erro/resultado/estado e `allowed_wiring_files`.
4. Task estritamente documental (`task_type: docs`, `requires_tests: false`): nenhum arquivo de código em `src/` ou de teste em `tests/` é criado ou alterado, `TESTS.md` não existe, todos os `test_hash` das demais tasks permanecem íntegros, e a suíte completa (`SDD_TEST_CMD`) + checks (`SDD_CHECK_CMD`) permanecem 100% verdes.
