# AGENTS.md — py-sdd-toolkit

Repositório do pacote Python `py-sdd-toolkit` (CLI determinística e motor de governança SDD v2), desenvolvido via **dogfooding** do próprio fluxo SDD.

## 1. Comandos Determinísticos (SDD)

<!-- SDD-CONFIG-START -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."
<!-- SDD-CONFIG-END -->

- Use exclusivamente os comandos acima para rodar a suíte completa de testes e validar estilo/tipagem (`ruff` e `mypy`).

## 2. Fluxo SDD e Guardrails

- Todo desenvolvimento segue `specs/<epico>/<NN_nome_spec>/` (tasks em `tasks/<NN_nome_task>/`), orquestrado pela skill `sdd-workflow`, com 1 etapa ou task por sessão (`/clear` entre etapas).
- **1 branch por épico:** trabalhe sempre na branch `<epico>` (nunca `main`/`master`).
- **Proibição absoluta de escrita Git por IA:** NUNCA execute `git commit`, `git push`, `git checkout`, `git reset` ou qualquer comando que altere histórico ou branch; diff, trocas de branch e commits são exclusivos do humano.
- **Autorização obrigatória para novas dependências:** NUNCA instale nem adicione uma nova dependência ao projeto — seja biblioteca Python fora da stdlib (`uv add`, `pip install`, edição de `pyproject.toml`/`uv.lock`) ou runtime/binário de sistema (`apt`, `brew`, `npm`, `cargo`, scripts de instalação etc.) — sem autorização explícita do usuário, justificando antes a necessidade e por que a stdlib ou as dependências já instaladas não bastam.

## 3. Referências Sob Demanda (`docs/references/`)

Consulte obrigatoriamente antes de desenhar, implementar, testar ou revisar código:

| Documento | Quando Consultar |
|---|---|
| [docs/references/architecture.md](docs/references/architecture.md) | Arquitetura do projeto, camadas, fronteiras de dependência, `app/`, `services/` e `allowed_wiring_files` (estende `architecture_standard/README.md`). |
| [docs/references/code_conventions/README.md](docs/references/code_conventions/README.md) | Granularidade, classes, funções, DTOs, exceções, config e isolamento por task (`# sdd-task:`). |
| [docs/references/testing.md](docs/references/testing.md) | Planejamento de `TESTS.md`, stubs, doubles/fixtures de sandbox e hashes TDD. |
| Skill `sdd-notes-reference` *(temporária)* | Consultar sob demanda (1 a 3 notas por vez) para validar contratos específicos de `F01`–`F25`, máquina de estados, contrato JSON ACI e DAG de ondas durante a construção do toolkit. |
