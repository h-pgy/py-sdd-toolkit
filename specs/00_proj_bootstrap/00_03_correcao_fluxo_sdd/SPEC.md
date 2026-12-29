---
status: approved
spec_version: 4
base_commit: "459693d669fffd1be43aa9d527669ecfe37678d9413e4601d1a48cb394b4837e"
---

# Especificação Macro: Correção do Fluxo SDD

## 1. Objetivo e Escopo

### Problema
A avaliação do workflow (25/12/2026, commit `459693d`) mostrou que o fluxo trava em alguns estados, fecha spec sem revisão, tem 14 contradições entre documentos e carrega até 237 itens de regra em uma sessão.

### O que entra
- Skills `sdd-*`, com o estado dos artefatos em um campo `status`.
- Correção das contradições nas guidelines e na arquitetura-alvo.
- Um `reading_guide.md` por pasta de guias, que diz quando ler cada um.
- Skill temporária `sdd-define-state`, que lê o estado e devolve um relatório fixo.
- Skill nova `sdd-fast-track` e remoção de `sdd-create-use-case`.
- Aprovação em dois passos: a divisão das tasks em `sdd-breakdown` e cada task, uma a uma, na skill nova `sdd-task-review`.
- Ruff, bloqueio de Git e de abertura de PR no Claude Code e no Antigravity, e `AGENTS.md`.
- Pasta da spec de refatoração do código, só com a ideação em rascunho.
- Limpeza das notas históricas: sai o que conflita com as guidelines ou com as skills.
- Uma revisão final do número e da clareza das instruções.

### O que fica fora
- Qualquer arquivo em `src/` e `tests/`.
- Regras de front-end, de mock e de teste de UI.
- Gates, hashes e medição em código, que entram com a CLI.

---

## 2. Código Existente Relacionado

Levantamento em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Pontos de partida: a máquina de estados (`.agents/skills/sdd-workflow/SKILL.md:34-45`), a trava de testes (`guidelines/py_sdd_toolkit/testing_standard.md:63-71`) e a arquitetura-alvo (`guidelines/project/architecture.md`).

---

## 3. Arquitetura e Componentes

**Âncora:** Transversal (Governança / Docs / Infra). Nenhuma camada de `src/` é tocada.

| Task | Entrega | Itens da avaliação |
|---|---|---|
| 01 | Skills do fluxo, estado em `status`, leitura do estado (`sdd-define-state`) e guias de leitura (`reading_guide.md`) | Contrato coberto por teste (5.1), review que reabre (5.2), rota da task não aprovada (5.3), `base_commit` (5.4), review grande e de documentação (5.5), linter antes do hash (5.7), C8, C11, C14, snippets (8.1), aprovação task a task, fast-track (8.2), contrato visível de fora (8.3), tipos e flags (8.4) e lacunas do fluxo |
| 02 | Configuração e arquivos da raiz | Marcador no ruff (5.6), bloqueio de Git, C6, C7, C12 |
| 03 | Padrão de código sem contradição | C1, C3, C4, C5, C9, C10, C13 |
| 04 | Arquitetura-alvo enxuta e spec de refatoração | C2, aviso de que o documento é o alvo, `sdd-create-use-case` |
| 05 | Revisão final das instruções | Número, repetição, contradição e clareza |

Os números entre parênteses são os da avaliação. Os códigos C1 a C14 são as contradições, com a regra que fica para cada uma na task 05, seção 5.3.

**Por que a task 01 troca tudo de uma vez:** skills e artefatos precisam falar o mesmo formato. Trocar em partes deixaria sessões lendo `approved` em um arquivo e `status` em outro. As tasks 02 a 05 já rodam no fluxo novo.

**Rascunhos:** arquivos reescritos por inteiro estão prontos em `tasks/<task>/rascunhos/`, já medidos juntos. A task move o rascunho para o lugar, sem deixar cópia. Você pode editar o rascunho antes de aprovar.

---

## 4. Contratos

### 4.1 Estado dos artefatos

