---
name: sdd-breakdown
description: >-
  Etapa 3 do SDD (breakdown) em modo manual (sem CLI). Fatia a SPEC.md aprovada
  em tasks de uma unidade arquitetural cada, converte itens aprovados do
  REVIEW.md em tasks e reapresenta tasks que aguardam aprovação. Aceita
  "detalhar <task> [trecho]" para escrever o código completo de um trecho.
---

# Breakdown (`sdd-breakdown`, etapa 3)

## 1. Antes de começar
- Confira o gate comum (`sdd-workflow`, seção 3).
- Se já existir `TASK.md` em `draft`, não recrie nada: reapresente as que existem e vá para a seção 5.
- Leia `SPEC.md`, `CODIGO_RELACIONADO.md`, `guidelines/project/architecture.md` e os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` indicar para estas tasks. Se faltar código relacionado, complemente com `sdd-code-discovery`.
- Para escrever os snippets, abra também os que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar.

## 2. Fatiar
Ordene de dentro para fora, sem ciclo, e escolha o tipo:

| `task_type` | Quando | Testes |
|---|---|---|
| `task` | Comportamento novo ou contrato que muda | TDD |
| `bugfix` | Comportamento previsto na `SPEC.md` que falha | TDD |
| `refactor` | A estrutura muda, o comportamento não | Os que já existem |
| `chore` | Documentação, configuração ou deploy sem lógica testável | Nenhum novo |

Cada `task` cobre no máximo uma unidade:
1. uma operação em `domain/<grupo>/<operacao>/` ou um item de `domain/<grupo>/shared/<nome>/` (extrair regra de uma operação pronta é `task`, porque pede teste novo);
2. uma integração em `integrations/<recurso>/`;
3. um módulo em `utils/<tema>.py`;
4. um caso de uso em `application/use_cases/<caso_de_uso>/`;
5. uma borda em `<interface>/` com lógica própria, ou uma página ou seção de UI;
6. só se nenhuma acima servir, outra unidade coesa, com o motivo escrito na `TASK.md`.

- Arquivo sem comportamento próprio (`constants.py`, `exceptions.py`, `dtos.py`) e wiring simples entram na task de quem os usa, exceto contratos compartilhados em spec de Fundação.
- Se uma unidade pedir mais de ~15 testes, reveja o tamanho da task com o usuário.

## 3. Escrever a `TASK.md`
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

## 4. Spec revisada ou contrato que muda
- Se `REVIEW.md` estiver em `approved`, ao criar a task volte-o para `draft` e a `SPEC.md` para `approved`.
- Item `[x]` de `Bugfixes` (ou grupo coeso deles) vira `bugfix`; de `Refatoração`, `refactor`. Anote a task ao lado do item: `- [x] B1. ... -> <EE>_<SS>_<TT>`.
- Muda contrato o que contradiz o escopo, os contratos ou os critérios de aceite da `SPEC.md`. Trocar um componente interno não conta.
- Se mudar contrato, a `SPEC.md` volta para `draft` até o "Sim". Com task já em `done`, suba `spec_version` e registre a mudança em uma linha no Registro de Versões; sem nenhuma, corrija no lugar. Só então crie a task e acerte as pendentes que a mudança afeta.

## 5. Aprovar
- Apresente as tasks em ordem, com tipo, unidade, dependências e resumo. Destaque unidade do tipo 6, arquivo existente a alterar e teste que muda.
- Ofereça `Sim`, `Não` ou `detalhar <task> [trecho]` (também em chamada direta: `/sdd-breakdown detalhar ...`). Em `detalhar`, escreva na própria `TASK.md` o código completo do trecho, ou de toda a lógica da task, comentando o porquê de cada decisão. Não mude o `status` e pergunte de novo. Vale só para aquela task.
- Com o "Sim", ponha as tasks em `approved` e atualize o painel da `SPEC.md` (`Task`, `Tipo`, `Spec Version`, `Depende de`, `Status`).
