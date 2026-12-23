# Convenções de Código (SDD)

Este diretório concentra as convenções de escrita, granularidade e governança SDD de código Python em projetos que seguem `@docs/references/architecture_standard/README.md`.

Consulte apenas o arquivo correspondente ao elemento que você vai escrever ou revisar agora:

| O que você vai escrever / revisar agora | Leia |
|---|---|
| Criar ou organizar arquivos `.py`, decidir limites por arquivo ou promover módulo a subpacote | [granularity.md](granularity.md) |
| Escrever uma classe de comportamento (serviço, adapter, orquestrador, helper) | [classes.md](classes.md) |
| Escrever uma função ou método | [functions_and_methods.md](functions_and_methods.md) |
| Escrever um DTO, dataclass ou modelo de dados (`models.py`) | [dtos_and_models.md](dtos_and_models.md) |
| Criar ou tratar exceções (`exceptions.py`, `try`/`except`) | [exceptions.md](exceptions.md) |
| Ler variável de ambiente, definir configuração ou usar estado global / *singleton* | [config_and_globals.md](config_and_globals.md) |
| Criar/editar arquivos dentro de uma task SDD (`allowed_wiring_files`, `allowed_existing_files`, `# sdd-task:`) | [task_isolation.md](task_isolation.md) |