| Artefato | `status` | Quando muda |
|---|---|---|
| `IDEACAO.md`, `MOCK.md` | `draft`, `approved` | "Sim" do usuário |
| `SPEC.md` | `draft`, `approved`, `needs_review`, `done` | "Sim" aprova. Outra spec que afeta o contrato põe em `needs_review`. Fecha em `done` com review aprovado e comandos passando. Volta para `approved` se ganhar task nova e para `draft` se o contrato mudar |
| `TASK.md` | `draft`, `approved`, `done` | Nasce em `draft`. O "Sim" em `sdd-task-review` (ou em `sdd-fast-track`) aprova só aquela task; critérios cumpridos fecham |
| `TESTS.md` | `draft`, `approved`, `locked` | "Sim" aprova; fase Red concluída trava |
| `REVIEW.md` | `draft`, `approved` | A escolha dos itens aprova; task nova na spec volta para `draft` |

- A divisão das tasks não tem `status`: o "Sim" a ela é o que põe as tasks no painel da `SPEC.md`. Task no painel sem `TASK.md` é escrita que ficou pela metade.
- Saem `approved`, `implemented`, `needs_review`, `requires_tests` e `allowed_wiring_files`.
- `allowed_existing_files` vira a lista única de arquivos existentes que a task altera. O motivo vai na árvore de arquivos da `TASK.md`.
- `REVIEW.md` ganha `reviewed_commit`, de onde parte a rodada seguinte.
- `fast_track: true` só aparece em task criada por `sdd-fast-track`.

### 4.2 Tipos de task

| `task_type` | Uso | TDD |
|---|---|---|
| `task` | Comportamento novo ou contrato que muda | Sim |
| `bugfix` | Comportamento previsto que falha | Sim |
| `refactor` | A estrutura muda, o comportamento não | Usa os testes que existem |
| `chore` | Documentação, configuração ou deploy sem lógica testável | Não |

### 4.3 Testes travados
- Os hashes ficam em `<spec_dir>/tests.sha256`, no formato do `sha256sum`, e `sha256sum -c` confere.
- Teste travado só muda em quatro casos, com aprovação: teste errado, teste que falta, contrato trocado por uma `task` e arquivo movido por um `refactor`.
- As specs já fechadas mantêm `test_files` nos `TESTS.md`, como histórico.

### 4.4 Onde cada regra mora
Cada regra tem um dono. Os outros documentos apontam para ele, sem repetir.

| Assunto | Dono |
|---|---|
| Leitura do estado, task liberada e bloqueio | `sdd-define-state`, até uma ferramenta da CLI devolver o mesmo relatório |
| Rota, condições comuns, commit e `/clear` | `sdd-workflow` |
| Validar a divisão das tasks | `sdd-breakdown` |
| Revisar, detalhar e aprovar uma task | `sdd-task-review` |
| Passo a passo e leitura obrigatória da etapa | Skill da etapa |
| Como é um bom teste e quando um teste travado muda | `testing_standard.md` |
| Arquivo existente e marcador `# sdd-task:` | `task_isolation.md` |
| Quando abrir cada guia | `reading_guide.md` de `architecture_standard/` e de `code_conventions/`. As skills só apontam para eles |
| Camadas, dependências e fachada | `architecture_standard/` |
| Forma de cada elemento (classe, função, DTO, `Protocol`, exceção, constante) | O guia dele em `code_conventions/` |
| O que é próprio do projeto | `guidelines/project/` |
| Proibições que valem fora do fluxo (Git, dependências) | `AGENTS.md` |

### 4.5 Teto de instruções
Cada célula traz a leitura obrigatória da etapa / o pior caso, com todos os guias sob demanda.

| Etapa | Itens hoje | Itens com os rascunhos | Frases hoje | Frases com os rascunhos | Palavras hoje | Palavras com os rascunhos |
|---|---:|---:|---:|---:|---:|---:|
| ideation | 53 / 53 | 53 / 53 | 92 / 92 | 91 / 91 | 1.990 / 1.990 | 1.500 / 1.500 |
| planning | 137 / 172 | 98 / 140 | 223 / 273 | 179 / 247 | 4.619 / 5.734 | 3.118 / 4.427 |
| breakdown | 192 / 237 | 102 / 195 | 298 / 364 | 194 / 342 | 5.952 / 7.456 | 3.059 / 5.943 |
| task-review | - | 41 / 138 | - | 80 / 233 | - | 1.219 / 4.184 |
| tdd | 161 / 176 | 88 / 143 | 251 / 274 | 148 / 234 | 5.028 / 5.536 | 2.483 / 4.216 |
| implementation | 136 / 225 | 61 / 189 | 220 / 355 | 123 / 329 | 4.485 / 7.420 | 1.687 / 5.636 |
| review | 160 / 160 | 114 / 114 | 243 / 243 | 198 / 198 | 4.951 / 4.951 | 3.258 / 3.258 |
| refactor | 123 / 202 | 56 / 184 | 194 / 314 | 116 / 322 | 3.880 / 6.315 | 1.602 / 5.551 |
| fast-track | - | 43 / 186 | - | 80 / 328 | - | 1.201 / 5.608 |

