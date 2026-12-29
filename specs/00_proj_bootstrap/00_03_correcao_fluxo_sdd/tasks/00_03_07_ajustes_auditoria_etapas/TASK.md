---
status: done
task_type: chore
fast_track: true
spec_version: 4
depends_on:
  - 00_03_06_ajustes_auditoria_skills
allowed_existing_files:
  - .agents/skills/sdd-architecture-check/SKILL.md
  - .agents/skills/sdd-breakdown/SKILL.md
  - .agents/skills/sdd-define-state/SKILL.md
  - .agents/skills/sdd-fast-track/SKILL.md
  - .agents/skills/sdd-ideation/SKILL.md
  - .agents/skills/sdd-implementation/SKILL.md
  - .agents/skills/sdd-planning/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
  - .agents/skills/sdd-review/SKILL.md
  - .agents/skills/sdd-task-review/SKILL.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-ui-mock/SKILL.md
  - .agents/skills/sdd-workflow/SKILL.md
  - guidelines/py_sdd_toolkit/architecture_standard/checklist.md
  - guidelines/py_sdd_toolkit/code_conventions/task_isolation.md
  - guidelines/py_sdd_toolkit/testing_standard.md
---

# Task 07 (Fast-track): Correções da Auditoria por Etapa

## O que acontece hoje e o que deveria acontecer
Em 29/12/2026, 11 agentes sem contexto auditaram uma etapa cada (commit `3578fdd`). O caminho feliz funciona, mas retomada, mudança no meio da task e comando falhando levam a loop, a ordens contraditórias ou a um ponto sem próximo passo. São 51 achados. Todo desvio deve ter um próximo passo escrito, dentro dos tetos da `SPEC.md` (§4.5, versão 4).

O texto exato foi aprovado em `rascunhos/correcoes.patch`, aplicado sem mudança e apagado ao fechar.

## Causa e correção

### Regras novas, cada uma em um lugar só
| Regra | Onde fica | O que resolve |
|---|---|---|
| **Falha explicada:** teste ou stub de outra task em `locked` não reprova a suíte nem o linter. Ao começar, também não reprovam o defeito que a task corrige e o que ela deixou pela metade | `sdd-workflow` §3 | Suíte vermelha impedia até a task que a consertaria (`sdd-workflow:36-38`, `sdd-implementation:13-14`, `sdd-fast-track:13`) |
| **Mudança no meio da etapa:** segue para `sdd-breakdown` §5 na mesma sessão, para ficar gravada nos arquivos | `sdd-workflow` §1 | "Pare" sem registro, que voltava à mesma etapa (`sdd-fast-track:11`, `sdd-implementation:22`, `sdd-refactor:17`, `sdd-task-review:21`) |
| **`(breakdown pendente)`** no Registro de Versões, até as tasks da mudança de contrato estarem escritas | `sdd-breakdown` §5 | Contrato novo ia para o review sem virar task (`sdd-workflow:47-54`) |
| **Teste de comportamento que já existe** passa de primeira e é provado quebrando o código por um instante | `testing_standard.md` §4 | Lógica sem teste e refactor sem cobertura (`sdd-review:23`, `sdd-tdd:28`) |

