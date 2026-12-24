---
approved: true
implemented: true
test_files:
  - path: "tests/cli/test_models.py"
    hash: "7dbf8f29ee87fd940584b3bbdeacf74620f3174ad8d917cbc53980e4a4463b3d"
  - path: "tests/cli/utils/test_utils.py"
    hash: "a6e2ac51decd074e191891bf4c7f472a57509044cd5fbfdcf08af82fcb571d66"
  - path: "tests/cli/formatters/test_formatters.py"
    hash: "4a9f30587f993120409a9a85f84781f12c46b19a7cbc2cdb23468dd8d70b29db"
  - path: "tests/cli/parser/test_parser.py"
    hash: "8211ec4e7a4fcd635260913cbed1302770aa3278b30e1a964f0b38209cdbd6ae"
---

# Plano de Testes — Task 11: Modelos (`cli/models.py`), Utilitários (`cli/utils/`), Formatadores (`cli/formatters/`) e Bindings (`cli/parser/`)

- **Baseline da suíte antes da task:** 74 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/cli/test_models_and_formatters.py` *(reorganizado na Task 20: dividido em `tests/cli/test_models.py`, `tests/cli/utils/test_utils.py`, `tests/cli/formatters/test_formatters.py` — consolidando também `B4` da Task 17 — e `tests/cli/parser/test_parser.py`)*
- **Total planejado:** 16 testes unitários/contrato (teto de 10 testes ampliado mediante autorização explícita do usuário em razão da amplitude dos 4 submódulos da task).

---

## Casos de Teste

### 1. `test_cli_mode_and_status_to_exit_code_are_immutable_and_exhaustive`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliMode` define os valores `human` e `agent` e que `STATUS_TO_EXIT_CODE` é um mapeamento imutável (`MappingProxyType`) cobrindo todos os membros de `ResultStatus` (`OK -> 0`, `BLOCKED -> 1`, `CORRUPTED -> 2`, `ERROR -> 3`).
- **Entrada / Estado inicial:** Membros `CliMode.HUMAN`, `CliMode.AGENT`, conjunto completo de `ResultStatus`, inspeção de `STATUS_TO_EXIT_CODE` e tentativa de reatribuição de chave no mapeamento.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `CliMode.HUMAN == "human"` e `CliMode.AGENT == "agent"`; `set(STATUS_TO_EXIT_CODE.keys()) == set(ResultStatus)` com valores `0`, `1`, `2` e `3`; a tentativa de mutação em `STATUS_TO_EXIT_CODE` lança `TypeError`.

### 2. `test_resolve_exit_code_maps_all_result_statuses`
- **Camada:** Unitário
- **O que valida:** Garante que `resolve_exit_code` converte deterministicamente cada membro de `ResultStatus` no seu código de saída CLI correspondente.
- **Entrada / Estado inicial:** Invocação de `resolve_exit_code` para `ResultStatus.OK`, `ResultStatus.BLOCKED`, `ResultStatus.CORRUPTED` e `ResultStatus.ERROR`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Retorna exatamente `0` para `OK`, `1` para `BLOCKED`, `2` para `CORRUPTED` e `3` para `ERROR`.

### 3. `test_params_to_cli_flags_formats_sorted_flags_booleans_and_none`
- **Camada:** Unitário
- **O que valida:** Garante que `params_to_cli_flags` retorna string vazia para mapeamento vazio, ordena chaves alfabeticamente, converte `snake_case` em `--kebab-case`, omite `None`/`False` e emite flag booleana simples para `True`.
- **Entrada / Estado inicial:** Mapeamento vazio e mapeamento fora de ordem contendo chaves em `snake_case` com valores `True`, `False`, `None`, inteiro e string simples.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Para entrada vazia retorna `""`; para o mapeamento composto retorna flags ordenadas alfabeticamente em `--kebab-case`, sem as chaves `None`/`False`, com flag booleana sem argumento para `True` e par `--chave valor` para os demais campos.

### 4. `test_params_to_cli_flags_repeats_sequences_and_quotes_special_values`
- **Camada:** Unitário
- **O que valida:** Garante que `params_to_cli_flags` repete a flag para cada elemento de sequências não-textuais, trata `str`/`bytes` como escalares (sem iterar caractere a caractere) e escapa espaços e aspas com `shlex.quote`.
- **Entrada / Estado inicial:** Mapeamento contendo uma lista de múltiplos itens (incluindo texto com espaço), uma tupla de itens, uma string com espaços e aspas simples e um valor `bytes`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Cada elemento de lista/tupla gera uma repetição `--flag <valor>` escapada; strings e bytes não são desmembrados por caractere; a string resultante é reconstruível sem ambiguidade via `shlex.split`.

