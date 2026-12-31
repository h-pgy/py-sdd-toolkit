---
status: approved
spec_version: 6
base_commit: "29f1a78346294075dd783b58be008a71489549cf9cbb9bc479b7238c23245b6c"
---

# Especificação Macro: Refatoração de `app/` para `application/`

## 1. Objetivo e Escopo

### Problema
O código foi escrito antes do padrão atual, e os documentos do projeto foram reduzidos ao mínimo na `00_03`. O `init`, que vem depois, distribui esse padrão e será o primeiro caso de uso real: precisa encontrar os dois prontos.

### O que entra
- `guidelines/project/architecture.md` e `testing.md` completos, como em um projeto novo.
- Testes de ponta a ponta do que a CLI já faz, antes de mexer no código.
- `app/` vira `application/`, com testes, imports e marcadores `# sdd-task:`.
- `BaseComposer` no lugar de `BaseContainer` e `BaseOrchestrator`, e `BaseUseCase` sem estado entre chamadas.
- `cli/` com um roteiro só e o caminho de `sdd` e de `sdd_agent` explícito.
- Correção dos sete defeitos da `IDEACAO.md`, seção 4.
- Recusa de chave desconhecida na entrada de uma ação.

### O que fica fora
- Casos de uso novos, inclusive o `init`, e `domain/`, `integrations/` e `utils/`, que nascem com conteúdo.
- Reescrever teste que a refatoração não toca.
- Atualizar as specs `00_05` e `00_06`: o planning de cada uma cuida disso.
- Os defeitos raros listados no fim da seção 4 da `IDEACAO.md`.
- Dependência nova.

---

## 2. Código Existente Relacionado

Levantamento em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Pontos de partida, em `src/py_sdd_toolkit/`:
- `app/base/use_case/base.py:35`: `BaseUseCase`, com o ciclo de vida e o estado guardado na instância.
- `app/base/use_case/error_handler.py:18`, `cli/router/emitters/error_mapper.py:13` e `cli/runner/error_handler.py:25`: os três lugares que montam resposta de erro.
- `cli/router/dispatchers/human.py:19` e `agent.py:22`: os dois roteiros que viram um.
- `app/bootstrap.py:11` e `cli/runner/factory.py:27`: a montagem que o `init` vai usar.

---

## 3. Arquitetura e Componentes

**Âncora:** Fundação. É uma refatoração estrutural com um objetivo só: deixar o código no padrão atual.

### `application/`
| Componente | Responsabilidade |
|---|---|
| `context.py`, `bootstrap.py` | Configuração e recursos compartilhados; `build_shared_context()` os monta e registra as ações |
| `base/` | `BaseComposer` monta o caso de uso; `BaseUseCase` executa; `UseCaseExecution` guarda o que é de uma execução só |
| `commands/` | Passo atômico com `execute()` e `undo()` |
| `error_handling/` | Hierarquia de `ApplicationError` e catálogo de códigos |
| `results/` | `ExecutionResult`, `NextAction` e `WarningItem` |
| `state/` | Estados, contexto do fluxo e contrato de validação em duas fases |
| `registry/actions/`, `registry/skills/` | Catálogos de ações e de skills |

### `cli/`
| Componente | Responsabilidade |
|---|---|
| `runner/` | `CliRunner` escolhe o modo e conduz o roteiro único, com um ponto de captura; `build_cli_runner()` o monta |
| `parser/` | Lê `argv` e `stdin` de cada modo; bindings por ação |
| `formatters/` | Texto, envelope JSON e conversão de exceção em resposta |
| `utils/`, `models.py` | Exit codes, flags, JSON e `CliMode` |

`cli/router/` sai: o roteiro fica no `CliRunner` e a leitura da entrada, em `parser/`.

O roteiro, com o caminho de cada modo à vista:

```text
main() -> CliRunner.run(argv)
            ├─ sdd        -> _run_human: lê argv        ; responde em texto ou --json
            └─ sdd_agent  -> _run_agent: lê argv e stdin; responde em JSON
                    └─ passo comum: executar a ação -> capturar o erro -> escrever a resposta
```

O que sai do código é a tabela 3.3 da `IDEACAO.md`, mais uma consequência dela: `LoggerPort`, que só servia ao logger próprio. `ActionDescriptor.required_states` deixa de ser um campo preenchido à parte e passa a ler o do caso de uso. O que ainda não tem uso, mas tem uso previsto, fica (decisão C).

