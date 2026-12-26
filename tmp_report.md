# Avaliação crítica do workflow SDD

**O que foi avaliado:** as 12 skills `sdd-*`, as 2 skills internas, os 15 arquivos de `guidelines/` e o `AGENTS.md` (o `CLAUDE.md` é um link para ele).
**Linha de base:** a spec `00_02` e o repositório em 25/12/2026 (commit `459693d`). As demais specs aparecem só como histórico.
**Situação:** em validação. Nada foi aplicado nas skills, nas guidelines nem na configuração.

---

## 1. Resumo executivo

**Veredito.** A base é boa e vale manter: o estado fica em arquivos, cada etapa tem aprovação humana, os testes são travados por hash e a revisão é separada da implementação. A `00_02` melhorou bastante o padrão de código. O que ainda não está pronto é o fluxo em volta dele. Há situações em que ele trava ou fecha uma spec sem revisão, e a primeira aparece justamente na próxima spec que a `00_02` anuncia, a refatoração de `app/` para `application/`. Eu corrigiria isso antes de rodar essa spec e antes de levar as skills para outros projetos.

**São instruções demais?** Depende do recorte:

- **Por arquivo, não.** Toda skill tem menos de 100 linhas e o `AGENTS.md` tem 31. A Anthropic recomenda até 500 e até 200, respectivamente.
- **Por etapa, está no limite.** `sdd-breakdown` e `sdd-implementation` chegam a cerca de 7.400 palavras e 230 a 240 itens de regra por sessão. O orçamento que você mesmo definiu, na nota do padrão `AGENTS.md`, é de 150 a 200 instruções.
- **Para mudança pequena, sim.** Um bugfix de uma linha passa por 3 sessões, 2 aprovações e cerca de 15 mil palavras de instrução.

**Há contradições?** Sim. Encontrei 14 entre os documentos: 7 podem mudar o que o agente faz e 7 são de redação. Quase todas se resolvem em uma ou duas linhas. O review da própria `00_02` terminou com "Nenhum achado", porque o checklist que ele usa é quase todo de código.

**O que eu corrigiria primeiro:**

| # | Problema | Consequência | Correção |
|---|---|---|---|
| 1 | Teste aprovado só pode mudar se tiver bug; falta regra para quando o contrato muda | A refatoração `app/` → `application/` não cabe no fluxo: 25 dos 26 arquivos de teste usam `py_sdd_toolkit.app` | Exceção controlada para mover testes e para aposentar os de contrato substituído |
| 2 | Task criada depois do review fecha sem novo review | Bugfix e fast-track entram sem revisão | Reabrir o `REVIEW.md` quando a spec ganha task nova |
| 3 | `TASK.md` aguardando aprovação não tem rota no orquestrador | Se a sessão cai antes do "Sim", o orquestrador não sabe continuar | Uma regra nova em `sdd-workflow` |
| 4 | Mudança pequena paga a cerimônia inteira | O caminho mais fácil passa a ser sair do fluxo | Fast-track de verdade, em 1 sessão |
| 5 | Os snippets de código da `TASK.md` não têm padrão | Na `00_01`, só 27% das linhas de Python das tasks eram lógica; o resto era import, assinatura e campo | Padrão com a lógica central e comando `detalhar` para pedir mais |

O plano completo está na seção 11, com os textos prontos para colar.

---

## 2. Como avaliei

Li na íntegra as skills, as guidelines, o `AGENTS.md` e a `00_02` (ideação, spec e 7 tasks). Das 20 notas históricas, li o índice e três notas, e fiz busca por termo nas demais. Além da leitura:

- rodei a suíte, o ruff e o mypy, e conferi links e hashes;
- simulei a tabela de estados do `sdd-workflow` para achar combinações sem saída;
- comparei as regras com o que aconteceu no histórico do Git.

**Limite principal:** não rodei as skills em sessões reais. O que digo sobre o comportamento do agente vem das regras escritas e do histórico.

**Severidade:** *alta* trava o fluxo ou deixa código sem revisão; *média* causa decisão errada ou retrabalho; *baixa* é redação ou risco que não encontrei no histórico.

---

## 3. O que está bom e eu manteria

- **Estado em arquivos.** Qualquer sessão retoma de onde parou, sem depender da conversa anterior.
- **Trava de hash nos testes.** Funciona: os 31 hashes registrados batem com o disco.
- **"Nunca chute o runner"** e a parada após 3 tentativas sem avanço. São regras curtas que evitam os erros mais caros.
- **`TESTS.md` sem código.** É rápido de revisar e força a discutir comportamento.
- **`sdd-code-discovery` e `sdd-architecture-check`.** Têm escopo claro, trabalham com ponteiros `arquivo:linha` e usam subagente.
- **Separação entre `guidelines/py_sdd_toolkit/` e `guidelines/project/`.** É o que permite distribuir o padrão sem sobrescrever o projeto.
- **As quatro proibições de `classes.md`.** São concretas e verificáveis, a melhor parte da `00_02`.
- **A migração da `00_02` ficou limpa:** nenhum resíduo dos nomes antigos que ela mandou eliminar e nenhum dos 73 links relativos quebrado.

