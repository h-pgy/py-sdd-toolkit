---
status: approved
requires_ui_mock: false
---

# Ideação: Refatoração de `app/` para `application/`

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_04_refatoracao_application/`
- Âncora: Fundação. É uma refatoração estrutural com um objetivo só: deixar o código no padrão atual.
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
O código foi escrito antes do padrão atual, e `guidelines/project/architecture.md` foi reduzido ao mínimo na `00_03`. O objetivo é, nesta ordem:

1. completar `guidelines/project/architecture.md` e `guidelines/project/testing.md`, a partir do padrão e das skills atuais, como em um projeto novo;
2. levar `src/` e `tests/` até eles, sem mudar o que a CLI faz, fora os defeitos da seção 4.

Precisa terminar antes do `init`, que distribui esse padrão a outros projetos e será o primeiro caso de uso real deste.

## 3. O que a comparação mostrou
Feita em 29/12/2026, no commit `29f1a78`, com o código inteiro contra `architecture_standard/`, `code_conventions/` e `testing_standard.md`.

**Ponto de partida bom.** Os 146 testes passam, `ruff` e `mypy` estão limpos e nenhum teste está travado (não há `tests.sha256`). A direção das dependências já está certa: `app/` não importa `cli/`. Não há global mutável, `import *` nem leitura de variável de ambiente.

**Nenhuma ação existe ainda.** Nada em `src/` registra ação, então todo comando responde "Ação não registrada". O caminho depois disso só roda em teste. Mudar contrato agora não quebra nenhum usuário.

### 3.1 `app/`
- `app/` vira `application/`. `domain/`, `integrations/` e `utils/` nascem quando houver conteúdo.
- `BaseContainer` e `BaseOrchestrator` saem. `BaseComposer` monta as dependências e devolve o `BaseUseCase` pronto. `ActionDescriptor.orchestrator_factory` vira `use_case_factory`.
- **`BaseUseCase` guarda estado entre chamadas** (`app/base/use_case/base.py:82`, `command_executor.py:27`): avisos, retrato do estado e pilha de comandos. Hoje o `BaseOrchestrator` esconde isso, porque cria um caso de uso por execução. Sem ele, o defeito aparece (seção 4, item 1).
- Regras escritas em dois lugares: a montagem do resultado de erro, o valor padrão de `context` e `state`, o `required_states` (no descritor e no caso de uso) e "ação externa exige humano".

### 3.2 `cli/`
É onde há mais sobra. Uma chamada passa por cerca de dez classes, e várias só repassam para a próxima.
- Exceção é capturada em três pontos (`cli/runner/runner.py:46` e os dois dispatchers). O padrão pede um.
- Os dispatchers `human` e `agent` repetem o mesmo roteiro. Só mudam a leitura da entrada e o formato da saída.
- `cli/router/streams/` tem sete arquivos pequenos para ler e escrever em streams que o Python já oferece.
- `--json` é detectado em dois lugares.

### 3.3 O que sai ou muda de forma
Os nomes novos são sugestão.

| Hoje | Destino | Por quê |
|---|---|---|
| `CliRunnerFactory`, `CliRouterFactory`, `SharedContextFactory` | `build_cli_runner()`, `build_cli_router()`, `build_shared_context()` | `Factory` única |
| `ExecutionResultFactory` | Sai. O caso de uso monta só o resultado de sucesso, e a `cli/`, a resposta de erro | `Factory` única |
| `UseCaseLoggerFactory`, `LoggerType` | `logging` direto | `Factory` única, e ela mexe nos handlers globais |
| `ResultProtocol`, `CliRunnerProtocol`, `CliBootstrapErrorHandlerProtocol`, `CliResultEmitterProtocol`, `NextActionValidatorPort`, `SkillValidatorPort` | Usar a classe concreta | `Protocol` com uma implementação, fora de I/O |
| `NullStdin`, `NullOutputStream`, `NoOpOutputWriter` | Saem. Os streams de `CliIO` passam a ser obrigatórios | `Null Object` único ou sem uso |
| `StdoutWriter`, `StderrWriter`, `PassthroughStdinResolver`, `LifoStack` | Escrita direta no stream e `list` | Só embrulham o que o Python já tem |
| `CliRouter`, `AgentStdinResolver`, `HumanArgvParser` | Função, ou absorvidos por quem usa | Classe curta sem dependência |
| `ReversibleCommand`, `app/results/status.py`, `ExecutionResult.has_errors`, `has_error_code` e `violation_rules` | Saem | Sem uso em `src/`, ou só reexportam |
| Fachadas de `app/`, `app/registry/`, `cli/` e `cli/router/` | `__init__.py` vazio | O padrão aceita fachada só na unidade |
| `ports.py` | `protocols.py`, só com o que sobrar | Nome do padrão |

### 3.4 Testes
- 25 dos 26 arquivos importam `py_sdd_toolkit.app` e mudam ao menos o import.
- 51 dos 146 testes verificam contrato que sai ou muda. Outros 11 verificam as fachadas que ficam vazias.
- Dois testes congelam a estrutura antiga e precisam sair: `tests/cli/runner/test_runner.py:363` e `tests/cli/router/test_router.py:571` exigem que todo `__call__` só repasse para um método privado.
- Alguns testes procuram o texto `py_sdd_toolkit.app` para proibir imports (`tests/test_main.py:142`, `tests/app/state/test_base.py:73`, `tests/app/state/test_state_validator_port.py:220`). Se o rename não trocar o texto, continuam verdes sem verificar nada.
- **Falta proteção de ponta a ponta.** Pela `main`, só há teste de comando ausente, ação inexistente e falha na inicialização. Faltam sucesso, bloqueio e exceção inesperada dentro de um caso de uso, `schema`, JSON inválido e entrada por pipe.

### 3.5 Marcadores `# sdd-task:`
São 294, em 73 dos 96 arquivos de `src/`, todos fora do topo. Sem as repetições, ficam 76. Citam 15 tasks da `00_01`, e nenhum caminho existe mais: mudaram a pasta do épico, a da spec e o número da task (`tasks/08_ciclo_de_vida_app` hoje é `tasks/00_01_08_ciclo_de_vida_app`). A troca é direta, uma para uma.

