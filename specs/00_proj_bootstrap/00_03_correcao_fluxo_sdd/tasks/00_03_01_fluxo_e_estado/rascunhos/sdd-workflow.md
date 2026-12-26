---
name: sdd-workflow
description: >-
  Orquestrador do fluxo SDD em modo manual (sem CLI). Acione ao iniciar,
  continuar ou diagnosticar uma funcionalidade em
  specs/<EE>_<epico>/<EE>_<SS>_<spec>/, ou ao receber um pedido novo sobre uma
  spec que já existe. Lê o estado dos arquivos e aponta a próxima etapa.
---

# Orquestrador SDD (`sdd-workflow`)

## 1. Regras gerais
- O estado vive nos arquivos de `specs/`. Leia-o direto, com comandos de leitura (`git branch --show-current`, `git rev-parse HEAD`, `git diff`, `sha256sum`).
- Só mude `status` com o "Sim" do usuário ou com todos os critérios da etapa cumpridos.
- Cada épico vive na branch `<EE>_<epico>`. Commit e troca de branch são do usuário: nunca rode `git commit`, `push`, `checkout`, `switch`, `reset`, `merge` ou `rebase`.
- Faça uma etapa ou uma task por sessão. Ao terminar, mostre o que mudou, sugira o commit (um por task) e o `/clear` e diga qual é a próxima etapa.

## 2. Arquivos e `status`
```text
specs/<EE>_<epico>/<EE>_<SS>_<spec>/
├── IDEACAO.md              # draft | approved
├── MOCK.md, mock.html      # draft | approved; só com requires_ui_mock: true
├── CODIGO_RELACIONADO.md   # sem status; gerado por sdd-code-discovery
├── SPEC.md                 # draft | approved | needs_review | done
├── REVIEW.md               # draft | approved
├── tests.sha256            # hashes dos testes travados da spec
└── tasks/<EE>_<SS>_<TT>_<task>/
    ├── TASK.md             # draft | approved | done
    └── TESTS.md            # draft | approved | locked; só em task e bugfix
```

## 3. Gate comum
Confira antes de qualquer etapa, além das condições da própria skill:
- a branch é `<EE>_<epico>`;
- do breakdown em diante, `SPEC.md` está em `approved` (ou em `done`, para abrir task nova);
- a task está em `approved`, as de `depends_on` em `done`, e a `spec_version` é igual à da `SPEC.md`, ou menor se as mudanças registradas desde então não afetam a task;
- se a etapa roda testes, `AGENTS.md` (ou `CLAUDE.md`) declara `SDD_TEST_CMD`. Nunca chute o runner. Repositório ainda sem testes (no pytest, código de saída 5) conta como suíte verde.

Se algo falhar, pare e diga o quê.

## 4. Próxima etapa
Spec aberta é a que tem a `SPEC.md` ausente ou fora de `done`, ou alguma task fora de `done`. Se houver mais de uma e o usuário não disser qual, proponha a de menor número e confirme. Se não houver nenhuma, veja a seção 5. Depois siga a primeira linha que casar; task liberada é a que passa no gate comum.

| Situação | Próximo passo |
|---|---|
| `IDEACAO.md` ausente ou em `draft` | `sdd-ideation` |
| `requires_ui_mock: true` e `MOCK.md` ausente ou em `draft` | `sdd-ui-mock` |
| `SPEC.md` ausente, em `draft` ou em `needs_review` | `sdd-planning` |
| Task com `fast_track: true` fora de `done` | `sdd-fast-track` |
| Outra task em `draft` | `sdd-breakdown`: reapresentar as tasks que já existem e pedir aprovação |
| Nenhuma task, ou item `[x]` do `REVIEW.md` sem task anotada | `sdd-breakdown` |
| `task` ou `bugfix` liberada, sem `TESTS.md` em `locked` | `sdd-tdd` |
| `task` ou `bugfix` liberada com `TESTS.md` em `locked`, ou `chore` liberada | `sdd-implementation` |
| `refactor` liberada | `sdd-refactor` |
| Todas em `done`, `REVIEW.md` ausente ou em `draft` | `sdd-review` |
| Todas em `done` e `REVIEW.md` em `approved` | Rodar `SDD_TEST_CMD` e `SDD_CHECK_CMD`; se passarem, marcar os critérios atendidos e pôr a `SPEC.md` em `done` |

Se nada casar, pare e descreva o estado.

## 5. Pedido novo
- Funcionalidade nova: `sdd-ideation`.
- `bugfix` ou `chore` que não muda contrato de uma spec existente: `sdd-fast-track`.
- `refactor`, task nova ou mudança de contrato em spec existente: `sdd-breakdown`.
- Código sem `SPEC.md`: avise o usuário. Não crie spec só para uma mudança pequena.
