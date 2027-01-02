---
status: approved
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
| `.agents/skills/sdd-*` | As 15 skills SDD | Idêntico, informa e segue; diferente, bloqueia (3.6) |
| `.claude/skills` | Symlink para as skills (3.4) | Preserva as skills da pessoa |
| `guidelines/py_sdd_toolkit/` | `architecture_standard/`, `code_conventions/` e `testing_standard.md` | Idêntico, informa e segue; diferente, bloqueia (3.6) |
| `guidelines/project/architecture.md` | Esqueleto mínimo para a pessoa preencher | Não mexe; se diferente do esqueleto, sugere a revisão (3.8) |
| `AGENTS.md` e `CLAUDE.md` | Seção do SDD (3.3) e os dois comandos (3.4) | Acrescenta no final o que falta; seção do SDD diferente bloqueia |
| `.claude/settings.json` e hook do Antigravity | Bloqueio de escrita Git por agentes (3.5) | Acrescenta as nossas chaves e avisa; chave conflitante bloqueia |
| `specs/.gitkeep` | Pasta das specs | Não mexe; se `specs/` já tem conteúdo, não cria o `.gitkeep` |

As 15 skills: `sdd-architecture-check`, `sdd-architecture-doc-check` (nova, 3.8), `sdd-breakdown`, `sdd-code-discovery`, `sdd-define-state`, `sdd-fast-track`, `sdd-ideation`, `sdd-implementation`, `sdd-planning`, `sdd-refactor`, `sdd-review`, `sdd-task-review`, `sdd-tdd`, `sdd-ui-mock` e `sdd-workflow`. A `sdd-define-state` é temporária, mas vai junto porque o gate do `sdd-workflow` depende dela.

### 3.2 Bundle em `src/py_sdd_toolkit/resources/`
A pasta `resources/` não existe hoje; esta spec a cria. Nomes ilustrativos:

```text
src/py_sdd_toolkit/resources/
├── skills      -> .agents/skills               # symlink
├── guidelines  -> guidelines/py_sdd_toolkit    # symlink
├── hooks       -> .agents/hooks                # symlink
├── AGENTS.md   -> AGENTS.md                    # symlink; só a seção do SDD é usada (3.3)
├── architecture_skeleton.md                    # novo: modelo de guidelines/project/architecture.md (3.8)
└── git_deny_rules.json                         # novo: regras que vão para o .claude/settings.json da pessoa (3.5)
```

- **Um original só:** skills, guidelines universais, seção do SDD e hook do Antigravity ficam onde este repositório já os usa. Não há segunda cópia versionada, então editar um deles aqui já muda o que a ação instala.
- **Em desenvolvimento:** `resources/` tem os symlinks da árvore acima. A ação lê só as skills `sdd-*`.
- **No pacote:** um hook de build do `hatchling` (`hatch_build.py`) acha as pastas `sdd-*` e as põe no wheel, com os outros originais. Skill nova entra sozinha. Sem `.zip` próprio: o wheel já é um.
- O código lê tudo por `importlib.resources`, igual nos dois casos.
- **Os dois arquivos novos** não podem ser symlink: o `architecture.md` daqui descreve o toolkit, e o `settings.json` pode ganhar configuração só nossa.
- As regras de Git ficam então em dois lugares: no `settings.json` daqui e em `git_deny_rules.json`. Um teste confere que toda regra da lista está também no `settings.json` daqui.
- Um teste constrói o wheel pelo caminho padrão (`sdist` e depois wheel) e compara o conteúdo com os originais: nada falta, sobra ou difere.
- A ação nunca instala o que é só deste repositório: `bootstrap-notes-reference`, `guidelines/project/`, `specs/` e o que está fora da seção do SDD no `AGENTS.md`.

### 3.3 Seção do SDD no `AGENTS.md`
- As regras entram direto no `AGENTS.md` da pessoa, em uma seção entre marcadores. Não há arquivo `sdd_agents.md` no projeto: um link não é carregado sozinho, e o agente poderia trabalhar sem ler as regras, inclusive a de não escrever no Git.
- Traz as regras do fluxo com a skill `sdd-workflow` como entrada, a política de Git, a regra de dependências e a tabela de quando ler cada guia. É curta, porque ocupa o contexto de toda sessão.
- O que está entre os marcadores é nosso e igual em todo projeto; a pessoa escreve fora deles. Vale a regra de 3.6, aplicada só a esse trecho: idêntico, informa e segue; diferente, bloqueia. Marcador sem par ou repetido também bloqueia.
- **O original é a seção do `AGENTS.md` deste repositório**, que passa a ter os marcadores. A ação extrai o trecho com a mesma função que lê a seção no projeto da pessoa. O que é só daqui, como a linha da `bootstrap-notes-reference`, fica fora dos marcadores.
- O original não fica em `guidelines/py_sdd_toolkit/` porque essa pasta vai inteira para a pessoa, e as regras chegariam a ela em dois lugares.

