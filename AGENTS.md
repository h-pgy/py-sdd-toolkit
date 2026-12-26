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
- **Proibição absoluta de escrita Git por IA:** NUNCA execute `git commit`, `git push`, `git checkout`, `git reset` ou qualquer comando que altere histórico ou branch; diff, trocas de branch e commits são exclusivos do humano.
- **Autorização obrigatória para novas dependências:** NUNCA instale nem adicione uma nova dependência ao projeto — seja biblioteca Python fora da stdlib (`uv add`, `pip install`, edição de `pyproject.toml`/`uv.lock`) ou runtime/binário de sistema (`apt`, `brew`, `npm`, `cargo`, scripts de instalação etc.) — sem autorização explícita do usuário, justificando antes a necessidade e por que a stdlib ou as dependências já instaladas não bastam.

## 3. Referências Sob Demanda (`guidelines/`)

Consulte obrigatoriamente antes de desenhar, implementar, testar ou revisar código:

| Documento | Quando Consultar |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Arquitetura do projeto, camadas, fronteiras de dependência (`application/`, `domain/`, `integrations/`, `utils/`) e `allowed_wiring_files` (estende `guidelines/py_sdd_toolkit/architecture_standard/README.md`). |
| [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md) | Granularidade, classes, funções, DTOs, modelos, protocolos, exceções, config e isolamento por task (`# sdd-task:`). |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Padrão universal de testes atômicos, TDD, stubs e trava SHA-256. |
| [guidelines/project/testing.md](guidelines/project/testing.md) | Especialização local de testes (sandboxes Git, contratos ACI e exit codes; estende `testing_standard.md`). |
| Skill `bootstrap-notes-reference` *(temporária)* | Consultar sob demanda (1 a 3 notas por vez) para validar contratos específicos de `F01`–`F25`, máquina de estados, contrato JSON ACI e DAG de ondas durante a construção do toolkit. |
