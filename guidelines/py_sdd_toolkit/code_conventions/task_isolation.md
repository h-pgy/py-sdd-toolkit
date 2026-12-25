# Isolamento por Escopo de Task e Rastreabilidade (`# sdd-task:`)

Regras de governança SDD sobre criação/edição de arquivos e rastreabilidade no código-fonte:

- **Regra padrão (escopo explícito declarado na `TASK.md`):** em `task_type: task`, toda nova lógica nasce preferencialmente em arquivos novos (status `A` no Git), evitando alterações silenciosas em código já desenvolvido por tasks anteriores.
- **Exceções controladas:**
  - `task_type: bugfix` e `task_type: refactor` podem editar arquivos existentes dentro do escopo aprovado na `TASK.md`.
  - **Wiring de rotina (`allowed_wiring_files`):** arquivos de composição, contexto, roteamento ou documentação rotineira (ex.: `application/context.py`, `composer.py` quando houver alteração de composição existente, roteadores/registros da interface de entrada, `guidelines/project/architecture.md` — conforme a lista definida no `guidelines/project/architecture.md` do projeto) listados explicitamente em `allowed_wiring_files` no frontmatter da `TASK.md`. (O `composer.py` e o `use_case.py` de um novo caso de uso nascem como arquivos novos em `application/use_cases/<caso_de_uso>/`.)
  - **Alteração explícita de arquivo existente fora do wiring (`allowed_existing_files`):** quando uma `task_type: task` precisar alterar lógica em um arquivo existente fora de `allowed_wiring_files` (por extensão necessária ou conflito com código já desenvolvido), a alteração é permitida **desde que** esteja:
    1. listada explicitamente em `allowed_existing_files` no frontmatter da `TASK.md`;
    2. justificada claramente no corpo da `TASK.md` (motivo e escopo exato da mudança); e
    3. destacada e **autorizada explicitamente pelo usuário** na aprovação da task.
- **Fail-safe em tempo de execução (`sdd-tdd` / `sdd-implementation`):** se, durante a escrita de stubs ou implementação, surgir conflito com código existente em arquivo fora de `allowed_wiring_files` e `allowed_existing_files`, o agente **NUNCA** deve editá-lo silenciosamente. Deve **PARAR**, explicar qual arquivo precisa ser alterado, qual é o conflito e qual é a mudança mínima necessária (sinalizando eventual impacto em contrato da `SPEC.md`) e pedir **autorização explícita do usuário**. Somente após aprovação humana, registrar o arquivo e a justificativa em `allowed_existing_files` na `TASK.md`, aplicar a alteração mínima e reportar explicitamente no resumo final.
- **Marcador de rastreabilidade empilhado exclusivamente no topo do arquivo:** todo arquivo de código criado ou alterado por tasks SDD registra a rastreabilidade apenas no cabeçalho do arquivo, empilhando uma linha `# sdd-task:` por task contribuinte:
  ```python
  # sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md
  # sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT2>_<outra_task>/TASK.md
  ```
  Quando uma nova task alterar um arquivo já existente (via `allowed_wiring_files`, `allowed_existing_files`, `bugfix` ou `refactor`), empilhe a nova linha `# sdd-task:` no topo do arquivo (sem duplicar se a mesma task já constar). **Não** repita `# sdd-task:` acima de cada `class` ou `def` individual.