### Documentos
- `architecture.md`: contratos da seção 4, invariantes de cada parte de `application/` e `cli/`, e os arquivos de wiring (os que uma ação nova altera). A seção "Ainda sem definição" sai.
- `testing.md`: sandboxes, contratos da CLI, contratos de `application/` e a fixture única da ação de teste. A seção "Ainda sem definição" sai.
- Os dois descrevem o alvo desde a primeira task. Um aviso no topo do `architecture.md` diz que `src/` ainda está em transição e sai na última.

---

## 4. Contratos

### 4.1 O que não muda na CLI
- Comandos: `sdd <acao> [args] [--json]`, `sdd_agent <acao> [--input <json>]`, `sdd_agent schema <acao>` e `sdd_agent <acao> --schema`.
- Envelope de 10 chaves, `schema_version` `1.0` e exit codes `0` a `3`.
- Saída: em JSON, tudo em `stdout`; em texto, sucesso em `stdout` e erro em `stderr`.
- Entrada do `sdd_agent`: `--input`, depois pipe, depois `{}`.

### 4.2 O que muda na CLI
| Situação | Hoje | Depois |
|---|---|---|
| Próxima ação ou skill não registrada, no sucesso | Desfaz tudo e responde `blocked` | Continua `ok`, com `next_action` vazio e o aviso `NEXT_ACTION_UNREGISTERED` |
| O mesmo, sugerido por um erro | O erro original se perde | O erro original, com `next_action` vazio e o mesmo aviso |
| Falha depois de um sucesso na mesma instância | Desfaz também a execução anterior | Desfaz só a própria |
| Ctrl+C durante a execução | Não desfaz nada | Desfaz os comandos já concluídos e encerra como hoje, sem envelope |
| Exceção inesperada fora do caso de uso, com comando conhecido | `command` é `bootstrap` | `command` é o comando chamado |
| Exceção inesperada dentro do caso de uso | Traz `context`, `state` e avisos | `context` e `state` no valor padrão; avisos de rollback só no log |
| `ApplicationError` na inicialização | Vira `INTERNAL_ERROR` | Mantém código e status |
| `stdin` fechado no `sdd_agent`, sem `--input` | `INTERNAL_ERROR`, saída `3` | Vale como sem entrada: a ação recebe `{}` |
| `stdin` com bytes inválidos ou com falha na leitura, no `sdd_agent` | `INTERNAL_ERROR`, saída `3` | `INVALID_ARGUMENT`, saída `1` |
| `sdd <acao> --x y` em ação sem binding próprio | Descarta os argumentos | `INVALID_ARGUMENT`, saída `1` |
| Chave que a entrada da ação não tem | É ignorada, e a ação roda | `INVALID_ARGUMENT`, saída `1`, com cada chave em `error.violations` |

A recusa de chave desconhecida:
- vale para toda ação, sem que ela precise declarar nada, e também para objetos dentro da entrada;
- pega a chave digitada errada e o envelope de uma ação passado por pipe direto para outra, que hoje roda com os valores padrão;
- não muda a resposta de `schema`.

O campo `command` de uma resposta de erro:

| Quando falha | `command` |
|---|---|
| Na montagem do contexto | `bootstrap` |
| Sem comando válido em `argv` | `cli` no `sdd`, `agent` no `sdd_agent` (como hoje) |
| Daí em diante | O comando chamado |

O traceback vai para `stderr` só em exceção inesperada. `ApplicationError` já traz código e mensagem.

### 4.3 Caso de uso e composição

```python
class BaseComposer(ABC, Generic[TInput, TOutput]):
    use_case: ClassVar[type[BaseUseCase[Any, Any]]]   # a classe que build() devolve

    def __init__(self, context: SharedContext) -> None: ...
    @abstractmethod
    def build(self) -> BaseUseCase[TInput, TOutput]: ...


class BaseUseCase(ABC, Generic[TInput, TOutput]):
    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None,   # nenhum tem padrão: esquecer é erro
        action_registry: ActionRegistry | None,
        skill_registry: SkillRegistry | None,
        initial_state: AbstractState | None,
    ) -> None: ...

    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]: ...   # só devolve sucesso; erro sobe

    @property
    @abstractmethod
    def action(self) -> str: ...
    @abstractmethod
    def _execute(self, input_dto: TInput, execution: UseCaseExecution) -> TOutput: ...

    # ganchos opcionais, como hoje
    def _resolve_context(self, input_dto: TInput) -> WorkflowContext: ...
    def _build_next_action(self, output: TOutput) -> NextAction | None: ...


class UseCaseExecution:   # nasce em cada run() e morre com ele
    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut: ...
    def add_warning(self, warning: WarningItem) -> None: ...
```

