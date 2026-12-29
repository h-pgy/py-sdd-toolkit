---
status: done
task_type: chore
fast_track: true
spec_version: 3
depends_on:
  - 00_03_05_revisao_de_instrucoes
allowed_existing_files:
  - .agents/skills/sdd-define-state/SKILL.md
  - .agents/skills/sdd-workflow/SKILL.md
  - .agents/skills/sdd-ideation/SKILL.md
  - .agents/skills/sdd-code-discovery/SKILL.md
  - .agents/skills/sdd-planning/SKILL.md
  - .agents/skills/sdd-breakdown/SKILL.md
  - .agents/skills/sdd-task-review/SKILL.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-implementation/SKILL.md
  - .agents/skills/sdd-review/SKILL.md
  - .agents/skills/sdd-architecture-check/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
  - .agents/skills/sdd-fast-track/SKILL.md
  - guidelines/py_sdd_toolkit/architecture_standard/checklist.md
---

# Task 06 (Fast-track): Ajustes das Contradições e Lacunas da Auditoria de Skills

## O que acontece hoje e o que deveria acontecer
Na simulação em contexto limpo das 11 etapas do fluxo SDD, o caminho feliz funcionou, mas desvios de fluxo (revisão de contrato, `bugfix`, `fast-track`, retomada, fechamento de review e pedidos explícitos com spec aberta) apresentaram contradições diretas, lacunas de gate e bugs pontuais nas skills e em `checklist.md`. Todas essas regras devem operar sem contradição, mantendo intactos os contratos e tetos da `SPEC.md` (§4.1–§4.6).

**Fora desta task (conforme `SPEC.md` §1 e §4.6):**
- `sdd-ui-mock/SKILL.md` (regras de front-end/mock estão fora do escopo da `00_03`).
- `task_isolation.md` continua sob demanda (não volta à leitura obrigatória; as skills citam apenas o formato curto do marcador).

## Causa (`arquivo:linha`) e Correção por Arquivo

1. **`.agents/skills/sdd-define-state/SKILL.md`** (`:16, 21-25, 39, 50-54, 56-59, 69-75`):
   - Remover o curto-circuito para `spec_version`: avaliar se toda task fora de `done` com versão menor foi afetada pelo Registro de Versões e reportar explicitamente no relatório.
   - Incluir `Hashes dos testes: falhou` em `Bloqueios` (exceto quando a etapa autorizar retomada).
   - Corrigir `detached HEAD` (não varrer `specs/` inteiro quando `$epico` estiver vazio), trocar `grep -v -- "-> "` por padrão com código de task (`-> [0-9]{2}_[0-9]{2}_[0-9]{2}`), corrigir `"seção 3.4"` → `"item 4 da seção 3"`, padronizar `<EE>_<SS>_<TT>_<task>` e cobrir `Specs abertas: nenhuma` e `Diff do review` sem commits (`ausente`).
2. **`.agents/skills/sdd-workflow/SKILL.md`** (`:32, 33-36, 42-53`):
   - Precisar que reacionar `sdd-define-state` após mudança de `status` vale quando ainda houver decisão/ação na mesma sessão.
   - No gate comum (§3): exigir `Hashes dos testes` ok (salvo retomada de `sdd-tdd`/`sdd-fast-track`), incluir `fast_track` em `Liberada` (quando já existe) e definir fallback para `SDD_CHECK_CMD` (`se declarado, rode; se ausente, avise no resumo e siga`).
   - Em §4/§5: atender pedido explícito do usuário (`Pedido novo` ou revisar task em `draft`/`approved` sem `TESTS.md`) mesmo havendo spec aberta; na tabela automática, checar `spec_version` antes de `fast_track`.
3. **`.agents/skills/sdd-tdd/SKILL.md`** (`:25, 28`) e **`.agents/skills/sdd-implementation/SKILL.md`** (`:12-13, 18`):
   - Em `sdd-tdd` §3.1/§3.4: diferenciar `bugfix` (não substituir código existente por `NotImplementedError`; o teste novo falha pelo defeito atual) e mostrar o formato curto `# sdd-task: <caminho da TASK.md>` no topo dos arquivos em `src/`.
   - Em `sdd-implementation` §1.2–§1.3/§2.2: alinhar pré-condição para *"testes novos e antigos reescritos pelo contrato"*, checar `sha256sum -c` na entrada de `chore` (se `tests.sha256` existir) e citar `# sdd-task: <caminho da TASK.md>` para arquivos novos e editados em `src/`.
