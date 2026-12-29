---
name: sdd-task-review
description: >-
  Revisão de uma task do SDD com o usuário, em modo manual (sem CLI), depois do
  breakdown e antes de qualquer teste ou código. Apresenta uma TASK.md em draft,
  tira dúvidas, ajusta o texto e termina com ela em approved. Aceita a task e
  "detalhar [trecho]" para escrever o código completo de um trecho.
---

# Revisão da task (`sdd-task-review`)

Uma task por vez. Escreva só na `TASK.md` e no painel da `SPEC.md`.

1. Confira o gate comum (`sdd-workflow`, seção 3). A task é a que o usuário pediu ou a de menor número em `draft`. Se ele quiser rever uma em `approved`, pare se já houver `TESTS.md` (use `sdd-breakdown`); senão, volte-a para `draft` e atualize o painel.
2. Leia a `TASK.md`, a `SPEC.md` e o código que a task aponta. Confira se ela ainda bate com o que as tasks anteriores entregaram; se uma dependência não está pronta, avise que a task pode mudar.
3. Apresente em poucas linhas: o que a task entrega, a lógica central, o que ficou em `Para detalhar:` e as decisões a conferir (alternativa, risco, caso não coberto). Destaque arquivo existente a alterar e teste que muda, porque o "Sim" autoriza os dois.
4. Converse até o usuário não ter mais dúvida:
   - pergunta: responda, com o código à mão;
   - ajuste: mude a `TASK.md` na hora (e o painel, se mudar tipo ou dependência) e mostre o trecho que mudou;
   - `detalhar [trecho]`: escreva na `TASK.md` o código completo do trecho, ou de toda a lógica, comentando o porquê de cada decisão. Abra antes `guidelines/project/architecture.md` e os guias que os `reading_guide.md` de `guidelines/py_sdd_toolkit/architecture_standard/` e `guidelines/py_sdd_toolkit/code_conventions/` indicarem.
5. Se o ajuste criar, remover, juntar ou dividir task, trocar a unidade ou mexer em outra task ou em contrato da `SPEC.md`, pare: isso é `sdd-breakdown`, seção 5.
6. Pergunte "Aprova a task `<EE>_<SS>_<TT>`?". Só o "Sim" a essa pergunta aprova; dúvida respondida ou ajuste feito, não. Com ele, ponha a `TASK.md` em `approved` e atualize o painel.
