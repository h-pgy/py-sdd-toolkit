---
status: draft
requires_ui_mock: false
---

# Ideação: Esqueleto de Código do Projeto (`sdd scaffold-project`)

Criada em 01/01/2027, na divisão da antiga `00_05_init_projeto`. O conteúdo vem da ideação revista em 31/12/2026.

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_06_scaffold_projeto/`
- Âncora: **Vertical**, com um caso de uso, `application/use_cases/scaffold_project/`, e os módulos que só ele usa.
- Interface visual (`requires_ui_mock`): `false`
- A ação roda sozinha, sem o `configure-project` ter sido usado, em qualquer projeto Python dentro de um repositório Git. O código dela depende da `00_05` pronta, porque reutiliza a conferência da pasta alvo (3.5).

## 2. Problema e Objetivo
Criar com um comando as pastas e os arquivos base da arquitetura padrão, para o projeto começar na estrutura que o fluxo SDD espera, sem estragar o que já existe.

## 3. O que Entra

### 3.1 Esqueleto
- Cria, sem sobrescrever nada:
  - `src/<pacote>/application/`, com `context.py` (`SharedContext`), `base.py` (`BaseComposer` e `BaseUseCase`) e `use_cases/`;
  - `src/<pacote>/domain/`, `integrations/` e `utils/`;
  - `tests/`, espelhando essas pastas.
- `context.py` e `base.py` são versões mínimas do padrão universal, não cópias da base deste repositório.
- Não cria `main.py` nem `<interface>/`, porque dependem do tipo de projeto.

### 3.2 Nome do pacote
- Vem do `pyproject.toml` ou da pasta única em `src/`. `--package <nome>` informa o nome.
- Sem um nome único, a ação bloqueia antes de escrever, lista os candidatos e sugere `--package`. Não adivinha nem pergunta no terminal.

### 3.3 Repetição e rollback
- Rodar de novo só cria o que falta. Com tudo no lugar, termina com sucesso e não muda nada.
- Se algo falhar no meio, inclusive com Ctrl+C, o que esta execução criou é removido.

### 3.4 Conferência do esqueleto
- Utilitário somente leitura em `domain/`, que diz quais pastas e arquivos do esqueleto existem e quais faltam. A ação o usa antes de escrever, e a `00_07` o usa no comando de conferência.
- Confere só a existência, não o conteúdo: depois de criados, esses arquivos são da pessoa.

### 3.5 CLI
- `sdd scaffold-project [--package <nome>] [--path <diretorio>] [--json]` e `sdd_agent scaffold-project [--input <json>]`.
- `--path` segue as mesmas regras da `00_05` (`SPEC.md`, seção 4.1), com os mesmos códigos e mensagens:
  - se só a última pasta do caminho não existe, ela é criada; se falta também a de cima, bloqueia;
  - a pasta pessoal (`~`) e caminho que não é pasta bloqueiam;
  - o alvo precisa estar em um repositório Git, e a ação nunca roda `git init`.
- A conferência é a mesma operação da `00_05` (`domain/project_setup/check_target/`), sem uma segunda cópia das regras.
- A resposta separa o que foi criado e o que foi pulado.

## 4. Fora de Escopo
- Skills, guidelines, `AGENTS.md` e configuração: `00_05_configuracao_projeto`.
- Comando único que executa as duas ações: `00_07_init_projeto`.
- Criar ou alterar o `pyproject.toml`.

## 5. Restrições e Riscos
- **Esqueleto divergir do padrão:** os nomes vêm de `guidelines/py_sdd_toolkit/architecture_standard/`. Se o padrão mudar, o esqueleto muda junto.
- **Dependências:** nenhuma nova. O `pyproject.toml` é lido com `tomllib`, da stdlib.
