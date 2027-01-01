---
status: draft
requires_ui_mock: false
---

# Ideação: Configuração de Projeto (`sdd configure-project`) e Bundle de Resources

Revista em 31/12/2026, depois das specs `00_03_correcao_fluxo_sdd` e `00_04_refatoracao_application`. Em 01/01/2027, a antiga `00_05_init_projeto` foi dividida em três: esta, a `00_06_scaffold_projeto` e a `00_07_init_projeto`.

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_05_configuracao_projeto/`
- Âncora: **Vertical**, com um caso de uso, `application/use_cases/configure_project/`, e os módulos que só ele usa.
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Hoje, para usar o fluxo SDD em outro projeto, é preciso copiar à mão skills, guidelines e configuração. O `sdd configure-project` (e o `sdd_agent configure-project`) faz isso com um comando: leva os arquivos gerais do fluxo e prepara os arquivos próprios do projeto, sem estragar o que já existe.

É também a primeira ação real da CLI, sobre a base entregue pela `00_04`.

## 3. O que Entra

### 3.1 O que a ação deixa no projeto

| Destino | Conteúdo | Se já existir |
|---|---|---|
| `.agents/skills/sdd-*` | As 14 skills SDD | Idêntico, pula; diferente, bloqueia |
| `.claude/skills` | Symlink para as skills (3.4) | Preserva as skills da pessoa |
| `guidelines/py_sdd_toolkit/` | `architecture_standard/`, `code_conventions/` e `testing_standard.md` | Idêntico, pula; diferente, bloqueia |
| `guidelines/py_sdd_toolkit/sdd_agents.md` | Regras do fluxo, comandos e tabela de guias (3.3) | Não mexe |
| `guidelines/project/architecture.md` | Esqueleto mínimo para a pessoa preencher | Não mexe |
| `AGENTS.md` e `CLAUDE.md` | Referência ao `sdd_agents.md` (3.4) | Acrescenta só a referência |
| `.claude/settings.json` e hook do Antigravity | Bloqueio de escrita Git por agentes (3.5) | Acrescenta as nossas chaves e avisa; chave conflitante bloqueia |
| `specs/.gitkeep` | Pasta das specs | Não mexe |
| `.gitignore` | Entrada `.sdd/` | Acrescenta só se faltar |

As 14 skills: `sdd-architecture-check`, `sdd-breakdown`, `sdd-code-discovery`, `sdd-define-state`, `sdd-fast-track`, `sdd-ideation`, `sdd-implementation`, `sdd-planning`, `sdd-refactor`, `sdd-review`, `sdd-task-review`, `sdd-tdd`, `sdd-ui-mock` e `sdd-workflow`. A `sdd-define-state` é temporária, mas vai junto porque o gate do `sdd-workflow` depende dela.

### 3.2 Bundle em `src/py_sdd_toolkit/resources/`
- Arquivos soltos e versionados, sem `.zip`, incluídos no wheel pelo `hatchling` e lidos com `importlib.resources`.
- Skills e guidelines universais ficam em dois lugares: onde este repositório as usa e em `resources/`. Um teste acusa qualquer diferença entre as cópias, inclusive arquivo que falta ou sobra.
- Fora do bundle, por ser só deste repositório: `bootstrap-notes-reference`, `AGENTS.md`, `guidelines/project/` e `specs/`.

### 3.3 `sdd_agents.md`
- Separa o que é do SDD do que é da pessoa: o `AGENTS.md` continua dela e só aponta para este arquivo.
- Traz as regras do fluxo, a política de Git, `SDD_TEST_CMD`, `SDD_CHECK_CMD` e a tabela de quando ler cada guia.
- A pessoa edita os dois comandos. Por isso, a ação não mexe no arquivo se ele já existir, nem o trata como conflito. Ao criá-lo, avisa que os comandos precisam ser conferidos.
- A `sdd-define-state` hoje só procura os comandos em `AGENTS.md` e `CLAUDE.md`. Ela passa a procurar também neste arquivo.

### 3.4 Arquivos e pastas da pessoa
- **`AGENTS.md` e `CLAUDE.md`:** nunca sobrescrever. A referência é um bloco com marcadores, que não se repete se já estiver lá.

  | Situação | O que faz |
  |---|---|
  | Nenhum existe | Cria um `AGENTS.md` enxuto com a referência e o symlink `CLAUDE.md -> AGENTS.md` |
  | Só `AGENTS.md` | Acrescenta a referência no final e cria o symlink |
  | Só `CLAUDE.md`, arquivo real | Cria o `AGENTS.md` com o conteúdo do `CLAUDE.md` e a referência, e acrescenta a referência ao `CLAUDE.md` |
  | Os dois, arquivos reais | Acrescenta a referência aos dois e avisa que estão separados |

- **`.claude/skills`:** se não existir, vira symlink para `../.agents/skills`. Se for uma pasta real, preserva as skills da pessoa e recebe um symlink para cada skill do bundle.

### 3.5 Bloqueio de escrita Git
- Instala o que este repositório já usa: a lista `permissions.deny` de `.claude/settings.json` e, para o Antigravity, `.agents/hooks.json` e `.agents/hooks/block_git_writes.py`.
- Sempre nos arquivos do projeto. A ação nunca lê nem altera a configuração global da pessoa (`~/.claude/`).
- Arquivo que falta é criado. Nos JSON que já existem, acrescenta só o que falta, preserva o resto e avisa o que entrou:
  - `settings.json`: as regras que faltam no fim de `permissions.deny`;
  - `hooks.json`: a chave `block-git-writes`.
- É conflito, e bloqueia antes de qualquer escrita, como em 3.6:
  - regra nossa que a pessoa pôs em `permissions.allow` ou `permissions.ask`;
  - `block-git-writes` já existente com outro conteúdo;
  - JSON inválido, ou `permissions` e `deny` com tipo inesperado.
- `block_git_writes.py` segue a regra dos arquivos do bundle: idêntico, pula; diferente, bloqueia.

### 3.6 Colisão e rollback
- Para arquivos do bundle, a checagem usa só os nomes exatos. Uma skill da pessoa chamada `sdd-minha-skill` não é conflito.
- Todos os conflitos são levantados e listados antes da primeira escrita.
- Rodar a ação de novo em um projeto já configurado e sem arquivos do bundle alterados termina com sucesso e não muda nada.
- Se algo falhar no meio, inclusive com Ctrl+C, o que foi criado é removido e o que foi alterado volta ao original. O rollback de `BaseUseCase` já faz isso com comandos reversíveis.

### 3.7 CLI
- `sdd configure-project [--path <diretorio>] [--json]` e `sdd_agent configure-project [--input <json>]`.
- A resposta separa o que foi criado, alterado e pulado. Os avisos saem em `warnings`.
- Envelope, exit codes, `--json` e `schema` já existem. Aqui entram só o registro da ação em `application/bootstrap.py` e o binding em `cli/runner/factory.py`.

## 4. Fora de Escopo
- Esqueleto de `src/<pacote>/` e `tests/`: `00_06_scaffold_projeto`.
- Comando único que executa as duas ações: `00_07_init_projeto`.
- Modelo de `guidelines/project/testing.md`: é opcional no padrão, e a pessoa cria quando tiver regra própria.
- Templates dos artefatos SDD (`IDEACAO.md`, `SPEC.md`, `TASK.md` etc.): ficam para `sdd init-spec` e `sdd init-task` (`F07` e `F08`).
- `sdd update` (`F04`), inclusive atualizar arquivo do bundle que ficou diferente.
- Máquina de estados: a ação roda em `NeutralState`.
- Remover a skill `bootstrap-notes-reference`.

## 5. Restrições e Riscos
- **Cópias divergirem:** o teste de igualdade acusa. Toda mudança em skill ou guideline universal passa a exigir a edição das duas cópias.
- **Estragar arquivo da pessoa:** checagem completa antes de escrever e rollback do que mudou.
- **Symlink errado ou sem suporte no sistema:** só symlinks relativos, testados em `tmp_path`. Falha ao criar um deles desfaz a execução.
- **Bundle fora do wheel:** conferir o conteúdo do wheel construído, não só a instalação editável.
- **Dependências:** nenhuma nova.

## 6. Decisões da Revisão (31/12/2026 e 01/01/2027)

| Tema | Decisão |
|---|---|
| Divisão da spec | Três specs, com um caso de uso cada |
| Nome da ação | `configure-project` |
| Original de skills e guidelines | Cópias nos dois lugares, com teste de igualdade |
| `sdd_agents.md` | Continua separado do `AGENTS.md` da pessoa |
| `AGENTS.md` e `CLAUDE.md` | Mantidos os 4 cenários |
| `guidelines/project/` | A ação cria o esqueleto mínimo de `architecture.md` |
| Arquivo do bundle já existente | Pula se idêntico, bloqueia se diferente |
| Bloqueio de escrita Git | Instala no projeto, nunca no global; acrescenta aos JSON existentes, avisa e só bloqueia em chave conflitante |
