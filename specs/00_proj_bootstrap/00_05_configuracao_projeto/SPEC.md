---
status: approved
spec_version: 1
base_commit: "5bad6996f69a519684c2f2acf4444fe7b7536a4ac409e14f542cd496c431d870"
---

# Especificação Macro: Configuração de Projeto (`configure-project`) e Bundle de Resources

## 1. Objetivo e Escopo

### Problema
Para usar o fluxo SDD em outro projeto, hoje é preciso copiar à mão skills, guidelines e configuração. O `configure-project` faz isso com um comando, sem estragar o que já existe. É também a primeira ação real da CLI.

### O que entra
- **Bundle:** `resources/`, com symlinks para os originais em desenvolvimento e hook de build no wheel.
- **Ação:** `sdd configure-project` e `sdd_agent configure-project`. Os arquivos do Claude Code só entram com `--claude` ou se o projeto já o usa.
- **Conferência:** operação somente leitura que diz a situação de cada item. A ação a usa antes de escrever, e a `00_07` a reutiliza.
- **Escrita com `undo`:** funções de arquivo em `utils/`, quatro commands em `application/commands/`, e correção das duas brechas de Ctrl+C no rollback da base.
- **Skills:** a nova `sdd-architecture-doc-check`, o gate sem repetição, o fim do ciclo entre `sdd-breakdown` e `sdd-planning` e o teste das citações.
- **Este repositório:** seção do SDD com marcadores no `AGENTS.md`.

### O que fica fora
- Esqueleto de `src/` e `tests/` (`00_06`), comando único e comando de conferência (`00_07`).
- `sdd update`, inclusive atualizar arquivo do bundle que ficou diferente.
- Criar o repositório Git: a ação exige um e diz como criar.
- `.gitignore`, modelo de `guidelines/project/testing.md` e templates dos artefatos SDD.
- Máquina de estados: a ação roda em `NeutralState`.
- Remover a skill `bootstrap-notes-reference`.

---

## 2. Código Existente Relacionado

Levantamento em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Pontos de partida, em `src/py_sdd_toolkit/`:
- `application/bootstrap.py:12` e `cli/runner/factory.py:15`: registro da ação e binding do `sdd`, hoje vazios.
- `application/base/use_case/execution.py:33` e `:44`: `run_command` e `rollback`, onde estão as brechas de Ctrl+C.
- `application/commands/base.py:12`: `BaseCommand`, base dos quatro commands.
- `application/error_handling/codes.py:5`: `ErrorCode`, que ganha um código.

---

## 3. Arquitetura e Componentes

**Âncora:** Vertical, com um caso de uso e os módulos que só ele usa.

```text
cli/ (binding) -> application/use_cases/configure_project/
                    ├─ domain/project_setup/check_target/  confere a pasta alvo
                    │     ├─ lê o caminho  <- integrations/project_files/
                    │     └─ lê o Git      <- integrations/git/
                    ├─ domain/project_setup/check_setup/   confere e diz o que falta
                    │     ├─ lê o bundle    <- integrations/bundle/
                    │     └─ lê o projeto   <- integrations/project_files/
                    └─ application/commands/               escreve, com undo
                          └─ utils/files                   escrita segura em disco
```

| Componente | Responsabilidade |
|---|---|
| `application/use_cases/configure_project/` | Confere o alvo e chama a conferência; bloqueia se o alvo não serve ou se houver conflito; senão, executa as mudanças que ela devolveu |
| `application/commands/` | Os quatro passos de escrita, com `undo` (abaixo) |
| `domain/project_setup/check_target/` | Diz se a pasta alvo serve: caminho, pasta pessoal e repositório Git (4.1). Não lê nem escreve direto |
| `domain/project_setup/check_setup/` | Única dona das regras da seção 4.2: compara cada item e devolve a situação e a mudança que o resolve. Não lê nem escreve direto |
| `integrations/bundle/` | Lê `resources/` por `importlib.resources` e entrega só o que é distribuído |
| `integrations/project_files/` | Lê o projeto alvo: bytes, tipo do caminho, destino de symlink |
| `integrations/git/` | Pergunta ao comando `git` se uma pasta está em um repositório; só leitura |
| `application/base/use_case/` | Adia o Ctrl+C durante um command e durante o rollback |
| `utils/files` | Cria pasta, arquivo e symlink e troca arquivo, sem deixar nada pela metade (4.6). Não conhece SDD nem `undo` |
| `utils/` | Comparação de textos, adiamento do Ctrl+C e inserção em JSON sem reformatar o resto |
| `cli/` | Binding da ação: leitura de `--path` e `--claude` e resposta em texto |
| `resources/` | Symlinks para os originais e `architecture_skeleton.md` |
| `scripts/hatch_build.py` | Hook de build que põe os originais no wheel |
| `.agents/skills/sdd-architecture-doc-check/` | Compara `guidelines/project/architecture.md` com as guidelines do SDD e propõe ajustes |