### Correções por arquivo
| Arquivo | Correção |
|---|---|
| `sdd-workflow` (`:32-55`) | `TESTS.md` em `locked` vai para a implementação antes de outro TDD. Hash divergente só passa, ao retomar, nos testes da própria task, inclusive em refactor. Fast-track espera `depends_on`. Comando que falha no fechamento reabre o review. Prevê ferramenta sem subagente |
| `sdd-define-state` (`:45,56-59,72`) | Diff só é `ausente` sem origem válida, e não por falta de commit. Informa `Breakdown pendente`. Spec de outro épico é bloqueio |
| `sdd-ideation` (`:16-33`) | Épico novo: conversa, fecha o nome, mostra o `git switch` e só então grava. Regras de numeração, de placeholder e de âncora para refatoração. Sai `bootstrap-notes-reference` |
| `sdd-planning` (`:14-43`) | Espera a decisão se falta `architecture.md`. Mock inviável volta para `draft`. `needs_review` registra origem e motivo. Acerto das tasks fica só no breakdown |
| `sdd-breakdown` (`:36-80`) | Seção 5 reescrita por caso: task nova, que sai, que só muda de conteúdo ou tipo, e contrato que muda. Destino de task removida, fundida ou que muda só de conteúdo ou tipo. `TESTS.md` volta para `draft` em qualquer estado. Spec e review reabrem antes do painel. Notação `[M]` e `[D]` e formato do nome |
| `sdd-task-review` (`:15-21`) | Define o que muda a divisão, mantém o painel em dia e avisa de dependência não pronta |
| `sdd-tdd` (`:13-30`) | Diz o que vai nos stubs e que código existente mantém o corpo. Aponta o `reading_guide.md` |
| `sdd-implementation` (`:15-23`) | Lê o `TESTS.md`. Em UI, segue o mock |
| `sdd-refactor` (`:13-23`) | Libera teste que só atualiza import. Retomada, contagem inicial anotada na `TASK.md` e conferência com `-uall` |
| `sdd-review` (`:16-52`) | Inclui mudança sem commit e arquivo não rastreado. Separa o que é de outra spec. Critério não atendido só fecha se você aceitar. Rascunho sem escolha é reapresentado |
| `sdd-architecture-check`, `checklist.md` §1 | Marcador só em código de `src/`. Vale a união das listas das tasks |
| `sdd-fast-track` (`:11-23`) | Acha a spec dona do código, cria a linha no painel, separa ajuste de desistência e cobre teste que muda. "Pequeno" vira "um assunto só, sem limite de arquivos" |
| `testing_standard.md` §4 | Hash acertado em toda spec que lista o arquivo. Teste que não passa no linter entra no caso "teste errado" |
| `task_isolation.md` (`:4-5`) | Stub e teste da própria task contam como novos. Arquivo extra que afeta contrato vai para o breakdown |
| `sdd-ui-mock` (§1 e §4) | Só o encaixe no fluxo: gate comum, retomada, resposta sem "Sim" e projeto sem catálogo. Camadas, tokens e visual não mudam |

## Decisões a conferir
1. **`sdd-ui-mock` entra**, embora a `00_03_06` a tenha deixado de fora. Para manter fora, tire o trecho dela do patch e a linha do frontmatter.
2. **Fast-track sem limite de arquivos:** o critério passa a ser um assunto só.
3. **Spec pode fechar com critério não atendido**, desde que você aceite e a pendência fique anotada.
4. **Lógica sem teste vira `bugfix`**, tanto a achada no review quanto a que precisa de cobertura antes de um refactor.
5. **Texto em listas, sem espremer:** o total vai de 11.027 para 11.929 palavras, com teto de 13.000. Os cortes que compensavam as regras novas saíram.

## Validação
- [x] `git apply` aplica o patch inteiro e só mudam os 16 arquivos da lista.
- [x] O script da `00_03_05` (§6.1), com os tetos novos (`(130, 200), 350, 13_000, 60`) e comparando só palavras com o `459693d`, termina com `Dentro do teto.`. Medição final registrada aqui.
- [x] Os comandos de `sdd-define-state` rodam nesta spec e devolvem os campos do relatório.
- [x] Os cinco casos graves têm próximo passo escrito: duas tasks aprovadas, import em refactor, refactor interrompido, task que muda de tipo e épico novo.
- [x] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, sem mudança em `src/` e `tests/`.
- [x] `rascunhos/` apagada ao fechar.

### Medição final
Obrigatória / pior caso por etapa, em 29/12/2026. Resultado do script: `Dentro do teto.`

| Etapa | Itens | Frases | Palavras |
|---|---|---|---|
| ideation | 59 / 59 | 112 / 112 | 1.719 / 1.719 |
| planning | 92 / 119 | 167 / 213 | 2.777 / 3.681 |
| breakdown | 97 / 171 | 187 / 314 | 2.835 / 5.191 |
| task-review | 46 / 124 | 95 / 227 | 1.445 / 3.882 |
| tdd | 89 / 143 | 169 / 259 | 2.610 / 4.261 |
| implementation | 58 / 174 | 112 / 308 | 1.631 / 5.197 |
| review | 101 / 101 | 189 / 189 | 3.129 / 3.129 |
| refactor | 54 / 170 | 111 / 307 | 1.595 / 5.161 |
| fast-track | 57 / 182 | 105 / 326 | 1.532 / 5.406 |

Total de skills `sdd-*` (sem `sdd-define-state`) e guidelines: 11.929 palavras (teto: 13.000).
