---
spec: specs/00_proj_bootstrap/00_05_configuracao_projeto
updated_at: 2027-01-01
---

# Código Relacionado: Configuração de Projeto (`configure-project`) e Bundle de Resources

Caminhos de código a partir de `src/py_sdd_toolkit/`, salvo quando começam por outra pasta da raiz.

## 1. Resumo da Varredura
- Áreas inspecionadas: `application/`, `cli/`, `tests/`, `.agents/`, `.claude/`, `guidelines/`, `AGENTS.md`, `pyproject.toml`.
- Padrões observados: ação registrada por `ActionDescriptor` com a classe do composer; caso de uso sem estado, com commands desfeitos em ordem inversa; erro sobe como exceção e só o `CliRunner` o converte em resposta.
- Ainda não existem `application/use_cases/`, `domain/`, `integrations/`, `utils/`, `resources/`, `scripts/` nem command concreto. Os dois registros e os bindings estão vazios.

## 2. Código Existente Relacionado

### `application/`
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `application/bootstrap.py:12` | `build_shared_context` | Cria o contexto com registros vazios | Onde a ação e a skill são registradas |
| `application/context.py:15` | `AppConfig` | `project_root` (pasta atual) e `debug` | Pasta alvo quando `--path` não vem |
| `application/base/composer.py:14` | `BaseComposer` | Recebe `SharedContext` e devolve o caso de uso em `build()` | Base do composer da ação |
| `application/base/use_case/base.py:31` | `BaseUseCase` | Conduz a execução; quatro parâmetros obrigatórios no `__init__` | Base do caso de uso |
| `application/base/use_case/base.py:111` | `BaseUseCase.run` | Em falha ou Ctrl+C, chama `rollback()` e deixa o erro subir | Ponto da brecha de Ctrl+C durante o rollback |
| `application/base/use_case/execution.py:33` | `UseCaseExecution.run_command` | Executa o command e só depois o registra | Ponto da brecha entre o fim do command e o registro |
| `application/base/use_case/execution.py:44` | `UseCaseExecution.rollback` | Desfaz em ordem inversa; captura só `Exception` | Ctrl+C aqui interrompe o rollback |
| `application/commands/base.py:12` | `BaseCommand` | Contrato de `execute()` e `undo()` | Base dos quatro commands da ação |
| `application/error_handling/codes.py:5` | `ErrorCode` | Catálogo de 16 códigos | Não tem código para conflito de arquivo. `GATE_PRECONDITION_FAILED` existe e ninguém usa ainda; serve para a falta de Git |
| `application/error_handling/exceptions.py:48` | `BlockedActionError` | Bloqueio com `violations` | Leva a lista de conflitos |
| `application/error_handling/models.py:7` | `ErrorViolation` | `rule`, `target` e `detail` | Formato de cada conflito |
| `application/results/models/warning.py:7` | `WarningItem` | `code`, `message` e `target` | Avisos da ação |
| `application/results/models/next_action.py:29` | `NextAction` | Próximo passo; externa exige `actor=human` | Prompt da revisão do `architecture.md` |
| `application/base/use_case/next_action.py:43` | `NextActionValidator._check_skill` | Omite a sugestão se a skill não está registrada | Exige registrar `sdd-architecture-doc-check` |
| `application/registry/actions/models.py:22` | `ActionDescriptor` | Ação, entrada e composer | Registro da ação |
| `application/registry/actions/input_validator.py:47` | `ActionInputValidator._validate_model` | Valida a entrada e recusa chave desconhecida | Já cobre a entrada do `sdd_agent` |
| `application/registry/skills/registry.py:31` | `SkillRegistry.register` | Registra uma skill | Registro da skill nova |

### `cli/`
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `cli/runner/factory.py:15` | `HUMAN_BINDINGS` | Bindings do `sdd`, vazio | Onde entra o binding da ação |
| `cli/parser/models.py:36` | `CliHumanCommandBinding` | `parse_args` e `render` por ação | Leitura de `--path` e resposta em texto |
| `cli/parser/defaults.py:11` | `reject_args` | Recusa argumentos com `INVALID_ARGUMENT` | Modelo de erro para argumento errado |
| `cli/formatters/human.py:13` | `HumanResultFormatter` | Mostra `data` como JSON em uma linha | Ilegível com dezenas de caminhos |
| `cli/formatters/next_action.py:26` | `NextActionFormatter._format_command` | Ação externa sai com o texto como está | Mostra o prompt sem mudança |