### 3.4 Arquivos e pastas da pessoa
- **`AGENTS.md` e `CLAUDE.md`:** nunca sobrescrever. A seção do SDD (3.3) entra no final do arquivo e não se repete se já estiver lá.

  | Situação | O que faz |
  |---|---|
  | Nenhum existe | Cria um `AGENTS.md` enxuto com a seção e o symlink `CLAUDE.md -> AGENTS.md` |
  | Só `AGENTS.md` | Acrescenta a seção no final e cria o symlink |
  | Só `CLAUDE.md`, arquivo real | Cria o `AGENTS.md` com o conteúdo do `CLAUDE.md` e a seção, e acrescenta a seção ao `CLAUDE.md` |
  | `CLAUDE.md` já é symlink para `AGENTS.md` | Acrescenta a seção só ao `AGENTS.md`, se faltar |
  | Os dois, arquivos reais | Acrescenta a seção aos dois e avisa que estão separados |

- **Comandos:** `SDD_TEST_CMD` e `SDD_CHECK_CMD` entram logo antes da seção, fora dos marcadores, para a pessoa editar sem causar bloqueio. Vêm com um valor padrão e um aviso para conferir. O comando que o arquivo já declara não entra de novo. Com `AGENTS.md` e `CLAUDE.md` separados, cada um recebe o que lhe falta, com o valor já declarado no outro, se houver. A `sdd-define-state` já procura nos dois e não muda por isso.
- **Comentário dos comandos:** acima deles vai um comentário de uma linha, que diz o que são e que a pessoa pode editá-los. É curto porque o `AGENTS.md` ocupa o contexto de toda sessão. Ele não repete `SDD_TEST_CMD:` nem `SDD_CHECK_CMD:` com dois-pontos, porque a `sdd-define-state` procura por esse texto e contaria o comentário como declaração.

  ```markdown
  <!-- Testes e linter do SDD (editável) -->
  SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
  SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."

  <!-- SDD-START (não editar) -->
  ...
  <!-- SDD-END -->
  ```
- **`.claude/skills`:** se não existir, vira symlink para `../.agents/skills`. Se for uma pasta real, preserva as skills da pessoa e recebe um symlink para cada skill do bundle. Se já houver ali uma skill com o mesmo nome, vale a regra de 3.6.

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
- `block_git_writes.py` segue a regra dos arquivos do bundle (3.6).

### 3.6 Arquivo que já existe, colisão e rollback
- Arquivo do bundle com o mesmo caminho no projeto é comparado na hora com o original:
  - **idêntico:** aparece na resposta como informação, na lista de pulados, sem `warning`, e a ação segue;
  - **diferente:** é conflito e bloqueia. O erro mostra a primeira linha diferente de cada arquivo, para a pessoa ver se foi edição ou formatador.
- A comparação é entre os dois textos, não entre os bytes. Não conta como diferença:
  - encoding e BOM: o arquivo do projeto é lido como UTF-8, UTF-16 ou Windows-1252, e basta um deles dar o texto original;
  - tipo de quebra de linha (`CRLF` ou `LF`);
  - espaço no fim da linha e quebras de linha no fim do arquivo.
- Qualquer outra diferença bloqueia, inclusive indentação, linha em branco no meio do texto e reformatação. Arquivo que nenhum desses encodings lê também é diferente.
- Arquivo do bundle com texto igual, mas em UTF-16 ou Windows-1252, é regravado em UTF-8 com o conteúdo original. Aparece como informação, na lista de alterados, com o motivo e sem `warning`. Sem isso, o Python não executaria `block_git_writes.py`. Como toda escrita, só acontece se não houver conflito, e o rollback devolve os bytes anteriores.
- Sem hash: os dois conteúdos já estão na mão, e compará-los direto dá o mesmo resultado. Nada fica gravado no projeto.
- A comparação é uma função pequena em `utils/`.
- A checagem usa só os nomes exatos. Uma skill da pessoa chamada `sdd-minha-skill` não é conflito.
- Todos os conflitos são levantados e listados antes da primeira escrita.
- Rodar a ação de novo em um projeto já configurado e sem arquivos do bundle alterados termina com sucesso e não muda nada.
- Se algo falhar no meio, inclusive com Ctrl+C, o que foi criado é removido e o que foi alterado volta ao original. O rollback de `BaseUseCase` já faz isso com comandos reversíveis.

