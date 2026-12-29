---
name: sdd-breakdown
description: >-
  Etapa 3 do SDD (breakdown) em modo manual (sem CLI). Divide a SPEC.md aprovada,
  ou os itens aprovados do REVIEW.md, em tasks de uma unidade arquitetural cada.
  Valida a divisão com o usuário e só então escreve cada TASK.md, em draft. O
  conteúdo de cada task é aprovado depois, uma a uma, em sdd-task-review.
---

# Breakdown (`sdd-breakdown`, etapa 3)

## 1. Antes de começar
- Confira o gate comum (`sdd-workflow`, seção 3).
- Leia `SPEC.md`, `CODIGO_RELACIONADO.md`, `REVIEW.md` (se existir), `guidelines/project/architecture.md` e os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` indicar para estas tasks. Se faltar código relacionado, complemente com `sdd-code-discovery`.
- Para escrever os snippets, abra também os que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar.
- Task que está no painel da `SPEC.md` já teve a divisão validada: se faltar a `TASK.md` dela, pule as seções 2 e 3 e vá direto à seção 4.

## 2. Fatiar
Ordene de dentro para fora, sem ciclo, e escolha o tipo:

| `task_type` | Quando | Testes |
|---|---|---|
| `task` | Comportamento novo ou contrato que muda | TDD |
| `bugfix` | Comportamento previsto na `SPEC.md` que falha | TDD |
| `refactor` | A estrutura muda, o comportamento não | Os que já existem |
| `chore` | Documentação, configuração ou deploy sem lógica testável | Nenhum novo |

Cada `task` cobre no máximo uma unidade:
1. uma operação em `domain/<grupo>/<operacao>/` ou um item de `domain/<grupo>/shared/<nome>/` (extrair regra de operação pronta é `task`, pede teste novo e lista o `service.py` antigo em `allowed_existing_files`);
2. uma integração em `integrations/<recurso>/`;
3. um módulo em `utils/<tema>.py`;
4. um caso de uso em `application/use_cases/<caso_de_uso>/`;
5. uma borda em `<interface>/` com lógica própria, ou uma página ou seção de UI;
6. só se nenhuma acima servir, outra unidade coesa, com o motivo escrito na `TASK.md`.

- Arquivo sem comportamento próprio (`constants.py`, `exceptions.py`, `dtos.py`) e wiring simples entram na task de quem os usa, exceto contratos compartilhados em spec de Fundação.

## 3. Validar a divisão
Antes de escrever qualquer `TASK.md`, mostre:
- as tasks em ordem, em tabela, com tipo, entrega, unidade, `depends_on`, arquivos principais e número aproximado de testes;
- qual task atende cada critério de aceite da `SPEC.md` e qual critério ficou sem task;
- o que o usuário precisa conferir, como task grande (mais de ~15 testes) ou pequena demais, unidade do tipo 6 ou ordem que poderia ser outra.

Pergunte "A divisão está certa em tamanho, cobertura e ordem?" e ajuste até o "Sim", que não aprova o conteúdo de nenhuma task. Com ele, registre as tasks em `draft` no painel da `SPEC.md` (`Task` no formato `<EE>_<SS>_<TT>_<nome>`, `Entrega`, `Tipo`, `Spec Version`, `Depende de`, `Status`).

## 4. Escrever a `TASK.md`
Em `tasks/<EE>_<SS>_<TT>_<nome>/TASK.md`:
```yaml
---
status: draft
task_type: task
spec_version: 1   # a versão atual da SPEC.md
depends_on: []
allowed_existing_files: []   # arquivos que já existem e serão alterados, inclusive testes
---
```
Seções, sem repetir a `SPEC.md`:
1. Objetivo: o que a task entrega e qual unidade cobre; em `bugfix`, o que acontece hoje e o que deveria acontecer.
2. Código relacionado: ponteiros `arquivo:linha` para abrir e reutilizar.
3. Arquivos: árvore em bloco `text`, com `[C]` e o papel do arquivo ou `[A]` e o motivo da alteração, em comentários com o `#` alinhado (os longos continuam na linha de baixo).
4. Composição (só caso de uso): entrada e saída, o que o composer usa do `SharedContext` e qual client atende cada `Protocol`.
5. Testes que mudam (se houver): em `refactor`, os arquivos a mover ou renomear; em `task`, os testes do contrato que deixa de valer e por quê.
6. Snippets, como descrito abaixo.
7. Critérios de conclusão: verificáveis por teste, incluindo os caminhos de falha; em `chore`, por comando ou inspeção.

Snippets, para leitura humana:
- Contratos: só assinaturas e campos que outra task ou camada usa, sem corpo.
- Lógica central: corpo completo do que decide o comportamento da task (regra, algoritmo, ordem dos passos, tratamento de falha). Antes de cada bloco, 1 a 3 frases: o que faz, por que assim e o que acontece quando falha. Referência: ~40 linhas de lógica por task.
- Fora: imports, docstrings, `__init__` que só guarda dependências, `__all__`, wiring, mensagens e conversões mecânicas.
- Feche com `Para detalhar:` e a lista dos trechos com lógica que ficaram de fora.

Se a escrita mostrar que a divisão estava errada, volte à seção 3. Ao terminar, não peça aprovação das tasks, que ficam em `draft` e são aprovadas uma a uma em `sdd-task-review`.

## 5. Spec revisada, contrato ou divisão que muda
- Toda task nova ou dividida de outro jeito passa pela seção 3.
- Ao criar a task, se `SPEC.md` estiver em `done`, volte-a para `approved`; se `REVIEW.md` estiver em `approved`, volte-o para `draft` (preservando `reviewed_commit`).
- Item `[x]` de `Bugfixes` (ou grupo coeso) vira `bugfix` e de `Refatoração`, `refactor` — salvo documentação/skills (`chore`) e extração para `shared/` (`task`), conforme a seção 2. Anote a task ao lado: `- [x] B1. ... -> <EE>_<SS>_<TT>`.
- Muda contrato o que contradiz o escopo, os contratos ou os critérios de aceite da `SPEC.md`. Trocar um componente interno não conta.
- Se mudar contrato, a `SPEC.md` volta para `draft` (preservando `base_commit`); com task em `done`, suba `spec_version` e registre no Registro de Versões (sem nenhuma, corrija no lugar). Com o "Sim", volte a `SPEC.md` para `approved`, ponha outras specs abertas afetadas em `needs_review` e só então proponha a divisão.
- Acerte as tasks pendentes afetadas, atualize sua `spec_version` e volte-as para `draft`; se alguma tiver `TESTS.md` em `locked`, volte-o para `draft` e remova de `tests.sha256` os arquivos usados só por ela.
