---
status: draft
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

# Task 04: Arquitetura-Alvo Enxuta e Spec de Refatoração

## 1. Objetivo
Deixar a arquitetura-alvo coerente com o padrão e curta, e abrir a pasta da spec que vai refatorar o código.

**Unidade:** a especialização deste projeto (`guidelines/project/architecture.md` e o que depende dela).

## 2. Dependências Prévias
- `00_03_02_configuracao_e_raiz`: o `AGENTS.md` já sem os nomes antigos.
- `00_03_03_padrao_de_codigo`: `application_layer.md` precisa já ter as regras de C1 e C4 antes de `sdd-create-use-case` sair.

## 3. Código Existente Relacionado
- `guidelines/project/architecture.md:11-55`: inventário de classes e as quatro factories.
- `.agents/skills/toolkit-create-command/SKILL.md:16,44,63,71,90`: pré-requisito e nomes antigos.
- `.agents/skills/sdd-create-use-case/SKILL.md`: skill que sai.

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/project/architecture.md               # [A] rascunho
.agents/skills/
├── toolkit-create-command/SKILL.md              # [A] nomes novos e pré-requisito (5.3)
└── sdd-create-use-case/                         # sai (5.2)
specs/00_proj_bootstrap/
├── 00_04_refatoracao_application/IDEACAO.md     # [C] rascunho, em draft
├── 00_05_init_projeto/                          # [A] era 00_04
└── 00_06_autodocumentacao_readme_dominio/       # [A] era 00_05
```

Os dois rascunhos estão prontos em `rascunhos/`, ao lado deste arquivo. Os links relativos de `architecture.md` só funcionam no destino.

## 5. Contratos e Snippets

### 5.1 `project/architecture.md`: de 1.003 para 458 palavras
- **Fica:** as regras da borda dual, os invariantes de `application/` e a lista de wiring.
- **Entra:** o aviso, no topo, de que o documento descreve o alvo. Hoje quem lê conclui que `application/` já existe.
- **Muda (C2):** as quatro factories viram funções e `ResultProtocol` sai. O padrão proíbe `Factory` e `Protocol` de implementação única, e este documento pedia cinco.
- **Sai:** o inventário de classes, que envelhece e que o código mostra. Os nomes ainda não implementados vão para a ideação da refatoração. Sai também a descrição de `domain/`, `integrations/` e `utils/`, que repetia o padrão universal.

### 5.2 `sdd-create-use-case` sai
Nenhuma etapa a chama, e o conteúdo já tem lugar:

| Conteúdo da skill | Onde está |
|---|---|
| Anatomia e papel de cada arquivo | `application_layer.md`, seção 2 |
| Tradução de exceções | `application_layer.md`, seção 3 |
| Vários fronts sobre o mesmo caso de uso | `application_layer.md`, seção 4 |
| Testes de `use_case.py` e `composer.py` | `testing_standard.md`, seção 3 |
| Gancho para uma skill local de registro | A descrição da própria skill local já diz quando usá-la |

### 5.3 `toolkit-create-command`
Cada bloco mostra o trecho exato que sai (`-`) e o que entra (`+`). Caminhos a partir de `.agents/skills/`.

```diff
@@ toolkit-create-command/SKILL.md:44
- O retorno `ExecutionResult[TOutput]` (`ResultProtocol`) é construído automaticamente via `ExecutionResultFactory` (`application/results/factory.py`).
+ O retorno `ExecutionResult[TOutput]` é construído automaticamente por `ok_result()`, `blocked_result()`, `corrupted_result()` ou `failed_result()` (`application/results/`).

@@ toolkit-create-command/SKILL.md:63
- no fluxo de composição de `SharedContextFactory.create(...)`
+ na função `build_shared_context()`

@@ toolkit-create-command/SKILL.md:70
- - **Composição de roteamento (`cli/router/factory.py` e `cli/runner/factory.py`):**
+ - **Composição de roteamento (`cli/router/` e `cli/runner/`):**