- Os quatro parâmetros de `BaseUseCase.__init__` são obrigatórios. Quem não tem um deles passa `None` de propósito, e `initial_state=None` vale `NeutralState()`; quem esquece é acusado pelo `mypy` e recebe `TypeError` na montagem.
- `execution` substitui `self._run_command` e `self._warnings`. É ela que deixa o caso de uso sem estado, e `add_warning()` é o jeito de avisar algo no sucesso, que o `init` vai usar.
- `BaseUseCase.__call__` continua como atalho de `run()`. `BaseUseCase.rollback()` sai: fora de uma execução, não há o que desfazer.
- Um comando só pode ser desfeito depois que termina. O que falha no meio limpa o próprio rastro antes de levantar o erro.
- O comando guarda o que precisa para se desfazer, então nasce dentro de `_execute` e nunca fica no caso de uso.

### 4.4 Erros
O caso de uso levanta o erro e não monta resposta. Antes de deixá-lo subir, `run()` desfaz os comandos e, se for `ApplicationError`, preenche nele:

```python
class ApplicationError(Exception):
    # code, message, status, violations, log_path e next_action: como hoje
    context: WorkflowContext | None = None
    state: StateSnapshot | None = None
    warnings: tuple[WarningItem, ...] = ()   # os da execução e os do rollback
```

- Outra exceção sobe como está. Os avisos de rollback dela vão para o log.
- A `cli/` captura em um ponto só e monta a resposta. Campo vazio vira o valor padrão do envelope.
- `application/` escreve log com `logging.getLogger(__name__)` e não configura handler. O destino é `stderr`.

### 4.5 Registrar uma ação
Uma ação nova altera no máximo dois arquivos que já existem:

```python
# application/bootstrap.py -> build_shared_context()
action_registry.register(
    ActionDescriptor[InitInput](   # o tipo explícito liga a checagem do mypy
        action="init",
        description="...",
        input_model=InitInput,
        composer=InitComposer,   # a classe, não o objeto
    )
)

# cli/runner/ -> build_cli_runner(), só se a ação recebe argumentos no sdd
def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = ...,   # padrão: os do projeto
    agent_bindings: Mapping[str, CliAgentCommandBinding] = ...,
) -> CliRunner: ...
```

O descritor sabe executar a ação e dizer em que estados ela roda:

```python
@dataclass(frozen=True)
class ActionDescriptor(Generic[TInput]):   # TInput é um BaseModel
    action: str
    description: str
    input_model: type[TInput]
    composer: type[BaseComposer[TInput, Any]]

    @property
    def required_states(self) -> tuple[type[AbstractState], ...]: ...   # os de composer.use_case
    def run(self, context: SharedContext, input_dto: TInput) -> ExecutionResult[Any]: ...
```

- Quem executa chama só `descriptor.run(context, input_dto)`. A montagem pelo composer fica dentro do descritor.
- Com o tipo explícito no registro, `ActionDescriptor[InitInput](...)`, o `mypy` recusa a ação cujo `input_model` ou composer não é de `InitInput`. Sem ele, dentro do `register(...)`, o erro passa. O registro guarda ações de entradas diferentes, então devolve `ActionDescriptor[BaseModel]`: dali em diante, quem garante o DTO certo é a validação da entrada.
- `required_states` do descritor só informa. Quem bloqueia é `BaseUseCase.run()`.
- Toda ação passa por um composer, cujo `__init__` recebe só o `SharedContext`.
- `main.py` não muda por causa de uma ação.

---

## 5. Restrições Não Funcionais
- `application/` não importa `cli/`, e `cli/` não importa `domain/` nem `integrations/`.
- `ruff` e `mypy --strict` limpos, sem dependência nova.
- A suíte termina verde em cada etapa: documentos, proteção, mover, contratos de `application/` e `cli/`. Dá para parar entre elas.
- Os testes de proteção valem do começo ao fim. Só a fixture da ação de teste acompanha os contratos; as asserções não mudam.

