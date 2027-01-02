---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_01_ajustes_das_skills
allowed_existing_files:
  - AGENTS.md
---

# Task 03: Seção do SDD e teste das citações

## 1. Objetivo
Separar, no `AGENTS.md` deste repositório, o que vale para qualquer projeto do que é só daqui. O trecho entre os marcadores vira o original que a ação instala (seção 4.4 da [SPEC.md](../../SPEC.md)). Um teste passa a conferir essa seção, e outro, as citações das skills e guidelines do bundle.

Unidade do tipo 6: são textos distribuídos, sem código em `src/`.

## 2. Código relacionado
- `AGENTS.md:7`: os marcadores `SDD-CONFIG-START` e `SDD-CONFIG-END`, que saem. Nenhuma skill `sdd-*` os lê.
- `.agents/skills/sdd-define-state/SKILL.md`, seção 2: procura `SDD_(TEST|CHECK)_CMD:` no `AGENTS.md` e no `CLAUDE.md`.
- `CLAUDE.md`: symlink para o `AGENTS.md`; muda junto.

## 3. Arquivos
```text
AGENTS.md                  # [A] conteúdo próprio, comandos e seção do SDD, nessa ordem
tests/resources/
├── test_sdd_section.py    # [C] critério 24 da SPEC.md
└── test_citations.py      # [C] critério 29 da SPEC.md
```

## 4. Conteúdo do `AGENTS.md`
Fora dos marcadores ficam a apresentação, a linha do `guidelines/project/testing.md` (opcional no projeto da pessoa) e a da `bootstrap-notes-reference`.

```markdown
# AGENTS.md — py-sdd-toolkit

Repositório do pacote Python `py-sdd-toolkit` (CLI determinística e motor de governança SDD v2), desenvolvido via **dogfooding** do próprio fluxo SDD.

## Só deste repositório

| Documento | Leia antes de |
|---|---|
| [guidelines/project/testing.md](guidelines/project/testing.md) | Escrever, alterar ou mover testes: o que é próprio daqui (sandboxes Git, contratos da CLI, exit codes) |
| Skill `bootstrap-notes-reference` *(temporária)* | Conferir a origem de uma decisão de `F01` a `F25`, como histórico |

<!-- Testes e linter do SDD (editável) -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."

<!-- SDD-START (não editar) -->
## Fluxo SDD

- Todo desenvolvimento segue `specs/<EE>_<epico>/<EE>_<SS>_<spec>/`, com as tasks em `tasks/<EE>_<SS>_<TT>_<task>/`. A entrada é a skill `sdd-workflow`, que lê o estado e aponta a próxima etapa.
- **Uma etapa ou task por sessão**, com `/clear` entre elas.
- **Uma branch por épico:** trabalhe sempre na branch `<EE>_<epico>`, nunca em `main` ou `master`.
- **Testes e linter:** rode só os comandos declarados em `SDD_TEST_CMD` e `SDD_CHECK_CMD`.
- **Escrita no Git é do usuário:** NUNCA execute `git commit`, `git push`, `git checkout`, `git reset`, `gh pr create` ou outro comando que altere histórico ou branch.
- **Dependência nova só com autorização:** antes de adicionar biblioteca ou instalar programa no sistema, explique por que o que já existe não basta e espere o "Sim" do usuário.
- **Arquivo de lock** (como `uv.lock`): NUNCA edite à mão. Use o gerenciador de pacotes (`uv add`, `uv remove`, `uv lock`).

### Quando ler cada guia

Cada skill `sdd-*` diz o que ler na etapa dela. Fora do fluxo, leia o guia da linha antes de mexer no assunto:

| Guia | Leia antes de |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Desenhar, implementar ou revisar código deste projeto |
| [guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md](guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md) e [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md) | Criar, mudar ou revisar código Python: dizem qual guia abrir |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Escrever, alterar ou mover testes |
<!-- SDD-END -->
```

## 5. Snippets

**O que conta como citação.** São quatro formas: skill, guia a partir da raiz, link relativo e número de seção. Em "seção N", o arquivo é o da skill citada logo antes ou o do `de ...md` logo depois; sem nenhum dos dois, é o próprio documento. Os dois documentos opcionais do projeto não precisam existir.

Rodada nas skills e guidelines de hoje, esta checagem achou 202 citações e nenhuma quebrada. O teste passa de primeira: marque-o assim no `TESTS.md` e prove que ele detecta o erro.

```python
# tests/resources/test_citations.py
OPTIONAL = {"guidelines/project/testing.md", "guidelines/project/design_system.md"}
SKILL = re.compile(r"`(sdd-[a-z-]+)`")
GUIDE = re.compile(r"`((?:guidelines|\.agents)/[^`<*]+\.md)`")  # a partir da raiz
LINK = re.compile(r"\]\(([^)#:]+\.md)\)")  # a partir do documento
SECTION = re.compile(
    r"(?:`(?P<skill>sdd-[a-z-]+)`,? \(?)?"
    r"seç(?:ão|ões) (?P<first>\d+)(?: e (?P<second>\d+))?"
    r"(?: de `(?P<guide>[^`]+\.md)`)?"
)


def _section_numbers(document: Path) -> set[str]:
    return set(re.findall(r"^## (\d+)\.", document.read_text(encoding="utf-8"), re.MULTILINE))
```

Para detalhar: a função que junta as citações quebradas de um documento e a lista dos documentos do bundle.

## 6. Critérios de conclusão
- [ ] O `AGENTS.md` tem um par de marcadores, com os dois comandos antes dele e sem `SDD-CONFIG`.
- [ ] A seção cita só skills `sdd-*` e guias que a ação instala, não tem `SDD_TEST_CMD:` nem `SDD_CHECK_CMD:` e cabe em Windows-1252.
- [ ] Nenhuma regra do `AGENTS.md` de hoje se perdeu: cada uma está na seção ou na parte própria.
- [ ] O teste das citações passa, e falha com skill, guia, link ou número de seção inexistente.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
