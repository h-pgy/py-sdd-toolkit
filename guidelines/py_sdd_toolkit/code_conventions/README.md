# Convenções de Código (SDD — Padrão Universal)

Este diretório concentra as convenções universais de escrita, granularidade, anti-overengineering e governança SDD de código Python em projetos que adotam [../architecture_standard/README.md](../architecture_standard/README.md).

Consulte apenas o arquivo correspondente ao elemento que você vai escrever ou revisar agora:

| O que você vai escrever / revisar agora | Leia |
|---|---|
| Criar ou organizar arquivos `.py`, avaliar SRP + OCP ou promover módulo a subpacote | [granularity.md](granularity.md) |
| Escrever uma classe de comportamento (serviço, client, composer, caso de uso, helper) ou validar proibições anti-overengineering | [classes.md](classes.md) |
| Escrever uma função ou método (incluindo `__call__` vs. função nomeada) | [functions_and_methods.md](functions_and_methods.md) |
| Definir `dtos.py`, `models.py` ou `protocols.py` (e saber quando dispensar em `utils/`) | [dtos_and_models.md](dtos_and_models.md) |
| Criar ou tratar exceções (`exceptions.py`, `try`/`except`) | [exceptions.md](exceptions.md) |
| Ler variável de ambiente, definir configuração, criar `constants.py` imutáveis ou evitar estado global mutável | [config_and_globals.md](config_and_globals.md) |
| Criar/editar arquivos dentro de uma task SDD (`allowed_wiring_files`, `allowed_existing_files`, `# sdd-task:`) | [task_isolation.md](task_isolation.md) |
