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
- Só mude `status` com o "Sim" do usuário ou com todos os critérios da etapa cumpridos. Cada "Sim" aprova um artefato só.
- Cada épico vive na branch `<EE>_<epico>`. Commit e troca de branch são do usuário: nunca rode `git commit`, `push`, `checkout`, `switch`, `reset`, `merge` ou `rebase`.
- Faça uma etapa ou uma task por sessão. Ao terminar, mostre o que mudou, sugira o commit e o `/clear` e diga qual é a próxima etapa.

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
    └── TESTS.md            # draft | approved | locked; só em task e bugfix fora do fast-track
```

## 3. Gate comum
Antes de qualquer etapa, acione `sdd-define-state`, com a spec se o usuário disse qual, espere o relatório e decida por ele, não pela conversa. Se a ferramenta não abre a skill em subagente sozinha (`context: fork`), não a leia: mande um subagente com terminal ler e seguir o `SKILL.md` dela. Se algum `status` mudar depois e ainda houver decisão ou ação na mesma sessão, acione-a de novo. Além das condições da própria skill, confira:
- não há bloqueio e `Hashes dos testes` está `ok` ou `sem arquivo` (salvo retomada de `sdd-tdd` ou `sdd-fast-track`);
- do breakdown em diante, `SPEC.md` está em `approved` (ou em `done`, para abrir task nova);
- em TDD, implementação, refactor e `fast_track` já existente (em `draft`, exige só `SPEC.md`, `depends_on` e `spec_version` ok), a task está liberada;
- se a etapa roda testes, `SDD_TEST_CMD` está declarado (nunca chute o runner; pytest com saída 5 conta como verde). Se `SDD_CHECK_CMD` estiver declarado, rode; se ausente, avise no resumo e siga.

Se algo falhar, pare e diga o quê.

## 4. Próxima etapa
Se o usuário trouxer pedido explícito (seção 5, ou revisar task em `draft` ou `approved` sem `TESTS.md`), atenda-o mesmo havendo spec aberta. Senão, com mais de uma spec aberta e sem indicação, proponha a de menor número e confirme; sem nenhuma, veja a seção 5. Depois siga a primeira linha que casar.

| Situação | Próximo passo |
|---|---|
| `IDEACAO.md` ausente ou em `draft` | `sdd-ideation` |
| `requires_ui_mock: true` e `MOCK.md` ausente ou em `draft` | `sdd-ui-mock` |
| `SPEC.md` ausente, em `draft` ou em `needs_review` | `sdd-planning` |
| Nenhuma task, task no painel sem `TASK.md`, item `[x]` do `REVIEW.md` sem task anotada, ou task pendente afetada por nova `spec_version` | `sdd-breakdown` |
| Task com `fast_track: true` fora de `done` | `sdd-fast-track` |
| `task` ou `bugfix` liberada, sem `TESTS.md` em `locked` | `sdd-tdd` |
| `task` ou `bugfix` liberada com `TESTS.md` em `locked`, ou `chore` liberada | `sdd-implementation` |
| `refactor` liberada | `sdd-refactor` |
| Task em `draft` | `sdd-task-review`, com a pedida ou a de menor número |
| Todas em `done`, `REVIEW.md` ausente ou em `draft` | `sdd-review` |
| Todas em `done` e `REVIEW.md` em `approved` | Rodar `SDD_TEST_CMD` e `SDD_CHECK_CMD`; se passarem, marcar os critérios atendidos e pôr a `SPEC.md` em `done` |

Se nada casar, pare e descreva o estado.

## 5. Pedido novo
- Funcionalidade nova: `sdd-ideation`.
- `bugfix` ou `chore` que não muda contrato de uma spec existente: `sdd-fast-track`.
- `refactor`, task nova, mudança de contrato ou da divisão em spec existente: `sdd-breakdown`.
- Código sem `SPEC.md`: avise o usuário. Não crie spec só para uma mudança pequena.
