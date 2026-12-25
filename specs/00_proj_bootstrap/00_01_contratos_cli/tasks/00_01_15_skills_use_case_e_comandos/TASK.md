---
approved: true
implemented: true
task_type: docs
requires_tests: false
spec_version: 9
depends_on:
  - 00_01_14_alinhamento_documentacao
allowed_wiring_files: []
fast_track: false
---

# Task 15: Skills Utilitárias de Criação de Use Case (`sdd-create-use-case`) e Comandos (`toolkit-create-command`)

## 1. Objetivo
Criar duas skills utilitárias transversais complementares e desacopladas em `.agents/skills/`:
1. **Skill universal distribuível (`sdd-create-use-case`):** destinada a ser distribuída pelo `py-sdd-toolkit` a qualquer projeto Python que adote `architecture_standard/`. Ensina o fluxo padronizado para criar um novo caso de uso em `app/use_cases/<caso_de_uso>/` (`__init__.py`, `container.py`, `orchestrator.py`, `use_case.py`), mantendo 100% de agnosticismo de domínio e oferecendo ponto explícito de composição com especializações locais do projeto.
2. **Skill específica do `py-sdd-toolkit` (`toolkit-create-command`):** skill interna de desenvolvimento deste repositório (prefixo `toolkit-*`, não distribuída em `resources/` aos projetos usuários). Conversa explicitamente com `sdd-create-use-case` (estendendo-a sem duplicar o esqueleto base) para guiar a criação de novos comandos/ações do toolkit sobre `BaseCommand`/`ReversibleCommand`/`IrreversibleCommand`, `BaseUseCase`, `ActionRegistry`, `SkillRegistry`, `app/error_handling/`, `ExecutionResult` e borda CLI dual (`sdd` / `sdd_agent`).

## 2. Dependências Prévias
- `00_01_14_alinhamento_documentacao` (garante que `docs/references/architecture_standard/` e `docs/references/architecture.md` já estejam atualizados com o padrão `BaseContainer -> BaseOrchestrator -> BaseUseCase` e os contratos normativos do projeto).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/architecture_standard/app_layer.md` — contrato universal da camada `app/` (`SharedContext`, `BaseContainer`, `BaseOrchestrator`, `BaseUseCase` e `app/use_cases/<caso_de_uso>/`).
- `docs/references/architecture_standard/checklist.md` — critérios de conformidade arquitetural que `sdd-create-use-case` deve respeitar.
- `docs/references/architecture.md` — especialização normativa do `py-sdd-toolkit` referenciada por `toolkit-create-command`.
- `.agents/skills/sdd-architecture-check/SKILL.md:1-55` e `.agents/skills/sdd-code-discovery/SKILL.md` — referência de formato e estilo de skill utilitária transversal (frontmatter YAML, natureza sem gate próprio, enxuta e objetiva).
- Contratos reais do projeto em `src/py_sdd_toolkit/app/` (`commands/`, `base/`, `registry/`, `error_handling/`, `results/`, `state/`, `context.py`, `bootstrap.py`) e `src/py_sdd_toolkit/cli/` (`parser/`, `router/`, `formatters/`, `runner/`).

## 4. Escopo de Criação/Alteração da Task

```text
.agents/skills/
├── sdd-create-use-case/
│   └── SKILL.md   # [C] Skill universal (distribuível em resources/skills/):
│                  #     criação de casos de uso em app/use_cases/ segundo o
│                  #     architecture_standard/ (100% agnóstica de domínio)
└── toolkit-create-command/
    └── SKILL.md   # [C] Skill interna do py-sdd-toolkit (não distribuída):
                   #     conversa com sdd-create-use-case e adiciona
                   #     BaseCommand, registros, erros/estado e borda CLI dual
