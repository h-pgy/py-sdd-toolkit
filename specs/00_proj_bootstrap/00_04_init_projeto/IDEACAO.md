---
approved: true
implemented: false
requires_ui_mock: false
---

# Ideacao: Inicializacao de Projeto (`sdd init`) e Bundle de Resources

## 1. Epico e Identificador
- Epico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_04_init_projeto/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Entregar a primeira funcionalidade executavel da CLI do `py-sdd-toolkit` (`sdd init` e `sdd_agent init`): empacotar em `src/py_sdd_toolkit/resources/` todos os ativos **gerais** do fluxo SDD (skills, documentacao de referencia universal e templates) — separados do que e especifico do dogfooding deste repositorio — e materializa-los de forma segura em qualquer projeto Python alvo, criando tambem o esqueleto inicial da arquitetura padrao (`src/<pacote>/` e `tests/` espelhado).

## 3. Principios e Escopo (O que Entra)

### 3.1 Bundle de Ativos Gerais (`src/py_sdd_toolkit/resources/`)
- Arquivos **soltos e versionados** no repositorio (sem `.zip`/`.tar.gz`), lidos em tempo de execucao via `importlib.resources` e empacotados no wheel pelo `hatchling`.
- **O que entra no bundle (geral):**
  - As 11 skills SDD (`sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-code-discovery`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-review`, `sdd-refactor`, `sdd-architecture-check`).
  - Documentacao universal em `docs/sdd_references/`:
    - `sdd_agents.md` (regras do fluxo SDD, politica Git, bloco `<!-- SDD-CONFIG-START -->` com `SDD_TEST_CMD`/`SDD_CHECK_CMD` e tabela de Progressive Disclosure).
    - `architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`).
    - `code_conventions/` (`README.md`, `granularity.md`, `classes.md`, `functions_and_methods.md`, `dtos_and_models.md`, `exceptions.md`, `config_and_globals.md`, `task_isolation.md`).
    - `testing_standard.md` (padrao universal de testes: espelhamento, anti-bloat 5-10, isolamento por camada, ciclo TDD e hash SHA-256).
    - Templates de especializacao do projeto: `architecture.md` (estendendo `architecture_standard/README.md`) e `testing.md` (estendendo `testing_standard.md`).
- **O que fica fora do bundle (especifico deste repo):** `sdd-notes-reference/`, `AGENTS.md` atual, `docs/references/architecture.md` especifico do toolkit e `specs/00_proj_bootstrap/`.

### 3.2 Namespace Prefixado com `sdd` + Fail-Fast por Arquivos Literais do Bundle
- Todos os ativos gerenciados pelo toolkit usam prefixo `sdd` para minimizar colisao com arquivos do projeto alvo (`docs/sdd_references/`, `docs/sdd_references/sdd_agents.md`, skills `sdd-*`).
- **Regra de colisao (Fail-Fast + Rollback):** a checagem de colisao **nao** bloqueia por prefixo/wildcard (`sdd-*`) nem pela existencia generica da pasta pai; ela valida exclusivamente contra a **lista explicita de nomes literais dos arquivos que compoem o bundle** em seus respectivos destinos (ex.: cada arquivo literal do bundle em `docs/sdd_references/` e cada skill/arquivo literal do bundle em `.agents/skills/` e `.claude/skills/`).
  - Se o usuario possuir arquivos ou skills proprias cujo nome comece com `sdd` (ex.: `.agents/skills/sdd-minha-skill/` ou `docs/sdd_references/sdd_custom.md`), **nao ha erro**, desde que nao seja um arquivo especifico do bundle.
  - Se ja existir no destino um arquivo com o **mesmo nome literal** de algum arquivo do bundle, o comando **falha imediatamente (fail-fast)**, desfaz (rollback) tudo o que tiver sido criado/modificado nesta execucao — preservando intacto o que ja existia — e informa claramente ao usuario quais arquivos entraram em conflito.

### 3.3 Principio de Extensao Nao-Destrutiva (Arquivos do Usuario)
- **`AGENTS.md` e `CLAUDE.md` (nunca sobrescrever, sempre estender):**
  - Se nenhum dos dois existir: cria `AGENTS.md` raiz enxuto referenciando `docs/sdd_references/sdd_agents.md` + symlink `CLAUDE.md -> AGENTS.md`.
  - Se apenas `AGENTS.md` existir: preserva o conteudo e faz append idempotente no final (bloco delimitado por marcador) referenciando `docs/sdd_references/sdd_agents.md` + symlink `CLAUDE.md -> AGENTS.md`.
  - Se `CLAUDE.md` ja existir como arquivo real:
    - Se `AGENTS.md` nao existir: cria `AGENTS.md` baseado no `CLAUDE.md` + referencia a `docs/sdd_references/sdd_agents.md`, e adiciona a referencia a `docs/sdd_references/sdd_agents.md` no final do `CLAUDE.md`.
    - Se ambos existirem como arquivos reais: adiciona a referencia a `docs/sdd_references/sdd_agents.md` no final dos dois (idempotente) e emite `warning` informativo.
- **Skills (`.agents/skills/` e `.claude/skills/`):**
  - Cria `.agents/skills/` se nao existir e adiciona as skills `sdd-*`, preservando integralmente qualquer skill propria ja existente.
  - Se `.claude/skills` nao existir: cria symlink `.claude/skills -> ../.agents/skills`.
  - Se `.claude/skills/` ja existir como pasta real: preserva todas as skills proprias do usuario e cria symlinks individuais apenas para as nossas (`.claude/skills/sdd-* -> ../../.agents/skills/sdd-*`).
- **Pasta `specs/` e `.gitignore`:**
  - Cria `specs/.gitkeep` (se ausente).
  - Garante entrada `.sdd/` no `.gitignore` via append idempotente (sem duplicar nem alterar linhas existentes).

### 3.4 Esqueleto da Arquitetura Padrao (`src/<pacote>/` e `tests/`)
- Cria de forma idempotente (sem sobrescrever arquivos existentes) a estrutura base definida em `architecture_standard/README.md`:
  - `src/<pacote>/app/` (`context.py`, `base.py`, `use_cases/`)
  - `src/<pacote>/services/` (`domain/`, `integrations/`, `utils/`)
  - `tests/` espelhando (`tests/app/`, `tests/services/{domain,integrations,utils}/`)
- Inferencia automatica do `<pacote>` (via `pyproject.toml` ou estrutura `src/`) com suporte a `--package <nome>` e `--no-scaffold` para pular a geracao do esqueleto de codigo.
- Se nao for possivel inferir um pacote unico (ex.: multiplos pacotes em `src/` sem `--package`), pula o scaffold de codigo e emite `warning` acionavel em vez de chutar.

### 3.5 Checagens Minimas de Integridade e Relatorio (`created`, `skipped`, `warnings`)
- Alem do fail-fast para colisoes com arquivos literais do bundle, o `init` retorna relatorio estruturado separando **`created`**, **`skipped`** e **`warnings`** (ex.: `AGENTS.md` e `CLAUDE.md` reais separados, pacote `src/` ambiguo, ou lembrete para configurar `SDD_TEST_CMD`/`SDD_CHECK_CMD` em `docs/sdd_references/sdd_agents.md`).

### 3.6 Interface CLI (Dogfooding da Arquitetura Padrao)
- Inaugura a arquitetura padrao no proprio `py-sdd-toolkit` (`main.py`, `cli/`, `app/context.py`, `app/base.py`, `app/use_cases/`, `services/domain/scaffold/`, `services/integrations/`).
- Expoe `sdd init` (saida legivel para humanos) e `sdd_agent init` (JSON simples estruturado).

## 4. Fora de Escopo
- Templates de artefatos SDD (`IDEACAO.md`, `MOCK.md`, `CODIGO_RELACIONADO.md`, `SPEC.md`, `TASK.md`, `TESTS.md`, `REVIEW.md`) — ficam para as specs futuras de `lifecycle` (`F07`/`F08`, `sdd init-spec` / `sdd init-task`), com a previsao de que posteriormente o `sdd init` tambem os disponibilize em `docs/sdd_references/` para leitura e consulta pelo usuario (durante a Fase 0 de bootstrap, o formato de cada artefato segue diretamente as instrucoes das respectivas skills `sdd-*/SKILL.md`).
- Comando `sdd update` (atualizacao cirurgica de skills `sdd-*` em projetos ja inicializados — spec futura F04).
- Envelope JSON ACI completo de 8 chaves e maquina de estados completa (specs dedicadas).
- Migracao/remocao da skill temporaria `sdd-notes-reference` deste repositorio.

## 5. Restricoes e Riscos
- **Risco de rollback incompleto em caso de erro no meio da execucao:** mitigado por validacao pre-flight de todas as colisoes contra a lista de arquivos literais do bundle antes de escrever no disco + rastreamento explicito de caminhos criados/modificados para reversao atomica em caso de falha.
- **Risco de symlinks em sistemas sem suporte ou caminhos relativos errados:** mitigado usando sempre symlinks relativos testados em `tmp_path`.
- **Risco de divergencia entre as skills no repo e em `resources/` durante o dogfooding:** na etapa de planning/implementacao, alinhar os ponteiros das skills para `docs/sdd_references/` e garantir consistencia.