- **Uma regra só:** a mudança que resolve um item sai da mesma operação que o conferiu. Por isso a ação e a conferência nunca discordam.
- **Parte do Claude:** uma função própria da conferência identifica se o projeto já usa o Claude Code, sem olhar a flag. A parte vale com a flag ou com essa identificação (4.1). Quando não vale, os itens dela não aparecem como `missing`.
- **Commands:** cada um é um passo do `configure-project`, que os roda por `execution.run_command()` e nunca escreve direto. Todos escrevem por `utils/files`. Os que criam arquivo ou symlink criam também as pastas que faltam, e o `undo` remove só as que eles criaram.

  | Command | O que faz | `undo` |
  |---|---|---|
  | `CreateProjectDirectory` | Cria a pasta do projeto, se só ela falta no `--path` | Remove a pasta |
  | `InstallSddFile` | Põe no projeto um arquivo que falta: skill, guia, hook, `AGENTS.md`, modelo do `architecture.md`, `specs/.gitkeep` | Remove o arquivo |
  | `UpdateProjectFile` | Acrescenta o que falta do SDD a um arquivo que já existe, ou o regrava em UTF-8 | Devolve os bytes originais |
  | `LinkClaudeToAgents` | Cria `CLAUDE.md -> AGENTS.md`, `.claude/skills -> ../.agents/skills` ou o symlink de uma skill | Remove o symlink |
- As regras da conferência são grandes demais para um arquivo. Ficam separadas por assunto dentro da operação: arquivos do bundle, `AGENTS.md` e `CLAUDE.md`, `.claude/skills` e bloqueio de Git.

---

## 4. Contratos

### 4.1 Comando e resposta

- `sdd configure-project [--path <diretorio>] [--claude] [--json]`
- `sdd_agent configure-project [--input '{"path": "<diretorio>", "claude": true}']`

`path` é opcional e vale a pasta atual. Se só a última pasta do caminho não existe, a ação a cria, informa `PROJECT_DIR_CREATED` e a remove no rollback. Se falta também a pasta de cima, bloqueia, porque pode ser erro de digitação.

O alvo precisa estar dentro de um repositório Git, na raiz ou em uma subpasta, porque os gates do SDD dependem do Git. Para pasta que ainda não existe, vale o repositório da pasta de cima. A ação nunca roda `git init`.

O alvo é conferido antes de tudo. Se não serve, a resposta é `BLOCKED`, exit code `1`, nada é escrito, e a mensagem diz o que houve e o que fazer:

| Código | `rule` | Quando | Mensagem |
|---|---|---|---|
| `INVALID_ARGUMENT` | `path_is_home` | É a pasta pessoal (`~`), por `--path` ou por ser a pasta atual | "`/home/ana` é a sua pasta pessoal, não um projeto. O `.claude/` dela é a configuração global do Claude Code, que esta ação nunca altera. Entre na pasta do projeto ou informe-a com `--path`." |
| `INVALID_ARGUMENT` | `path_parent_missing` | Falta mais do que a última pasta | "`/home/ana/projtos/loja` não pode ser criada, porque `/home/ana/projtos` não existe. Confira o caminho ou crie essa pasta antes." |
| `INVALID_ARGUMENT` | `path_not_directory` | O caminho, ou a pasta de cima, não é uma pasta | "`/home/ana/loja.txt` não é uma pasta. Informe a pasta do projeto." |
| `GATE_PRECONDITION_FAILED` | `git_not_installed` | O comando `git` não foi encontrado | "O Git não foi encontrado. O fluxo SDD depende dele para conferir branch e commits. Instale o Git e rode de novo." |
| `GATE_PRECONDITION_FAILED` | `not_a_git_repository` | O alvo não está em um repositório, ou o Git se recusa a lê-lo; `detail` traz a resposta do Git | "`/home/ana/loja` não está em um repositório Git. O fluxo SDD depende dele para conferir branch e commits. Rode `git init` na pasta do projeto e tente de novo." |

Se a pasta ainda não existe, a última mensagem manda criá-la antes do `git init`.

`claude` é opcional e vale `false`. A **parte do Claude** é `CLAUDE.md`, `.claude/skills` e `.claude/settings.json`:

| No projeto | Sem `--claude` | Com `--claude` |
|---|---|---|
| Nem `CLAUDE.md` nem `.claude/` | Só `AGENTS.md`, `.agents/` e o resto de 4.2; nada do Claude é criado | Faz também a parte do Claude |
| `CLAUDE.md` ou `.claude/`, basta um | Faz também a parte do Claude | Igual |

- As regras de Git do Claude Code, no `settings.json`, são da parte do Claude: sem flag e sem identificação, não entram.

Sucesso, em `data`, com caminhos relativos ao projeto:

```json
{
  "project_root": "/home/ana/loja",
  "info": [{"code": "CLAUDE_DETECTED", "message": "Este projeto já usa o Claude Code (CLAUDE.md, .claude/). Os arquivos dele também são configurados."}],
  "created": [".agents/skills/sdd-workflow/SKILL.md", ".agents/hooks.json"],
  "changed": [{"path": "AGENTS.md", "reason": "Seção do SDD e comandos acrescentados."}],
  "skipped": ["guidelines/py_sdd_toolkit/testing_standard.md"]
}
```

- `created` traz arquivos e symlinks. Pasta criada só aparece por meio do que está dentro dela.
- `skipped` traz o que já estava certo, sem `warning`.
- Em texto, a resposta lista os criados, os alterados com o motivo e os pulados, um caminho por linha, com a quantidade no título de cada grupo. Traz os mesmos caminhos que `--json`.

`info` explica uma decisão da ação que a pessoa não pediu e não precisa corrigir. Não é `warning`. Em texto, sai antes das listas, uma por linha, como `[INFO] <mensagem>`.

| `info[].code` | Quando |
|---|---|
| `PROJECT_DIR_CREATED` | A pasta do projeto não existia e foi criada; a mensagem traz o caminho |
| `CLAUDE_DETECTED` | O projeto já usa o Claude Code, com ou sem `--claude`; a mensagem diz o que foi achado |
| `CLAUDE_MD_IMPORTS_AGENTS_MD` | O `CLAUDE.md` já importa o `AGENTS.md`: a mensagem diz que a seção do SDD fica só no `AGENTS.md`, e que o Claude Code a lê pelo import |

| `warnings[].code` | Quando |
|---|---|
| `SDD_TEST_CMD_DEFAULT` | `SDD_TEST_CMD` entrou com o valor padrão; a pessoa precisa conferir |
| `SDD_CHECK_CMD_DEFAULT` | `SDD_CHECK_CMD` entrou com o valor padrão; a pessoa precisa conferir |
| `CLAUDE_MD_NOT_LINKED` | `CLAUDE.md` é um arquivo próprio, e não um symlink para o `AGENTS.md`: o que a pessoa mudar em um não aparece no outro. Só sem o import de 4.4; a mensagem diz que a seção do SDD fica nos dois |
| `SETTINGS_JSON_UPDATED` | O `.claude/settings.json` que já existia recebeu regras de bloqueio de Git; a mensagem diz quais |
| `HOOKS_JSON_UPDATED` | O `.agents/hooks.json` que já existia recebeu a chave `block-git-writes` |

Conflito responde `BLOCKED`, exit code `1`, com o código novo `FILE_CONFLICT`. Nada é escrito, e todos os conflitos vêm de uma vez, um por item de `error.violations`:

| `rule` | Conflito |
|---|---|
| `bundle_file_differs` | Arquivo do bundle diferente do original; `detail` traz o número e o texto da primeira linha diferente dos dois lados |
| `sdd_section_differs` | Seção do SDD diferente da original, com o mesmo `detail` |
| `sdd_section_malformed` | Marcador sem par, repetido ou fora de ordem |
| `settings_json_git_rule_allowed` | No `.claude/settings.json`, uma regra que bloqueamos está em `permissions.allow` ou `permissions.ask` |
| `agy_block_git_writes_differs` | Em `.agents/hooks.json`, o hook `block-git-writes` do Antigravity já existe com outro conteúdo. O script `block_git_writes.py` diferente é `bundle_file_differs` |
| `invalid_json` | JSON inválido ou campo com tipo inesperado |
| `unreadable_text` | Arquivo que receberia acréscimo, mas cujo encoding não é reconhecido |
| `unexpected_path` | Pasta onde deveria haver arquivo, ou o contrário; symlink quebrado |
| `path_outside_project` | Um symlink leva o caminho para fora do projeto |

`next_action`: se `guidelines/project/architecture.md` já existe e é diferente do modelo, traz o prompt que pede a revisão com a skill `sdd-architecture-doc-check` (`is_external=True`, `actor=human`). Senão, sai vazio.