### 3.7 CLI
- `sdd configure-project [--path <diretorio>] [--json]` e `sdd_agent configure-project [--input <json>]`.
- A resposta separa o que foi criado, alterado e pulado por já estar idêntico. Os avisos saem em `warnings`.
- Envelope, exit codes, `--json` e `schema` já existem. Aqui entram só o registro da ação em `application/bootstrap.py` e o binding em `cli/runner/factory.py`.

### 3.8 `guidelines/project/architecture.md`
- **Se não existe:** a ação cria um modelo quase vazio, porque o padrão exige esse arquivo e o `sdd-planning` para sem ele. O modelo só aponta para o padrão e não repete nenhuma regra dele:

  ```markdown
  # Arquitetura do Projeto

  Estende [o padrão de arquitetura](../py_sdd_toolkit/architecture_standard/README.md) e
  [as convenções de código](../py_sdd_toolkit/code_conventions/reading_guide.md).
  Aqui fica só o que é próprio deste projeto.

  ## 1. O que o projeto é
  <!-- preencher -->

  ## 2. Regras próprias
  <!-- preencher; sem contradizer o padrão -->
  ```
- **Se já existe:** a ação não altera o arquivo nem bloqueia. Se ele for diferente do modelo, `next_action` traz um prompt pronto, que pede ao agente para usar a skill `sdd-architecture-doc-check`.
- A skill é nova e curta: compara `guidelines/project/architecture.md` com `architecture_standard/`, lista as contradições com a linha de cada uma e propõe o ajuste. Só escreve com o "Sim" da pessoa.
- É diferente da `sdd-architecture-check`, que compara código com o padrão e é somente leitura.
- `NextAction` não tem campo de prompt, mas não precisa mudar: com `is_external=True` e `actor=human`, o texto de `action` sai como está, e `skill` leva o nome da skill. Ela precisa ser registrada no `SkillRegistry`, hoje vazio, em `application/bootstrap.py`.

### 3.9 Ajustes nas skills antes de distribuí-las
- **Gate repetido:** quem entra pelo `sdd-workflow` passa pelo gate comum, e a skill da etapa manda passar de novo. O gate passa a dizer: se já foi conferido nesta sessão e nenhum `status`, branch ou commit mudou, use o relatório que já tem. As condições próprias da etapa continuam sendo conferidas.
- **Ciclo entre `sdd-breakdown` e `sdd-planning`:** a seção 5 do breakdown manda ler a seção 3 do planning, que volta ao breakdown. A regra que ela busca lá (pôr em `needs_review` as outras specs afetadas e anotar a origem) passa a ficar escrita na própria seção 5.
- **Teste das citações:** toda skill, guia e número de seção citados em uma skill ou guideline do bundle precisam existir. Ele não pega seção que mudou de assunto sem mudar de número.

### 3.10 Teste principal: rodar neste repositório
Este repositório já usa tudo o que a ação instala. Por isso, o grande teste da spec é rodar `configure-project` nele:
- termina com sucesso, sem conflito e sem `warning`;
- reconhece que tudo já existe: as listas de criados e alterados saem vazias, e o resto aparece como pulado;
- nenhum arquivo muda (`git status` igual antes e depois);
- `next_action` sugere a revisão do `architecture.md` (3.8), porque o daqui é diferente do modelo. É o esperado, não uma falha.

Como o teste automático roda, sem tocar nos arquivos reais:
1. copia o repositório para `tmp_path` com `shutil.copytree(..., symlinks=True)`, sem `.git`, `.venv` e caches;
2. fotografa a cópia: conteúdo de cada arquivo e destino de cada symlink;
3. roda a ação com `--path` apontando para a cópia;
4. fotografa de novo e compara: tem que ser igual.

São três casos:
- **código em desenvolvimento:** os originais vêm do repositório, e o alvo é a cópia;
- **wheel:** igual, mas com o código e os originais vindos do wheel construído, aberto em `tmp_path` e posto no `PYTHONPATH`, sem instalar nada. Prova que o pacote leva tudo;
- **um arquivo alterado na cópia:** a ação tem que bloquear. Sem ele, uma comparação que sempre diz "idêntico" passaria nos outros dois.

No fim da spec, a ação roda também no repositório de verdade, com o `git status` limpo antes, como critério de aceite.

