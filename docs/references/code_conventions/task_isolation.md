# Isolamento Físico por Task e Rastreabilidade (`# sdd-task:`)

Regras de governança SDD sobre criação/edição de arquivos e rastreabilidade no código-fonte:

- **1 task = arquivos `.py` novos:** em `task_type: task`, toda nova lógica nasce em arquivos `.py` novos (status `A` no Git).
- **Exceções controladas:**
  - `task_type: bugfix` e `task_type: refactor` podem editar arquivos `.py` existentes.
  - Arquivos de composição/roteamento (`__init__.py` de agrupadores, `app/context.py` quando houver novo recurso compartilhado, roteadores da interface de entrada como `cli/router.py`, `urls.py`, `routes.py`) listados explicitamente em `allowed_wiring_files` no frontmatter da `TASK.md`. (O `container.py` e o `orchestrator.py` de um novo caso de uso nascem como arquivos novos em `app/use_cases/<caso_de_uso>/`.)
- **Marcador de rastreabilidade:** toda `class` ou `def` nova criada em uma task deve conter imediatamente acima da assinatura (ou dos decoradores):
  ```python
  # sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md
  ```
