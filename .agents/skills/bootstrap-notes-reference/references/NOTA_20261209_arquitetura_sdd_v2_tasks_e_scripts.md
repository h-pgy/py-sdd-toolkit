# Arquitetura SDD v2: Fronteira do Pacote, Contrapressao e ACI (py-sdd-toolkit)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #governanca-deterministica, #aci, #backpressure, #py-sdd-toolkit

---

## Contexto e Motivacao

O que separa o pacote `py-sdd-toolkit` do projeto que o usa, e como a CLI `sdd` conversa com agentes de IA.

## Conteudo / Decisao / Regras

### 1. Fronteira de Reuso (Pacote py-sdd-toolkit vs. Projeto Alvo)

- Pacote `py-sdd-toolkit` (distribuido no PyPI e executado via `uvx` ou `uv tool install`): centraliza o motor deterministico de governanca (CLI `sdd`), os templates canonicos de Markdown e as skills empacotadas em `resources/`.
- Skills no projeto alvo (`.agents/skills/` e/ou `.claude/skills/`): so arquivos `SKILL.md`, sem scripts `.py` soltos nem templates duplicados.

### 2. Contrapressao, ACI e Fail-Fast na CLI

- Contrapressao de Contexto (Backpressure) e Padrao Python (`uv + pytest + ruff + mypy`):
  - Stack padrao configurada para os projetos do autor: `SDD_TEST_CMD` com `uv run pytest -q --tb=short --no-header` e `SDD_CHECK_CMD` com `uv run ruff check . && uv run mypy .`, permanecendo editaveis no `AGENTS.md` caso outro projeto use outra stack.
  - Quando `exit code == 0` (sucesso): `sdd test` e `sdd check` suprimem toda a saida detalhada e imprimem apenas uma linha limpa (ex.: `PASS: suite de testes verde (exit 0, 2.8s)` ou `PASS: linter limpo (exit 0)`).
  - Quando `exit code != 0` (falha): a CLI grava o log bruto completo em `.sdd/logs/` (ou arquivo temporario), extrai apenas os itens que quebraram (blocos FAILED/ERRORS e resumo final do pytest; apontamentos de erro do ruff/mypy) omitindo testes aprovados e ruido, e informa o caminho do log completo.
- Contrato de ACI (Agent-Computer Interface):
  - Poka-yoke e caminhos sem ambiguidade: a CLI resolve e valida caminhos de forma consistente a partir da raiz do repositorio (ou absolutos), usando subcomandos e flags descritivos que minimizem erros de invocacao pelo LLM.
  - Mensagens de erro orientadas a recuperacao: qualquer falha ou bloqueio de gate (`exit code != 0`) declara explicitamente qual pre-condicao falhou e imprime o comando exato de recuperacao ou a acao humana necessaria.
  - Execucao como caixa-preta: as skills instruem o agente a executar `sdd <comando>` diretamente via terminal (usando `--help` ou `--json`), sem carregar o codigo-fonte do toolkit na janela de contexto.
- Regra Fail-Fast de Comandos: `SDD_TEST_CMD` e `SDD_CHECK_CMD` sao lidos do `AGENTS.md` (ou `CLAUDE.md`) em formato estruturado. Se `SDD_TEST_CMD` estiver ausente ou vazio, a CLI aborta com erro explicito, proibindo o agente de inferir ou chutar o runner.
- Politica de Git: agentes de IA sao estritamente proibidos de executar `git commit`, `git push`, `git checkout` ou alterar historico/branch. O controle de versao, a troca de branch do epico e os checkpoints de commit por task sao responsabilidade exclusiva do desenvolvedor humano.

## Referencias

- Empacotamento e arquitetura do toolkit: `NOTA_20261210_empacotamento_shipping_cli_pypi`.
- Padrao de AGENTS.md: `NOTA_20261209_padrao_agents_md_sdd`.
- Referencias teoricas no caderno: Anthropic (Building effective agents, Agent Skills), Martin Fowler (Understanding Spec-Driven-Development), HumanLayer (Writing a good CLAUDE.md, Context-Efficient Backpressure), GitHub Spec Kit, Fabio Akita (Competente o Suficiente).
