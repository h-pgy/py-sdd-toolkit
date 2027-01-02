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
- Leia `SPEC.md`, `CODIGO_RELACIONADO.md`, `REVIEW.md` e `MOCK.md` (se existirem), `guidelines/project/architecture.md` e os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` indicar para estas tasks. Se faltar código relacionado, complemente com `sdd-code-discovery`.
- Para listar os arquivos e escrever os snippets, abra também os que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar.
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

- Arquivo sem comportamento próprio (`constants.py`, `exceptions.py`, `dtos.py`) e wiring simples entram na task de quem os usa, exceto contratos compartilhados em spec de Fundação (`chore`, se não houver o que testar).

## 3. Validar a divisão
Antes de escrever qualquer `TASK.md`, mostre:
- as tasks em ordem, com as que saem ou se fundem, em tabela com tipo, entrega, unidade, `depends_on`, arquivos principais e número aproximado de testes;
- qual task atende cada critério de aceite da `SPEC.md` e qual critério ficou sem task;
- o que o usuário precisa conferir, como task grande (mais de ~15 testes) ou pequena demais, unidade do tipo 6 ou ordem que poderia ser outra.

Pergunte "A divisão está certa em tamanho, cobertura e ordem?" e ajuste até o "Sim", que não aprova o conteúdo de nenhuma task. Com ele, registre as tasks em `draft` no painel da `SPEC.md` (`Task` no formato `<EE>_<SS>_<TT>_<nome>`, com o nome em `snake_case` sem acento, `Entrega`, `Tipo`, `Spec Version`, `Depende de`, `Status`).

## 4. Escrever a `TASK.md`
Em `tasks/<EE>_<SS>_<TT>_<nome>/TASK.md`:
```yaml
---
status: draft
task_type: task
spec_version: 1   # a versão atual da SPEC.md
depends_on: []   # nome completo da pasta da task
allowed_existing_files: []   # arquivos que já existem e serão alterados, inclusive testes
---
```
Seções, sem repetir a `SPEC.md`:
1. Objetivo: o que a task entrega e qual unidade cobre; em `bugfix`, o que acontece hoje e o que deveria acontecer.
2. Código relacionado: ponteiros `arquivo:linha` para abrir e reutilizar.
3. Arquivos: árvore em bloco `text`, com `[C]` e o papel do arquivo, `[A]` e o motivo da alteração, `[M] antigo -> novo` ou `[D]`, em comentários com o `#` alinhado (os longos continuam na linha de baixo).
4. Composição (só caso de uso): entrada e saída, o que o composer usa do `SharedContext` e qual client atende cada `Protocol`.
5. Testes que mudam (se houver): em `refactor`, os que mudam de lugar, nome ou só de import; em `task`, os testes do contrato que deixa de valer e por quê.
6. Snippets, como descrito abaixo.
7. Critérios de conclusão: verificáveis por teste, incluindo os caminhos de falha; em `chore`, por comando ou inspeção.

Snippets, para leitura humana:
- Todo snippet começa com um comentário com o caminho completo do arquivo, desde a raiz do repositório (`# src/.../arquivo.py`).
- Contratos: só assinaturas e campos que outra task ou camada usa, sem corpo.
- Lógica central: corpo completo do que decide o comportamento da task (regra, algoritmo, ordem dos passos, tratamento de falha). Antes de cada bloco, 1 a 3 frases: o que faz, por que assim e o que acontece quando falha. Referência: ~40 linhas de lógica por task.
- Fora: imports, docstrings, `__init__` que só guarda dependências, `__all__`, wiring, mensagens e conversões mecânicas.
- Feche com `Para detalhar:` e a lista dos trechos com lógica que ficaram de fora.

Se a escrita mostrar que a divisão estava errada, volte à seção 3. Ao terminar, não peça aprovação das tasks, que ficam em `draft` e são aprovadas uma a uma em `sdd-task-review`.

## 5. Spec revisada, contrato ou divisão que muda
Task nova, ou dividida de outro jeito:
- Passa pela seção 3. Com o "Sim", antes de registrar no painel, volte a `SPEC.md` de `done` para `approved` e o `REVIEW.md` de `approved` para `draft` (preservando `reviewed_commit`).
- Item `[x]` do `REVIEW.md` (ou grupo coeso) vira task: `Bugfixes` vira `bugfix`, inclusive lógica sem teste; `Refatoração` vira `refactor`. Exceções, conforme a seção 2: documentação e skills são `chore`, e extração para `shared/` é `task`.
- Ao registrar no painel, anote a task ao lado do item: `- [x] B1. ... -> <EE>_<SS>_<TT>`.

Task que sai ou se funde com outra:
- Mostre na divisão o que será apagado e, com o "Sim", apague a pasta, a linha do painel, os hashes, os stubs e os testes que são só dela.
- Se ela está anotada no `REVIEW.md`, apague a anotação ou, na fusão, troque-a pela da task que ficou com o item. Se o usuário desistiu também do item, volte-o para `[ ]`.

Task em que só muda o conteúdo ou o tipo:
- Ajuste a `TASK.md`, liste nela o código já escrito, tire `fast_track` se ela deixou de caber no fast-track e siga para `sdd-task-review`.

Contrato que muda (contradiz o escopo, os contratos ou os critérios de aceite da `SPEC.md`; trocar um componente interno não conta):
- Volte a `SPEC.md` para `draft` (preservando `base_commit`) e, com task em `done`, suba `spec_version`.
- Anote a mudança no Registro de Versões, terminando a linha com `(breakdown pendente)`. A marca só sai quando todas as tasks da mudança estiverem escritas.
- Com o "Sim", ponha a `SPEC.md` em `approved`. Ponha em `needs_review` as outras specs abertas cujo contrato ou premissa mudou, anote no Registro de Versões de cada uma a origem e o que mudou, e liste-as ao usuário. Só então proponha a divisão.

Em todos os casos, a task pendente que mudar:
- volta para `draft`, com `spec_version` e painel em dia;
- se tiver `TESTS.md`, ele também volta para `draft`, e saem de `tests.sha256` os arquivos usados só por ela.