### Originais do bundle e configuração
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `.agents/skills/` | 14 skills `sdd-*` e `bootstrap-notes-reference` | Skills usadas neste repositório | Originais; a última não é distribuída |
| `.agents/skills/sdd-workflow/SKILL.md:32` | Gate comum | Manda conferir o estado antes de qualquer etapa | Gate repetido |
| `.agents/skills/sdd-breakdown/SKILL.md` | Seção 5, "Contrato que muda" | Remete à seção 3 do `sdd-planning` | Ciclo entre as duas skills |
| `.agents/skills/sdd-define-state/SKILL.md` | Seção 2 | Procura `SDD_(TEST\|CHECK)_CMD:` em `AGENTS.md` e `CLAUDE.md` | Define como um comando é declarado |
| `guidelines/py_sdd_toolkit/` | 14 documentos | Padrão universal | Originais |
| `AGENTS.md:7` | Marcadores `SDD-CONFIG-START` e `SDD-CONFIG-END` | Envolvem os dois comandos | Dão lugar à seção do SDD; nenhuma skill `sdd-*` os lê |
| `.claude/settings.json:3` | `permissions.deny` | 8 regras de escrita Git | Origem de `git_deny_rules.json` |
| `.agents/hooks.json:2` | `block-git-writes` | Liga o hook do Antigravity | Original |
| `.agents/hooks/block_git_writes.py:9` | `SETTINGS` | Lê as regras de `.claude/settings.json` | Quebra em projeto sem `.claude/` |
| `.agents/hooks/block_git_writes.py:1` | Marcador `# sdd-task:` | Aponta para uma task deste repositório | Seria copiado para o projeto da pessoa |
| `.claude/skills` e `CLAUDE.md` | Symlinks relativos | `../.agents/skills` e `AGENTS.md` | Mesma forma que a ação cria |
| `pyproject.toml:32` | `tool.hatch.build.targets.wheel` | Só `packages` | Configuração do build |
| `pyproject.toml:51` | `tool.mypy` | `strict`, sem exceções | Acusa `hatch_build.py` |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:147` | `run_cli` | Ponta a ponta com a ação `demo`; troca `build_shared_context` |
| `tests/application/test_bootstrap.py:12` | `build_shared_context` | Contextos isolados entre chamadas |
| `tests/application/base/use_case/test_execution.py:54` | Rollback | Ordem inversa; command que falhou não é desfeito |
| `tests/application/base/use_case/test_use_case.py:768` | Interrupção | Ctrl+C levantado por um command desfaz os anteriores |
| `tests/application/error_handling/test_error_handling.py:20` | Catálogo de códigos | Lista exata dos 16 códigos |
| `tests/cli/runner/test_runner.py` | `CliRunner` | Bindings e respostas |

## 4. Pontos de Atenção e Dependências de Impacto
- Todos os testes acima estão travados em `00_04_refatoracao_application/tests.sha256`. Código novo em `ErrorCode` muda `test_error_handling.py:20`.
- `run_cli` usa só a ação `demo`, e `guidelines/project/testing.md`, seção 4, proíbe outra ação de teste. A ação real não passa por essa fixture.
- `BaseUseCase.run` é usado por toda ação futura: mudança no tratamento de Ctrl+C vale para todas.
- Testado em cópia do repositório, com `hatchling` 1.33.0:
  - symlink de pasta some no wheel construído a partir do `sdist`, sem erro;
  - no build direto do wheel ele é seguido e leva junto os 11 arquivos de `bootstrap-notes-reference`;
  - symlink de arquivo entra nos dois casos e, se o hook também o incluir, o build falha por caminho repetido.
- O hook de build funciona fora da raiz, com `path` na configuração: testado em `scripts/hatch_build.py`, com `uv build` e `uv build --wheel`.
- Na mesma cópia, `ruff check .` passou com os symlinks de `resources/`, e o `mypy .` só acusou `hatch_build.py`, por falta do `hatchling`.