### 5. `test_serialize_json_normalizes_pydantic_models_preserves_utf8_and_sorts_keys`
- **Camada:** Unitário
- **O que valida:** Garante que `serialize_json` normaliza instâncias de `BaseModel` via `model_dump(mode="json")`, serializa estruturas Python preservando caracteres UTF-8 acentuados (`ensure_ascii=False`) e respeita `sort_keys`.
- **Entrada / Estado inicial:** Uma instância de subclasse local de `BaseModel` contendo texto UTF-8 acentuado e campo `Path` (ou `StrEnum`), além de um dicionário com chaves fora de ordem contendo acentuação serializado com `sort_keys=False` e `sort_keys=True`.
- **Doubles / Fixtures / Mocks:** Subclasse mínima local de `pydantic.BaseModel`.
- **Resultado esperado:** Para o `BaseModel`, produz JSON válido parseável por `json.loads()` com `Path`/enum convertidos e acentos preservados sem escape unicode; para o dicionário com `sort_keys=True`, a ordem das chaves na string JSON segue ordem alfabética estrita preservando UTF-8.

### 6. `test_next_action_formatter_formats_human_mode_with_and_without_params_and_skill`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `NextActionFormatter` formata ações internas no modo `CliMode.HUMAN` com e sem parâmetros, preserva `actor`, serializa `skill` como `skill.name` ou `None` e retorna `FormattedNextAction` imutável.
- **Entrada / Estado inicial:** Duas instâncias de `NextAction` internas: (a) sem parâmetros e sem skill; (b) com parâmetros fora de ordem e `SkillDescriptor` associado, ambas formatadas com `CliMode.HUMAN`, além de tentativa de mutação em `FormattedNextAction`.
- **Doubles / Fixtures / Mocks:** `SkillDescriptor` real (Task 02) e `NextAction` real (Task 05).
- **Resultado esperado:** Em (a), retorna `command == "sdd <action>"` e `skill is None`; em (b), retorna `command == "sdd <action> <flags>"` com flags ordenadas, `actor == next_action.actor.value` e `skill == descriptor.name`; a tentativa de mutação em `FormattedNextAction` lança `pydantic.ValidationError`.

### 7. `test_next_action_formatter_formats_agent_mode_with_sorted_json_input`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `NextActionFormatter` formata ações internas no modo `CliMode.AGENT` omitindo `--input` quando `params` está vazio e serializando `params` em JSON UTF-8 com chaves ordenadas quando presente.
- **Entrada / Estado inicial:** Duas instâncias de `NextAction` internas: (a) sem parâmetros; (b) com parâmetros fora de ordem incluindo texto acentuado e `SkillDescriptor` associado, ambas formatadas com `CliMode.AGENT`.
- **Doubles / Fixtures / Mocks:** `SkillDescriptor` real (Task 02) e `NextAction` real (Task 05).
- **Resultado esperado:** Em (a), retorna `command == "sdd_agent <action>"`; em (b), retorna `command == "sdd_agent <action> --input '<json ordenado UTF-8>'"` com payload parseável por `json.loads()` e `skill == descriptor.name`.

### 8. `test_next_action_formatter_preserves_literal_command_for_external_actions`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `NextActionFormatter` preserva literalmente `next_action.action` quando `is_external=True`, sem prefixar `sdd` ou `sdd_agent` em nenhum modo.
- **Entrada / Estado inicial:** Instância de `NextAction` com `is_external=True`, `actor=ActionActor.HUMAN`, `action="git commit -m 'feat: cli'"` e `params` preenchido, formatada em `CliMode.HUMAN` e `CliMode.AGENT`.
- **Doubles / Fixtures / Mocks:** `NextAction` real (Task 05).
- **Resultado esperado:** Em ambos os modos (`HUMAN` e `AGENT`), retorna `actor == "human"` e `command == "git commit -m 'feat: cli'"` inalterado.

