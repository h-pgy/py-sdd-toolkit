# Empacotamento e Shipping do py-sdd-toolkit

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #pypi, #cli, #uvx, #empacotamento, #shipping

---

## Contexto e Motivacao

Distribuir o fluxo Spec-Driven Development (SDD v2) como um pacote Python publicado no PyPI (`py-sdd-toolkit`, entrypoint `sdd`) para evitar clonagem manual de repositorios e unificar o motor deterministico.

## Conteudo / Decisao / Regras

### 1. Decisao Arquitetural de Distribuicao

- Pacote PyPI: `py-sdd-toolkit`, expondo o comando de terminal `sdd`.
- Execucao zero-install via `uvx --from py-sdd-toolkit sdd ...` ou instalacao global via `uv tool install py-sdd-toolkit`, mantendo o ambiente da aplicacao alvo limpo.
- Skills puramente declarativas nos projetos alvo: `.agents/skills/` (ou `.claude/skills/`) passa a conter apenas os arquivos `SKILL.md`, sem scripts `.py` soltos nem duplicacao de templates. Toda a logica deterministica e os templates canonicos residem dentro do pacote `py-sdd-toolkit`.
- Publicacao automatizada no PyPI via GitHub Actions com Trusted Publishing (OIDC) a cada tag de versao.

### 2. Interface de Comandos da CLI (sdd)

Comandos de ergonomia para o desenvolvedor humano:
- `sdd init [--target agents|claude|all]`:
  - `--target agents` (padrao): materializa `.agents/skills/` (com os `SKILL.md`), `AGENTS.md` na raiz (se ausente), pasta `specs/` e entrada `.sdd/` no `.gitignore`.
  - `--target claude`: materializa `.claude/skills/` e `CLAUDE.md` na raiz.
  - `--target all`: materializa `.agents/skills/` e `AGENTS.md` como arquivos reais e cria symlinks relativos em `.claude/skills` e `CLAUDE.md` apontando para eles, evitando duplicacao e dessincronizacao de regras.
- `sdd update [--target agents|claude|all] [--dry-run]`: atualiza de forma cirurgica apenas os arquivos `SKILL.md` dentro de `sdd-*`, preservando `AGENTS.md`, `CLAUDE.md` e outras skills locais do repositorio.
- `sdd doctor`: verifica repositorio Git valido, branch atual diferente de `main`, configuracao `SDD_TEST_CMD` / `SDD_CHECK_CMD` no `AGENTS.md` (ou `CLAUDE.md`), disponibilidade dos executaveis de teste/linter e compatibilidade entre versao da CLI e skills instaladas.
- `sdd new-epic <epico>`: cria a branch Git do epico e inicializa `specs/<epico>/`.
- `sdd list`: exibe resumo consolidado de todos os epicos, specs (`spec_version` e status) e progresso das tasks do repositorio.

Comandos e recursos para agentes de IA (ACI):
- Flag global `--json` nos comandos de leitura, diagnostico e validacao (`status`, `next`, `list`, `gate`, `diff`, `doctor`) para consumo estruturado sem parsing heuristico de texto.
- `sdd next [<spec_dir>]`: retorna diretamente a proxima skill a ser acionada e o caminho alvo.
- Governanca e ciclo de vida: `sdd status`, `sdd gate`, `sdd init-spec`, `sdd init-task`, `sdd bump-spec`, `sdd approve`, `sdd mark-implemented`, `sdd sync`, `sdd test`, `sdd check` e `sdd diff`.

## Referencias

- Arquitetura SDD v2: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`
