# AGENTS.md — py-sdd-toolkit

Repositório do pacote Python `py-sdd-toolkit` (CLI determinística e motor de governança SDD v2), desenvolvido via **dogfooding** do próprio fluxo SDD.

## 1. Comandos Determinísticos (SDD)

<!-- SDD-CONFIG-START -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."
<!-- SDD-CONFIG-END -->

- Use exclusivamente os comandos acima para rodar a suíte completa de testes e validar estilo/tipagem (`ruff` e `mypy`).

## 2. Fluxo SDD e Guardrails

- Todo desenvolvimento segue `specs/<EE>_<epico>/<EE>_<SS>_<spec>/` (tasks em `tasks/<EE>_<SS>_<TT>_<task>/`), orquestrado pela skill `sdd-workflow`, com 1 etapa ou task por sessão (`/clear` entre etapas).
- **1 branch por épico:** trabalhe sempre na branch `<EE>_<epico>` (nunca `main`/`master`).
- **Proibição absoluta de escrita Git por IA:** NUNCA execute `git commit`, `git push`, `git checkout`, `git reset`, `gh pr create` ou qualquer comando que altere histórico ou branch; trocas de branch, commits e pull requests são exclusivos do humano.
- **Autorização obrigatória para novas dependências:** NUNCA instale nem adicione uma nova dependência ao projeto — seja biblioteca Python fora da stdlib (`uv add`, `pip install`, edição de `pyproject.toml`/`uv.lock`) ou runtime/binário de sistema (`apt`, `brew`, `npm`, `cargo`, scripts de instalação etc.) — sem autorização explícita do usuário, justificando antes a necessidade e por que a stdlib ou as dependências já instaladas não bastam.

## 3. Referências (`guidelines/`)

Cada skill `sdd-*` diz o que é leitura obrigatória na etapa dela. Fora do fluxo, leia o documento da linha antes de mexer no assunto:

| Documento | Leia antes de |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Desenhar, implementar ou revisar código deste projeto. |
| [guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md](guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md) e [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md) | Criar, mudar ou revisar código Python (dizem qual guia abrir). |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Escrever, alterar ou mover testes. |
| [guidelines/project/testing.md](guidelines/project/testing.md) | Idem, para o que é próprio deste repositório (sandboxes Git, contratos ACI, exit codes). |
| Skill `bootstrap-notes-reference` *(temporária)* | Conferir a origem de uma decisão de `F01`–`F25`, como histórico. |