### 9. `test_json_result_formatter_builds_ten_key_aci_envelope_across_statuses`
- **Camada:** Contrato
- **O que valida:** Garante que `JsonResultFormatter` satisfaz `ResultFormatterProtocol`, constrói `JsonEnvelope` imutável com `SCHEMA_VERSION == "1.0"` e serializa exatamente as 10 chaves fixas de primeiro nível para todos os `ResultStatus` (`ok`, `blocked`, `corrupted`, `error`).
- **Entrada / Estado inicial:** Quatro `ExecutionResult` construídos via `ExecutionResultFactory` (`ok` com `BaseModel` em `data` e `WarningItem`; `blocked` com `ExecutionError` e `ErrorViolation`; `corrupted` com `StateSnapshot` composto por subclasse local de `AbstractSpecState`; `error` com `INTERNAL_ERROR`), formatados via `JsonResultFormatter(mode=CliMode.AGENT)`, mais tentativa de mutação em `JsonEnvelope`.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory`, `WorkflowContext`, `StateSnapshot`, subclasse local de `AbstractSpecState`, `BaseModel` local para `data`, `WarningItem`, `ExecutionError` e `ErrorViolation`.
- **Resultado esperado:** Toda saída é JSON UTF-8 válido parseável por `json.loads()` contendo exatamente o conjunto de 10 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`), com `schema_version == "1.0"`, `exit_code` igual a `0/1/2/3`, `state` serializado para `str`, dados/avisos/erros preservados e `JsonEnvelope` rejeitando mutação com `pydantic.ValidationError`.

### 10. `test_json_result_formatter_adapts_next_action_by_mode_and_handles_none`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `JsonResultFormatter` adapta o campo `next_action` do envelope ao `CliMode` configurado (`HUMAN` vs. `AGENT`) e retorna `None` em `solve_next_action` quando `result.next_action` está ausente.
- **Entrada / Estado inicial:** Um `ExecutionResult` com `NextAction` (com parâmetros e `SkillDescriptor`) e outro sem `next_action`, avaliados por `JsonResultFormatter(mode=CliMode.HUMAN)` e `JsonResultFormatter(mode=CliMode.AGENT)`.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory`, `NextAction` e `SkillDescriptor`.
- **Resultado esperado:** Com `next_action`, o formatter `HUMAN` gera `"sdd ..."` e o formatter `AGENT` gera `"sdd_agent ... --input '...'"` no JSON; sem `next_action`, `solve_next_action()` retorna `None` e o JSON contém `"next_action": null`.

### 11. `test_json_result_formatter_accepts_custom_result_protocol_and_next_action_formatter`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `JsonResultFormatter` opera sobre qualquer implementação estrutural de `ResultProtocol` (sem depender de `ExecutionResult`) e utiliza o `NextActionFormatter` injetado no construtor.
- **Entrada / Estado inicial:** Objeto fake mínimo implementando `ResultProtocol` com `next_action` preenchido, formatado por `JsonResultFormatter(mode=CliMode.AGENT, next_action_formatter=...)` recebendo stub/subclasse local de `NextActionFormatter`.
- **Doubles / Fixtures / Mocks:** Fake local implementando `ResultProtocol` e stub/subclasse local de `NextActionFormatter`.
- **Resultado esperado:** O stub injetado é chamado exatamente com `(result.next_action, CliMode.AGENT)` e o `FormattedNextAction` devolvido aparece no JSON final mantendo o contrato de 10 chaves.

### 12. `test_human_result_formatter_renders_minimal_and_complete_results`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `HumanResultFormatter` satisfaz `ResultFormatterProtocol`, renderiza apenas o cabeçalho quando não há seções extras e formata todas as seções legíveis (`Dados`, `Avisos` com e sem `target`, `Erro` com violações e `Próxima ação` com `skill`) quando presentes.
- **Entrada / Estado inicial:** (a) Resultado mínimo `ok` com `data=None`, sem warnings, sem erro e sem `next_action`; (b) resultado `blocked` completo contendo `data` com texto UTF-8 acentuado, dois `WarningItem` (um com `target` e outro com `target=None`), `ExecutionError` com `ErrorViolation` e `NextAction` com `SkillDescriptor`.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory`, `WarningItem`, `ExecutionError`, `ErrorViolation`, `NextAction` e `SkillDescriptor`.
- **Resultado esperado:** Em (a), retorna exatamente `"[OK] <action>"` sem linhas extras; em (b), produz cabeçalho `"[BLOCKED] <action>"`, `"Dados: ..."` em UTF-8, bloco `"Avisos:"` incluindo `(target)` apenas no item com alvo, `"Erro [<CODE>]: ..."` seguido das violações e `"Próxima ação (<actor>): sdd ... [skill: <nome>]"`.

