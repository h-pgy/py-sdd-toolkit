---
name: bootstrap-notes-reference
description: >-
  Skill temporária com as notas históricas do py-sdd-toolkit. Acione para
  conferir a origem de uma decisão ou o escopo de uma funcionalidade (F01-F25).
  Para arquitetura, código, testes e fluxo, valem guidelines/ e as skills sdd-*.
---

# Notas Históricas do Toolkit (`bootstrap-notes-reference`)

Skill temporária: a pasta inteira pode sair do repositório quando o toolkit estiver pronto.

- As notas são histórico: em conflito com `guidelines/` ou com as skills `sdd-*`, valem `guidelines/` e as skills.
- O que conflitava com elas foi apagado em 26/12/2026. A versão original está no histórico do Git.
- Abra só as notas de que precisa, de 1 a 3 por vez. Entre duas notas, vale a mais recente.

## Pacote e projeto padrão

| Nota | O que tem | Quando abrir |
|---|---|---|
| [NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md](references/NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts.md) | Fronteira entre o pacote e o projeto alvo, contrapressão de contexto, contrato ACI e fail-fast dos comandos | F01, F14, F15 ou mensagens de erro da CLI |
| [NOTA_20261209_padrao_agents_md_sdd.md](references/NOTA_20261209_padrao_agents_md_sdd.md) | Bloco `SDD-CONFIG` do `AGENTS.md`, orçamento de instruções e proibição de regras de estilo | F01 e template do `AGENTS.md` (F03) |
| [NOTA_20261210_empacotamento_shipping_cli_pypi.md](references/NOTA_20261210_empacotamento_shipping_cli_pypi.md) | Distribuição no PyPI e comandos de setup da CLI (`init`, `update`, `doctor`, `new-epic`, `list`) | F03 a F06 e publicação do pacote |

## CLI, estado e erros

| Nota | O que tem | Quando abrir |
|---|---|---|
| [NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md](references/NOTA_20261210_roteamento_cli_sdd_agent_e_skills.md) | Papéis de `sdd` e `sdd_agent` e da futura skill `sdd-cli` | F02 e uso da CLI pelas skills |
| [NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md](references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md) | Nove comandos de observabilidade: `report`, `current`, `next`, `loose-ends`, `check-arch`, `trace`, `check-refs`, `graph` e `changelog` | F17 a F25 |
| [NOTA_20261212_arquitetura_maquina_estados_e_gates.md](references/NOTA_20261212_arquitetura_maquina_estados_e_gates.md) | Estado derivado em tempo de execução, `SpecState` e `TaskState`, comandos neutros e de domínio, validação em duas fases | Máquina de estados, F13 e F20 |
| [NOTA_20261214_contrato_json_aci_e_codigos_erro.md](references/NOTA_20261214_contrato_json_aci_e_codigos_erro.md) | Uso de `stdout` e `stderr`, códigos de saída e os 16 `error.code`. O envelope JSON está em `guidelines/project/architecture.md` | Saída e erros da CLI |

## Escopo e ordem

| Nota | O que tem | Quando abrir |
|---|---|---|
| [NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md](references/NOTA_20261211_planejamento_escopo_funcionalidades_toolkit.md) | Catálogo das funcionalidades F01 a F25, com escopo e caso de uso | Escopo de uma funcionalidade |
| [NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md](references/NOTA_20261212_ordem_implementacao_e_grafo_dependencias_toolkit.md) | Dependências entre as funcionalidades, ondas 0 a 5 e caminho crítico | O que implementar a seguir |
| [NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md](references/NOTA_20261212_ideia_comando_board_web_e_dashboard_sdd.md) | Ideia futura: quadro e dashboard web, só leitura | Só depois das ondas 0 a 5 |