### 4.2 O que fica no projeto

| Destino | Falta | Já existe |
|---|---|---|
| `.agents/skills/sdd-*` (15 skills) | Cria | Regra de texto (4.3) |
| `guidelines/py_sdd_toolkit/` | Cria | Regra de texto |
| `.agents/hooks/`: `block_git_writes.py` e `git_deny_rules.json` | Cria | Regra de texto |
| `.agents/hooks.json` | Cria | Acrescenta a chave `block-git-writes` |
| `.claude/settings.json` (parte do Claude) | Cria com as regras de `git_deny_rules.json` | Acrescenta as regras que faltam no fim de `permissions.deny` |
| `AGENTS.md` | 4.4 | 4.4 |
| `CLAUDE.md` (parte do Claude) | 4.4 | 4.4 |
| `.claude/skills` (parte do Claude) | Symlink para `../.agents/skills` | Abaixo |
| `guidelines/project/architecture.md` | Cria com o modelo | Acrescenta a seção padrão se faltar a citação do padrão (abaixo) |
| `specs/.gitkeep` | Cria se `specs/` não existe ou está vazia | Não mexe |

- Só contam os caminhos exatos do bundle. Arquivo a mais, inclusive dentro de uma pasta `sdd-*`, é da pessoa e não é conferido.
- `.claude/skills` que já existe:
  - leva à mesma pasta que `.agents/skills`, em qualquer direção: está certo;
  - pasta real: recebe um symlink relativo por skill do bundle e mantém as da pessoa. Skill de mesmo nome segue a regra de texto;
  - symlink para outro lugar: `unexpected_path`.
- `guidelines/project/architecture.md` que já existe: a ação só procura no texto os dois links, `](../py_sdd_toolkit/architecture_standard/README.md)` e `](../py_sdd_toolkit/code_conventions/reading_guide.md)`. Com os dois, não mexe. Se falta algum, acrescenta no fim do arquivo esta seção, sempre inteira, e ele sai em `changed` com o motivo:

  ```markdown
  ## Padrão que este projeto estende

  Estende [../py_sdd_toolkit/architecture_standard/README.md](../py_sdd_toolkit/architecture_standard/README.md) e [../py_sdd_toolkit/code_conventions/reading_guide.md](../py_sdd_toolkit/code_conventions/reading_guide.md). Aqui fica só o que é próprio deste projeto.
  ```
- Caminho que já é symlink dentro do projeto: o arquivo de destino é lido ou alterado, e o symlink fica.

### 4.3 Regra de texto
- Dois textos são iguais mesmo que difiram em encoding (UTF-8, UTF-16 ou Windows-1252), BOM, tipo de quebra de linha, espaço no fim da linha e quebras no fim do arquivo. Qualquer outra diferença é conflito.
- Igual: entra em `skipped`. Igual, mas em UTF-16 ou Windows-1252: é regravado em UTF-8 com o original e entra em `changed`, com o motivo.

### 4.4 `AGENTS.md` e `CLAUDE.md`

O que entra no fim do arquivo:

```markdown
<!-- Testes e linter do SDD (editável) -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."

<!-- SDD-START (não editar) -->
...
<!-- SDD-END -->
```

| Situação | O que faz |
|---|---|
| Nenhum existe | Cria `AGENTS.md`; com a parte do Claude, também o symlink `CLAUDE.md -> AGENTS.md` |
| Só `AGENTS.md` | Acrescenta o que falta; com a parte do Claude, cria também o symlink |
| Só `CLAUDE.md`, que já importa um `AGENTS.md` inexistente | Cria `AGENTS.md` só com o que falta, sem copiar o `CLAUDE.md`, e informa a decisão |
| Só `CLAUDE.md`, arquivo real, sem o import | Cria `AGENTS.md` com o conteúdo dele e o que falta; acrescenta o que falta ao `CLAUDE.md`; avisa que estão separados |
| Um é symlink para o outro | Acrescenta uma vez só, no arquivo real |
| Os dois, arquivos reais, e o `CLAUDE.md` importa o `AGENTS.md` | Acrescenta só ao `AGENTS.md` e informa a decisão |
| Os dois, arquivos reais, sem o import | Acrescenta o que falta aos dois e avisa |

