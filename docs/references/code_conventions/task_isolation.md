# Isolamento Físico por Task e Rastreabilidade (`# sdd-task:`)

Regras de governança SDD sobre criação/edição de arquivos e rastreabilidade no código-fonte:

- **Regra padrão (`1 task = arquivos .py novos`):** em `task_type: task`, toda nova lógica nasce preferencialmente em arquivos `.py` novos (status `A` no Git), evitando alterações silenciosas em código já desenvolvido por tasks anteriores.
- **Exceções controladas:**
  - `task_type: bugfix` e `task_type: refactor` podem editar arquivos `.py` existentes dentro do escopo aprovado na `TASK.md`.
  - **Wiring de rotina (`allowed_wiring_files`):** arquivos de composição/roteamento (`__init__.py` de agrupadores, `app/context.py` quando houver novo recurso compartilhado, roteadores da interface de entrada como `cli/router.py`, `urls.py`, `routes.py`, conforme definidos no `docs/references/architecture.md` do projeto) listados explicitamente em `allowed_wiring_files` no frontmatter da `TASK.md`. (O `container.py` e o `orchestrator.py` de um novo caso de uso nascem como arquivos novos em `app/use_cases/<caso_de_uso>/`.)
  - **Alteração explícita de arquivo existente fora do wiring (`allowed_existing_files`):** quando uma `task_type: task` precisar alterar um arquivo `.py` já existente fora dos arquivos de *wiring* (por extensão necessária ou conflito com código já desenvolvido), a alteração é permitida **desde que** esteja:
    1. listada explicitamente em `allowed_existing_files` no frontmatter da `TASK.md`;
    2. justificada claramente no corpo da `TASK.md` (motivo e escopo exato da mudança); e
    3. destacada e **autorizada explicitamente pelo usuário** na aprovação da task.
- **Fail-safe em tempo de execução (`sdd-tdd` / `sdd-implementation`):** se, durante a escrita de stubs ou implementação, surgir conflito com código já existente em arquivo fora de `allowed_wiring_files` e `allowed_existing_files`, o agente **NUNCA** deve editá-lo silenciosamente. Deve **PARAR**, explicar o arquivo afetado, o conflito e a mudança mínima necessária (sinalizando eventual impacto em contrato de spec) e pedir **autorização explícita do usuário**. Somente após aprovação humana, registrar o arquivo e a justificativa em `allowed_existing_files` na `TASK.md`, aplicar a alteração mínima e reportar explicitamente no resumo final.
- **Marcador de rastreabilidade:** toda `class` ou `def` nova criada em uma task (em arquivo novo ou adicionada a arquivo existente autorizado) deve conter imediatamente acima da assinatura (ou dos decoradores):
  ```python
  # sdd-task: specs/<epico>/<NN_nome_spec>/tasks/<NN_nome_task>/TASK.md
  ```