### 3.11 Conferência do projeto
Um utilitário somente leitura olha o projeto inteiro e diz a situação de cada item da tabela 3.1:

| Situação | Exemplo |
|---|---|
| Certo | Skill idêntica à original |
| Falta | Symlink `.claude/skills` apagado, regra de Git fora do `permissions.deny` ou comando não declarado |
| Diferente | Skill ou seção do SDD editada, com a primeira linha diferente |
| Da pessoa | `guidelines/project/architecture.md`: só confere se existe |

- É a mesma conferência que `configure-project` faz antes de escrever: o que falta, cria ou acrescenta; o que está diferente, bloqueia. Há uma regra só, e os dois nunca discordam.
- Usa a comparação de textos de `utils/` (3.6), mas fica em `domain/`, porque conhece as regras do bundle. Assim, a `00_07` o usa sem importar este caso de uso.
- Os testes também o usam, por exemplo para conferir que um projeto recém-configurado sai todo certo. O teste de que nada mudou (3.10) continua com a fotografia dos arquivos, que não depende dele: se o utilitário tiver um defeito, ele não pode aprovar a si mesmo.
- Nesta spec não vira comando. Isso fica para a `00_07`.

### 3.12 Escrita com `undo`
O motor já existe (`BaseCommand` e o rollback de `BaseUseCase`), mas ainda não há nenhum comando que mexa em arquivo. Esta spec cria quatro, em `application/commands/`, para as próximas specs reutilizarem:

| Comando | `undo` |
|---|---|
| Criar pasta | Remove só a que ele criou, e só se estiver vazia |
| Criar arquivo | Remove o arquivo |
| Alterar arquivo existente | Devolve os bytes e a permissão de antes |
| Criar symlink | Remove o symlink |

Ao alterar arquivo existente (`AGENTS.md`, `CLAUDE.md`, `settings.json`, `hooks.json` ou arquivo regravado em UTF-8):
- guarda os **bytes** originais antes de escrever, não o texto, para o `undo` devolver o arquivo idêntico, com o encoding e as quebras de linha dele;
- o trecho acrescentado segue o encoding e as quebras de linha do arquivo da pessoa, e o resto não muda;
- escreve em um arquivo temporário ao lado e só então troca. Se falhar no meio, o original continua inteiro;
- se o caminho é um symlink, altera o arquivo de destino e mantém o symlink.

Regra para todo o projeto, a registrar em `guidelines/project/architecture.md`: caso de uso nunca escreve direto em arquivo, só por comando com `undo`.

Teste: em uma cópia com arquivos da pessoa já existentes, provocar a falha em cada passo da execução, um por vez, com erro de escrita e com Ctrl+C. Em todos, a fotografia da cópia (3.10) tem que ser igual à de antes.

## 4. Fora de Escopo
- Comando de conferência para o gate dos agentes: `00_07_init_projeto`.
- `.gitignore`: a única entrada própria do SDD seria `.sdd/`, e nada cria essa pasta hoje. Entra com a funcionalidade que gravar nela, prevista na `F14` (`sdd test`).
- Esqueleto de `src/<pacote>/` e `tests/`: `00_06_scaffold_projeto`.
- Comando único que executa as duas ações: `00_07_init_projeto`.
- Modelo de `guidelines/project/testing.md`: é opcional no padrão, e a pessoa cria quando tiver regra própria.
- Templates dos artefatos SDD (`IDEACAO.md`, `SPEC.md`, `TASK.md` etc.): ficam para `sdd init-spec` e `sdd init-task` (`F07` e `F08`).
- `sdd update` (`F04`), inclusive atualizar arquivo do bundle que ficou diferente.
- Máquina de estados: a ação roda em `NeutralState`.
- Remover a skill `bootstrap-notes-reference`.