---

## 6. Critérios de Aceite
- [ ] 1. `architecture.md` e `testing.md` cobrem o que a seção 3 pede, estendem o padrão sem contradizê-lo e não têm mais aviso de versão mínima, de transição nem "Ainda sem definição".
- [ ] 2. Testes pela `main` e pela `main_agent` cobrem sucesso, bloqueio, estado corrompido, exceção inesperada no caso de uso, `schema` nas duas formas, JSON inválido e entrada por pipe, com uma ação de teste em fixture única. Eles entram antes de qualquer mudança em `src/`.
- [ ] 3. `src/py_sdd_toolkit/app/` e `tests/app/` não existem, e nada em `src/` ou `tests/` cita `py_sdd_toolkit.app` como pacote, nem em texto. `tests/` espelha `src/`.
- [ ] 4. Nenhum nome que sai (tabela 3.3 da `IDEACAO.md`, `BaseContainer`, `BaseOrchestrator`, `UseCaseErrorHandler` e `LoggerPort`) existe em `src/`.
- [ ] 5. A mesma instância de um caso de uso, chamada duas vezes, não leva comando, aviso nem estado de uma execução para a outra.
- [ ] 6. Falha no caso de uso desfaz os comandos em ordem inversa e sobe o `ApplicationError` com `context`, `state` e avisos. Exceção inesperada sobe a mesma, com os avisos de rollback no log.
- [ ] 7. Ctrl+C durante a execução desfaz os comandos concluídos e continua subindo.
- [ ] 8. Próxima ação ou skill não registrada não muda o status nem apaga o erro original, e gera o aviso `NEXT_ACTION_UNREGISTERED`.
- [ ] 9. Aviso criado com `add_warning()` aparece em `warnings` no sucesso e no `ApplicationError`.
- [ ] 10. O campo `command` segue a tabela da seção 4.2, e `ApplicationError` na inicialização mantém código e status.
- [ ] 11. `sdd_agent` com bytes inválidos em `stdin`, e `sdd` com argumentos em ação sem binding, respondem `INVALID_ARGUMENT` com saída `1`. `sdd_agent` com `stdin` fechado e sem `--input` executa a ação com `{}`.
- [ ] 12. Em `cli/`, um `try/except` só transforma exceção em resposta, e a escolha entre `sdd` e `sdd_agent` está no começo do `CliRunner`.
- [ ] 13. Só a unidade tem fachada: os `__init__.py` de `application/`, `application/registry/` e `cli/` estão vazios.
- [ ] 14. Todo `# sdd-task:` de `src/` está no topo do arquivo, sem repetição e com caminho que existe.
- [ ] 15. `ActionDescriptor.run()` monta e executa a ação com o contexto recebido, e `ActionDescriptor.required_states` devolve os do caso de uso, sem montá-lo. Com `ActionDescriptor[<Input>](...)`, o `mypy` acusa `input_model` ou composer de outra entrada.
- [ ] 16. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `pyproject.toml` e `uv.lock` não ganham dependência.
- [ ] 17. Chave desconhecida na entrada, no primeiro nível ou em objeto interno, responde `INVALID_ARGUMENT` com saída `1` e o nome da chave em `error.violations`, e a ação não roda.
- [ ] 18. Montar um `BaseUseCase` sem `state_validator`, `action_registry`, `skill_registry` ou `initial_state` levanta `TypeError`, e o `mypy` acusa a falta. Passar `None` continua valendo.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
| Task | Entrega | Tipo | Spec Version | Depende de | Status |
|---|---|---|---|---|---|
| [00_04_01_documentos_do_projeto](tasks/00_04_01_documentos_do_projeto/TASK.md) | `architecture.md` e `testing.md` completos, com aviso de transição | `chore` | `1` | `-` | `done` |
| [00_04_02_testes_ponta_a_ponta](tasks/00_04_02_testes_ponta_a_ponta/TASK.md) | Proteção pela `main` e pela `main_agent`, com ação de teste em fixture única | `task` | `1` | `00_04_01_documentos_do_projeto` | `done` |
| [00_04_03_mover_para_application](tasks/00_04_03_mover_para_application/TASK.md) | `app/` vira `application/`, com testes, imports e marcadores | `refactor` | `1` | `00_04_02_testes_ponta_a_ponta` | `done` |
| [00_04_04_resposta_de_erro_unica](tasks/00_04_04_resposta_de_erro_unica/TASK.md) | Uma só conversão de exceção em resposta, com o `command` certo | `task` | `1` | `00_04_03_mover_para_application` | `done` |
| [00_04_05_proxima_acao_tolerante](tasks/00_04_05_proxima_acao_tolerante/TASK.md) | Próxima ação não registrada vira aviso e não derruba a execução | `task` | `1` | `00_04_03_mover_para_application` | `done` |
| [00_04_06_execucao_sem_estado](tasks/00_04_06_execucao_sem_estado/TASK.md) | `UseCaseExecution`, `add_warning()` e rollback também no Ctrl+C | `task` | `1` | `00_04_05_proxima_acao_tolerante` | `done` |
| [00_04_07_erro_sobe_do_caso_de_uso](tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md) | `run()` só devolve sucesso e o erro sobe com contexto, estado e avisos | `task` | `1` | `00_04_04_resposta_de_erro_unica`, `00_04_06_execucao_sem_estado` | `done` |
| [00_04_08_composer_e_registro](tasks/00_04_08_composer_e_registro/TASK.md) | `BaseComposer`, `ActionDescriptor` que executa a ação, `build_shared_context()` e fachadas vazias | `task` | `3` | `00_04_07_erro_sobe_do_caso_de_uso` | `done` |
| [00_04_09_leitura_da_entrada](tasks/00_04_09_leitura_da_entrada/TASK.md) | `argv` e `stdin` lidos em `cli/parser/`, com entrada ruim bloqueada | `task` | `5` | `00_04_04_resposta_de_erro_unica` | `done` |
| [00_04_10_roteiro_unico_da_cli](tasks/00_04_10_roteiro_unico_da_cli/TASK.md) | `CliRunner` com roteiro único e `build_cli_runner()`; sai `cli/router/` | `task` | `5` | `00_04_08_composer_e_registro`, `00_04_09_leitura_da_entrada` | `done` |
| [00_04_11_recusa_de_chave_desconhecida](tasks/00_04_11_recusa_de_chave_desconhecida/TASK.md) | Chave desconhecida na entrada responde `INVALID_ARGUMENT`, com o nome da chave | `task` | `4` | `00_04_10_roteiro_unico_da_cli` | `done` |
| [00_04_12_falha_ao_escrever_erro](tasks/00_04_12_falha_ao_escrever_erro/TASK.md) | Resposta de erro que não pode ser escrita vira `INTERNAL_ERROR`, com saída `3` | `bugfix` | `5` | `00_04_10_roteiro_unico_da_cli` | `done` |
| [00_04_13_composer_repassa_contexto](tasks/00_04_13_composer_repassa_contexto/TASK.md) | `BaseUseCase` exige todos os parâmetros do `__init__`, e o `architecture.md` mostra o composer que os passa | `task` | `6` | `00_04_12_falha_ao_escrever_erro` | `approved` |
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-29` | Versão inicial da especificação. |
| `2` | `2026-12-29` | Seções 3, 4.3 e 4.5: o descritor guarda a classe do composer (`composer`), no lugar de `use_case_factory`, e ganha `run()` e `required_states` lido do caso de uso; `BaseComposer` declara `use_case`. Critério 15 novo; o antigo 15 vira 16. |
| `3` | `2026-12-29` | Seção 4.5: `ActionDescriptor` é genérico na entrada (`TInput`), e o registro declara o tipo, `ActionDescriptor[InitInput](...)`, para o `mypy` conferir se `input_model` é a entrada do composer. Critério 15 cobre essa verificação. |
| `4` | `2026-12-30` | Seções 1 e 4.2: chave desconhecida na entrada de uma ação passa a responder `INVALID_ARGUMENT`, em vez de ser ignorada. Critério 17 novo. |
| `5` | `2026-12-30` | Seção 4.2: `stdin` fechado no `sdd_agent` passa a valer como sem entrada (`{}`), em vez de responder `INVALID_ARGUMENT`. Bytes inválidos continuam bloqueados. Critério 11 ajustado. |
| `6` | `2026-12-31` | Seção 4.3: `state_validator`, `action_registry`, `skill_registry` e `initial_state` perdem o valor padrão em `BaseUseCase.__init__`; o tipo ainda aceita `None`. Critério 18 novo. |
<!-- SDD-VERSIONS-END -->