- **Import:** havendo `CLAUDE.md`, o Claude Code só lê o `AGENTS.md` pelo import ([documentação](https://code.claude.com/docs/en/memory)).
  - Conta `@AGENTS.md` ou `@./AGENTS.md` em qualquer ponto do texto, fora de trecho de código e de comentário HTML. Link comum ou só o nome do arquivo não conta.
  - A ação nunca cria o import: ele faria o Claude Code ler todo o `AGENTS.md`, que a pessoa pode ter separado de propósito.
  - Seção do SDD que já esteja no `CLAUDE.md` continua sendo conferida, mesmo com o import.
- Um comando está declarado se `SDD_TEST_CMD:` ou `SDD_CHECK_CMD:` aparece fora dos marcadores. Só entra o que falta, logo antes da seção, mesmo que ela já exista. Com os arquivos separados, vale o valor já declarado no outro.
- O acréscimo segue o encoding e as quebras de linha do arquivo, e o resto não muda em nenhum byte. O mesmo vale para os dois JSON e para o `architecture.md`.
- **Seção do SDD:** o original é o trecho entre os marcadores no `AGENTS.md` deste repositório. Traz:
  - a skill `sdd-workflow` como entrada do fluxo, com uma etapa ou task por sessão e uma branch por épico;
  - a proibição de escrita Git por agentes;
  - a autorização para dependência nova e a regra do arquivo de lock;
  - a tabela de quando ler cada guia de `guidelines/`.
- A seção não cita nada que só exista aqui, não usa os nomes dos comandos seguidos de dois-pontos e só tem caracteres de Windows-1252, para caber em qualquer arquivo da pessoa.

### 4.5 Bundle e wheel

```text
src/py_sdd_toolkit/resources/
├── skills      -> .agents/skills
├── guidelines  -> guidelines/py_sdd_toolkit
├── hooks       -> .agents/hooks
├── hooks.json  -> .agents/hooks.json
├── AGENTS.md   -> AGENTS.md
└── architecture_skeleton.md      # modelo da IDEACAO.md, seção 3.8
```

- O alvo `wheel` exclui os cinco symlinks, e o hook de build inclui os originais deles. Sem a exclusão, o build falha por caminho repetido ou leva a `bootstrap-notes-reference`.
- O hook acha as `sdd-*` sozinho e falha se não achar nenhuma. Na instalação editável, não faz nada: valem os symlinks.
- `uv build` e `uv build --wheel` geram o mesmo conteúdo em `resources/`.
- O hook fica em `scripts/hatch_build.py`, indicado por `path` em `[tool.hatch.build.targets.wheel.hooks.custom]`. `scripts/` guarda os hooks e scripts de desenvolvimento deste repositório e não vai no wheel.
- `scripts/hatch_build.py` passa no `mypy .` com duas exceções em `pyproject.toml`: `ignore_missing_imports` para `hatchling.*` e `disallow_subclassing_any = false` só para ele. Sem dependência nova.
- **Regras de Git:** a lista fica em `.agents/hooks/git_deny_rules.json`, no formato de `permissions.deny`. `block_git_writes.py` passa a ler esse arquivo, ao lado dele, e não mais `.claude/settings.json`. Assim o bloqueio do Antigravity funciona em projeto sem `.claude/`.
- `block_git_writes.py` perde o marcador `# sdd-task:`, que só faz sentido aqui.

### 4.6 O que as próximas specs usam

```python
# domain/project_setup/check_setup/
class SetupStatus(StrEnum):
    OK = "ok"                 # certo; nada a fazer
    MISSING = "missing"       # falta algo, ou o encoding é outro; a ação resolve
    CONFLICT = "conflict"     # a ação bloqueia

class SetupItem(BaseModel):   # frozen
    path: str
    status: SetupStatus
    rule: str | None          # a regra de conflito de 4.1, se CONFLICT
    detail: str | None        # o que falta ou o que difere
    # leva também a mudança que resolve o item, usada só por esta ação

class CheckSetupInput(BaseModel):   # frozen
    project_root: Path        # se não existe, conta como pasta vazia
    claude: bool = False      # confere a parte do Claude mesmo que o projeto ainda não o use

class CheckSetupOutput(BaseModel):   # frozen
    items: tuple[SetupItem, ...]
    info: tuple[SetupInfo, ...]   # código e mensagem de 4.1

class CheckSetup:
    def __call__(self, input_dto: CheckSetupInput) -> CheckSetupOutput: ...   # nunca escreve
```

```python
# utils/files: só disco; a 00_06 usa as mesmas funções nos commands dela
def create_directory(path: Path) -> None: ...
def create_file(path: Path, content: bytes) -> None: ...
def replace_file(path: Path, content: bytes) -> None: ...
def create_symlink(path: Path, target: Path) -> None: ...
```

| Função | Garantia |
|---|---|
| `create_directory` | Cria uma pasta só; falha se já existe |
| `create_file` | Nunca sobrescreve |
| `replace_file` | Mantém a permissão e o symlink; troca por arquivo temporário ao lado |
| `create_symlink` | Só destino relativo; nunca sobrescreve |

Nenhuma delas deixa arquivo pela metade, nem com o processo morto à força.

### 4.7 Ctrl+C na base
- Durante um command, o Ctrl+C espera ele terminar e ser registrado. Só então a execução para e tudo é desfeito.
- Durante o rollback, espera o rollback terminar.
- Nos dois casos o processo encerra como hoje, sem envelope. Command que falha sozinho continua limpando o próprio rastro.
- Vale para todo caso de uso. Command demorado atrasa o Ctrl+C até terminar, e a `00_07`, que roda ações inteiras como commands, precisa considerar isso.

### 4.8 Skills
- **`sdd-architecture-doc-check`:** compara `guidelines/project/architecture.md` com todos os guias de `guidelines/py_sdd_toolkit/`, lista cada contradição com `arquivo:linha` e propõe o ajuste. Só escreve com o "Sim". Não confere código.
- **Gate comum:** se já foi conferido na sessão e nenhum `status`, branch ou commit mudou, vale o relatório que já existe. As condições próprias da etapa continuam sendo conferidas.
- **`sdd-breakdown`, seção 5:** passa a dizer ali mesmo como tratar as outras specs afetadas, sem remeter ao `sdd-planning`.

---

## 5. Restrições Não Funcionais
- **Somente o projeto:** a ação nunca lê nem altera `~/.claude/` nem escreve fora da pasta alvo, que ela pode criar. No Git, só lê.
- **Sem dependência nova.** O teste do wheel usa `uv build`, que precisa do `hatchling` no cache do `uv` ou de rede.
- **Testes sem tocar no repositório real:** toda escrita acontece em `tmp_path`, com `git init` no alvo. As fotografias ignoram `.git/`. Os testes da ação real não usam `run_cli`, que é só da ação `demo`.
- **Teste travado que muda:** o catálogo exato de `ErrorCode` (`test_error_handling.py:20`) ganha `FILE_CONFLICT`.
- **Processo morto à força:** não há rollback. Rodar de novo completa o que falta.
- **Edição sem versão:** skill pela metade não pode estar no commit que gera a release.

---

## 6. Critérios de Aceite

### Ação
- [ ] 1. Em repositório Git vazio, com `--claude`, a ação cria todos os itens de 4.2; sem ele, todos menos a parte do Claude. Nos dois casos, a conferência feita em seguida não traz nenhum `missing` nem `conflict`.
- [ ] 2. Rodar de novo termina com sucesso, com `created` e `changed` vazios, e nenhum arquivo muda.
- [ ] 3. Cada situação da tabela 4.4 dá o resultado descrito, e o conteúdo que já existia continua igual, byte a byte.
- [ ] 4. O acréscimo segue o encoding e as quebras de linha em arquivo UTF-8, UTF-8 com BOM, UTF-16 e Windows-1252, com `LF` e `CRLF`.
- [ ] 5. Cada `rule` de conflito de 4.1 bloqueia com `FILE_CONFLICT`, exit code `1` e nenhuma escrita. Com vários conflitos, todos aparecem.
- [ ] 6. Cada variação de 4.3 conta como igual; indentação e linha em branco no meio contam como diferença.
- [ ] 7. Arquivo do bundle em UTF-16 ou Windows-1252 é regravado em UTF-8 e aparece em `changed`.
- [ ] 8. Regras e chaves de Git entram nos JSON existentes sem mudar o resto do texto, com o aviso `SETTINGS_JSON_UPDATED` ou `HOOKS_JSON_UPDATED`, conforme o arquivo.
- [ ] 9. `.claude/skills` dá o resultado de 4.2 em cada caso, e as skills da pessoa continuam lá.
- [ ] 10. `architecture.md` que já existe sem um dos dois links de 4.2 recebe a seção padrão no fim, e o resto continua igual, byte a byte. Com os dois links, o arquivo não muda.
- [ ] 11. Cada linha da tabela de bloqueio do alvo em 4.1 responde com o código, a `rule` e a mensagem dela, sem nenhuma escrita. A pasta pessoal bloqueia também sem `--path` e por symlink.
- [ ] 12. Se só a última pasta do `path` não existe e a de cima está em um repositório Git, a ação a cria e informa `PROJECT_DIR_CREATED`. Com falha no meio, a pasta some no rollback. Subpasta de um repositório também é aceita.
- [ ] 13. `sdd`, `sdd --json`, `sdd_agent` e `schema` respondem como em 4.1, e `next_action` só aparece com `architecture.md` diferente do modelo.
- [ ] 14. Sem `--claude`, só `CLAUDE.md` ou só `.claude/` já basta para a ação fazer a parte do Claude inteira e informar `CLAUDE_DETECTED`. Sem nenhum dos dois, nada do Claude é criado nem informado.
- [ ] 15. Cada forma de import de 4.4 põe a seção só no `AGENTS.md`, com a info `CLAUDE_MD_IMPORTS_AGENTS_MD` e sem `CLAUDE_MD_NOT_LINKED`. Link comum, nome solto, trecho de código e comentário HTML não contam como import.
- [ ] 16. Cada `info` aparece em texto, como `[INFO]`, e em `data.info`.
- [ ] 17. Em projeto sem `.claude/`, `block_git_writes.py` nega cada regra da lista e libera os outros comandos.

### Escrita e rollback
- [ ] 18. Cada função de `utils/files` cumpre a garantia de 4.6, e cada command da seção 3 faz e desfaz o que a tabela diz.
- [ ] 19. Com falha provocada em cada passo, um por vez, por erro de escrita e por Ctrl+C, a pasta alvo volta a ser igual à de antes. O alvo desse teste já tem arquivos da pessoa.
- [ ] 20. Um sinal real de Ctrl+C durante um command o desfaz junto com os anteriores, e um durante o rollback não o interrompe.

### Bundle
- [ ] 21. O wheel de `uv build` e o de `uv build --wheel` têm em `resources/` os mesmos arquivos, idênticos aos originais, sem `bootstrap-notes-reference` nem `guidelines/project/`.
- [ ] 22. O build falha se não houver nenhuma skill `sdd-*`.
- [ ] 23. Toda regra de `git_deny_rules.json` está no `.claude/settings.json` deste repositório, que pode ter outras.
- [ ] 24. A seção do `AGENTS.md` deste repositório cumpre o último item de 4.4.

### Neste repositório
- [ ] 25. Em uma cópia dele, com `git init`, a ação termina com sucesso, sem conflito e sem `warning`, com `created` e `changed` vazios; a fotografia da cópia é igual antes e depois; e `next_action` sugere a revisão do `architecture.md`.
- [ ] 26. O mesmo resultado, com o código e os originais vindos do wheel aberto em `tmp_path`.
- [ ] 27. Com um arquivo do bundle alterado na cópia, a ação bloqueia.
- [ ] 28. Inspeção final: rodada no repositório de verdade, com `git status` limpo antes, ele continua limpo depois.

### Skills e documentos
- [ ] 29. Toda skill, guia e número de seção citados nas skills e guidelines do bundle existem, conferidos por teste.
- [ ] 30. `sdd-architecture-doc-check` existe, está no `SkillRegistry` e segue 4.8. Gate e `sdd-breakdown` também.
- [ ] 31. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `uv.lock` não muda.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
| Task | Entrega | Tipo | Spec Version | Depende de | Status |
|---|---|---|---|---|---|
| [00_05_01_ajustes_das_skills](tasks/00_05_01_ajustes_das_skills/TASK.md) | Skill `sdd-architecture-doc-check`, gate sem repetição e fim do ciclo entre breakdown e planning | `chore` | `1` | `-` | `done` |
| [00_05_02_bloqueio_git_sem_claude](tasks/00_05_02_bloqueio_git_sem_claude/TASK.md) | Hook do Antigravity lê `git_deny_rules.json` e funciona sem `.claude/` | `task` | `1` | `-` | `draft` |
| [00_05_03_secao_sdd_e_citacoes](tasks/00_05_03_secao_sdd_e_citacoes/TASK.md) | Seção do SDD com marcadores no `AGENTS.md` e teste das citações | `task` | `1` | `00_05_01_ajustes_das_skills` | `draft` |
| [00_05_04_resources_e_wheel](tasks/00_05_04_resources_e_wheel/TASK.md) | `resources/` com symlinks, modelo do `architecture.md` e hook de build do wheel | `task` | `1` | `00_05_02_bloqueio_git_sem_claude`, `00_05_03_secao_sdd_e_citacoes` | `draft` |
| [00_05_05_escrita_em_disco](tasks/00_05_05_escrita_em_disco/TASK.md) | `utils/files`: as quatro funções que nunca deixam arquivo pela metade | `task` | `1` | `-` | `draft` |
| [00_05_06_ctrl_c_na_base](tasks/00_05_06_ctrl_c_na_base/TASK.md) | Ctrl+C espera o command e o rollback terminarem | `task` | `1` | `-` | `draft` |
| [00_05_07_texto_de_arquivo](tasks/00_05_07_texto_de_arquivo/TASK.md) | `utils/text`: ler encoding, comparar textos e acrescentar no mesmo formato | `task` | `1` | `-` | `draft` |
| [00_05_08_insercao_em_json](tasks/00_05_08_insercao_em_json/TASK.md) | `utils/json_text`: inserir em JSON sem reformatar o resto | `task` | `1` | `-` | `draft` |
| [00_05_09_leitura_do_bundle](tasks/00_05_09_leitura_do_bundle/TASK.md) | `integrations/bundle`: lê `resources/` e entrega só o que é distribuído | `task` | `1` | `00_05_04_resources_e_wheel` | `draft` |
| [00_05_10_leitura_do_projeto](tasks/00_05_10_leitura_do_projeto/TASK.md) | `integrations/project_files`: lê bytes, tipo do caminho e destino de symlink | `task` | `1` | `-` | `draft` |
| [00_05_11_consulta_ao_git](tasks/00_05_11_consulta_ao_git/TASK.md) | `integrations/git`: diz se a pasta está em um repositório | `task` | `1` | `-` | `draft` |
| [00_05_12_conferencia_do_alvo](tasks/00_05_12_conferencia_do_alvo/TASK.md) | `check_target`: as cinco regras de bloqueio da pasta alvo | `task` | `1` | `-` | `draft` |
| [00_05_13_conferencia_de_arquivos](tasks/00_05_13_conferencia_de_arquivos/TASK.md) | `check_setup`: contratos, arquivos do bundle, `architecture.md` e `specs/` | `task` | `1` | `00_05_07_texto_de_arquivo` | `draft` |
| [00_05_14_conferencia_da_secao_sdd](tasks/00_05_14_conferencia_da_secao_sdd/TASK.md) | `check_setup`: marcadores, comandos que faltam e acréscimo em um arquivo | `task` | `1` | `00_05_13_conferencia_de_arquivos` | `draft` |
| [00_05_15_conferencia_agents_e_claude](tasks/00_05_15_conferencia_agents_e_claude/TASK.md) | `check_setup`: situações da tabela 4.4, import e detecção do Claude Code | `task` | `1` | `00_05_14_conferencia_da_secao_sdd` | `draft` |
| [00_05_16_conferencia_skills_e_git](tasks/00_05_16_conferencia_skills_e_git/TASK.md) | `check_setup`: `.claude/skills`, `settings.json` e `hooks.json` | `task` | `1` | `00_05_08_insercao_em_json`, `00_05_15_conferencia_agents_e_claude` | `draft` |
| [00_05_17_commands_de_escrita](tasks/00_05_17_commands_de_escrita/TASK.md) | Os quatro commands de escrita, com `undo` | `task` | `1` | `00_05_05_escrita_em_disco` | `draft` |
| [00_05_18_caso_de_uso](tasks/00_05_18_caso_de_uso/TASK.md) | Ação `configure-project` registrada, com `FILE_CONFLICT`, avisos e `next_action` | `task` | `1` | `00_05_09_leitura_do_bundle`, `00_05_10_leitura_do_projeto`, `00_05_11_consulta_ao_git`, `00_05_12_conferencia_do_alvo`, `00_05_16_conferencia_skills_e_git`, `00_05_17_commands_de_escrita` | `draft` |
| [00_05_19_comando_no_terminal](tasks/00_05_19_comando_no_terminal/TASK.md) | `--path`, `--claude` e resposta em texto no `sdd` | `task` | `1` | `00_05_18_caso_de_uso` | `draft` |
| [00_05_20_prova_de_ponta_a_ponta](tasks/00_05_20_prova_de_ponta_a_ponta/TASK.md) | Testes em cópia deste repositório, pelo wheel e com falha em cada passo | `task` | `1` | `00_05_06_ctrl_c_na_base`, `00_05_19_comando_no_terminal` | `draft` |
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2027-01-01` | Reescrita completa a partir da `IDEACAO.md` revista. Substitui o rascunho de `2026-12-17`, que nunca foi aprovado nem teve task, e já segue os contratos da `00_04_refatoracao_application`, versão `6`. |
| `1` | `2027-01-02` | Seção 4.8: a `sdd-architecture-doc-check` compara o documento com todos os guias de `guidelines/py_sdd_toolkit/`, e não só com `architecture_standard/`. Muda só o conteúdo da `00_05_01`. A versão fica em `1`, porque nenhuma task está em `done`. |
<!-- SDD-VERSIONS-END -->