## 5. Restrições e Riscos
- **Wheel incompleto sem aviso:** em teste numa cópia do repositório, só com symlinks o build padrão gerou um wheel sem nenhuma skill, e sem erro. Com o hook de build, os 29 arquivos de hoje saíram iguais aos originais. O hook falha se não achar nenhuma `sdd-*`, e o teste do wheel cobre o resto.
- **Edição sem versão:** como editar a skill já muda o bundle, skill pela metade não pode estar no commit que gera a release.
- **`next_action` perdida no `init-project`:** a `00_07` executa esta ação como um passo e precisa repassar a sugestão de 3.8.
- **Estragar arquivo da pessoa:** checagem completa antes de escrever e `undo` em toda escrita (3.12).
- **Brechas do rollback com Ctrl+C:** na base atual, um Ctrl+C durante o próprio rollback o interrompe, e um que chegue entre o fim do comando e o registro dele em `UseCaseExecution` deixa esse comando sem `undo`. Esta spec corrige as duas na base, com teste.
- **Processo morto à força** (`kill -9`, queda de energia): não há rollback. Nenhum arquivo fica pela metade, e rodar a ação de novo completa o que falta.
- **Symlink errado ou sem suporte no sistema:** só symlinks relativos, testados em `tmp_path`. Falha ao criar um deles desfaz a execução.
- **Checagem de tipos do `hatch_build.py`:** o `hatchling` não está no ambiente de desenvolvimento. O planning define como o `mypy .` trata esse arquivo, sem dependência nova.
- **Dependências:** nenhuma nova.

## 6. Decisões da Revisão (31/12/2026 e 01/01/2027)

| Tema | Decisão |
|---|---|
| Divisão da spec | Três specs, com um caso de uso cada |
| Nome da ação | `configure-project` |
| Original de skills e guidelines | Um só, onde o repositório já usa; symlinks em desenvolvimento e hook de build no wheel |
| Regras do SDD | Seção entre marcadores no `AGENTS.md` da pessoa, sem arquivo `sdd_agents.md`; se já existir diferente, bloqueia. O original é a seção do `AGENTS.md` daqui |
| `SDD_TEST_CMD` e `SDD_CHECK_CMD` | No `AGENTS.md`, fora dos marcadores |
| `AGENTS.md` e `CLAUDE.md` | Mantidos os 4 cenários |
| `guidelines/project/` | A ação cria o esqueleto mínimo de `architecture.md`; se já existir diferente, sugere a skill `sdd-architecture-doc-check` |
| Arquivo do bundle já existente | Informa e segue se idêntico, bloqueia se diferente; compara o texto na hora, sem hash, e ignora encoding, tipo de quebra de linha, espaço no fim da linha e quebras no fim do arquivo; em outro encoding, regrava em UTF-8 e informa |
| `.gitignore` | Fora desta spec |
| Escrita em arquivo | Só por comando com `undo`, que devolve os bytes originais; regra para todo o projeto |
| Brechas do rollback com Ctrl+C | Corrigidas na base, nesta spec |
| Conferência do projeto | Utilitário somente leitura, usado pela ação, pelos testes e depois pela `00_07` |
| Teste principal | Rodar a ação neste repositório: sucesso, tudo já existe e nada muda |
| Citações entre skills | Gate sem repetição, fim do ciclo entre breakdown e planning e teste das citações, nesta spec |
| Bloqueio de escrita Git | Instala no projeto, nunca no global; acrescenta aos JSON existentes, avisa e só bloqueia em chave conflitante |
| Arquivos do Claude Code | Decidido no planning, vale sobre 3.1, 3.2, 3.4 e 3.5: `CLAUDE.md` e `.claude/` só entram com `--claude` ou se o projeto já tem um dos dois. As regras de Git ficam em `.agents/hooks/git_deny_rules.json`, lidas pelo hook do Antigravity |
| `CLAUDE.md` que já importa o `AGENTS.md` | Decidido no planning, vale sobre 3.4: a seção fica só no `AGENTS.md`, com uma info na resposta. A ação nunca cria o import |
| Pasta alvo e Git | Decidido no planning, vale sobre 3.7 e 3.10: se só a última pasta do `--path` não existe, a ação a cria. O alvo precisa estar em um repositório Git, sem o qual os gates não funcionam; a ação bloqueia com mensagem clara e nunca roda `git init`. Por isso, a cópia do teste principal recebe um `git init` |
| `architecture.md` que já existe | Decidido no planning, vale sobre 3.1, 3.8 e 3.11: a ação procura nele os links para o padrão de arquitetura e para as convenções de código. Se faltar algum, acrescenta no fim uma seção padrão com os dois; o resto não muda |
| Situações da conferência | Decidido no planning, vale sobre 3.11: são três, certo, falta e conflito. "Da pessoa" saiu, porque o `architecture.md` agora é conferido e `specs/` com conteúdo conta como certo |
| Comandos de escrita | Decidido no planning, vale sobre 3.12: a escrita em disco fica em `utils/`, para as próximas specs reutilizarem. Os commands com `undo` são passos do `configure-project`, com nome próprio, em `application/commands/`. A regra que 3.12 mandava registrar já está na parte de Commands do `architecture.md` |