@@ toolkit-create-command/SKILL.md:71
- Plugue os bindings no grafo criado por `CliRouterFactory.create(...)` / `CliRunnerFactory`.
+ Plugue os bindings no grafo criado por `build_cli_router()` e `build_cli_runner()`.

@@ toolkit-create-command/SKILL.md:90
- Despacho via `CliRouter` (`CliRouterFactory.create(...)`) com
+ Despacho via `CliRouter` (`build_cli_router()`) com

@@ toolkit-create-command/SKILL.md:5
- Compõe com
-   sdd-create-use-case para guiar a criação de novos comandos/ações sobre
+ Guia a
+   criação de novos comandos/ações sobre

@@ toolkit-create-command/SKILL.md:16
- - **Pré-requisito obrigatório (`sdd-create-use-case`):** use primeiro `.agents/skills/sdd-create-use-case/SKILL.md` para estruturar o esqueleto universal de `src/py_sdd_toolkit/application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`). Esta skill não repete regras genéricas de DI, fachadas ou fronteiras de camadas; ela aplica a especialização normativa de `guidelines/project/architecture.md`.
+ - **Antes, leia `guidelines/py_sdd_toolkit/architecture_standard/application_layer.md`**, que traz a anatomia de `application/use_cases/<caso_de_uso>/`. Esta skill não repete essas regras: aplica a especialização de `guidelines/project/architecture.md`.

@@ toolkit-create-command/SKILL.md:17
- Consulte `guidelines/project/architecture.md` antes de editar arquivos de *wiring* (`allowed_wiring_files`). Não altere flags YAML (`approved`, `implemented`) fora da etapa SDD correspondente.
+ Consulte `guidelines/project/architecture.md` antes de editar arquivos de *wiring*. Não altere o `status` dos artefatos fora da etapa SDD correspondente.
```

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

### 5.5 Pendente: acertar com a task 03 antes de aprovar
A task 03 mudou a regra C1: o caso de uso só converte a exceção que tem significado no projeto, e a interface captura e padroniza todas. Aqui, quem registra o log e responde com `INTERNAL_ERROR` passa a ser a `cli/`; o caso de uso desfaz os comandos e relança. O formato do resultado é próprio deste projeto. A decidir: se `BaseUseCase` ainda converte `ApplicationError` em `ExecutionResult` ou se isso também vai para a `cli/`. Estes textos ainda seguem a regra antiga:

- [ ] `rascunhos/architecture.md`, seção 3, item "Caso de uso": "Exceção inesperada vira `INTERNAL_ERROR`, com log em `stderr`". A regra passa para a seção 2, da borda.
- [ ] `toolkit-create-command/SKILL.md:49`: a inesperada "será capturada por `UseCaseErrorHandler`". Falta um bloco em 5.3.
- [ ] `rascunhos/IDEACAO.md`: incluir a mudança no código. Hoje `app/base/use_case/base.py:177` captura tudo, e `cli/runner/runner.py:46` já tem a captura da borda. Os testes que esperam `INTERNAL_ERROR` vindo do caso de uso mudam. A decidir: a captura da borda responde com `action="bootstrap"` e sem `context` nem `state`, que hoje saem no envelope.

## 6. Critérios Objetivos de Conclusão

1. `project/architecture.md` tem o aviso de alvo e até 500 palavras.
2. O comando abaixo não encontra nada:
   ```bash
   grep -rnE "CliRunnerFactory|CliRouterFactory|SharedContextFactory|ExecutionResultFactory|ResultProtocol|sdd-create-use-case|allowed_wiring_files" AGENTS.md guidelines .agents/skills/{sdd,toolkit}-*/SKILL.md
   ```
3. As pastas `00_04` a `00_06` têm os nomes da seção 4, e as duas renumeradas não citam o próprio número antigo.
4. A pasta `rascunhos/` não existe mais, e nenhum link relativo em `guidelines/` está quebrado.
5. `git diff --stat -- src tests pyproject.toml` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera documentação.
