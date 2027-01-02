---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files:
  - src/py_sdd_toolkit/application/base/use_case/execution.py
  - guidelines/project/architecture.md
  - tests/application/base/use_case/test_execution.py
  - tests/application/base/use_case/test_use_case.py
---

# Task 06: Ctrl+C na base

## 1. Objetivo
Fechar as duas brechas do rollback (seção 4.7 da [SPEC.md](../../SPEC.md)):
- Ctrl+C entre o fim de um command e o registro dele: hoje o command fica sem `undo`;
- Ctrl+C durante o rollback: hoje ele o interrompe no meio.

Unidade do tipo 6: a execução da base com o utilitário que só ela usa. Separados, o utilitário não teria o que provar.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/use_case/execution.py:33` e `:44`: `run_command` e `rollback`.
- `src/py_sdd_toolkit/application/base/use_case/base.py:111`: `run()`, que não muda.
- `tests/application/base/use_case/test_use_case.py:768`: interrupção levantada pelo próprio command. Continua valendo.

## 3. Arquivos
```text
src/py_sdd_toolkit/
├── utils/
│   ├── __init__.py                      # [C] vazio, se a pasta ainda não existir
│   └── interrupts.py                    # [C] defer_interrupt()
└── application/base/use_case/
    └── execution.py                     # [A] as duas operações rodam dentro de defer_interrupt()
guidelines/project/architecture.md       # [A] seção 4, "Execução": o Ctrl+C espera o command e o rollback
tests/
├── utils/test_interrupts.py             # [C]
└── application/base/use_case/
    ├── test_execution.py                # [A] testes novos, com sinal real
    └── test_use_case.py                 # [A] teste novo: Ctrl+C durante o rollback de um erro
```
Os dois arquivos de teste alterados estão travados na `00_04`. Só entram testes novos: regrave o hash também lá.

## 4. Snippets

**Adiar o Ctrl+C.** Enquanto o bloco roda, o sinal só é anotado. No fim, o tratamento anterior volta e recebe o que ficou anotado, o que levanta o `KeyboardInterrupt` de sempre. Por isso blocos aninhados funcionam: o de dentro entrega ao de fora. Isso importa para a `00_07`, que roda ações inteiras como commands. Fora da thread principal, o Python não permite trocar o tratamento do sinal, e lá o Ctrl+C também não chega: não há o que adiar.

```python
# src/py_sdd_toolkit/utils/interrupts.py
@contextmanager
def defer_interrupt() -> Iterator[None]:
    """Segura o Ctrl+C até o fim do bloco e só então o entrega."""
    previous = signal.getsignal(signal.SIGINT)
    in_main_thread = threading.current_thread() is threading.main_thread()
    if not in_main_thread or not callable(previous):
        yield
        return
    received: list[FrameType | None] = []
    signal.signal(signal.SIGINT, lambda _signum, frame: received.append(frame))
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, previous)
        if received:
            previous(signal.SIGINT, received[-1])
```

**Uso na execução.** O registro do command fica dentro do bloco, e é isso que fecha a primeira brecha. Se o command falhar sozinho com um Ctrl+C anotado, sobe o `KeyboardInterrupt`, com o erro original em `__context__`. O mesmo vale no rollback: ele termina, e depois o processo encerra sem envelope.

```python
# src/py_sdd_toolkit/application/base/use_case/execution.py
    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut:
        with defer_interrupt():
            output = command.execute(cmd_input)
            self._executed.append(command)
        return output

    def rollback(self) -> None:
        with defer_interrupt():
            while self._executed:
                self._undo(self._executed.pop())
```

Para detalhar: como o teste envia o sinal (`signal.raise_signal(signal.SIGINT)` dentro de um command ou de um `undo`).

## 5. Critérios de conclusão
- [ ] Sinal real durante um command: ele termina, é desfeito com os anteriores, em ordem inversa, e sobe `KeyboardInterrupt`.
- [ ] Sinal real durante o rollback: todos os `undo` rodam, e só depois sobe `KeyboardInterrupt`. Vale também quando o rollback começou por um erro comum.
- [ ] Blocos aninhados entregam o sinal uma vez só, no fim do de fora.
- [ ] Depois do bloco, com ou sem erro, o tratamento anterior do sinal está de volta.
- [ ] Fora da thread principal, o bloco roda sem erro.
- [ ] Os testes que já existiam passam sem mudança.
- [ ] O `architecture.md` diz que um command demorado atrasa o Ctrl+C até terminar.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
Sobra um intervalo de microssegundos entre o erro e o começo do rollback em que um Ctrl+C ainda o impediria. Fechá-lo exigiria controlar o sinal durante toda a execução, e o Ctrl+C deixaria de ser imediato fora dos commands.