4. **`.agents/skills/sdd-review/SKILL.md`** (`:18, 23-24, 51-52`) e **`.agents/skills/sdd-architecture-check/SKILL.md`** (`:18`):
   - Em `sdd-review` §5: quando não houver item aprovado, rodar `SDD_TEST_CMD` e `SDD_CHECK_CMD` **antes** de pôr `REVIEW.md` em `approved` (se falhar, mantém `draft` e para, evitando loop).
   - Em `sdd-review` §3: incluir achados de `Bugfixes` vindos do `sdd-architecture-check`.
   - Em `sdd-review` §2.3 e `sdd-architecture-check` §2.2: passar a pasta da spec / `TASK.md` para auditar `allowed_existing_files`.
5. **`.agents/skills/sdd-planning/SKILL.md`** (`:41`) e **`.agents/skills/sdd-breakdown/SKILL.md`** (`:78-79`):
   - Em ambos: ao voltar task pendente afetada por mudança de contrato para `draft`, se já houver `TESTS.md` em `locked`, voltá-lo para `draft` (e remover suas entradas de `tests.sha256` se não houver outra task usando o arquivo) para não pular `sdd-tdd`.
   - Em `sdd-breakdown` §5: explicitar que após o `"Sim"` da `SPEC.md` ela volta a `approved`, marcar outras specs abertas afetadas como `needs_review` e atualizar `spec_version` das tasks pendentes acertadas.
6. **`.agents/skills/sdd-fast-track/SKILL.md`** (`:13, 19, 20-23`):
   - Permitir retomada no passo 1 se o teste do `bugfix` já estiver Red.
   - Se o usuário responder `"Não"` no passo 3, remover a `TASK.md` em `draft` recém-criada.
   - Em `bugfix`, gravar `<spec_dir>/tests.sha256` ao fim do passo 4 (alinhado a `testing_standard.md` §4) e conferir com `sha256sum -c` no passo 7; citar `# sdd-task: <caminho da TASK.md>` para arquivos em `src/`.
7. **`.agents/skills/sdd-refactor/SKILL.md`** (`:11-12, 17, 23`):
   - Conferir `testing_standard.md` §4 antes do baseline se houver testes a mover/renomear (guardar contagem inicial).
   - Explicitar `# sdd-task: <caminho da TASK.md>` para arquivos novos e editados em `src/` e `sha256sum -c <spec_dir>/tests.sha256` no fechamento sempre que o arquivo existir.
8. **`.agents/skills/sdd-task-review/SKILL.md`** (`:13, 15, 19`):
   - Atualizar o painel ao reverter task `approved` para `draft` (e avisar para usar `sdd-breakdown`/parar se já tiver `TESTS.md`), incluir `Para detalhar:` na apresentação e incluir `guidelines/project/architecture.md` em `detalhar`.
9. **`.agents/skills/sdd-ideation/SKILL.md`** (`:26, 36`) e **`.agents/skills/sdd-code-discovery/SKILL.md`** (`:20-21`):
   - Remover título legado `(Via Inspeção Direta de specs/)` e delimitar leitura em `sdd-ideation` §2 a `AGENTS.md` e `guidelines/project/architecture.md`.
   - Em `sdd-code-discovery` §1: esclarecer que, se o subagente for somente leitura, devolve os ponteiros para o agente principal gravar `CODIGO_RELACIONADO.md`.
10. **`guidelines/py_sdd_toolkit/architecture_standard/checklist.md`** (`:58`):
    - Alinhar §7 com `code_conventions/classes.md:16`: restringir a exceção de fronteira de I/O testável apenas a `Protocol` (sem exceção para `Factory` e `Null Object` com implementação única).

## Validação
- `SDD_TEST_CMD` e `SDD_CHECK_CMD` passando (`src/` e `tests/` sem alterações).
- Script de medição da `00_03_05` terminando com `Dentro do teto.` (tetos da `SPEC.md` §4.5 e nenhum item > 60 palavras).
