# Isolamento por Task e Rastreabilidade (`# sdd-task:`)

- **Arquivo novo primeiro:** em `task`, lógica nova nasce em arquivo novo, para não mudar em silêncio o que outra task entregou.
- **Arquivo existente só com autorização:** em qualquer tipo de task, cada arquivo que já existe e será alterado entra em `allowed_existing_files`, inclusive teste e wiring (composição, registro, rota), e o motivo vai na árvore de arquivos da `TASK.md`. O "Sim" do usuário na task autoriza a lista.
- **O que a task cria é dela:** arquivo criado pela própria task, inclusive stub e teste, conta como novo até ela fechar.
- **Precisou de outro arquivo no meio do caminho:** pare e diga qual é, qual o conflito e a menor mudança possível.
  - Se ela afeta um contrato da `SPEC.md`, siga `sdd-breakdown`, seção 5.
  - Senão, peça o "Sim", acrescente o arquivo à lista, faça só essa mudança e cite-a no resumo final. Com o "Não", relate o que falta e pare.
- **Marcador no topo do arquivo:** todo arquivo de código em `src/` criado ou alterado leva uma linha por task, sem repetir a mesma task nem marcar cada `class` ou `def`:
  ```python
  # sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/TASK.md
  ```