`sdd-define-state` fica fora desta conta e do total de palavras: roda em subagente, devolve só o relatório e sai quando a CLI existir. Em ferramenta sem subagente, ela soma à carga da sessão.

Item é cada item de lista ou linha de tabela. A frase também conta, porque juntar duas regras em um item baixa os itens sem tirar instrução. É o que se vê no pior caso de breakdown, implementation e refactor: com os rascunhos, os itens caem, mas as frases quase não mudam. O volume ali está nos guias, que repetem as mesmas regras. A task 05 cortou essa repetição para chegar aos tetos da versão 1. Eles ficaram apertados: a auditoria de 29/12/2026 achou uma instrução perdida no corte, e regra nova só cabia espremida em frase longa. Os tetos desde a versão 4:

- até 130 itens na leitura obrigatória e até 200 no pior caso (eram 120 e 180), para uma lista clara não perder para um parágrafo denso;
- até 350 frases no pior caso (eram 320);
- nenhuma etapa com mais palavras do que no commit `459693d` (a comparação de frases saiu);
- skills `sdd-*` e guidelines com até 13.000 palavras no total (eram 11.500; no commit `459693d`, 16.993);
- nenhum item com mais de 60 palavras, porque item longo esconde várias instruções.

### 4.6 Regras que saem das skills
Os rascunhos foram comparados com as skills de hoje, regra por regra. Fora o que a avaliação já pedia para mudar, saem estas oito. O resto que saiu é detalhe de formatação e de apresentação. Para manter alguma, diga qual ou edite o rascunho antes de aprovar.

| # | Regra que sai | Onde está hoje | O que fica no lugar |
|---|---|---|---|
| 1 | Task de `docs`, `config` ou `deploy` pode passar por TDD, com `requires_tests: true` | `sdd-breakdown:42,52`, `sdd-tdd:20` | As três viram `chore`, sem TDD. Se há lógica para testar, a task é do tipo `task` |
| 2 | Toda `TASK.md` traz o "Mapa Arquitetural e DI", ou "Não se aplica" com o motivo | `sdd-breakdown:59-62` | O mapa continua em caso de uso. Nas outras camadas, os contratos do snippet mostram entrada, saída e `Protocol` |
| 3 | A `TASK.md` tem uma seção "Dependências prévias" | `sdd-breakdown:57` | A mesma lista em `depends_on`, no frontmatter |
| 4 | `IDEACAO.md` e `MOCK.md` são marcados como consumidos quando a `SPEC.md` é aprovada | `sdd-planning:60,69` | Ficam em `approved`. Nenhuma etapa lê essa marca hoje |
| 5 | O agente para ao achar um estado corrompido: `task` ou `bugfix` com `requires_tests: false`, ou `TESTS.md` em task sem TDD | `sdd-workflow:39,42-43`, `sdd-tdd:19`, `sdd-implementation:20,28,50` | Sem a flag, o primeiro caso deixa de existir. No segundo, o arquivo é ignorado |
| 6 | O `REVIEW.md` repete `spec_version` e `base_commit` | `sdd-review:38-39` | `reviewed_commit`, até onde o review já foi. Os outros dois continuam na `SPEC.md` |
| 7 | Leitura obrigatória de `testing_standard.md` no breakdown, de `project/architecture.md` e `task_isolation.md` no TDD e de `architecture_standard/README.md` na implementação e no refactor | `sdd-breakdown:22`, `sdd-tdd:52`, `sdd-implementation:34`, `sdd-refactor:26` | Cada etapa lê só os guias que os `reading_guide.md` indicam para o que vai escrever. `task_isolation.md` é aberto quando falta um arquivo na lista autorizada |
| 8 | A `TASK.md` de `refactor` cita o código do achado (`R1`) | `sdd-breakdown:73` | O vínculo fica no `REVIEW.md`, com a task anotada ao lado do item |

---

