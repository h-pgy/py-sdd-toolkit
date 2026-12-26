---
status: approved
task_type: chore
spec_version: 1
depends_on:
  - 00_03_02_configuracao_e_raiz
  - 00_03_03_padrao_de_codigo
allowed_existing_files:
  - guidelines/project/architecture.md
  - .agents/skills/toolkit-create-command/SKILL.md
  - .agents/skills/sdd-create-use-case/SKILL.md
  - specs/00_proj_bootstrap/00_04_init_projeto/*.md
  - specs/00_proj_bootstrap/00_05_autodocumentacao_readme_dominio/*.md
---

# Task 04: Arquitetura Mínima e Spec de Refatoração

## 1. Objetivo
Reduzir `project/architecture.md` ao mínimo, quase como em um projeto novo, e abrir a pasta da spec que vai completá-lo e refatorar o código.

**Unidade:** a especialização deste projeto (`guidelines/project/architecture.md` e o que depende dela).

## 2. Dependências Prévias
- `00_03_02_configuracao_e_raiz`: o `AGENTS.md` já sem os nomes antigos.
- `00_03_03_padrao_de_codigo`: `application_layer.md` precisa já ter as regras de C1 e C4 antes de `sdd-create-use-case` sair.

## 3. Código Existente Relacionado
- `guidelines/project/architecture.md:11-55`: inventário de classes e as quatro factories.
- `.agents/skills/toolkit-create-command/SKILL.md` e `.agents/skills/sdd-create-use-case/SKILL.md`: skills que saem.

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/project/architecture.md               # [A] rascunho
.agents/skills/
├── toolkit-create-command/                      # sai (5.3)
└── sdd-create-use-case/                         # sai (5.2)
specs/00_proj_bootstrap/
├── 00_04_refatoracao_application/IDEACAO.md     # [C] rascunho, em draft
├── 00_05_init_projeto/                          # [A] era 00_04
└── 00_06_autodocumentacao_readme_dominio/       # [A] era 00_05
```

Os dois rascunhos estão prontos em `rascunhos/`, ao lado deste arquivo. Os links relativos de `architecture.md` só funcionam no destino.

## 5. Contratos e Snippets

### 5.1 `project/architecture.md`: de 1.003 para 183 palavras
O documento volta ao mínimo para ser retomado na `00_04`, sem herdar decisões do código antigo.

- **Fica:** o que o projeto é e o contrato da CLI que se vê de fora (dois comandos, envelope JSON, `stdout`/`stderr` e exit codes).
- **Entra:** o aviso de versão mínima e a lista do que ainda não tem definição. Task que depender de um desses itens para e pergunta.
- **Sai:** tudo o que descreve `application/` por dentro, o inventário de classes, a lista de wiring e a descrição de `domain/`, `integrations/` e `utils/`, que repetia o padrão universal. Com isso somem as quatro factories e o `ResultProtocol`, que contradiziam o padrão (C2).
- **Onde achar o que saiu:** `git show d7efe6f:guidelines/project/architecture.md`. A ideação da `00_04` aponta para lá e lista os nomes.

### 5.2 `sdd-create-use-case` sai
Nenhuma etapa a chama, e o conteúdo já tem lugar:

| Conteúdo da skill | Onde está |
|---|---|
| Anatomia e papel de cada arquivo | `application_layer.md`, seção 2 |
| Tradução de exceções | `application_layer.md`, seção 3 |
| Vários fronts sobre o mesmo caso de uso | `application_layer.md`, seção 4 |
| Testes de `use_case.py` e `composer.py` | `testing_standard.md`, seção 3 |
| Gancho para uma skill local de registro | A descrição da própria skill local já diz quando usá-la |

### 5.3 `toolkit-create-command` sai
Ela ensina, classe por classe, a criar comando sobre a arquitetura antiga, que deixa de ser referência nesta task. Também depende de `sdd-create-use-case`. Nenhuma outra skill ou guideline a cita.

Se a `00_04` precisar de uma skill assim, ela nasce da arquitetura nova. O texto antigo continua no Git: `git show f361347:.agents/skills/toolkit-create-command/SKILL.md`.

### 5.4 Pastas das specs
A refatoração precisa vir antes do `init`, então ocupa o número `00_04`:

```bash
cd specs/00_proj_bootstrap
mv 00_05_autodocumentacao_readme_dominio 00_06_autodocumentacao_readme_dominio
mv 00_04_init_projeto 00_05_init_projeto
sed -i 's/00_05_autodocumentacao_readme_dominio/00_06_autodocumentacao_readme_dominio/g' 00_06_*/*.md
sed -i 's/00_04_init_projeto/00_05_init_projeto/g' 00_05_*/*.md
mkdir 00_04_refatoracao_application
mv 00_03_correcao_fluxo_sdd/tasks/00_03_04_arquitetura_alvo/rascunhos/IDEACAO.md 00_04_refatoracao_application/
```

As duas continuam em `needs_review`: o planning delas ainda precisa conciliar o texto com o padrão atual.

A `SPEC.md` do `init` ainda manda distribuir 12 skills, incluindo `sdd-create-use-case` (linhas 16 e 367), e cita `toolkit-create-command`. Fica para o planning dela.

### 5.5 Fica para a `00_04`
Quem converte `ApplicationError` e o que o envelope traz na exceção inesperada são desenho de código. As duas perguntas estão em "A decidir", na ideação.

## 6. Critérios Objetivos de Conclusão

1. `project/architecture.md` é o rascunho aprovado, com o aviso de versão mínima e até 250 palavras.
2. O comando abaixo não encontra nada:
   ```bash
   grep -rnE "CliRunnerFactory|CliRouterFactory|SharedContextFactory|ExecutionResultFactory|ResultProtocol|sdd-create-use-case|toolkit-create-command|allowed_wiring_files" AGENTS.md guidelines .agents/skills/*/SKILL.md
   ```
3. As pastas `toolkit-create-command` e `sdd-create-use-case` não existem mais. As pastas `00_04` a `00_06` têm os nomes da seção 4, e as duas renumeradas não citam o próprio número antigo.
4. A pasta `rascunhos/` não existe mais, e nenhum link relativo em `guidelines/` está quebrado.
5. `git diff --stat -- src tests pyproject.toml` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera documentação.
