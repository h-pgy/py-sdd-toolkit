---
approved: false
implemented: false
task_type: config
requires_tests: false
spec_version: 1
depends_on:
  - 00_03_01_fluxo_e_estado
allowed_wiring_files:
  - pyproject.toml
  - AGENTS.md
  - .agents/skills/bootstrap-notes-reference/SKILL.md
allowed_existing_files: []
fast_track: false
---

# Task 02: Configuração e Arquivos da Raiz

## 1. Objetivo
Ajustar o que vale para toda sessão: linter, bloqueio de Git e `AGENTS.md`.

**Unidade:** outra unidade coesa (exceção justificada). São quatro ajustes pequenos de raiz, que não rendem uma task cada.

## 2. Dependências Prévias
- `00_03_01_fluxo_e_estado`: o `AGENTS.md` passa a dizer que cada skill define a leitura da etapa, o que só é verdade depois dela.

## 3. Código Existente Relacionado
- `pyproject.toml:44`: `[tool.ruff.lint]`.
- `AGENTS.md:18,21-31`: regra de Git e tabela de referências.
- `.agents/skills/bootstrap-notes-reference/SKILL.md:18-21`: como consultar as notas.

## 4. Escopo de Criação/Alteração da Task

```text
pyproject.toml                                # [A] marcador # sdd-task: no ruff
.claude/settings.json                         # [C] bloqueio de Git no Claude Code
AGENTS.md                                     # [A] linha de Git e seção 3
.agents/skills/
└── bootstrap-notes-reference/SKILL.md        # [A] notas são histórico
```

## 5. Contratos e Snippets

### 5.1 Ruff
O marcador passa de 100 colunas em 18 das 27 tasks. Esta configuração trata `sdd-task` como etiqueta de tarefa e libera só essas linhas. Testada: outra linha longa continua falhando com `E501`.

```toml
[tool.ruff.lint]
# acrescentar à seção existente
task-tags = ["TODO", "FIXME", "XXX", "sdd-task"]

[tool.ruff.lint.pycodestyle]
ignore-overlong-task-comments = true
```

### 5.2 Bloqueio de Git
Hoje a proibição é só texto, repetido em dez arquivos. O bloqueio vale mesmo se o agente se distrair. Não é barreira de segurança (`git -C . push` passa), então a regra escrita continua.

Atenção: `deny` vence qualquer permissão. Com ele, nem a seu pedido o Claude faz commit neste repositório.

```json
{
  "permissions": {
    "deny": [
      "Bash(git commit *)",
      "Bash(git push *)",
      "Bash(git checkout *)",
      "Bash(git switch *)",
      "Bash(git reset *)",
      "Bash(git merge *)",
      "Bash(git rebase *)"
    ]
  }
}
```

### 5.3 Notas históricas (C6) e `git diff` (C7)
O `AGENTS.md` mandava validar contratos nas notas, que divergem do padrão atual, e reservava o "diff" ao usuário, enquanto quatro skills mandam rodar `git diff`. O trecho exato que sai (`-`) e o que entra (`+`):

```diff
@@ .agents/skills/bootstrap-notes-reference/SKILL.md:19
- - NUNCA carregue todas as 20 notas de uma vez na janela de contexto.
+ - As notas são histórico: em conflito com `guidelines/` ou com as skills `sdd-*`, valem `guidelines/` e as skills.
+ - NUNCA carregue todas as 20 notas de uma vez na janela de contexto.

@@ AGENTS.md:18
- qualquer comando que altere histórico ou branch; diff, trocas de branch e commits são exclusivos do humano.
+ qualquer comando que altere histórico ou branch; trocas de branch e commits são exclusivos do humano.
```

### 5.4 `AGENTS.md`, seção 3 (C12)
A seção se chamava "sob demanda" e dizia "consulte obrigatoriamente". Passa a apontar para as skills, que são donas da leitura de cada etapa. Substitui do título `## 3. Referências Sob Demanda` até o fim do arquivo:

```markdown
## 3. Referências (`guidelines/`)

Cada skill `sdd-*` diz o que é leitura obrigatória na etapa dela. Fora do fluxo, leia o documento da linha antes de mexer no assunto:

| Documento | Leia antes de |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Desenhar, implementar ou revisar código deste projeto. |
| [guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md](guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md) e [guidelines/py_sdd_toolkit/code_conventions/reading_guide.md](guidelines/py_sdd_toolkit/code_conventions/reading_guide.md) | Criar, mudar ou revisar código Python (dizem qual guia abrir). |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Escrever, alterar ou mover testes. |
| [guidelines/project/testing.md](guidelines/project/testing.md) | Idem, para o que é próprio deste repositório (sandboxes Git, contratos ACI, exit codes). |
| Skill `bootstrap-notes-reference` *(temporária)* | Conferir a origem de uma decisão de `F01`–`F25`, como histórico. |
```

## 6. Critérios Objetivos de Conclusão

1. O ruff aceita o marcador longo e recusa outro comentário longo. O primeiro comando passa; o segundo falha com `E501`:
   ```bash
   printf '# sdd-task: specs/%0100d/TASK.md\n' 0 | uv run ruff check --stdin-filename exemplo.py -
   printf '# comentario comum %0100d\n' 0 | uv run ruff check --stdin-filename exemplo.py -
   ```
2. Em uma sessão nova do Claude Code, o pedido de rodar `git commit --dry-run` é recusado pela configuração.
3. `AGENTS.md` não tem mais palavras do que hoje (338).
4. `git diff --stat -- src tests` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera configuração e documentação.
