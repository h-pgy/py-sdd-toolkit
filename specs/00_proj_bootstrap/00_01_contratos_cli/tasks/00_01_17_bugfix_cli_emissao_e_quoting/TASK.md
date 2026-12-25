---
approved: true
implemented: true
task_type: bugfix
requires_tests: true
spec_version: 9
depends_on:
  - 00_01_15_skills_use_case_e_comandos
allowed_wiring_files: []
allowed_existing_files:
  - src/py_sdd_toolkit/cli/router/emitters/emitter.py
  - src/py_sdd_toolkit/cli/formatters/next_action.py
fast_track: false
---

# Task 17: Bugfix de Emissão de Erros na CLI Humana e Quoting de Comandos Agente (`B1`, `B4`)

## 1. Objetivo
Corrigir os dois defeitos na camada `cli/` identificados na revisão ([REVIEW.md](../../REVIEW.md)):
- **`B1` (resultados de erro retornados por `BaseUseCase.run()` escritos em `stdout` no modo humano textual):**
  - *Comportamento atual:* quando um caso de uso real retorna `ExecutionResult` com `status` `BLOCKED`, `CORRUPTED` ou `ERROR` (em vez de lançar `ApplicationError`), `HumanModeDispatcher._dispatch_invocation()` repassa o resultado para `CliResultEmitter.emit_result(result, io=io, renderer=binding.render)`, que usa `binding.render` e escreve em `stdout` (`_result_writer`) em vez de `stderr` (`_error_writer`) via `_error_formatter`.
  - *Comportamento esperado:* `CliResultEmitter.emit_result()` verifica `if not result.is_ok:` e roteia qualquer resultado não-`OK` para `self._error_writer(self._error_formatter(result), io=io)`. Assim, no modo humano textual (`sdd <action>` sem `--json`), `BLOCKED`/`CORRUPTED`/`ERROR` vão exclusivamente para `stderr` via `error_formatter` (mantendo `stdout` vazio e ignorando `binding.render`), enquanto `sdd --json` e `sdd_agent` (cujo `error_writer` é `StdoutWriter` e `error_formatter` é `JsonResultFormatter`) continuam emitindo um único envelope JSON ACI válido em `stdout` com `stderr` vazio.
- **`B4` (quoting inseguro em `NextActionFormatter._format_agent_command()`):**
  - *Comportamento atual:* interpola `payload` JSON diretamente entre aspas simples (`f"sdd_agent {next_action.action} --input '{payload}'"`), quebrando o comando de shell ou expondo injeção de comandos quando qualquer valor em `params` contiver apóstrofo `'`.
  - *Comportamento esperado:* utiliza `shlex.quote(payload)` (`f"sdd_agent {next_action.action} --input {shlex.quote(payload)}"`), preservando saída idêntica para payloads sem apóstrofo e garantindo escape POSIX seguro (round-trip fiel via `shlex.split` -> `json.loads`) para qualquer caractere especial.

## 2. Dependências Prévias
- `00_01_15_skills_use_case_e_comandos` (todas as tasks originais da spec implementadas antes do ciclo pós-review).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `src/py_sdd_toolkit/cli/router/emitters/emitter.py:33-49` — `CliResultEmitter.emit_result()` e `emit_error()`.
- `src/py_sdd_toolkit/cli/router/dispatchers/human.py:54-69` — `HumanModeDispatcher._dispatch_invocation()` (ponto de integração com `CliResultEmitter`).
- `src/py_sdd_toolkit/cli/router/factory.py:66-115` — configuração de `human_emitter` (`StderrWriter`), `json_emitter` (`StdoutWriter`) e `agent` emitter (`StdoutWriter`).
- `src/py_sdd_toolkit/cli/formatters/next_action.py:35-40` — `NextActionFormatter._format_agent_command()`.
- `tests/cli/test_router.py` e `tests/cli/test_models_and_formatters.py` — suítes existentes das Tasks 11 e 12 (hashes travados; NÃO alterar).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/cli/
├── formatters/
│   └── next_action.py          # [A] Substitui interpolação '{payload}' por
│                               #     shlex.quote(payload) em _format_agent_command()
└── router/
    └── emitters/
        └── emitter.py          # [A] Roteia resultados com not result.is_ok para
                                #     _error_writer + _error_formatter em emit_result()

tests/cli/
└── test_cli_bugfixes.py        # [C] Novos testes TDD dedicados a B1 e B4
                                #     (preserva intactos os arquivos das Tasks 11 e 12)
```

Os arquivos em `allowed_existing_files` (`emitter.py` e `next_action.py`) pertencem ao escopo direto de `B1` e `B4` aprovados em `REVIEW.md`. Os arquivos de teste das Tasks 11 e 12 permanecem intocados para preservar seus `test_hash`.

## 5. Contratos e Snippets de Referência

### `src/py_sdd_toolkit/cli/router/emitters/emitter.py`
```python
class CliResultEmitter(CliResultEmitterProtocol):
    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int:
        if not result.is_ok:
            self._error_writer(self._error_formatter(result), io=io)
            return resolve_exit_code(result.status)
        formatter = renderer or self._default_formatter
        self._result_writer(formatter(result), io=io)
        return resolve_exit_code(result.status)
```

### `src/py_sdd_toolkit/cli/formatters/next_action.py`
```python
import shlex


class NextActionFormatter:
    def _format_agent_command(self, next_action: NextAction) -> str:
        if not next_action.params:
            return f"sdd_agent {next_action.action}"
        payload = serialize_json(dict(next_action.params), sort_keys=True)
        return f"sdd_agent {next_action.action} --input {shlex.quote(payload)}"
```

## 6. Critérios Objetivos de Conclusão
1. (`B1`) `CliResultEmitter.emit_result()` com `ExecutionResult` em status `BLOCKED`, `CORRUPTED` ou `ERROR` utiliza `error_formatter` e `error_writer` (ignorando `renderer`), retornando `exit_code` `1`, `2` ou `3` respectivamente.
2. (`B1`) No fluxo integrado `CliRouterFactory` / `HumanModeDispatcher` em modo humano textual (`sdd <action>` sem `--json`), um `BaseUseCase` real que retorna `ExecutionResult` `BLOCKED`, `CORRUPTED` ou `ERROR` mantém `stdout` vazio, escreve a saída formatada pelo `HumanResultFormatter` em `stderr` (mesmo havendo `CliHumanCommandBinding` com `render` customizado) e retorna `1`/`2`/`3`.
3. (`B1`) Em `sdd <action> --json` e `sdd_agent <action>`, o mesmo `BaseUseCase` retornando erro emite exatamente um envelope JSON ACI válido de 10 chaves em `stdout` e mantém `stderr` vazio.
4. (`B4`) `NextActionFormatter._format_agent_command()` escapa com `shlex.quote` parâmetros contendo apóstrofo `'` e metacaracteres de shell (ex.: `$(...)`, `;`, `` ` ``), de modo que `shlex.split(formatted.command)` produz exatamente `["sdd_agent", action, "--input", payload]` e `json.loads(payload)` reconstrói os parâmetros originais sem perda nem injeção.
5. (`B4`) Payloads sem caracteres especiais preservam exatamente o formato canônico `sdd_agent <action> --input '{...}'`.
6. Suíte completa (`SDD_TEST_CMD`) 100% verde (5 a 7 novos testes focados em `tests/cli/test_cli_bugfixes.py`), `SDD_CHECK_CMD` limpo e todos os `test_hash` anteriores preservados.