## 4. Defeitos encontrados
Reproduzidos, salvo os marcados como *lido*, que foram vistos só no código.

**Entram na spec,** porque ficam nas partes que serão reescritas:

1. Depois de um sucesso, uma falha na mesma instância desfaz também os comandos da execução anterior.
2. Se um erro sugere uma próxima ação não registrada, o erro original se perde e uma exceção escapa do caso de uso (`error_handler.py:56`).
3. Se a execução termina bem, mas a próxima ação sugerida não está registrada, tudo é desfeito e a resposta culpa o usuário. *Lido.*
4. Ctrl+C no meio da execução não desfaz nada. Importa para o `init`, que cria arquivos.
5. Qualquer exceção que chega ao runner sai com `command="bootstrap"`, mesmo depois de o comando ser conhecido. Um `ApplicationError` na inicialização também perde código e status.
6. `sdd_agent` com stdin fechado ou com bytes inválidos responde erro interno (saída 3), quando o problema é a entrada.
7. Sem binding próprio, `sdd <acao> --x y` descarta os argumentos em silêncio (`cli/parser/human.py:12`). *Lido.*

**Ficam fora,** por serem raros e não dependerem da estrutura. Se incomodarem, viram `sdd-fast-track`: stdout fechado ou disco cheio, terminal sem UTF-8, byte inválido nos argumentos, número gigante no JSON e `Path` ou data dentro de `data` na saída em texto.

## 5. Decisões

**A. Quem transforma erro em resposta: a `cli/`.** *(Confirmada em 29/12/2026.)*
- O caso de uso levanta o erro de forma semântica, como um `ApplicationError`, e não monta resposta de erro.
- Antes de o erro subir, o `BaseUseCase` desfaz os comandos e anexa a ele `context`, `state` e os avisos de rollback.
- A `cli/` captura tudo em um ponto só e monta a resposta.
- A exceção inesperada sobe como está. A resposta traz o comando chamado, e os avisos de rollback vão para o log em `stderr`.

**B. Até onde ir na `cli/`: simplificar de verdade.** *(Confirmada em 29/12/2026.)*
- Os dois modos passam por um roteiro só, com um ponto de captura e sem as peças da seção 3.3.
- **O roteamento entre os modos fica explícito.** Quem lê a classe que executa a chamada vê, nela mesma e logo no começo, quando segue para o modo humano (`sdd`) e quando segue para o modo agente (`sdd_agent`). A escolha não fica escondida em dicionário, factory ou parâmetro genérico.

Esboço, com nomes ilustrativos:

```python
class CliRunner:
    def run(self, argv: Sequence[str]) -> int:
        match self._mode:
            case CliMode.HUMAN:   # sdd
                return self._run_human(argv)
            case CliMode.AGENT:   # sdd_agent
                return self._run_agent(argv)
```

`_run_human` e `_run_agent` dizem só o que é próprio de cada modo: como ler a entrada e como formatar a saída. O roteiro comum (executar a ação, capturar o erro e escrever a resposta) fica em um método que os dois chamam.

**C. O que ainda não tem uso: manter o que tem uso previsto.** *(Confirmada em 29/12/2026.)*
- Ficam os estados de spec e task, o validador de estado, os comandos com rollback, os registros e os 13 códigos de erro que ninguém cita. Servem ao `init`, à máquina de estados e aos gates.
- Sai só o que está na seção 3.3.

## 6. Ordem do trabalho
A divisão em tasks é do breakdown. A ordem proposta é:

1. **Documentos.** Completar `architecture.md` e `testing.md`.
2. **Proteção.** Criar os testes de ponta a ponta que faltam, com uma ação de teste em uma fixture única, antes de mexer no código. O que a seção 4 muda não entra aqui.
3. **Mover.** `app/` para `application/`, com testes, imports, fachadas e marcadores. Sem mudar contrato.
4. **Contratos de `application/`.** `BaseComposer`, `BaseUseCase` sem estado, erros e resultado.
5. **`cli/`.** Roteiro único, com o roteamento entre `sdd` e `sdd_agent` explícito (decisão B).

Mover e renomear é `refactor`. Trocar contrato é `task`, com os testes que saem listados na `TASK.md`.

## 7. Fora de escopo
- Casos de uso novos, inclusive o `init`.
- Reescrever a suíte inteira. Há testes longos, repetidos ou de pouco valor, mas só mudam os que a refatoração tocar.
- Atualizar as specs `00_05` e `00_06`, que ainda citam a estrutura antiga. O planning de cada uma cuida disso.
- Skill para criar comandos. Melhor decidir depois do `init`, com um exemplo real.
- Dependência nova. Nada aqui precisa.

## 8. Riscos
- **Perder comportamento ao simplificar a `cli/`:** por isso a etapa 2 vem antes. O envelope de 10 chaves, os exit codes e a separação entre `stdout` e `stderr` não mudam.
- **Spec grande:** as etapas 3, 4 e 5 terminam cada uma com a suíte verde, e dá para parar entre elas.

## 9. Referência
O alvo antigo não é contrato, mas os invariantes dele ajudam a completar o `architecture.md`: `git show d7efe6f:guidelines/project/architecture.md`.
