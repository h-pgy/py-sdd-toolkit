# Diretriz de Roteamento Dual da CLI (sdd vs sdd_agent) e Registro nas Skills

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #cli, #sdd-agent, #skills, #aci, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definir a estrategia de exposicao e registro da CLI do pacote `py-sdd-toolkit` para uso simultaneo por desenvolvedores humanos e agentes de codigo (Antigravity e Claude Code), mantendo toda a configuracao restrita ao nivel de repositorio sem alterar configuracoes globais da maquina.

## Conteudo / Decisao / Regras

- Escopo estritamente no nivel de projeto: toda materializacao de arquivos de instrucao e skills (`AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, `.claude/skills/`) ocorre exclusivamente dentro do repositorio alvo, sem configuracao global nos ambientes dos agentes.
- Roteamento dual na camada CLI do pacote Python: o toolkit expoe dois entrypoints sobre os mesmos orquestradores internos:
  - `sdd`: interface voltada ao desenvolvedor humano no terminal.
  - `sdd_agent`: interface projetada especificamente para agentes de IA (ACI), retornando JSON estruturado por padrao, sem prompts interativos e adaptada para consumo deterministico por LLM.
- Skill dedicada da CLI (`sdd-cli`): centraliza a documentacao e o catalogo exclusivo dos comandos `sdd_agent`, assinaturas e contratos de retorno, aplicando Progressive Disclosure para detalhar flags e codigos de erro sob demanda.
- Diretriz para as skills especificas de etapa: cada skill de etapa do fluxo SDD deve listar os comandos `sdd_agent` aplicaveis e especificar em qual momento do fluxo cada comando deve ser acionado, referenciando a skill `sdd-cli` por Progressive Disclosure para detalhes de parametros (o mapeamento exato de comandos por skill sera definido posteriormente).

## Referencias

- `NOTA_20261210_empacotamento_shipping_cli_pypi`
- `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- `NOTA_20261209_padrao_agents_md_sdd`
