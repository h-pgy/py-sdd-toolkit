---
approved: true
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on: []
allowed_wiring_files:
  - .agents/skills/sdd-workflow/SKILL.md
  - .agents/skills/sdd-ideation/SKILL.md
  - .agents/skills/sdd-ui-mock/SKILL.md
  - .agents/skills/sdd-planning/SKILL.md
  - .agents/skills/sdd-code-discovery/SKILL.md
  - .agents/skills/sdd-breakdown/SKILL.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-implementation/SKILL.md
  - .agents/skills/sdd-review/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
  - .agents/skills/sdd-architecture-check/SKILL.md
  - guidelines/py_sdd_toolkit/testing_standard.md
  - guidelines/py_sdd_toolkit/architecture_standard/README.md
  - guidelines/py_sdd_toolkit/architecture_standard/checklist.md
  - guidelines/py_sdd_toolkit/code_conventions/README.md
  - guidelines/py_sdd_toolkit/code_conventions/task_isolation.md
  - guidelines/project/architecture.md
  - AGENTS.md
  - specs/**/*.md
allowed_existing_files: []
fast_track: false
---

# Task 01: Skills do Fluxo e Estado em `status`

## 1. Objetivo
Trocar, de uma vez, as skills do fluxo e o formato de estado dos artefatos (`SPEC.md`, seções 4.1 a 4.4).

**Unidade:** outra unidade coesa (exceção justificada). Skills e artefatos precisam falar o mesmo formato, então dividir deixaria sessões lendo dois formatos ao mesmo tempo.

## 2. Dependências Prévias
Nenhuma.

## 3. Código Existente Relacionado
As 11 skills `sdd-*` do fluxo, `testing_standard.md:63-71` e `task_isolation.md`, detalhados em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md).

## 4. Escopo de Criação/Alteração da Task

```text
.agents/skills/
├── sdd-define-state/SKILL.md        # [C] rascunho: lê o estado; temporária
├── sdd-fast-track/SKILL.md          # [C] rascunho: mudança pequena em uma sessão
├── sdd-task-review/SKILL.md         # [C] rascunho: revisa e aprova uma task por vez
├── sdd-workflow/SKILL.md            # [A] rascunho
├── sdd-planning/SKILL.md            # [A] rascunho
├── sdd-breakdown/SKILL.md           # [A] rascunho
├── sdd-tdd/SKILL.md                 # [A] rascunho
├── sdd-implementation/SKILL.md      # [A] rascunho
├── sdd-refactor/SKILL.md            # [A] rascunho
├── sdd-review/SKILL.md              # [A] rascunho
├── sdd-architecture-check/SKILL.md  # [A] rascunho
├── sdd-ideation/SKILL.md            # [A] só o campo de estado (5.4)
├── sdd-ui-mock/SKILL.md             # [A] só o campo de estado (5.4)
└── sdd-code-discovery/SKILL.md      # [A] limites e campo de estado (5.4)
guidelines/py_sdd_toolkit/
├── testing_standard.md              # [A] links (5.4) e seção 4 (5.3)
├── architecture_standard/
│   ├── reading_guide.md             # [C] rascunho: quando ler cada guia
│   ├── README.md                    # [A] trechos e seção 4 (5.4)
│   └── checklist.md                 # [A] 2 trechos (5.4)
└── code_conventions/
    ├── reading_guide.md             # [C] rascunho: substitui o README.md
    ├── README.md                    # sai
    └── task_isolation.md            # [A] rascunho
guidelines/project/architecture.md   # [A] só o link (5.4)
AGENTS.md                            # [A] só o link (5.4)
specs/**/*.md                        # [A] só o frontmatter (5.5)
```

"Rascunho" é o arquivo inteiro, pronto em `rascunhos/`, ao lado deste arquivo. Os dois `reading_guide.md` estão em subpastas com o nome da pasta de destino. Você pode editá-lo antes de aprovar.

## 5. Contratos e Snippets

### 5.1 O que muda em cada arquivo reescrito

