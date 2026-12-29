# Isolamento por Task e Rastreabilidade (`# sdd-task:`)

- **Arquivo novo primeiro:** em `task`, lógica nova nasce em arquivo novo, para não mudar em silêncio o que outra task entregou.
- **Arquivo existente só com autorização:** em qualquer tipo de task, cada arquivo que já existe e será alterado entra em `allowed_existing_files`, inclusive teste e wiring (composição, registro, rota), e o motivo vai na árvore de arquivos da `TASK.md`. O "Sim" do usuário na task autoriza a lista.
- **Precisou de outro arquivo no meio do caminho:** pare e diga qual é, qual o conflito, a menor mudança possível e se ela afeta um contrato da `SPEC.md`. Com o "Sim", acrescente o arquivo à lista, faça só essa mudança e cite-a no resumo final.
- **Marcador no topo do arquivo:** todo arquivo de código em `src/` criado ou alterado leva uma linha por task, sem repetir a mesma task nem marcar cada `class` ou `def`:
  ```python
  # sdd-task: specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/TASK.md
  ```
