---
status: done
task_type: chore
fast_track: true
spec_version: 4
depends_on:
  - 00_03_07_ajustes_auditoria_etapas
allowed_existing_files:
  - .agents/skills/sdd-breakdown/SKILL.md
  - .agents/skills/sdd-fast-track/SKILL.md
  - guidelines/py_sdd_toolkit/code_conventions/dtos_and_models.md
  - guidelines/py_sdd_toolkit/code_conventions/functions_and_methods.md
  - guidelines/py_sdd_toolkit/code_conventions/granularity.md
  - guidelines/py_sdd_toolkit/code_conventions/reading_guide.md
  - pyproject.toml
---

# Task 08 (Fast-track): Correções do Review

Resolve os quatro itens aprovados no [REVIEW.md](../../REVIEW.md): B1, B2, R1 e R2. É `chore` porque só muda skill, guia e configuração, sem lógica testável. Nenhum teste muda.

## B1. Anotação que sobra no `REVIEW.md`
- **Hoje:** quem desiste do fast-track, ou tira ou funde uma task, não é mandado limpar a anotação `-> <EE>_<SS>_<TT>`. `sdd-define-state` (`:41`) entende que o item já tem task, e a spec pode fechar sem ele.
- **Deveria:** o item volta a aparecer em "aprovados sem task" ou sai da lista por decisão do usuário.
- **Causa:** `sdd-fast-track/SKILL.md:27` e `sdd-breakdown/SKILL.md:81` só listam pasta, painel, hashes, stubs e testes.
- **Correção:** a regra fica em `sdd-breakdown`, seção 5, e o fast-track aponta para ela.

```diff
@@ .agents/skills/sdd-breakdown/SKILL.md, seção 5, "Task que sai ou se funde com outra"
 - Mostre na divisão o que será apagado e, com o "Sim", apague a pasta, a linha do painel, os hashes, os stubs e os testes que são só dela.
+- Se ela está anotada no `REVIEW.md`, apague a anotação ou, na fusão, troque-a pela da task que ficou com o item. Se o usuário desistiu também do item, volte-o para `[ ]`.
@@ .agents/skills/sdd-fast-track/SKILL.md:27
-   - Desistência: remova a pasta da task e a linha do painel.
+   - Desistência: remova a pasta da task, a linha do painel e a anotação no `REVIEW.md`, como em `sdd-breakdown`, seção 5.
```

## B2. Ruff libera linha longa com `TODO`, `FIXME` e `XXX`
- **Hoje:** `# TODO:` com mais de 100 colunas passa.
- **Deveria:** só o marcador `# sdd-task:` passa, como diz o critério 7 da `SPEC.md`.
- **Causa:** `ignore-overlong-task-comments` vale para todas as etiquetas de `task-tags` (`pyproject.toml:46`).

```diff
@@ pyproject.toml:46
-task-tags = ["TODO", "FIXME", "XXX", "sdd-task"]
+task-tags = ["sdd-task"]
```

## R1. Três regras que apontam em círculo
- **Hoje:** `classes.md:16` manda para o guia dono da regra, e o dono manda de volta para `classes.md`, que já não a tem.
- **Deveria:** só `classes.md` aponta. A regra continua inteira no dono.
- **Correção:** apagar ` (ver [classes.md](classes.md))` do fim de três trechos, sem mudar o resto:

| Arquivo | Trecho que perde a referência |
|---|---|
| `functions_and_methods.md:5` | "...embrulham atribuições ou chamadas simples" |
| `granularity.md:9` | "Mantenha lógica fortemente coesa junta no mesmo arquivo" |
| `dtos_and_models.md:5` | "...implementação única fora de fronteira de I/O" |

## R2. "Arquivo novo primeiro" não chega a quem decide os arquivos
- **Hoje:** a regra está em `task_isolation.md:3`, mas o breakdown, que monta a lista de arquivos, não é levado até ela.
- **Deveria:** quem lista os arquivos de uma task abre `task_isolation.md` antes.
- **Causa:** `sdd-breakdown/SKILL.md:15` só manda abrir os guias para os snippets, e `reading_guide.md:13` só cita arquivo fora da lista ou dúvida no marcador.
- **Correção:** ajustar os dois ponteiros, sem copiar a regra.

```diff
@@ .agents/skills/sdd-breakdown/SKILL.md:15
-- Para escrever os snippets, abra também os que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar.
+- Para listar os arquivos e escrever os snippets, abra também os que `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicar.
@@ guidelines/py_sdd_toolkit/code_conventions/reading_guide.md:13
-| Arquivo existente fora de `allowed_existing_files`, ou dúvida sobre o marcador `# sdd-task:` | [task_isolation.md](task_isolation.md) |
+| Lista de arquivos de uma task, arquivo existente fora de `allowed_existing_files` ou dúvida sobre o marcador `# sdd-task:` | [task_isolation.md](task_isolation.md) |
```

## Decisões a conferir
1. **Desistir do item, e não só da task, volta-o para `[ ]`.** O review não pedia isso. Sem essa frase, o item abandonado mandaria a spec de volta ao breakdown para sempre.
2. **`task_isolation.md` vira leitura de todo breakdown.** A seção 4.6 (item 7) da `SPEC.md` só previa abri-lo quando falta um arquivo na lista. O custo está na medição abaixo.

## Validação
- [x] `git diff --stat -- .agents guidelines pyproject.toml` lista só os 7 arquivos do frontmatter, com as mudanças acima.
- [x] `grep -rn "ver \[classes.md\]" guidelines` sai vazio.
- [x] O primeiro comando passa; os outros dois falham com `E501`:
  ```bash
  printf '# sdd-task: specs/%0100d/TASK.md\n' 0 | uv run ruff check --stdin-filename exemplo.py -
  printf '# TODO: %0100d\n' 0 | uv run ruff check --stdin-filename exemplo.py -
  printf '# comentario comum %0100d\n' 0 | uv run ruff check --stdin-filename exemplo.py -
  ```
- [x] O script da `00_03_05` (§6.1), com os tetos da versão 4 e `task_isolation.md` na leitura obrigatória do breakdown, termina com `Dentro do teto.`.
- [x] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, sem mudança em `src/` e `tests/`.

### Medição final
Feita em 29/12/2026, depois de aplicar as correções. Resultado do script: `Dentro do teto.`

| Medida | Antes | Depois | Teto |
|---|---|---|---|
| Itens do breakdown (obrigatória / pior caso) | 97 / 171 | 105 / 179 | 130 / 200 |
| Frases do breakdown (pior caso) | 314 | 325 | 350 |
| Total de palavras | 11.929 | 11.975 | 13.000 |