| Arquivo | O que muda no comportamento | Palavras |
|---|---|---:|
| `sdd-workflow` | Task em `draft` vai para `sdd-task-review`, depois das que já estão liberadas. Cada "Sim" aprova um artefato só. Fast-track e item `[x]` sem task têm rota. As condições comuns às etapas ficam em um lugar só. Com mais de uma spec aberta, propõe a de menor número. O estado vem do relatório de `sdd-define-state` | 1.067 → 602 |
| `sdd-define-state` | Nova e temporária: comandos exatos para ler o estado, o que torna uma task liberada, o que é bloqueio e um relatório fixo. Roda em subagente, e só o relatório volta para a sessão: no Claude Code, por `context: fork`; no Antigravity, que não tem esse campo, pela instrução de `sdd-workflow`. Só a seção 3 de `sdd-workflow` a chama, então a troca por ferramenta acontece ali | 564 |
| `sdd-fast-track` | Nova: `bugfix` ou `chore` em uma sessão, com uma aprovação | 282 |
| `sdd-task-review` | Nova: apresenta uma task, tira dúvidas, ajusta o texto e termina com o "Sim" que aprova só ela. O `detalhar` fica aqui | 300 |
| `sdd-planning` | Grava `base_commit` só se vazio. Contrato é o que se vê de fora. Retoma `SPEC.md` em rascunho | 916 → 450 |
| `sdd-breakdown` | O que você aprova é a divisão (tamanho, cobertura e ordem), antes de qualquer `TASK.md` ser escrita. As tasks nascem em `draft`. Quatro tipos de task. Padrão de snippets. Reabre o review ao criar task e anota a task ao lado do item convertido | 1.718 → 873 |
| `sdd-tdd` | Testes saem dos critérios, não dos snippets. Aposenta teste de contrato trocado. Linter antes do hash. Retoma sessão interrompida | 1.003 → 363 |
| `sdd-implementation` | Avisa se mudar a lógica que você aprovou. Tem regra para teste que falta | 1.104 → 310 |
| `sdd-refactor` | Pode mover o teste que a `TASK.md` lista. Confere dependências e aprovação da spec | 499 → 225 |
| `sdd-review` | Parte do último commit revisado (`reviewed_commit`, que ela grava no `REVIEW.md`) ou, na primeira rodada, de `base_commit`. O intervalo vem do relatório de `sdd-define-state`. Divide diff acima de ~2.000 linhas. Traz evidência por critério de aceite e critério para documentação | 680 → 420 |
| `sdd-architecture-check` | Informa o que foi coberto, não só as violações | 637 → 215 |
| `reading_guide.md` (dois, novos) | Único lugar que diz quando abrir cada guia. As skills apontam para eles, sem repetir nomes de guia. O de `code_conventions/` substitui o `README.md`, que já era só esse índice | 166 → 81 + 111 |
| `task_isolation.md` | Uma lista de arquivos no lugar de duas | 389 → 158 |

### 5.2 Regras que saem

São oito. A lista, com onde cada regra está hoje e o que fica no lugar, está na `SPEC.md`, seção 4.6.

### 5.3 `testing_standard.md`, seção 4

O passo a passo do TDD sai daqui, porque `sdd-tdd` já o descreve. A seção passa a dizer quando um teste travado pode mudar. É esta regra que libera a refatoração de `app/`. Substitui do título `## 4. Ciclo TDD` até o fim do arquivo:

```markdown
## 4. Testes Travados (Hash SHA-256)

O passo a passo do TDD está na skill `sdd-tdd`. Ao fim da fase Red, os testes da task ficam travados: o hash de cada arquivo entra em `<spec_dir>/tests.sha256`, no formato do `sha256sum` (uma linha por arquivo, com o caminho a partir da raiz). Para conferir, rode na raiz `sha256sum -c <spec_dir>/tests.sha256`.

Teste travado só muda ou sai nos casos abaixo, com a mudança escrita e aprovada pelo usuário. Nunca apague nem afrouxe um teste para a suíte passar. Acrescentar teste novo a um arquivo já travado é permitido: basta regravar o hash.

| Caso | O que fazer |
|---|---|
| O teste contradiz a `TASK.md` | Pare, mostre o erro e peça o "Sim" antes de corrigir |
| Um comportamento da `TASK.md` ficou sem teste | Pare, proponha o teste e peça o "Sim". Ele precisa falhar sem a implementação |
| Uma `task` troca um contrato | A `TASK.md` lista os testes que saem ou são reescritos e por quê. A troca acontece na fase Red |
| Um `refactor` move ou renomeia | A `TASK.md` lista os arquivos. Mudam só caminho, imports e nomes. Prove com a contagem de testes coletados, igual antes e depois, e com o diff de cada arquivo, sem asserção alterada |

Depois de mudar, regrave o hash e cite a mudança no resumo final. Em `refactor`, inclua a lista antes -> depois.
```

### 5.4 Trocas pontuais

Cada bloco mostra o trecho exato que sai (`-`) e o que entra (`+`), no arquivo e na linha indicados.