```

Ambos os arquivos são novos (`[C]`), sem alteração em `src/` ou `tests/`. A convenção de prefixo (`sdd-*` para skill universal distribuível vs. `toolkit-*` para skill exclusiva de desenvolvimento deste repositório) garante que o bundle de `02_init_projeto` inclua `sdd-create-use-case` e nunca vaze `toolkit-create-command` para projetos usuários.

## 5. Contratos e Snippets de Referência

### Contrato da Skill Universal (`.agents/skills/sdd-create-use-case/SKILL.md`)
- **Frontmatter:** `name: sdd-create-use-case`, `description` clara indicando natureza utilitária transversal (acionada durante `sdd-breakdown`, `sdd-tdd` ou `sdd-implementation` ao criar um novo caso de uso em `app/use_cases/`, sem gate próprio).
- **Agnosticismo estrito:** proibido citar qualquer classe, pacote ou termo específico do `py-sdd-toolkit` (`SkillRegistry`, `ActionRegistry`, `ErrorCode`, `BlockedActionError`, `CorruptedStateError`, `StateValidatorPort`, `ResultProtocol`, `ExecutionResult`, `BaseCommand`, `ReversibleCommand`, `sdd_agent`, `exit_code`, `schema_version`, `sdd-notes-reference`).
- **Conteúdo objetivo:**
  1. Leitura prévia de `docs/references/architecture_standard/app_layer.md`, `docs/references/architecture.md` e eventuais skills/guias especializados do projeto.
  2. Anatomia padrão de `app/use_cases/<caso_de_uso>/` (`__init__.py`, `container.py`, `orchestrator.py`, `use_case.py`, mais `models.py` quando houver DTOs próprios do caso de uso).
  3. Responsabilidade de cada arquivo:
     - `container.py` (`BaseContainer`): recebe `SharedContext`, instancia/reutiliza adapters de `services/integrations/`, injeta nas portas (`ports.py`) de `services/domain/` e devolve o orquestrador;
     - `orchestrator.py` (`BaseOrchestrator`): recebe dependências montadas e instancia um `BaseUseCase` limpo a cada execução (sem estado residual entre chamadas);
     - `use_case.py` (`BaseUseCase`): coordena a sequência de serviços, centraliza tradução/captura de exceções de `services/` (herdadas da stdlib) e devolve o resultado tipado sem depender de `<interface>/`.
  4. Fronteira com `<interface>/` (layer fino chamando o orquestrador sem lógica de negócio) e testes espelhados em `tests/app/use_cases/<caso_de_uso>/` usando *doubles*/*fakes*.
  5. **Gancho de extensão:** instrução explícita para aplicar em seguida a especialização local do projeto (ex.: skill local de criação de comandos/endpoints ou regras de `docs/references/architecture.md`) quando existir.

### Contrato da Skill Específica do Projeto (`.agents/skills/toolkit-create-command/SKILL.md`)
- **Frontmatter:** `name: toolkit-create-command`, `description` clara indicando uso exclusivo no desenvolvimento interno do `py-sdd-toolkit` (fora do bundle distribuível `resources/`), acionada ao criar novos comandos/ações do toolkit.
- **Composição explícita com `sdd-create-use-case`:** declara `sdd-create-use-case` como pré-requisito/base estrutural para o esqueleto de `app/use_cases/<caso_de_uso>/`, sem repetir as regras genéricas de DI/fachada/camadas.
- **Conteúdo objetivo específico do `py-sdd-toolkit`:**
  1. **DTOs de entrada e saída:** `pydantic.BaseModel` com `ConfigDict(frozen=True)` e coleções imutáveis (`tuple`), gerando JSON Schema determinístico para `sdd_agent`.
  2. **Comandos atômicos (`app/commands/`):** quando e como encapsular passos de `services/` em `ReversibleCommand` (efeito colateral reversível com `undo()`) vs. `IrreversibleCommand` (somente leitura ou ação não-reversível) e executá-los via `self._run_command(...)` dentro de `BaseUseCase` para participar da pilha LIFO de `rollback()`.
  3. **Especialização do `BaseUseCase`:** definir `action` (`@property`), `required_states`, `_resolve_context`, `_execute` e `_build_next_action` (`ActionActor`, `NextAction`, `SkillDescriptor`), traduzindo exceções de `services/` para `BlockedActionError` / `CorruptedStateError` / `InternalApplicationError` (`ErrorCode`) e sem nunca usar `exit_code` ou `schema_version` em `app/`.
  4. **Registros centrais (`app/registry/`):** montar `ActionDescriptor` no `ActionRegistry` (conectando `input_model`, `orchestrator_factory` via `BaseContainer(context).build()` e `required_states`) e registrar qualquer `SkillDescriptor` referenciado em `NextAction` no `SkillRegistry`.
  5. **Borda CLI dual (`cli/`):** plugar `CliHumanCommandBinding` (parse de flags humanas + renderização textual) e `CliAgentCommandBinding` (pass-through JSON + `JsonResultFormatter`), verificando suporte automático a `sdd <action>`, `sdd <action> --json`, `sdd_agent <action> --input ...` e `sdd_agent schema <action>`.
  6. **Checklist rápido de testes por camada:** testes de `BaseCommand` (`execute` + `undo`/rollback), `BaseUseCase` (com fakes de `StateValidatorPort`, `ActionRegistry`, `SkillRegistry`) e integração na borda `CliRouter` (`CliIO` isolado).

## 6. Critérios Objetivos de Conclusão
1. `.agents/skills/sdd-create-use-case/SKILL.md` existe com frontmatter YAML válido, segue a estrutura enxuta das skills utilitárias do repositório, está 100% alinhada a `docs/references/architecture_standard/app_layer.md`, inclui gancho explícito de extensão por projeto e **não contém** nenhum termo ou contrato específico do `py-sdd-toolkit`.
2. `.agents/skills/toolkit-create-command/SKILL.md` existe com frontmatter YAML válido, declara explicitamente que é skill interna deste repositório (não distribuível em `resources/`), referencia e compõe com `sdd-create-use-case` sem duplicá-la, e cobre todo o wiring específico do `py-sdd-toolkit` (DTOs Pydantic, `BaseCommand`/`ReversibleCommand`/`IrreversibleCommand`, `BaseUseCase`, `app/error_handling/`, `ExecutionResult`, `ActionRegistry`/`SkillRegistry` e borda `cli/`).
3. As referências de caminhos e símbolos em ambas as skills correspondem fielmente aos arquivos reais implementados em `src/py_sdd_toolkit/` e à documentação atualizada na Task 14.
4. Task estritamente documental (`task_type: docs`, `requires_tests: false`): nenhum arquivo de código em `src/` ou de teste em `tests/` é criado ou alterado, `TESTS.md` não existe, todos os `test_hash` das demais tasks permanecem íntegros, e a suíte completa (`SDD_TEST_CMD`) + checks (`SDD_CHECK_CMD`) permanecem 100% verdes.
