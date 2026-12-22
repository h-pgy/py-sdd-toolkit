---
approved: false
implemented: false
task_type: task
spec_version: 5
depends_on:
  - 12_cli_router_e_main
allowed_wiring_files:
  - docs/references/architecture_standard/app_layer.md
  - docs/references/architecture.md
  - docs/references/architecture_standard/README.md
  - docs/references/architecture_standard/checklist.md
fast_track: false
---

# Task 13: Alinhamento Documental Normativo (`docs/references/`)

## 1. Objetivo
Atualizar a documentação normativa de arquitetura em `docs/references/` para refletir formalmente os contratos implementados nas Tasks 01–12 (`app/error_handling/`, `app/registry/skills/`, `app/registry/actions/`, `app/state/`, `app/results/`, `app/commands/`, `SharedContext -> BaseContainer -> BaseOrchestrator (factory) -> BaseUseCase (run/LIFO/rollback) -> BaseCommand / ReversibleCommand / IrreversibleCommand`, `ResultProtocol` e separação de exceções `services/` vs. `app/`), mantendo a auditoria `sdd-architecture-check` 100% consistente com o código.

## 2. Dependências Prévias
- `12_cli_router_e_main` (garante que todos os módulos e contratos de `app/`, `cli/` e `main.py` já estão implementados e validados).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/architecture_standard/app_layer.md:1-26` — documento atual da camada `app/` a atualizar.
- `docs/references/architecture.md:7-33` — especialização arquitetural do `py-sdd-toolkit` a atualizar.
- `docs/references/architecture_standard/README.md:39-76` — árvore ilustrativa e matriz de dependências da camada `app/` a sincronizar.
- `docs/references/architecture_standard/checklist.md:14-45` — critérios objetivos de auditoria (`sdd-architecture-check`) a sincronizar.

## 4. Escopo de Criação/Alteração da Task
- **Arquivos atualizados (`allowed_wiring_files`):**
  - `docs/references/architecture_standard/app_layer.md` — documentar `app/error_handling/`, `SharedContext`, `BaseContainer`, `BaseOrchestrator` (fábrica de `UseCase`), `BaseUseCase` (`run`, pilha LIFO, `rollback`), `BaseCommand`/`ReversibleCommand`/`IrreversibleCommand`, `ResultProtocol`, `ActionRegistry`, `ActionInputValidator`, `SkillRegistry` e separação de exceções `services/` vs. `app/` (gestor central em `app/error_handling/` e exceções de domínio em seus respectivos submódulos).
  - `docs/references/architecture.md` — atualizar visão geral, gancho abstrato de máquina de estados (`AbstractState`/`StateSnapshot`/`StateValidatorPort`), fluxo `CliRouter -> ActionRegistry -> ActionInputValidator -> BaseContainer -> BaseOrchestrator -> BaseUseCase` e `allowed_wiring_files`.
  - `docs/references/architecture_standard/README.md` — sincronizar a organização lógica e a tabela da camada `app/` com `app_layer.md`.
  - `docs/references/architecture_standard/checklist.md` — sincronizar os critérios de auditoria da camada `app/`, exceções e fronteiras com o novo padrão.

## 5. Contratos e Snippets de Referência

### Fluxo Normativo a Documentar em `docs/references/architecture_standard/app_layer.md` e `docs/references/architecture.md`
```text
main.py (Composition Root)
  -> CliRouter (sdd / sdd_agent) -> ActionRegistry (resolve ActionDescriptor) -> ActionInputValidator (valida InputDTO)
  -> BaseContainer(SharedContext).build() -> BaseOrchestrator.execute(input_dto)
  -> BaseUseCase.run(input_dto)  [instância limpa por execução + pilha LIFO fixa]
       -> StateValidatorPort (Fase 1: invariantes -> CORRUPTED; Fase 2: pré-condições -> BLOCKED)
       -> BaseCommand / ReversibleCommand / IrreversibleCommand (rollback LIFO em falha)
       -> validação de NextAction (ActionRegistry + SkillRegistry)
       -> ExecutionResult[TOutput] (implementa ResultProtocol[TOutput], sem exit_code/schema_version)
  -> CliFormatter (JSON ACI 10 chaves ou saída humana + exit_code)
```

### Política de Exceções a Documentar em `docs/references/architecture_standard/checklist.md`
```markdown
- [ ] `services/` define exceções locais herdando da stdlib Python e nunca importa `app/` ou `cli/`.
- [ ] `app/error_handling/` centraliza o gestor de erros (`ErrorCode`, `ErrorViolation`, `ExecutionError`, `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`), enquanto exceções específicas de domínio moram em seus respectivos submódulos herdando destas bases; `app/` nunca usa `exit_code` ou `schema_version`.
- [ ] `BaseOrchestrator` atua como fábrica de `BaseUseCase` (sem estado residual entre execuções) e `BaseUseCase` mantém pilha LIFO fixa com `rollback()`.
```

## 6. Critérios Objetivos de Conclusão
1. `docs/references/architecture_standard/app_layer.md` documenta integralmente `app/error_handling/`, `SharedContext`, `BaseContainer`, `BaseOrchestrator`, `BaseUseCase`, `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`, `ResultProtocol`, `ActionRegistry`, `ActionInputValidator` e `SkillRegistry`.
2. `docs/references/architecture.md` reflete a arquitetura efetiva de `app/`, `cli/` e `main.py` sem contradições com `app_layer.md`.
3. `docs/references/architecture_standard/README.md` e `docs/references/architecture_standard/checklist.md` não contêm referências obsoletas contraditórias ao modelo `BaseOrchestrator -> BaseUseCase` e ao gestor central `app/error_handling/`.
4. Testes de consistência documental (5 testes em `tests/test_architecture_docs.py`) validam a presença dos contratos normativos e a ausência de contradições, com suíte completa, `ruff` e `mypy --strict` 100% limpos.