```diff
@@ guidelines/py_sdd_toolkit/architecture_standard/README.md:7
- suas classes base de aplicação e seus `allowed_wiring_files` —
+ suas classes base de aplicação e seus arquivos de *wiring* —

@@ guidelines/py_sdd_toolkit/architecture_standard/checklist.md:13
- o isolamento por task (incluindo `allowed_wiring_files`, eventuais `allowed_existing_files` explicitamente autorizados na `TASK.md` e marcadores `# sdd-task:` empilhados no topo do arquivo).
+ o isolamento por task (só arquivos novos ou listados em `allowed_existing_files`, com marcadores `# sdd-task:` no topo do arquivo).

@@ guidelines/py_sdd_toolkit/architecture_standard/README.md:7
- `guidelines/py_sdd_toolkit/code_conventions/README.md`
+ `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md`

@@ guidelines/py_sdd_toolkit/architecture_standard/README.md:40
- (4 arquivos)
+ (5 arquivos)

@@ guidelines/py_sdd_toolkit/architecture_standard/checklist.md:11
- `guidelines/py_sdd_toolkit/code_conventions/README.md`
+ `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md`

@@ guidelines/py_sdd_toolkit/testing_standard.md:3
- [code_conventions/README.md](code_conventions/README.md)
+ [code_conventions/reading_guide.md](code_conventions/reading_guide.md)

@@ guidelines/project/architecture.md:3
- [../py_sdd_toolkit/code_conventions/README.md](../py_sdd_toolkit/code_conventions/README.md)
+ [../py_sdd_toolkit/code_conventions/reading_guide.md](../py_sdd_toolkit/code_conventions/reading_guide.md)

@@ AGENTS.md:28
- [guidelines/py_sdd_toolkit/code_conventions/README.md](guidelines/py_sdd_toolkit/code_conventions/README.md)
+ [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md)

@@ .agents/skills/sdd-code-discovery/SKILL.md:5
- atualizar specs/<epico>/<spec>/CODIGO_RELACIONADO.md com ponteiros
-   arquivo:linha exclusivamente do código relacionado já existente. Invocada
-   por
+ atualizar CODIGO_RELACIONADO.md, na pasta da spec, com ponteiros
+   arquivo:linha exclusivamente do código relacionado já existente. Invocada
+   por

@@ .agents/skills/sdd-code-discovery/SKILL.md:16
- definir o que será criado ou alterado é responsabilidade exclusiva de `sdd-breakdown` e `sdd-implementation`.
+ isso cabe a `sdd-planning`, `sdd-breakdown` e `sdd-implementation`.

@@ .agents/skills/sdd-code-discovery/SKILL.md:19
- NUNCA altera flags de status (`approved`, `implemented`) em artefatos da spec.
+ NUNCA altera o `status` dos artefatos da spec.

@@ .agents/skills/sdd-ideation/SKILL.md:25
- com `approved: false` e `implemented: false`.
+ com `status: draft`.

@@ .agents/skills/sdd-ideation/SKILL.md:42
-    approved: false
-    implemented: false
+    status: draft

@@ .agents/skills/sdd-ideation/SKILL.md:49
- atualize `approved: true` no frontmatter
+ atualize para `status: approved` no frontmatter

@@ .agents/skills/sdd-ui-mock/SKILL.md:15
- tem no frontmatter YAML `approved: true` e `requires_ui_mock: true`.
+ tem no frontmatter YAML `status: approved` e `requires_ui_mock: true`.

@@ .agents/skills/sdd-ui-mock/SKILL.md:41
-    approved: false
-    implemented: false
+    status: draft

@@ .agents/skills/sdd-ui-mock/SKILL.md:49
- - Atualize `approved: true` no frontmatter
+ - Atualize para `status: approved` no frontmatter
```

Em `architecture_standard/README.md`, a tabela da seção 4 passa para o `reading_guide.md`. Substitui do título `## 4. Guias Detalhados` até o fim do arquivo:

```markdown
## 4. Guias Detalhados

Quando ler cada guia: [reading_guide.md](reading_guide.md).
```

### 5.5 Conversão do estado

**Por que nesta task:** as skills novas só entendem `status`, e as atuais só entendem `approved` e `implemented`. Se as skills mudassem antes, `sdd-define-state` trataria todo artefato antigo como bloqueio. Se os artefatos mudassem antes, as skills atuais não achariam mais as aprovações. Nos dois casos o fluxo pararia, inclusive para abrir a task que faria a outra metade.

O script troca só o frontmatter e já foi testado em cópia: 52 artefatos convertidos, nenhum corpo alterado. Rodar de novo não muda nada, porque ele pula quem não tem `approved`. Regras: `implemented: true` vira `done` (ou `locked` em `TESTS.md`), `needs_review: true` vira `needs_review`, `approved: true` vira `approved` e o resto vira `draft`. Salve-o fora do repositório e rode uma vez na raiz.