## 5. Restrições Não-Funcionais
- As skills `sdd-*` e `guidelines/py_sdd_toolkit/` continuam universais: não citam este projeto.
- Nenhuma dependência nova. Os scripts desta spec usam só a stdlib, rodam uma vez e não entram no repositório. A exceção é o hook que faz o bloqueio no Antigravity (task 02).
- Os links `CLAUDE.md -> AGENTS.md` e `.claude/skills -> ../.agents/skills` continuam intactos.
- `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam ao fim de cada task.
- Para mover arquivo, use `mv`. Commit continua sendo do usuário, um por task.

---

## 6. Critérios de Aceite Macro

- [ ] 1. Toda combinação de estado tem próximo passo na tabela de `sdd-workflow` ou cai no "pare e descreva o estado".
- [ ] 2. Nenhum frontmatter em `specs/` e nenhuma skill ou guideline usa os campos que saíram (4.1).
- [ ] 3. Há caminho escrito e aprovado para mudar teste travado nos quatro casos de 4.3, em `sdd-breakdown`, `sdd-tdd`, `sdd-implementation` e `sdd-refactor`.
- [ ] 4. Task criada depois do review leva a um novo review, que parte de `reviewed_commit`.
- [ ] 5. Bugfix que não muda contrato cabe em uma sessão, com uma aprovação.
- [ ] 6. As contradições C1 a C14 têm uma regra só, conferida uma a uma na task 05.
- [ ] 7. O ruff aceita o marcador `# sdd-task:` acima de 100 colunas e continua recusando outras linhas longas.
- [ ] 8. O Claude Code e o Antigravity recusam os oito comandos listados na task 02, a partir de uma lista só.
- [ ] 9. Os tetos de 4.5 são cumpridos, com a medição final registrada na task 07.
- [ ] 10. Uma sessão sem contexto responde certo aos cenários da task 05.
- [ ] 11. A spec de refatoração existe como `00_04`, e as duas seguintes foram renumeradas.
- [ ] 12. `src/` e `tests/` não mudaram, e os dois comandos do projeto passam.
- [ ] 13. `sdd-breakdown` pede aprovação só da divisão, e toda task fora do fast-track é aprovada sozinha, em `sdd-task-review`.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
| Task | Tipo | Spec Version | Depende de | Status |
|---|---|---|---|---|
| [00_03_01_fluxo_e_estado](tasks/00_03_01_fluxo_e_estado/TASK.md) | `chore` | `1` | `-` | `done` |
| [00_03_02_configuracao_e_raiz](tasks/00_03_02_configuracao_e_raiz/TASK.md) | `chore` | `2` | `00_03_01_fluxo_e_estado` | `done` |
| [00_03_03_padrao_de_codigo](tasks/00_03_03_padrao_de_codigo/TASK.md) | `chore` | `3` | `00_03_01_fluxo_e_estado` | `done` |
| [00_03_04_arquitetura_alvo](tasks/00_03_04_arquitetura_alvo/TASK.md) | `chore` | `1` | `00_03_02_configuracao_e_raiz`, `00_03_03_padrao_de_codigo` | `done` |
| [00_03_05_revisao_de_instrucoes](tasks/00_03_05_revisao_de_instrucoes/TASK.md) | `chore` | `3` | todas as anteriores | `done` |
| [00_03_06_ajustes_auditoria_skills](tasks/00_03_06_ajustes_auditoria_skills/TASK.md) | `chore` | `3` | `00_03_05_revisao_de_instrucoes` | `done` |
| [00_03_07_ajustes_auditoria_etapas](tasks/00_03_07_ajustes_auditoria_etapas/TASK.md) | `chore` | `4` | `00_03_06_ajustes_auditoria_skills` | `done` |
| [00_03_08_correcoes_do_review](tasks/00_03_08_correcoes_do_review/TASK.md) | `chore` | `4` | `00_03_07_ajustes_auditoria_etapas` | `done` |
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-25` | Versão inicial da especificação. |
| `2` | `2026-12-26` | O bloqueio de Git passa a valer também no Antigravity, por um hook no repositório, e inclui `gh pr create`. As notas históricas entram no escopo e já foram limpas, a pedido do usuário. Só afeta a task 02. |
| `3` | `2026-12-26` | A task 03 ganha quatro trechos que ainda diziam a regra antiga de C4, C5 e C9, a pedido do usuário. Só afeta a task 03. |
| `4` | `2026-12-29` | Os tetos da seção 4.5 ganham folga, a pedido do usuário: 13.000 palavras, 350 frases e 130/200 itens. Só afeta a task 07. |
<!-- SDD-VERSIONS-END -->
