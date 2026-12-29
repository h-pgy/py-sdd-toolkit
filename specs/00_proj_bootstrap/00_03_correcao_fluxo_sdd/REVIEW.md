---
status: approved
reviewed_commit: "b49b19e1830a3833f92cf0bf2bd704fc91c49763c172f7cd653cc8c353b3896a"
---

# Review: 00_03_correcao_fluxo_sdd

## Critérios de aceite
1. atendido: tabela da seção 4 de `sdd-workflow` conferida por leitura contra os `status` da seção 2; o que sobra cai no "pare e descreva o estado". A perda de anotação do B1 foi corrigida na `00_03_08`.
2. atendido: nenhum frontmatter em `specs/` nem skill ou guideline usa os campos; só há citações no corpo da `00_01_20`, como histórico.
3. atendido: `sdd-breakdown` (seção 4, item 5), `sdd-tdd` (2.3 e 3.4), `sdd-implementation` (2.4) e `sdd-refactor` (2.3) levam à seção 4 de `testing_standard.md`.
4. atendido: `sdd-breakdown` (seção 5) e `sdd-fast-track` (passo 5) reabrem o `REVIEW.md` e preservam `reviewed_commit`; `sdd-define-state` parte dele.
5. atendido: `sdd-fast-track`, com a única aprovação no passo 4.
6. atendido: C1 a C14 conferidas na task 05 (seção 5) e relidas nos guias atuais, sem regra dupla.
7. atendido: o marcador longo passa; `# TODO:`, `# FIXME:`, `# XXX:` e comentário comum longos falham com `E501`.
8. atendido, com ressalva: a lista está carregada nesta sessão do Claude Code, e o hook, chamado por comando, nega os 8 (16 de 16) e libera os outros 3. A recusa em sessão real do Antigravity não foi testada neste review.
9. atendido: o script da task 05, com os tetos da versão 4, repete os números da task 08 e termina com `Dentro do teto.` (11.975 palavras; breakdown em 105 / 179 itens).
10. atendido, com ressalva: as respostas estão registradas na task 05 (seção 8), mas os cenários não foram repetidos em sessão sem contexto depois das tasks 06, 07 e 08. Só foram conferidos por leitura: todos na rodada 1 e, na rodada 2, os que passam pelo texto alterado (4, 7, 16 e 18).
11. atendido: existem `00_04_refatoracao_application`, `00_05_init_projeto` e `00_06_autodocumentacao_readme_dominio`, sem citação dos números antigos.
12. atendido: `git diff 459693d HEAD -- src tests` vazio; `pytest`, `ruff` e `mypy` passam.
13. atendido: `sdd-breakdown` (seções 3 e 4) aprova só a divisão; `sdd-task-review` (passo 6) aprova uma task por vez.

## Rodada 2 (`b2e0bb7..b49b19e`)
B1, B2, R1 e R2 conferidos no diff: corrigidos como a `00_03_08` descreve, só nos 7 arquivos autorizados. Nenhum achado novo.

## Bugfixes
- [x] B1. Desistir do fast-track, ou tirar ou fundir uma task, não manda limpar a anotação `-> <EE>_<SS>_<TT>` no `REVIEW.md`: o item aprovado some de "aprovados sem task" e a spec pode fechar sem ele (`.agents/skills/sdd-fast-track/SKILL.md:27`, `.agents/skills/sdd-breakdown/SKILL.md:81`) -> 00_03_08
- [x] B2. O ruff também libera linhas longas com `TODO`, `FIXME` e `XXX`, embora a task 02 diga que só o marcador passa; `task-tags = ["sdd-task"]` resolve, já testado (`pyproject.toml:46`) -> 00_03_08

## Refatoração
- [x] R1. Três regras apontam em círculo entre os guias: `classes.md` manda para o dono, e o dono manda de volta para `classes.md`, que já não tem a regra (`guidelines/py_sdd_toolkit/code_conventions/functions_and_methods.md:5`, `granularity.md:9`, `dtos_and_models.md:5`) -> 00_03_08
- [x] R2. "Arquivo novo primeiro" não chega a quem decide os arquivos: `sdd-breakdown` não a cita, e o `reading_guide.md` só manda abrir `task_isolation.md` por arquivo fora da lista ou dúvida no marcador (`guidelines/py_sdd_toolkit/code_conventions/reading_guide.md:13`, `task_isolation.md:3`) -> 00_03_08

Cobertura da arquitetura: 3 OK, 0 violações, 29 N/A (`src/` e `tests/` não mudaram). Não conferido: nada.