```python
"""Troca approved/implemented/needs_review por status. Rode uma vez, na raiz do repositório."""
import re
from pathlib import Path

SAEM = {"approved", "implemented", "needs_review", "requires_tests",
        "allowed_wiring_files", "allowed_existing_files", "fast_track"}
PRONTO = {"SPEC.md": "done", "TASK.md": "done", "TESTS.md": "locked"}


def ler_campos(frontmatter: str) -> dict[str, list[str]]:
    """Campo -> linhas dele: a primeira e as da lista que vem abaixo."""
    campos: dict[str, list[str]] = {}
    nome = ""
    for linha in frontmatter.splitlines():
        if inicio := re.match(r"(\w+):", linha):
            nome = inicio[1]
        campos.setdefault(nome, []).append(linha)
    return campos


def novo_status(arquivo: str, ligados: set[str]) -> str:
    if "implemented" in ligados and arquivo in PRONTO:
        return PRONTO[arquivo]
    if "needs_review" in ligados:
        return "needs_review"
    return "approved" if "approved" in ligados else "draft"


def arquivos_listados(campos: dict[str, list[str]]) -> list[str]:
    """Junta as duas listas antigas, sem repetir. Aceita itens em linhas ou entre colchetes."""
    achados: list[str] = []
    for nome in ("allowed_wiring_files", "allowed_existing_files"):
        for linha in campos.get(nome, []):
            if "[" in linha:
                achados += linha[linha.index("[") + 1 : linha.rindex("]")].split(",")
            elif linha.strip().startswith("- "):
                achados.append(linha.strip()[2:].split(" #")[0])
    limpos = [item.strip(" \"'") for item in achados]
    return list(dict.fromkeys(item for item in limpos if item))


for arquivo in sorted(Path("specs").rglob("*.md")):
    partes = re.match(r"---\n(.*?\n)---\n(.*)", arquivo.read_text(encoding="utf-8"), re.S)
    if not partes or not re.search(r"^approved:", partes[1], re.M):
        continue  # artefato sem estado (CODIGO_RELACIONADO.md) ou já migrado
    campos = ler_campos(partes[1])
    ligados = {nome for nome, linhas in campos.items() if re.match(r"\w+:\s*true\b", linhas[0])}
    saida = [f"status: {novo_status(arquivo.name, ligados)}"]
    for nome, linhas in campos.items():
        if nome not in SAEM:
            saida += linhas
    if arquivo.name == "TASK.md":
        troca = re.compile(r"^task_type:\s*(docs|config|deploy)\b.*")
        saida = [troca.sub("task_type: chore", linha) for linha in saida]
        listados = arquivos_listados(campos)
        saida.append("allowed_existing_files:" if listados else "allowed_existing_files: []")
        saida += [f"  - {item}" for item in listados]
        if "fast_track" in ligados:
            saida.append("fast_track: true")
    arquivo.write_text("---\n" + "\n".join(saida) + "\n---\n" + partes[2], encoding="utf-8")
    print(saida[0], arquivo)
```

### 5.6 Ordem de execução

1. Mova cada rascunho para o lugar com `mv`, apague a pasta `rascunhos/` e o `code_conventions/README.md`.
2. Aplique 5.3 e 5.4.
3. Rode o script de 5.5.
4. No painel da `SPEC.md`, troque o tipo das cinco tasks para `chore` e os status para os valores novos.
5. Esta task já fecha no formato novo: `status: done`, e não `implemented: true`.

## 6. Critérios Objetivos de Conclusão

1. Rodar o script de 5.5 pela segunda vez não imprime nada.
2. O comando abaixo só encontra `sdd-create-use-case`, `toolkit-create-command`, `project/architecture.md` e `project/testing.md`. Os três primeiros são da task 04; o último só cita o nome do bloco de comandos.
   ```bash
   grep -rnE "requires_tests|allowed_wiring_files|test_files|SDD-CONFIG-START|\bimplemented\b|approved: (true|false)" .agents/skills/{sdd,toolkit}-*/SKILL.md guidelines
   ```
3. `git diff --stat -- src tests pyproject.toml` sai vazio.
4. A pasta `rascunhos/` não existe mais, e os links simbólicos continuam intactos.
5. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
6. `grep -rn "code_conventions/README" AGENTS.md guidelines .agents/skills` não encontra nada, e nenhum link relativo em `guidelines/` está quebrado.
7. `sdd-define-state`, rodada no repositório, devolve o relatório completo e sem bloqueio. Com ele, a tabela de `sdd-workflow` aponta `sdd-task-review` com a task 02.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera documentação.