### 13. `test_human_result_formatter_omits_skill_suffix_when_absent_and_uses_injected_formatter`
- **Camada:** Unitário
- **O que valida:** Garante que `HumanResultFormatter` omite o sufixo `[skill: ...]` quando `FormattedNextAction.skill` é `None` e delega a formatação da próxima ação ao `NextActionFormatter` injetado sempre em `CliMode.HUMAN`.
- **Entrada / Estado inicial:** Resultado `ok` com `NextAction` sem `skill`, formatado por `HumanResultFormatter(next_action_formatter=...)` com stub/subclasse local de `NextActionFormatter`.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory`, `NextAction` e stub/subclasse local de `NextActionFormatter`.
- **Resultado esperado:** O formatter injetado é chamado com `(result.next_action, CliMode.HUMAN)` e a linha final de saída traz `"Próxima ação (<actor>): <comando>"` sem o trecho `[skill: ...]`.

### 14. `test_cli_human_command_binding_defaults_custom_callables_and_immutability`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliHumanCommandBinding` satisfaz `CliCommandBindingProtocol[Sequence[str]]`, é imutável (`frozen=True`), aplica defaults locais isolados (`parse_args` retornando `{}` e `render` via nova instância de `HumanResultFormatter`) e aceita callables customizados.
- **Entrada / Estado inicial:** Duas instâncias padrão de `CliHumanCommandBinding(action="status")`, uma instância com `parse_args` e `render` customizados, um `ExecutionResult` de teste e tentativa de mutação de atributo.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory` e callables fake locais para `parse_args` e `render`.
- **Resultado esperado:** No padrão, `parse_args(["--foo"]) == {}`, `render` é instância de `HumanResultFormatter` produzindo saída textual e as duas instâncias possuem objetos `render` distintos; na instância customizada, ambos os callables injetados são executados; tentativa de mutação lança `dataclasses.FrozenInstanceError`.

### 15. `test_cli_agent_command_binding_defaults_custom_callables_and_immutability`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliAgentCommandBinding` satisfaz `CliCommandBindingProtocol[str]`, é imutável (`frozen=True`), aplica defaults locais isolados (`parse_args` pass-through e `render` via nova instância de `JsonResultFormatter(mode=CliMode.AGENT)`) e aceita callables customizados.
- **Entrada / Estado inicial:** Duas instâncias padrão de `CliAgentCommandBinding(action="status")`, uma instância com `parse_args` e `render` customizados, um `ExecutionResult` (com `NextAction`) e tentativa de mutação de atributo.
- **Doubles / Fixtures / Mocks:** `ExecutionResultFactory`, `NextAction` e callables fake locais para `parse_args` e `render`.
- **Resultado esperado:** No padrão, `parse_args('{"x": 1}') == '{"x": 1}'`, `render` é instância de `JsonResultFormatter` produzindo envelope JSON com `next_action` formatado em modo `AGENT` (`sdd_agent ...`) e as duas instâncias possuem objetos `render` distintos; na instância customizada, ambos os callables injetados são executados; tentativa de mutação lança `dataclasses.FrozenInstanceError`.

### 16. `test_cli_public_facades_export_all_contracts_and_respect_layer_boundaries`
- **Camada:** Contrato / Arquitetura
- **O que valida:** Garante que as fachadas `cli`, `cli.utils`, `cli.formatters` e `cli.parser` reexportam via `__all__` todos os contratos públicos da Task 11 por referência idêntica aos módulos canônicos e que nenhum módulo sob `src/py_sdd_toolkit/cli/` importa `services/`.
- **Entrada / Estado inicial:** Importação dos pacotes `py_sdd_toolkit.cli`, `py_sdd_toolkit.cli.utils`, `py_sdd_toolkit.cli.formatters`, `py_sdd_toolkit.cli.parser` e dos respectivos módulos internos canônicos, mais inspeção estática via `ast` dos imports de todos os arquivos `.py` em `src/py_sdd_toolkit/cli/`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todos os símbolos esperados em `__all__` de cada fachada correspondem por identidade (`is`) às definições dos módulos canônicos e nenhum arquivo `.py` sob `src/py_sdd_toolkit/cli/` importa `py_sdd_toolkit.services`.