---

## 4. Volume de instruções

### 4.1 Carga por etapa

Soma do `AGENTS.md`, do orquestrador, da skill da etapa e dos documentos que ela manda ler. O máximo inclui os subguias "sob demanda" que a etapa costuma precisar.

| Etapa | Palavras (mínimo) | Palavras (máximo) | Itens de regra |
|---|---:|---:|---:|
| ideation | 1.990 | 1.990 | 54 |
| planning | 4.619 | 5.734 | 140 a 175 |
| **breakdown** | **5.952** | **7.456** | **196 a 241** |
| tdd | 5.028 | 5.536 | 162 a 177 |
| **implementation** | **4.485** | **7.420** | **140 a 229** |
| review | 4.951 | 4.951 | 161 |
| refactor | 3.880 | 6.315 | 127 a 206 |

"Item de regra" é cada item de lista ou linha de tabela. Contando só as frases com ordem ou proibição explícita, o máximo cai para 153, dentro do seu orçamento. Por isso digo "no limite".

O pico equivale a uns 17 mil tokens (estimativa), que cabem com folga na janela. O custo é de atenção: quanto mais regras simultâneas, menor a aderência a cada uma. Num [teste sintético com 500 instruções](https://arxiv.org/abs/2507.11538), os melhores modelos cumpriram cerca de 68%.

### 4.2 A tendência preocupa mais que o tamanho

Na `00_02`, as guidelines cresceram 35% (5.176 → 6.990 palavras) e as skills, 9% (9.158 → 10.003). A spec aplicou simplicidade ao código, mas o processo ficou maior.

### 4.3 Cortar repetição ajuda pouco

Os trechos das skills que repetem algo já carregado na mesma sessão, ou que são microformatação, somam cerca de 850 palavras, 9% do total. A repetição literal entre documentos também é baixa, no máximo 17%.

O volume vem de duas outras fontes:

- **Ramificações.** A combinação de `task_type` com `requires_tests` é explicada em quatro skills e ocupa quase 600 palavras (seção 8.4).
- **A mesma regra reescrita em vários lugares.** Para corrigir a contradição C1, por exemplo, é preciso editar 4 guias e 2 skills.

---

## 5. Problemas no fluxo

### 5.1 Contrato coberto por teste não pode mudar (alta)

- `sdd-refactor` proíbe criar, editar, remover ou renomear testes, sem exceção (`:22-23`), e proíbe mudar contratos públicos (`:27`).
- `sdd-implementation` só aceita mexer em teste quando o erro está no próprio teste (`:40-41`). Com `requires_tests: false`, nem isso (`:42`).
- `sdd-tdd` exige que todos os testes anteriores continuem passando na fase Red (`:59`).
- Quando o contrato muda, `sdd-breakdown:79-88` versiona a `SPEC.md`, mas não diz o que fazer com os testes do contrato antigo.

Na prática, a suíte só pode crescer. A spec anunciada pela `00_02` (`SPEC.md:33`, `IDEACAO.md:199`) troca `app/` por `application/` e elimina `BaseContainer` e `BaseOrchestrator`. Nenhum `task_type` comporta isso.

**Há precedente.** Na `00_01`, a task 20 precisou reorganizar 10 arquivos de teste. Só passou classificada como `config`, com uma autorização especial escrita no corpo da task.

**Correção:** duas exceções, declaradas na `TASK.md` e aprovadas por você.

1. *Mudança mecânica, em `refactor`:* mover, renomear e trocar imports. A condição é verificável: mesma quantidade de testes coletados, mesmas asserções e hashes regravados.
2. *Contrato substituído, em `task`:* a `TASK.md` lista os testes que deixam de valer e por quê. O `sdd-tdd` os remove ou reescreve na mesma fase Red em que cria os novos.

A CLI planejada tem o mesmo furo: na nota de escopo, a F11 bloqueia `--allow-test-edit` em `refactor`.

### 5.2 Task criada depois do review fecha sem review (alta)

O orquestrador só chama `sdd-review` se o `REVIEW.md` não existe ou está com `approved: false` (`sdd-workflow:44`). Depois do primeiro review ele fica aprovado, e nenhuma skill o reabre quando surgem tasks de pós-review ou fast-track. Quando elas terminam, a spec fecha só com testes e linter verdes (`:45`).

A mesma regra fala em itens `[x]` "pendentes de conversão", mas nada marca um item como convertido.

Na `00_01`, a saída foi fora da regra: no commit de fechamento (`f70e426`), o `REVIEW.md` foi reescrito com "Nenhum achado". O histórico não mostra se houve novo review. Os códigos B1 a B4 e R1 a R7, citados pelas tasks 16 a 20, sumiram do arquivo.

**Correção:** ao criar task numa spec já revisada, `sdd-breakdown` volta o `REVIEW.md` para `approved: false` e a `SPEC.md` para `implemented: false`. O `sdd-review` grava o commit revisado, parte dele na rodada seguinte e acrescenta achados sem apagar os antigos. Isso também resolve a marca de conversão.

### 5.3 `TASK.md` aguardando aprovação não tem rota (alta, correção de uma linha)

A regra 5 do orquestrador (`sdd-workflow:39`) envia a task para `sdd-tdd` sem olhar a aprovação, e `sdd-tdd:18` recusa. Tasks `refactor` e `docs` não aprovadas não casam com regra nenhuma (`sdd-workflow:42-43`). E `sdd-breakdown` não diz como retomar tasks já escritas.

Na simulação, 234 de 993 combinações ficam sem saída, todas por esse motivo. Com a regra proposta na seção 11, sobram zero. Esse estado existiu na própria `00_02` (commit `2bbecf1`: spec aprovada, 7 tasks aguardando).

### 5.4 `base_commit` é regravado e o review perde commits (média)

`sdd-planning:66-67` grava o HEAD atual em `base_commit` toda vez que a `SPEC.md` é aprovada. Uma spec em andamento pode voltar ao planning de duas formas: por `needs_review: true`, ou porque a sessão caiu no meio de um bump de versão (`sdd-breakdown:86-88`). Nos dois casos, o diff do review passa a começar depois das tasks já prontas. Não achei ocorrência no histórico.

**Correção:** gravar `base_commit` só quando estiver vazio.

### 5.5 O review não escala e não cobre documentação (média)

- **Tamanho.** No review da `00_01`, o diff fora de `specs/` tinha 127 arquivos, 9.705 linhas novas e uns 150 mil tokens (estimativa). Uma sessão não lê isso com atenção. A regra de âncora única deve reduzir as próximas specs, mas falta um limite escrito. Sugiro dividir por camada ou grupo de tasks acima de umas 2.000 linhas.
- **Documentação.** O checklist é quase todo de código. O review da `00_02` não apontou nada numa spec que proíbe `Factory` de implementação única (`SPEC.md:166`) e pede duas delas adiante (`:251`, `:253`). Falta um critério para docs e skills: contradição entre documentos, rota para cada estado e exemplos que funcionam.

### 5.6 O marcador `# sdd-task:` estoura o limite do ruff (média, aparece na próxima spec)

Com a numeração nova, a linha do marcador passa de 100 colunas em 18 das 27 tasks, e o projeto usa `line-length = 100`. Quando os marcadores forem migrados, 29 das 105 linhas vão falhar com `E501`, a menos que cada uma leve um `noqa`. A configuração da seção 11 libera só essas linhas; testei, e linhas comuns longas continuam falhando.

### 5.7 O linter não roda antes da trava de hash (baixa)

`sdd-tdd` trava o hash sem rodar `SDD_CHECK_CMD`. Se o linter apontar algo num teste, `sdd-implementation` fica obrigada a corrigir (`:47`) e proibida de tocar (`:40`).

Reexecutei 7 commits de fase Red e não encontrei esse conflito. O ruff passou nos testes em todos. O mypy acusou erros nos testes em 3, sempre por causa de stub incompleto, e eles sumiram com a implementação sem que os testes mudassem. Basta rodar o linter antes do hash e aceitar só o que o stub incompleto explica.

---

## 6. Contradições

### 6.1 Podem mudar o que o agente faz

| # | Um lado | Outro lado | Correção |
|---|---|---|---|
| C1 | A captura e o mapeamento das exceções de `domain/` e `integrations/` ficam centralizados em `BaseUseCase` (`architecture_standard/README.md:21`, `application_layer.md:40`, `exceptions.md:9`, `checklist.md:47`) | Cada `use_case.py` traduz essas exceções (`sdd-create-use-case:48`, `toolkit-create-command:45`) | O caso de uso traduz o que tem significado de negócio; a base converte `ApplicationError` em resultado e captura o inesperado, como `project/architecture.md:51` já descreve |
| C2 | `Factory` e `Protocol` de implementação única são proibidos fora de fronteira de I/O (`classes.md:17`, `checklist.md:58`) | A arquitetura-alvo ainda pede as quatro factories e o `ResultProtocol` do código antigo (`project/architecture.md:11,20,21,35,40`, `toolkit-create-command:44,63,71,90`) | Antes da refatoração, trocar no documento as factories por funções e `ResultProtocol` por `ExecutionResult` |
| C3 | `dtos.py` é obrigatório na fronteira de `domain/` (`dtos_and_models.md:7`, `checklist.md:45`) | Os mesmos guias dizem que todos os arquivos são opcionais (`dtos_and_models.md:3`, `modules_and_layers.md:7`), e a assinatura com DTO só aparece para classe, não para função (`:39-40`) | Opcionais, exceto `dtos.py` em `domain/`; mostrar a função recebendo e devolvendo DTO |
| C4 | `Protocol` só em `domain/` ou com duas implementações (`dtos_and_models.md:5`) | Caso de uso que chama um client direto é testado com fake (`application_layer.md:33`, `testing_standard.md:52`). Sem `Protocol`, o fake só passa no mypy se herdar do client real | Permitir `protocols.py` no caso de uso que consome I/O |
| C5 | Regra de negócio vive em `domain/` (`architecture_standard/README.md:16`) | Regra usada por duas operações não tem lugar: operação não importa operação (`:19`), o grupo só aceita dados (`modules_and_layers.md:33`) e `utils/` não aceita regra de negócio (`:58`) | Criar `domain/<grupo>/shared/<nome>/`, com a mesma anatomia de uma operação e importado só dentro do grupo |
| C6 | `AGENTS.md:31` manda validar contratos nas notas históricas | As notas divergem do padrão atual: 8 chaves no envelope (hoje 10), `SPEC_v<N>.md` (hoje arquivo único), alvo de 5 e máximo de 10 testes (hoje sem meta) e fachada em dois níveis (hoje um). O índice só define precedência entre notas (`bootstrap-notes-reference:21`) | Uma linha: em conflito, valem `guidelines/` e as skills |
| C7 | "Diff" é exclusivo do humano (`AGENTS.md:18`) | Quatro skills mandam rodar `git diff` (`sdd-workflow:12`, `sdd-review:24`, `sdd-refactor:35`, `sdd-architecture-check:26`) | Tirar "diff" da frase |

**C2, C3 e C5 foram revistas com as suas respostas:**

- **C2.** A origem é mesmo o código antigo: os nomes já estavam no documento antes da `00_02`, e a regra contra factory nasceu nela. Só que a refatoração não resolve sozinha, porque vai seguir esse documento (`SPEC.md:78` da `00_02`), que continua pedindo as factories. Tirei o `composer.py` do item: há um por caso de uso, então a regra não o atinge.
- **C3.** Eu sugeria dispensar o DTO em função curta, e estava errado: `functions_and_methods.md:8` só escolhe entre função e classe. Em `domain/`, sempre há DTO. Falta o texto parar de tratar `dtos.py` como opcional ali.
- **C5.** O padrão é `domain/<grupo>/shared/<nome>/`, com texto pronto na seção 11.

### 6.2 De redação

| # | Um lado | Outro lado | Correção |
|---|---|---|---|
| C8 | `sdd-review` só pode escrever `REVIEW.md` (`:20`) | Pode marcar `implemented: true` na `SPEC.md` (`:61`) | Ressalvar o fechamento |
| C9 | Só a unidade tem `__init__.py` com `__all__` (`modules_and_layers.md:23`, `checklist.md:36`) | Subpacote interno também tem (`granularity.md:6`) | Dizer que o subpacote interno faz parte da unidade |
| C10 | Teste em `<grupo>/test_<operacao>.py` (`testing_standard.md:22`) | Teste no diretório espelhado da operação (`:28`) | Escolher um |
| C11 | O gate exige `SDD_TEST_CMD` dentro do bloco `<!-- SDD-CONFIG-START -->` (`sdd-tdd:22`, `sdd-implementation:22`) | O Claude Code [remove comentários HTML](https://code.claude.com/docs/en/memory) do `CLAUDE.md` ao carregá-lo: o agente vê os comandos, mas não o bloco | Checar a variável, ou mandar abrir o arquivo |
| C12 | "Referências Sob Demanda" (`AGENTS.md:21`) | "Consulte obrigatoriamente antes de..." (`:23`) | Dizer qual documento é obrigatório em qual etapa |
| C13 | Arquitetura "recomendada" (`architecture_standard/README.md:3`) | "Deve", "obrigatoriamente" (`:7`) e "`application/` obrigatória" (`sdd-planning:20`) | "Padrão obrigatório" |
| C14 | Definir o que será criado cabe só a breakdown e implementation (`sdd-code-discovery:16`) | `sdd-planning:38-39` define componentes e contratos | Incluir planning |

Sobrou também um resíduo do formato antigo de caminho em `sdd-code-discovery:5` (`specs/<epico>/<spec>/`).

---

## 7. Lacunas

- **"`spec_version` compatível" não tem definição** (`sdd-tdd:18`, `sdd-implementation:19`, `sdd-refactor:16`). A task 07 da `00_02` foi feita em v1 com a spec já em v2. Sugestão: "igual, ou menor se a mudança registrada não afeta a task".
- **Mais de uma spec aberta.** O orquestrador não diz como escolher. Hoje `00_03` e `00_04` estão abertas, e a refatoração, que deveria vir antes, nem tem pasta. Um "continuar" pode levar à spec errada.
- **`project/architecture.md` não avisa que descreve o alvo.** Quem lê conclui que `application/` já existe. A explicação só está na `SPEC.md` da `00_02` (`:77-78`).
- **Critérios de aceite macro nunca são marcados.** São 0 de 12 na `00_02` e 0 de 10 na `00_01`, ambas fechadas. Nenhuma etapa é responsável. O `sdd-review` poderia registrar uma linha de evidência por critério.
- **A auditoria de arquitetura não deixa rastro.** `sdd-architecture-check:33` manda classificar "mentalmente", então "Nenhum achado" não distingue o conferido do que ficou de fora.
- **Bugfix em teste já travado.** `sdd-tdd:60` só fala em arquivo "criado". Se o teste novo entra num arquivo de outra task, o hash antigo deixa de bater e trava o `sdd-refactor`. Na `00_01`, os dois bugfixes criaram arquivos de teste paralelos, que a task 20 teve de juntar depois. Um registro de hash por spec, e não por task, resolveria.
- **Teste que falta, descoberto na implementação.** Nenhuma regra diz o que fazer.
- **`sdd-refactor` não confere `depends_on` nem a aprovação da spec** (`:14-18`), ao contrário das outras etapas.
- **Peças soltas.** A flag `fast_track` é gravada (`sdd-breakdown:47,89`) e ninguém a lê. A `sdd-create-use-case` não é chamada por nenhuma etapa.
- **Git protegido só por texto.** A proibição de commit está no `AGENTS.md` e em 9 skills, mas não há bloqueio no Claude Code. Uma regra em `.claude/settings.json` vale mais que as dez repetições.

---

## 8. Excesso de processo

### 8.1 Snippets da `TASK.md` sem padrão

*Item revisto depois da sua resposta. O código fica na `TASK.md`, porque é lendo o código que você entende a task. O volume da `00_01` foi um pedido seu, e não efeito da regra.*

`sdd-breakdown:66` pede blocos "curtos", mas não diz o que entra, o que fica de fora nem como pedir mais. O histórico da `00_01` ajuda a definir o padrão:

- **Só 27% era lógica.** Das 1.983 linhas de Python nas tasks, 545 eram corpo de função. O resto era import, assinatura, campo e `__init__`.
- **Ler a task é ler o código que vai entrar.** 97% das linhas dos snippets foram para o código final sem mudança.
- **Por isso, erro no snippet também entra.** Os 4 bugs que o review encontrou (B1 a B4) já estavam nos snippets aprovados, todos em caminho de falha ou caso de borda, e nenhum teste os pegou.

**Proposta** (textos na seção 11):

1. Um padrão que mostra a lógica central e diz o que acontece quando ela falha.
2. O comando `detalhar <task> [trecho]` na hora da aprovação, que escreve o código completo na própria `TASK.md`.
3. Testes derivados dos critérios de conclusão, e não do snippet.
4. Aviso no resumo quando a implementação mudar a lógica que você aprovou.

### 8.2 Fast-track que não é rápido

O modo só dispensa a ideação e o planning. Num bugfix, restam breakdown, TDD e implementação em sessões separadas, com aprovação da task e do `TESTS.md`. **Sugestão:** para bugfix, docs ou config que não mudam contrato, uma sessão com `TASK.md` curta, teste falhando, correção e validação. Seria uma aprovação antes do código, e a flag `fast_track` passaria a ter função.

### 8.3 A `SPEC.md` registra estrutura interna

`sdd-planning:38-39` pede componentes, modelos e constantes por camada. Na `00_01`, 6 das 8 revisões de versão (v3 a v8) foram de organização interna, como extrair uma classe ou promover um arquivo a subpacote. Em parte é natural numa spec de fundação, mas cada uma pede nova aprovação. **Sugestão:** só é contrato o que se vê de fora da spec. O resto fica na `TASK.md` e muda sem bump.

### 8.4 Tipos e flags demais

- `docs`, `config` e `deploy` seguem praticamente a mesma regra em todas as etapas. Para o fluxo, são um tipo só.
- `requires_tests` tem valor fixo em `task`, `bugfix` e `refactor`. Nesses três, a flag só serve para criar um estado corrompido.
- `allowed_wiring_files` e `allowed_existing_files` são aprovadas no mesmo momento. Uma lista única com o motivo bastaria.
- `implemented` tem quatro significados: consumido (`IDEACAO.md`, `MOCK.md`), fase Red pronta (`TESTS.md`), feito (`TASK.md`) e fechado (`SPEC.md`). Vale trocar por um `status` antes que a CLI fixe o contrato.

### 8.5 a 8.8: decididos na validação

- **8.5 Uma spec por caso de uso.** Fica como está: é o padrão.
- **8.6 Alerta de ~15 testes.** Fica como está.
- **8.7 Mock.** Entra depois, junto com a revisão das regras de front-end. Pontos para levar em conta nessa hora: `sdd-ideation:35` exige mock para qualquer alteração de tela; `sdd-ui-mock` pede 6 categorias de tokens, 5 camadas, 6 estados e 5 cenários; e `guidelines/` ainda não tem padrão de front-end nem de teste de UI.
- **8.8 Versão reduzida para projeto pequeno.** Retirado: projeto pequeno simplesmente não usa o fluxo.

---

## 9. Avaliação por skill

| Skill | Palavras | Avaliação | Ajuste principal |
|---|---:|---|---|
| `sdd-workflow` | 1.067 | Boa tabela de estados, com rotas faltando | Rota para task não aprovada; perguntar quando houver mais de uma spec aberta |
| `sdd-ideation` | 585 | A mais equilibrada: retoma rascunho e pergunta pouco | Nenhum agora; a exigência de mock (`:35`) entra depois, com o front-end |
| `sdd-ui-mock` | 597 | Pesada para mudança pequena | Entra depois, com o front-end (8.7) |
| `sdd-planning` | 916 | Boa separação entre o quê e como; o passo `:20` junta ordens demais | `base_commit` só se vazio; contrato é o que se vê de fora |
| `sdd-breakdown` | 1.718 | A mais pesada: três modos e versionamento no mesmo arquivo | Separar fast-track e versionamento; padronizar os snippets |
| `sdd-tdd` | 1.003 | Bom gate e bom plano; repete o padrão de testes que manda ler | Cortar `:29-32`; linter antes do hash |
| `sdd-implementation` | 1.104 | Boas condições de parada; muitas ramificações | Simplificar tipos; apontar para `task_isolation.md` em vez de repetir (`:36`) |
| `sdd-review` | 680 | Enxuta e com a postura certa | Limite de diff; critério para docs; evidência por critério de aceite |
| `sdd-refactor` | 499 | Enxuta, mas rígida demais | Exceção para mudança mecânica; conferir `depends_on` |
| `sdd-code-discovery` | 488 | Boa | Corrigir `:5` e `:16` |
| `sdd-architecture-check` | 637 | Boa | Informar o que foi coberto, não só as violações |
| `sdd-create-use-case` | 709 | Útil, mas ninguém a chama | Citar nas etapas ou juntar a `application_layer.md` |

Nas internas, `toolkit-create-command` está coerente com a arquitetura-alvo, mas só serve depois da refatoração. Em `bootstrap-notes-reference` falta a regra de precedência (C6).

---

## 10. Guidelines e `CLAUDE.md`

- **`AGENTS.md` / `CLAUDE.md`:** bom tamanho e bom conteúdo. Ajustar C6, C7 e C12.
- **`architecture_standard/`:** bem dividido. Concentra as contradições C1 a C5, quase todas em torno de `domain/` e da camada `application/`.
- **`code_conventions/`:** a melhor parte. São guias curtos, um por assunto.
- **`testing_standard.md`:** claro. Falta a regra para contrato que muda (5.1).
- **`project/architecture.md`:** denso. Boa parte é inventário de classes que o código já mostra e que vai envelhecer. Eu manteria invariantes, fronteiras e a lista de wiring.
- **`project/testing.md`:** enxuto e específico. Não mexeria.

---

## 11. Plano de ação

### Antes da spec de refatoração

1. Permitir mover testes e aposentar os de contrato substituído (5.1).
2. Reabrir o review quando a spec ganha task nova (5.2).
3. Criar a rota para task não aprovada (5.3).
4. Preservar `base_commit` (5.4).
5. Ajustar o ruff para o marcador (5.6).
6. Resolver C1 a C5, porque é contra esse padrão que o código será refeito. C2, C3 e C5 já têm texto pronto.
7. Criar a pasta da spec de refatoração e avisar que `project/architecture.md` é o alvo (seção 7).

### Antes de empacotar as skills na `00_03`

8. Resolver C6, C7 e as contradições de redação.
9. Criar o fast-track de uma sessão (8.2).
10. Padronizar os snippets da `TASK.md` e criar o comando `detalhar` (8.1).
11. Reduzir tipos e flags (8.4).
12. Bloquear Git no Claude Code e cortar as repetições.

### Na CLI

13. Levar para código os gates, hashes, painel e versionamento. É a redução de texto que mais vale, e já está nos seus planos. Só convém corrigir o contrato de estado antes: do jeito que as notas descrevem, a F10 regrava `base_commit` e a F11 bloqueia a edição de testes em `refactor`.

### Depois, com a revisão das regras de front-end

14. Definir quando o mock é obrigatório e criar o padrão de front-end e de teste de UI (8.7).

### Textos prontos

`sdd-workflow/SKILL.md`, entre as regras 4 e 5:

```text
Existe `TASK.md` com `approved: false` -> despachar para `sdd-breakdown` para reapresentar as tasks existentes e pedir aprovação (sem recriá-las).
```

`sdd-breakdown/SKILL.md`, seções 3 e 4:

```text
Se a spec já tiver `REVIEW.md` com `approved: true`, volte-o para `approved: false` e a `SPEC.md` para `implemented: false` ao criar a task.
```

`sdd-breakdown/SKILL.md:66`, no lugar do texto atual:

```text
- Snippets de Referência (para leitura humana):
  - Contratos: só assinaturas e campos que outra task ou camada usa, sem corpo.
  - Lógica central: corpo completo do que decide o comportamento da task (regra, algoritmo, ordem dos passos, tratamento de falha). Antes de cada bloco, 1 a 3 frases dizendo o que faz, por que assim e o que acontece quando falha. Referência de tamanho: ~40 linhas de lógica por task.
  - Fora: imports, docstrings, `__init__` que só guarda dependências, `__all__`, wiring, mensagens e conversões mecânicas.
  - Feche com `Para detalhar:` e a lista dos trechos com lógica que ficaram de fora.
```

`sdd-breakdown/SKILL.md:93`, na pergunta de aprovação:

```text
Ofereça três respostas: `Sim`, `Não` ou `detalhar <task> [trecho]` (aceite também em chamada direta: `/sdd-breakdown detalhar ...`). Em `detalhar`, escreva na própria `TASK.md` o código completo do trecho pedido, ou de toda a lógica da task se nenhum for indicado, comentando o porquê de cada decisão. Não altere `approved` e pergunte de novo. O detalhamento vale só para aquela task: as demais seguem o padrão.
```

`sdd-review/SKILL.md`, seções 2 e 5:

```text
Ao aprovar, grave `reviewed_commit: "<HEAD>"` no `REVIEW.md`. Em nova rodada, use esse commit como base do diff e acrescente os achados continuando a numeração, sem apagar os anteriores.
```

`sdd-planning/SKILL.md:67`:

```text
Grave `base_commit` apenas se estiver vazio; em revisão de spec, preserve o valor original.
```

`sdd-refactor/SKILL.md`, seção 2:

```text
Exceção controlada: se a `TASK.md` aprovada listar arquivos de teste a mover ou renomear, é permitido movê-los e trocar imports e nomes. Antes de fechar, comprove que a quantidade de testes coletados e as asserções são as mesmas, descontados os nomes trocados, regrave os hashes e registre a lista antes -> depois.
```

`sdd-tdd/SKILL.md`, seção 4:

```text
Se a task substitui um contrato, remova ou reescreva nesta fase os testes do contrato antigo listados e justificados na `TASK.md`, e atualize os hashes nas tasks de origem.
```

`sdd-tdd/SKILL.md`, seção 3:

```text
Derive os testes dos critérios de conclusão e dos contratos da `TASK.md`, incluindo os caminhos de falha, e não dos snippets: um erro no snippet precisa fazer algum teste falhar.
```

`sdd-implementation/SKILL.md`, seção 2:

```text
O usuário leu e aprovou a lógica central mostrada na `TASK.md`. Se precisar mudá-la, diga no resumo final o que mudou e por quê.
```

`bootstrap-notes-reference/SKILL.md`, seção 2:

```text
As notas são histórico: em conflito com `guidelines/` ou com as skills `sdd-*`, valem `guidelines/` e as skills.
```

`guidelines/project/architecture.md`, no topo, até a refatoração terminar:

```text
> Arquitetura-alvo. Até a spec de refatoração, `src/` ainda usa `app/`, `BaseContainer` e `BaseOrchestrator`.
```

`pyproject.toml`:

```toml
[tool.ruff.lint]
# acrescentar à seção existente
task-tags = ["TODO", "FIXME", "XXX", "sdd-task"]

[tool.ruff.lint.pycodestyle]
ignore-overlong-task-comments = true
```

`.claude/settings.json` (reduz o risco, mas não é barreira de segurança: `git -C . push`, por exemplo, [não é bloqueado](https://code.claude.com/docs/en/permissions)):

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

#### C2: factories e `ResultProtocol`

Trocas em `guidelines/project/architecture.md`:

| Linha | Hoje | Passa a ser |
|---|---|---|
| `:11`, `:21` | `CliRunnerFactory` | `build_cli_runner()` |
| `:20` | `CliRouterFactory` | `build_cli_router()` |
| `:35` | `SharedContextFactory` | `build_shared_context()` |
| `:40` | `ExecutionResultFactory` (`ok`, `blocked`, `corrupted`, `failed`) | Funções `ok_result()`, `blocked_result()`, `corrupted_result()` e `failed_result()`, ainda separadas do modelo |
| `:40` | `ResultProtocol[TOutput_co]` | Sai. A `cli/` usa `ExecutionResult` direto |

As mesmas trocas valem para `toolkit-create-command/SKILL.md:44,63,71,90`. No código, 13 dos 26 arquivos de teste citam esses nomes, então a refatoração depende da regra 5.1.

#### C3: DTO sempre em `domain/`

| Onde | Texto |
|---|---|
| `modules_and_layers.md:7` | Papéis Canônicos de Arquivo (Opcionais, Exceto `dtos.py` em `domain/`) |
| `dtos_and_models.md:3` | (opcionais, exceto `dtos.py` em `domain/`; crie os demais apenas quando houver conteúdo real) |
| `modules_and_layers.md:40` | Acrescentar: A fronteira é a mesma da classe: `def <operacao>(input_dto: <Operacao>Input) -> <Operacao>Output`. |
| `functions_and_methods.md:8` | Acrescentar: Em `domain/`, a função também recebe e devolve DTO, mesmo com um campo só. |
| `checklist.md:35` | Os papéis canônicos opcionais (`models.py`, `protocols.py`, `constants.py`, `exceptions.py` e, fora de `domain/`, `dtos.py`) são criados apenas quando... |
| `checklist.md:39` | Acrescentar: as duas formas recebem e devolvem DTO. |

#### C5: `domain/<grupo>/shared/`

`modules_and_layers.md:33`, no lugar do texto atual:

```text
- **Compartilhamento controlado em `domain/<grupo>/`:** o grupo compartilha dados em `models.py` e `constants.py` (somente dados, invariantes, enums e constantes imutáveis) e comportamento em `shared/<nome>/`. Nada além disso.
- **Comportamento comum (`domain/<grupo>/shared/<nome>/`):** regra usada por duas ou mais operações do mesmo grupo.
  - Tem a anatomia e a qualidade de uma operação: fachada com `__all__`, `dtos.py` obrigatório, `service.py` (função nomeada ou classe callable, pelo mesmo critério) e testes próprios. O `shared/__init__.py` fica vazio.
  - Só as operações do próprio grupo importam. Outro grupo, `application/` e `<interface>/`, nunca. Os DTOs dele também não aparecem no DTO de saída da operação.
  - Importa apenas `utils/`, `domain/<grupo>/{models,constants}.py`, stdlib e tipos puros. Nunca uma operação nem outro item de `shared/`.
  - Não faz I/O nem tem `protocols.py`: a operação lê os dados pelo Protocol dela e os passa no DTO.
  - Nasce quando a segunda operação precisa, com o nome do que faz (nunca `helpers`, `common` ou `utils`).
```

Ajustes que acompanham:

| Onde | Mudança |
|---|---|
| `architecture_standard/README.md:19,70`, `checklist.md:20`, `modules_and_layers.md:35` | Incluir `domain/<grupo>/shared/` no que a operação pode importar |
| `checklist.md:37` | `domain/<grupo>/` compartilha só dados (`models.py`, `constants.py`) e comportamento em `shared/<nome>/`, que tem DTOs, não faz I/O e só é importado por operações do próprio grupo |
| `project/architecture.md:63` | Citar `shared/` junto de `models.py` e `constants.py` |
| `testing_standard.md:28` | Incluir `domain/<grupo>/shared/<nome>/` nas unidades com teste espelhado |
| `sdd-breakdown:27` | `1` operação de domínio **ou** `1` item de `shared/`. Se a regra já está dentro de uma operação pronta, extraia com uma `task` que liste o `service.py` dela em `allowed_existing_files`. `refactor` não serve, porque não pode criar testes (`sdd-refactor:22`) |

Exemplo, com uma regra que os gates de implementação e de refactor usam:

```python
# domain/gates/shared/check_test_hashes/service.py
def check_test_hashes(input_dto: CheckTestHashesInput) -> CheckTestHashesOutput:
    current = {item.path: item.sha256 for item in input_dto.current}
    changed = tuple(
        item.path for item in input_dto.expected if current.get(item.path) != item.sha256
    )
    return CheckTestHashesOutput(changed=changed)


# domain/gates/allow_implementation/service.py
class AllowImplementation:
    def __init__(self, *, reader: TestHashReaderProtocol) -> None:
        self._reader = reader

    def __call__(self, input_dto: AllowImplementationInput) -> AllowImplementationOutput:
        current = self._reader.read(tuple(item.path for item in input_dto.expected))
        check = check_test_hashes(
            CheckTestHashesInput(expected=input_dto.expected, current=current)
        )
        return AllowImplementationOutput(allowed=not check.changed, changed_tests=check.changed)
```

A operação faz o I/O e o `shared/` decide. O DTO de saída leva só os caminhos, sem expor `CheckTestHashesOutput` fora do grupo.

---

## Anexo: verificações

| Verificação | Resultado |
|---|---|
| `SDD_TEST_CMD` | 146 testes passando |
| `SDD_CHECK_CMD` | ruff e mypy limpos (123 arquivos) |
| Hashes em `test_files` | 31 de 31 corretos |
| Links relativos em skills, guidelines e `AGENTS.md` | 73 conferidos, 0 quebrados |
| Nomes antigos que a `00_02` mandou eliminar | 0 ocorrências |
| Tabela de estados | 993 combinações, 234 sem saída; com a regra proposta, 0 |
| Arquivos de teste travados em mais de um `TESTS.md` | 5 de 26 |
| Exemplo do padrão `shared/` (C5) | ruff e mypy limpos com a configuração do projeto |

**Sobre os números:**

- A simulação cobre spec aprovada com até 2 tasks e dependências satisfeitas. O percentual é de combinações, não de probabilidade. Os problemas 5.2 e 5.4 vêm da leitura das regras, não da simulação.
- Tokens são estimados a 3,5 caracteres por token.
- "Repetição literal" (seção 4.3) é a parcela dos trechos de 8 palavras de um documento que aparece igual em outro.
- Na seção 8.1, "lógica" são as linhas de corpo de função, sem `__init__` que só atribui. Os 97% comparam a `TASK.md` de antes da implementação com o código do commit que concluiu a task.
- A diferença entre `app/` no código e `application/` nas guidelines não foi tratada como defeito, porque a `00_02` a declara como transição.

**Referências externas:** [boas práticas de skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [memória e `CLAUDE.md`](https://code.claude.com/docs/en/memory), [permissões do Claude Code](https://code.claude.com/docs/en/permissions) e [How Many Instructions Can LLMs Follow at Once?](https://arxiv.org/abs/2507.11538).
