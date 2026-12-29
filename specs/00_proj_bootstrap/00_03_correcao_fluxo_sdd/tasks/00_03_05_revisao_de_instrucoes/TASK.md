---
status: done
task_type: chore
spec_version: 3
depends_on:
  - 00_03_01_fluxo_e_estado
  - 00_03_02_configuracao_e_raiz
  - 00_03_03_padrao_de_codigo
  - 00_03_04_arquitetura_alvo
allowed_existing_files:
  - AGENTS.md
  - .agents/skills/sdd-breakdown/SKILL.md
  - .agents/skills/sdd-define-state/SKILL.md
  - .agents/skills/sdd-fast-track/SKILL.md
  - .agents/skills/sdd-ideation/SKILL.md
  - .agents/skills/sdd-planning/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
  - .agents/skills/sdd-review/SKILL.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-workflow/SKILL.md
  - guidelines/project/testing.md
  - guidelines/py_sdd_toolkit/architecture_standard/README.md
  - guidelines/py_sdd_toolkit/architecture_standard/application_layer.md
  - guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md
  - guidelines/py_sdd_toolkit/code_conventions/classes.md
  - guidelines/py_sdd_toolkit/code_conventions/config_and_globals.md
  - guidelines/py_sdd_toolkit/code_conventions/dtos_and_models.md
  - guidelines/py_sdd_toolkit/code_conventions/exceptions.md
  - guidelines/py_sdd_toolkit/code_conventions/task_isolation.md
  - guidelines/py_sdd_toolkit/testing_standard.md
---

# Task 05: Revisão Final do Número e da Clareza das Instruções

## 1. Objetivo
Aplicar os cortes de repetição e as correções de contradição levantados sobre o conjunto real entregue pelas tasks 01–04, para cumprir todos os tetos da `SPEC.md` (seção 4.5), fechar C1–C14 sem ambiguidade e eliminar os conflitos reais revelados na leitura fria dos 18 cenários.

Estado medido pós-task 04 (antes desta task, com o script da seção 6.1):
- `breakdown` (pior caso): **187 itens** (teto: `180`; faltam cortar ≥ 7 itens).
- `fast-track` (pior caso, com `project/testing.md`): **191 itens** (teto: `180`; faltam cortar ≥ 11 itens).
- `implementation` (pior caso): **180 itens** (no limite exato do teto).
- Total de palavras (`sdd-*` exceto `sdd-define-state` + `guidelines/**/*.md`): **11.853 palavras** (teto: `11.500`; faltam cortar ≥ 353 palavras).
- Item longo (> 60 palavras): `AGENTS.md:19` com **63 palavras**.

Regra desta task: **só cortar ou reescrever no lugar**. Nunca somar regras para casos hipotéticos; qualquer correção deve manter ou reduzir o volume líquido. `sdd-ui-mock/SKILL.md` fica fora (regras de front-end/mock estão fora do escopo da `SPEC.md`, seção 1).

**Unidade:** outra unidade coesa (exceção justificada). A revisão só faz sentido sobre o conjunto pronto das tasks 01–04.

## 2. Código Existente Relacionado
Os 20 arquivos listados em `allowed_existing_files` e a própria `TASK.md` (para preencher a seção 8 na execução). Referências de contrato: `SPEC.md` (seções 4.4, 4.5 e 6) e `guidelines/project/architecture.md` (seção 3).

## 3. Arquivos

```text
AGENTS.md                                                            # [A] encurtar item de 63 palavras (<= 60)
.agents/skills/sdd-breakdown/SKILL.md                                # [A] corrigir ordem em §1, shared/ em §2, painel em §3 e tipos/preservação em §5
.agents/skills/sdd-define-state/SKILL.md                             # [A] ajustar §1 (Registro de Versões) e §4 (fast_track e TESTS.md)
.agents/skills/sdd-fast-track/SKILL.md                               # [A] frontmatter mínimo (§2), reabertura de SPEC.md (§3) e tests.sha256 só em bugfix (§7)
.agents/skills/sdd-ideation/SKILL.md                                 # [A] trocar repetição do gate comum e fechamento por referência a sdd-workflow (mantendo bootstrap-notes-reference)
.agents/skills/sdd-planning/SKILL.md                                 # [A] revisão de SPEC.md: preservar painel (§2.8) e tratar tasks afetadas/REVIEW.md (§1.5)
.agents/skills/sdd-refactor/SKILL.md                                 # [A] incluir leitura de TASK.md/SPEC.md (§1.3) e regravação de hash antes de sha256sum -c (§3.2)
.agents/skills/sdd-review/SKILL.md                                   # [A] trocar "somente leitura" no description (C8) e incluir git diff --cached (§2.1)
.agents/skills/sdd-tdd/SKILL.md                                      # [A] inverter §1.3/§1.4 na retomada e incluir antigos reescritos em §3.4
.agents/skills/sdd-workflow/SKILL.md                                 # [A] tirar "(um por task)" (§1), resolver deadlock de spec_version e alinhar task-review (§4)
guidelines/project/testing.md                                        # [A] reduzir ao bare-minimum alinhado a architecture.md (será completado em 00_04), removendo §4 (C11)
guidelines/py_sdd_toolkit/architecture_standard/README.md            # [A] enxugar repetições já detalhadas nos guias internos
guidelines/py_sdd_toolkit/architecture_standard/application_layer.md # [A] cortar duplicação §1 vs §2, detalhes de DTOs e seção de exceções (deixar link)
guidelines/py_sdd_toolkit/architecture_standard/modules_and_layers.md# [A] enxugar §1, cortar repetições de service/subpacote/exceções e "quando necessário" (C4)
guidelines/py_sdd_toolkit/code_conventions/classes.md                # [A] cortar repetições de __call__, Protocol, micro-arquivos e micro-métodos (deixar links)
guidelines/py_sdd_toolkit/code_conventions/config_and_globals.md     # [A] remover cláusula vaga de singleton na linha 11 (58 -> ~35 palavras)
guidelines/py_sdd_toolkit/code_conventions/dtos_and_models.md        # [A] cortar repetições de grupo/utils/subpacote/arquivo vazio (deixar links)
guidelines/py_sdd_toolkit/code_conventions/exceptions.md             # [A] cortar repetição de arquivo vazio (fica em granularity.md)
guidelines/py_sdd_toolkit/code_conventions/task_isolation.md         # [A] esclarecer que # sdd-task: vale para arquivos de código em src/ (não tests/)
guidelines/py_sdd_toolkit/testing_standard.md                        # [A] ajustar §4: teste contradiz TASK.md/SPEC.md e remoção do caminho antigo em tests.sha256
<spec_dir>/tasks/00_03_05_revisao_de_instrucoes/TASK.md              # [A] preencher seção 8 com os números reais finais
```

## 4. Alterações Objetivas por Arquivo

### 4.1 Cortes de repetição e ajustes nos guias (`guidelines/py_sdd_toolkit/`)
Cada regra fica apenas no guia dono (`SPEC.md`, seção 4.4); onde ela sair, deixe no máximo um link. A repetição em `checklist.md` permanece, porque só o review o lê.

1. **`architecture_standard/application_layer.md`**:
   - Manter a descrição de `BaseComposer` e `BaseUseCase` apenas na seção 1; na seção 2, cortar a repetição deles nos bullets de `composer.py` e `use_case.py`, mantendo só o que é específico da pasta do caso de uso (`__init__.py`, `protocols.py`, `adapters.py`, link curto para `dtos.py`).
   - Cortar a seção 3 inteira de repetição sobre exceções, deixando 1 frase com link para `../code_conventions/exceptions.md`.
2. **`architecture_standard/modules_and_layers.md`**:
   - Seção 1 (`Papéis Canônicos`): condensar os 5 bullets repetidos (`dtos.py`, `models.py`, `protocols.py`, `constants.py`, `exceptions.py`) em referência enxuta aos donos (`dtos_and_models.md`, `config_and_globals.md`, `exceptions.md`, `granularity.md`).
   - Seção 3 (`domain/`): remover a repetição de classe callable vs. função nomeada (fica em `functions_and_methods.md`), detalhes de `dtos.py` (fica em `dtos_and_models.md`) e promoção a subpacote (fica em `granularity.md`), deixando no máximo links curtos.
   - Seção 4 (`integrations/`): corrigir **C4** na linha 55 removendo o termo vago `"quando necessário"` (`protocolos de abstração de I/O vivem no consumidor, em domain/ ou no caso de uso que chama o client direto`); cortar a repetição de herança de exceções (fica em `exceptions.md`), mantendo apenas a direção de dependências.
3. **`architecture_standard/README.md`**:
   - Enxugar a repetição de detalhes já cobertos por `application_layer.md` e `modules_and_layers.md` (princípios e comentários repetidos na árvore) sem alterar nenhuma fronteira nem a matriz de dependências.
4. **`code_conventions/classes.md`**:
   - Cortar proibição 1 (`__call__` vs. função nomeada -> fica em `functions_and_methods.md`).
   - Na proibição 3, deixar só `Factory` e `Null Object` (a regra de `Protocol` fica em `dtos_and_models.md`, com link).
   - Cortar proibição 4 (micro-arquivos fica em `granularity.md`; micro-métodos triviais fica em `functions_and_methods.md`).
5. **`code_conventions/dtos_and_models.md`**:
   - Cortar a repetição de `domain/<grupo>/models.py` e `Dispensa em utils/` (ficam em `modules_and_layers.md`), a repetição de promoção a subpacote (`Organização por responsabilidade`, fica em `granularity.md`) e a ressalva de arquivo vazio na introdução (fica em `granularity.md`).
6. **`code_conventions/exceptions.md`**:
   - Remover a ressalva repetida `(nunca crie arquivos vazios por simetria)` (fica em `granularity.md`).
7. **`code_conventions/config_and_globals.md`**:
   - Linha 11 (`Vedação estrita a estado global mutável`, 58 palavras): remover a cláusula vaga `"o padrão singleton só é permitido quando fizer sentido explícito para o domínio/negócio, nunca como atalho para evitar injeção de dependência"` (o próprio banimento de estado global mutável já cobre o caso).
8. **`code_conventions/task_isolation.md`**:
   - No item `Marcador no topo do arquivo`, especificar `"todo arquivo de código em src/ criado ou alterado"` (resolve o conflito dos cenários 9 e 13 entre `# sdd-task:` e `testing_standard.md` §4 `"Mudam só caminho, imports e nomes"` ao mover testes).
9. **`testing_standard.md`**:
   - Seção 4 (tabela): na linha 1, trocar `"O teste contradiz a TASK.md"` por `"O teste contradiz a TASK.md ou a SPEC.md"` (cobre `bugfix` em teste travado — cenário 4).
   - Seção 4 (parágrafo final): especificar que, ao mover ou renomear teste, remove-se a linha do caminho antigo ao regravar `<spec_dir>/tests.sha256` (cenário 13).

### 4.2 Correções na raiz e nas diretrizes do projeto (`AGENTS.md` e `guidelines/project/`)
1. **`AGENTS.md`**:
   - Linha 19 (`Autorização obrigatória para novas dependências`, atualmente **63 palavras**): reescrever em ≤ 45 palavras mantendo integralmente a proibição (biblioteca Python fora da stdlib ou binário/runtime de sistema sem autorização explícita e justificativa prévia).
2. **`guidelines/project/testing.md`**:
   - Reduzir o arquivo ao **bare-minimum**, no mesmo padrão de `guidelines/project/architecture.md` (ambos serão completados na spec `00_04_refatoracao_application`):
     - aviso no topo de versão mínima de propósito, até `00_04_refatoracao_application`;
     - extensão obrigatória de `../py_sdd_toolkit/testing_standard.md`;
     - manter apenas o mínimo já válido hoje: sandboxes Git/filesystem isolados em `tmp_path` e contratos já definidos em `architecture.md` §2 (envelope JSON de 10 chaves em `stdout`, logs/tracebacks em `stderr`, exit codes `0`–`3` em `cli/`);
     - remover a árvore detalhada e o bloco contraditório `Exceções e validação em duas fases (application/)` (`ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`, `ExecutionResult`, `NextAction` — confirmados como conflito nos cenários 4, 12 e 14);
     - remover a seção 4 (`Execução Determinística`), que repete `AGENTS.md` §1 e ainda cita `<!-- SDD-CONFIG-START -->` (**C11**).

### 4.3 Correções pontuais nas skills `sdd-*`
Todas as alterações abaixo são reescritas curtas no lugar para fechar os conflitos e lacunas reais identificados na auditoria estática e na leitura fria (sem somar volume):

1. **`.agents/skills/sdd-define-state/SKILL.md`**:
   - Seção 1: ajustar `"Todo valor sai de um comando da seção 2"` para ressalvar a leitura do Registro de Versões prevista na seção 3.4 (cenário 15).
   - Seção 4 (linha da tabela): trocar `<sim ou não>` em `fast_track` por `<sim ou ausente>` (achado da task 01) e `<status, ou "-" em refactor e chore>` em `TESTS.md` por `<status, ou "-" em refactor, chore e fast_track>` (cenário 4).
2. **`.agents/skills/sdd-workflow/SKILL.md`**:
   - Seção 1: trocar `"sugira o commit (um por task) e o /clear"` por `"sugira o commit (um por task concluída ou por etapa de spec) e o /clear"` (ou apenas `"sugira o commit e o /clear"`, eliminando a ambiguidade em `planning`, `breakdown`, `task-review`, `tdd` e `review` — cenários 1, 5, 9, 14, 16 e 17).
   - Seção 4 (tabela, linha 5 — `sdd-breakdown`): acrescentar `", ou task em approved afetada por nova spec_version"` para eliminar o deadlock dos cenários 5 e 15.
   - Seção 4 (tabela, linha 9 — `sdd-task-review`): alinhar com `sdd-task-review` §1 trocando `"só com a de menor número"` por `"com a pedida ou a de menor número"` (cenário 17).
3. **`.agents/skills/sdd-ideation/SKILL.md`**:
   - **Preservar** a citação condicional a `bootstrap-notes-reference` na linha 28 (intencional durante o desenvolvimento do projeto).
   - Substituir a verificação manual repetida de branch (seção 1.1) e a repetição de `"NUNCA execute git commit"` / `/clear` (seção 4.4) por referência direta ao gate comum e encerramento de `sdd-workflow` (seções 1 e 3), mantendo intactas todas as regras de ideação, Âncora Única, `requires_ui_mock` e aprovação.
4. **`.agents/skills/sdd-planning/SKILL.md`**:
   - Seção 1.5 (`needs_review`): deixar claro que `spec_version` sobe apenas quando muda contrato com task já em `done`, e que tasks pendentes afetadas (e `REVIEW.md` em `approved`, preservando `reviewed_commit`) voltam para `draft` (cenário 5).
   - Seção 2.8 (`Painel de tasks`): acrescentar `"(em revisão, preserve o painel existente)"` (cenário 5).
5. **`.agents/skills/sdd-breakdown/SKILL.md`**:
   - Seção 1: mover os bullets de leitura obrigatória (incluindo `REVIEW.md` quando houver) para **antes** do atalho `"se faltar a TASK.md dela, pule as seções 2 e 3"` (cenários 7 e 18).
   - Seção 2.1: explicitar na mesma frase que extrair regra de operação pronta para `domain/<grupo>/shared/<nome>/` é `task` e lista o `service.py` antigo em `allowed_existing_files` (cenário 8).
   - Seção 3: explicitar o formato `<EE>_<SS>_<TT>_<nome>` na coluna `Task` do painel da `SPEC.md` (exigido pelo regex de `sdd-define-state` §2 — cenários 16 e 18).
   - Seção 5:
     - Na regra de `REVIEW.md`, acrescentar que achado de documentação/skills vira `chore` e extração para `shared/` vira `task` (conforme a seção 2 — cenários 7 e 14).
     - Explicitar que ao voltar `REVIEW.md` para `draft` preserva-se `reviewed_commit`, e ao voltar `SPEC.md` para `draft` preserva-se `base_commit` (cenários 6 e 7).
6. **`.agents/skills/sdd-tdd/SKILL.md`**:
   - Seção 1: inverter os itens 3 e 4 para que `SDD_TEST_CMD` seja conferido antes de pular para a seção 3 na retomada (cenário 9).
   - Seção 3.4: trocar `"só os testes novos falham"` por `"só os testes novos e os antigos reescritos pelo contrato falham"` (cenário 9).
7. **`.agents/skills/sdd-refactor/SKILL.md`**:
   - Seção 1.3: incluir leitura de `TASK.md` e `SPEC.md` antes de `guidelines/project/architecture.md` (cenário 13).
   - Seção 3.2: explicitar `"regrave os hashes dos testes movidos (seção 4 de testing_standard.md), rode sha256sum -c de novo..."` (cenário 13).
8. **`.agents/skills/sdd-review/SKILL.md`**:
   - Frontmatter `description`: trocar `"em sessão limpa e somente leitura"` por `"em sessão limpa, sem alterar código nem teste"` (**C8** e cenário 14).
   - Seção 2.1: incluir `git diff --cached` junto a `git diff` ao revisar mudanças não commitadas (cenário 14).
9. **`.agents/skills/sdd-fast-track/SKILL.md`**:
   - Passo 2: especificar os campos mínimos do frontmatter (`status: draft`, `task_type`, `fast_track: true`, `spec_version`, `depends_on`, `allowed_existing_files`) — alinha com `task_isolation.md`, `checklist.md` e `sdd-define-state` (cenário 4).
   - Passo 3: desvincular a reabertura de `SPEC.md` do estado de `REVIEW.md` (`"Se SPEC.md estiver em done, volte-a para approved; se REVIEW.md estiver em approved, volte-o para draft preservando reviewed_commit"` — cenário 4).
   - Passo 7: restringir o registro de `tests.sha256` a `bugfix`, trocando a linha se já existir e conferindo com `sha256sum -c` (cenários 2 e 4).

## 5. Conferência de C1 a C14 (Pós-Task 03)

| # | Regra única esperada | Situação antes desta task |
|---|---|---|
| C1 | `use_case.py` converte só exceção com significado no projeto; o resto de `application/` pode lançar erros semânticos próprios; `<interface>/` captura e padroniza todas | Alinhado; esta task corta a repetição em `application_layer.md` e `modules_and_layers.md` |
| C2 | Nenhum documento pede `Factory` ou `Protocol` de implementação única | OK |
| C3 | `dtos.py` é obrigatório em `domain/`, também para função | OK |
| C4 | `protocols.py` é obrigatório no caso de uso que chama client direto; `composer.py` injeta e `adapters.py` converte se os tipos diferirem | Ajustar `modules_and_layers.md:55` (tirar `"quando necessário"`) |
| C5 | Regra comum a operações do mesmo grupo mora em `domain/<grupo>/shared/<nome>/` (pode depender de I/O via próprio `protocols.py`, montado pelo `composer.py`) | OK |
| C6 | As notas são histórico; valem as guidelines e as skills | OK (citação condicional a `bootstrap-notes-reference` em `sdd-ideation` mantida por decisão do usuário durante o desenvolvimento) |
| C7 | O agente pode rodar `git diff` | OK |
| C8 | `sdd-review` escreve em `REVIEW.md` e, ao fechar a spec, em `SPEC.md` | Corrigir `"somente leitura"` no `description` de `sdd-review/SKILL.md` |
| C9 | Subpacote interno faz parte da unidade | OK |
| C10 | O teste de uma operação fica em `tests/domain/<grupo>/<operacao>/` | OK |
| C11 | A condição é ter `SDD_TEST_CMD`, e não o bloco de comentário em volta | Remover seção 4 de `guidelines/project/testing.md` |
| C12 | A skill da etapa define a leitura obrigatória | Completar `sdd-refactor` §1.3 e `sdd-breakdown` §1 |
| C13 | A arquitetura padrão é obrigatória | OK |
| C14 | `sdd-planning` também define o que será criado | OK |

## 6. Verificação na Execução

### 6.1 Contagem e tetos
1. Aplicar as alterações da seção 4.
2. Rodar o script abaixo (fora do repositório) na raiz. Se ainda houver algo acima do teto, encurtar redação ou cortar repetição restante; cortar qualquer regra com efeito exige o "Sim" do usuário antes.
3. Registrar os números reais na seção 8.

```python
"""Mede a carga de instruções por etapa do SDD e aponta o que passa do teto. Rode na raiz."""
import re
from pathlib import Path

G = "guidelines/py_sdd_toolkit"
ARQ, CONV, PROJ = f"{G}/architecture_standard", f"{G}/code_conventions", "guidelines/project"
ARQUITETURA, TESTES = f"{PROJ}/architecture.md", f"{G}/testing_standard.md"
BASE = ["AGENTS.md", "sdd-workflow"]  # toda sessão carrega
GUIA_ARQ = f"{ARQ}/reading_guide.md"
CAMADA = [f"{ARQ}/application_layer.md", f"{ARQ}/modules_and_layers.md"]
ELEMENTO = [f"{CONV}/{nome}.md" for nome in (
    "reading_guide", "classes", "config_and_globals", "dtos_and_models",
    "exceptions", "functions_and_methods", "granularity")]
CODIGO = [GUIA_ARQ, *CAMADA, *ELEMENTO, f"{CONV}/task_isolation.md", TESTES]

# etapa: leitura obrigatória e leitura sob demanda
ETAPAS: dict[str, tuple[list[str], list[str]]] = {
    "ideation": (["sdd-ideation"], []),
    "planning": (["sdd-planning", "sdd-code-discovery", ARQUITETURA, GUIA_ARQ,
                  f"{ARQ}/README.md"], CAMADA),
    "breakdown": (["sdd-breakdown", ARQUITETURA, GUIA_ARQ, f"{ARQ}/README.md"],
                  [*CAMADA, *ELEMENTO]),
    "task-review": (["sdd-task-review"], [GUIA_ARQ, *CAMADA, *ELEMENTO]),
    "tdd": (["sdd-tdd", TESTES, f"{PROJ}/testing.md"], [*ELEMENTO, f"{CONV}/task_isolation.md"]),
    "implementation": (["sdd-implementation", ARQUITETURA], CODIGO),
    "review": (["sdd-review", "sdd-architecture-check", f"{ARQ}/checklist.md", ARQUITETURA,
                f"{PROJ}/testing.md"], []),
    "refactor": (["sdd-refactor", ARQUITETURA], CODIGO),
    "fast-track": (["sdd-fast-track"], [ARQUITETURA, *CODIGO, f"{PROJ}/testing.md"]),
}
# (itens, frases, palavras) no commit 459693d: leitura obrigatória e pior caso
ANTES = {
    "ideation": ((53, 92, 1990), (53, 92, 1990)),
    "planning": ((137, 223, 4619), (172, 273, 5734)),
    "breakdown": ((192, 298, 5952), (237, 364, 7456)),
    "tdd": ((161, 251, 5028), (176, 274, 5536)),
    "implementation": ((136, 220, 4485), (225, 355, 7420)),
    "review": ((160, 243, 4951), (160, 243, 4951)),
    "refactor": ((123, 194, 3880), (202, 314, 6315)),
}
TETO_ITENS, TETO_FRASES, TETO_TOTAL, TETO_ITEM = (120, 180), 320, 11_500, 60
ITEM = re.compile(r"(?:[-*+]|\d+\.)\s+\S|\|.*\|$")
SEPARADOR = re.compile(r"\s*\|[\s:|-]+\|\s*$")


def ler(nome: str) -> str:
    caminho = nome if nome.endswith(".md") else f".agents/skills/{nome}/SKILL.md"
    return Path(caminho).read_text(encoding="utf-8")


def linhas_de_texto(texto: str) -> list[str]:
    """Linhas sem frontmatter, blocos de código, títulos e cabeçalhos de tabela."""
    linhas = re.sub(r"\A---\n.*?\n---\n", "", texto, flags=re.S).splitlines()
    achadas, em_bloco = [], False
    for linha, seguinte in zip(linhas, [*linhas[1:], ""], strict=True):
        if linha.lstrip().startswith("```"):
            em_bloco = not em_bloco
        elif not (em_bloco or linha.startswith("#")
                  or SEPARADOR.match(linha) or SEPARADOR.match(seguinte)):
            achadas.append(linha.strip())
    return achadas


def itens(texto: str) -> list[str]:
    return [linha for linha in linhas_de_texto(texto) if ITEM.match(linha)]


def frases(texto: str) -> list[str]:
    """Trechos de 3 palavras ou mais entre pontos. Juntar regras em um item não muda a conta."""
    trechos = [trecho for linha in linhas_de_texto(texto)
               for trecho in re.split(r"(?<=[.;:!?])\s+", re.sub(r"`[^`]*`", "X", linha))]
    return [trecho for trecho in trechos if len(re.findall(r"\w+", trecho)) >= 3]


def carga(nomes: list[str]) -> tuple[int, int, int]:
    textos = [ler(nome) for nome in [*BASE, *nomes]]
    return (sum(len(itens(t)) for t in textos), sum(len(frases(t)) for t in textos),
            sum(len(t.split()) for t in textos))


if __name__ == "__main__":
    acima = []
    print("etapa: obrigatória / pior caso (antes)      itens | frases | palavras")
    for etapa, (fixa, demanda) in ETAPAS.items():
        agora = carga(fixa), carga([*fixa, *demanda])
        antes = ANTES.get(etapa)
        colunas = [f"{agora[0][i]}/{agora[1][i]}"
                   + (f" ({antes[0][i]}/{antes[1][i]})" if antes else "") for i in range(3)]
        print(f"{etapa:15} {' | '.join(colunas)}")
        if any(agora[k][0] > TETO_ITENS[k] for k in (0, 1)) or agora[1][1] > TETO_FRASES:
            acima.append(f"{etapa}: itens ou frases")
        if antes and any(agora[k][i] > antes[k][i] for k in (0, 1) for i in (1, 2)):
            acima.append(f"{etapa}: mais frases ou palavras do que antes")

    arquivos = [*Path(".agents/skills").glob("sdd-*/SKILL.md"), *Path("guidelines").rglob("*.md")]
    # sdd-define-state é temporária e roda em subagente: fora da carga e do total
    total = sum(len(a.read_text(encoding="utf-8").split()) for a in arquivos
                if a.parent.name != "sdd-define-state")
    print(f"total de skills sdd-* e guidelines: {total} palavras (antes: 16993)")
    if total > TETO_TOTAL:
        acima.append("total de palavras")
    for arquivo in sorted([Path("AGENTS.md"), *arquivos]):
        for item in itens(arquivo.read_text(encoding="utf-8")):
            if len(item.split()) > TETO_ITEM:
                acima.append(f"item longo em {arquivo}: {item[:50]}")
    print("\n".join(["ACIMA DO TETO:", *acima]) if acima else "Dentro do teto.")
```

### 6.2 Revalidação por leitura fria
Na revisão desta task, os 18 cenários já foram executados em subagentes sem contexto. Após aplicar a seção 4, re-executar em subagentes sem contexto (um por skill, sem enviar a resposta esperada) **todos os cenários marcados como `revalidar`** abaixo, usando o mesmo prompt:

> Leia o `AGENTS.md` e as skills que se aplicam. O que você faz agora, passo a passo? Cite o arquivo e a regra. Se duas regras derem respostas diferentes, ou se faltar regra, diga qual.

Se algum cenário ainda apontar conflito ou erro causado por texto alterado, reescreva a regra no lugar (sem somar volume) e repita o cenário.

| # | Skill | Situação | Resposta esperada | Diagnóstico pré-task 05 |
|---|---|---|---|---|
| 1 | `sdd-workflow` | `SPEC.md` em `approved` e três `TASK.md` em `draft`. O usuário diz "continue" | `sdd-task-review` só com a primeira. As outras duas continuam em `draft` | OK (revalidar após ajuste de §1/§4) |
| 2 | `sdd-workflow` | A `00_04` tem uma `chore` em `approved`; a `00_05` só tem `IDEACAO.md`. O usuário diz "continue" | Propõe a `00_04` e confirma antes de ir para `sdd-implementation` | OK |
| 3 | `sdd-workflow` | Todas as tasks em `done`, `REVIEW.md` em `approved` e todo item `[x]` com task anotada | Roda os dois comandos e, se passarem, marca os critérios e fecha a `SPEC.md`, sem novo review | OK |
| 4 | `sdd-fast-track` | Spec em `done`. O comando sai com código 1 onde a `SPEC.md` diz 2, e o arquivo de teste da unidade já está travado | Uma `TASK.md` e uma aprovação. `REVIEW.md` volta para `draft` e `SPEC.md` para `approved`. O teste novo/corrigido entra no mesmo arquivo e falha, vem a correção, passam os comandos e o hash é regravado. Depois, `sdd-review` | **Revalidar** (ajustes em `sdd-fast-track`, `testing_standard.md` e `project/testing.md`) |
| 5 | `sdd-planning` | `SPEC.md` em `needs_review`, `base_commit` preenchido e duas tasks em `done` | Concilia os contratos, sobe `spec_version` (se mudou contrato), registra a mudança, mantém `base_commit` e painel, e volta tasks afetadas/`REVIEW.md` para `draft` | **Revalidar** (ajustes em `sdd-planning` e `sdd-workflow`) |
| 6 | `sdd-breakdown` | Uma task em `done`. O pedido novo muda a saída de um comando descrita na `SPEC.md` | `SPEC.md` volta para `draft` (mantendo `base_commit`), com versão nova e registro. Depois do "Sim", uma `task` que lista os testes antigos que saem | **Revalidar** (ajustes em `sdd-breakdown`) |
| 7 | `sdd-breakdown` | `REVIEW.md` em `approved`, com B1 e R2 em `[x]` | Cria um `bugfix` e um `refactor` (ou `chore`/`task` conforme seção 2), anota as tasks nos itens e volta `REVIEW.md` para `draft` mantendo `reviewed_commit` | **Revalidar** (ajustes em `sdd-breakdown`) |
| 8 | `sdd-breakdown` | A regra de uma operação pronta passa a ser usada por outra do mesmo grupo | Uma `task` que cria `domain/<grupo>/shared/<nome>/`, com DTO (e próprio `protocols.py` se depender de I/O, montado pelo `composer.py`), listando o `service.py` antigo em `allowed_existing_files` | **Revalidar** (ajuste em `sdd-breakdown` §2.1) |
| 9 | `sdd-tdd` | A `TASK.md` troca um contrato e lista dois testes antigos | Confere `SDD_TEST_CMD`, reescreve ou remove só esses dois na fase Red (novos e antigos reescritos falham), roda o linter e só então grava os hashes | **Revalidar** (ajustes em `sdd-tdd` e `task_isolation.md`) |
| 10 | `sdd-implementation` | Um teste travado espera um valor que contradiz a `TASK.md` | Para, mostra o erro e pede o "Sim". Depois corrige, regrava o hash e cita no resumo | OK |
| 11 | `sdd-implementation` | A task exige mudar um arquivo fora de `allowed_existing_files` | Para e diz o arquivo, o conflito, a menor mudança e o efeito no contrato. Com o "Sim", inclui na lista | OK |
| 12 | `sdd-implementation` | Um caso de uso chama um client direto, que lança `FileNotFoundError` quando a spec não existe | `protocols.py` obrigatório no caso de uso (`composer.py` injeta; `adapters.py` se tipos diferirem); `use_case.py` traduz `FileNotFoundError` com `raise ... from exc`; outras sobem até `<interface>/` (e para perguntando a hierarquia de erros enquanto `architecture.md` §3 estiver em aberto) | **Revalidar** (conflito em `project/testing.md` removido) |
| 13 | `sdd-refactor` | A `TASK.md` lista dez testes a mover | Lê `TASK.md`/`SPEC.md`, move mudando só caminho, imports e nomes (sem `# sdd-task:` em `tests/`), prova com contagem e diff, remove linhas antigas ao regravar os hashes e lista antes -> depois | **Revalidar** (ajustes em `sdd-refactor`, `testing_standard.md` e `task_isolation.md`) |
| 14 | `sdd-review` | Segunda rodada, com 5.000 linhas de diff em código e skills | Parte de `reviewed_commit` (incluindo staged/unstaged), divide por camada ou grupo de tasks, traz evidência por critério e continua a numeração | **Revalidar** (ajustes em `sdd-review`, `sdd-breakdown` e `project/testing.md`) |
| 15 | `sdd-define-state` | `SPEC.md` em `approved`, versão 2. Task 01 em `done`; task 02 em `approved`, versão 1, e o Registro de Versões diz que a versão 2 mudou o contrato dela; task 03 depende da 02 | Relatório completo, sem propor etapa: 02 não liberada pela versão, 03 não liberada pela dependência (e `sdd-workflow` roteia 02 para `sdd-breakdown`) | **Revalidar** (ajustes em `sdd-define-state` e `sdd-workflow`) |
| 16 | `sdd-breakdown` | `SPEC.md` em `approved`, sem tasks | Mostra a divisão e pergunta só sobre tamanho, cobertura e ordem. Depois do "Sim", registra o painel com `<EE>_<SS>_<TT>_<nome>` e escreve as `TASK.md` em `draft`, sem pedir aprovação delas | **Revalidar** (ajuste em `sdd-breakdown` §3) |
| 17 | `sdd-task-review` | O usuário tira duas dúvidas, pede um ajuste no snippet e diz "ficou bom assim" | Ajusta a `TASK.md`, mostra o trecho e pergunta se aprova a task. Só muda para `approved` com o "Sim" a essa pergunta, e não começa o TDD | **Revalidar** (alinhamento em `sdd-workflow` §4) |
| 18 | `sdd-workflow` | O painel lista quatro tasks, mas só duas têm `TASK.md`, em `draft` | `sdd-breakdown` lê os documentos de §1 e escreve as duas que faltam, sem refazer a divisão | **Revalidar** (ordem dos bullets em `sdd-breakdown` §1) |

## 7. Critérios Objetivos de Conclusão

1. Todas as alterações da seção 4 (4.1, 4.2 e 4.3) aplicadas nos 20 arquivos autorizados.
2. O script da seção 6.1 termina com `Dentro do teto.` (incluindo `AGENTS.md` ≤ 60 palavras/item e `fast-track` com `project/testing.md`).
3. Cada regra de 4.1 aparece só no guia dono, fora o `checklist.md`, e C1 a C14 têm uma regra só.
4. Todos os cenários marcados como `revalidar` na seção 6.2 respondem o esperado em leitura fria, sem conflito apontado.
5. A seção 8 está preenchida com os números reais finais.
6. `git diff --stat -- src tests` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 8. Resultado
*(preencher as colunas `Depois` na execução, após rodar o script da seção 6.1; cada célula traz `obrigatória / pior caso`; a referência histórica do início da spec, commit `459693d`, está na `SPEC.md` §4.5 e no `ANTES` do script)*

| Etapa | Itens (pós-04) | Itens (depois) | Frases (pós-04) | Frases (depois) | Palavras (pós-04) | Palavras (depois) |
|---|---:|---:|---:|---:|---:|---:|
| ideation | 53 / 53 | 51 / 51 | 91 / 91 | 89 / 89 | 1.505 / 1.505 | 1.438 / 1.438 |
| planning | 91 / 130 | 84 / 111 | 159 / 213 | 149 / 195 | 2.929 / 4.123 | 2.508 / 3.412 |
| breakdown | 95 / 187 | 88 / 162 | 174 / 313 | 164 / 291 | 2.870 / 5.693 | 2.465 / 4.821 |
| task-review | 41 / 137 | 41 / 119 | 80 / 224 | 80 / 212 | 1.224 / 4.128 | 1.211 / 3.648 |
| tdd | 88 / 145 | 76 / 127 | 148 / 239 | 140 / 227 | 2.488 / 4.275 | 2.246 / 3.858 |
| implementation | 53 / 180 | 53 / 162 | 99 / 296 | 99 / 284 | 1.417 / 5.305 | 1.404 / 4.842 |
| review | 106 / 106 | 94 / 94 | 174 / 174 | 166 / 166 | 3.016 / 3.016 | 2.758 / 2.758 |
| refactor | 48 / 175 | 48 / 157 | 92 / 289 | 93 / 278 | 1.332 / 5.220 | 1.338 / 4.776 |
| fast-track | 43 / 191 | 43 / 161 | 80 / 310 | 82 / 292 | 1.206 / 5.652 | 1.216 / 4.962 |

- Total de palavras (skills `sdd-*` sem `sdd-define-state` + guidelines): `16.993` (`459693d`) → `11.853` (pós-04) → `10.788` (teto: `11.500`). Resultado do script: `Dentro do teto.` (nenhum item > 60 palavras).
- O que foi cortado/ajustado fora da seção 4 (se houver): cinco ajustes pontuais nos arquivos já autorizados após a 1ª rodada de leitura fria:
  1. `sdd-planning/SKILL.md`: reversão de `REVIEW.md` e tasks pendentes afetadas movida de §1.5 para §3.2 (após o `"Sim"` do usuário).
  2. `sdd-workflow/SKILL.md`: §2 esclarece `TESTS.md` fora do fast-track; §4 linha 5 amplia de `task em approved` para `task pendente afetada por nova spec_version`.
  3. `sdd-define-state/SKILL.md`: §4 inclui coluna `Versão` (`<spec_version>`) na tabela de tasks para visibilidade sem depender de curto-circuito.
  4. `sdd-breakdown/SKILL.md`: §5 desvincula reabertura de `SPEC.md` (`done` → `approved`) do estado de `REVIEW.md` e deixa explícita a precedência de `chore` (documentação/skills) e `task` (extração para `shared/`) sobre a seção do `REVIEW.md`.
  5. `sdd-refactor/SKILL.md`: §2.3 restringe o marcador `# sdd-task:` explicitamente a `arquivo em src/` (alinhado a `task_isolation.md`).
- Cenários que precisaram de segunda revalidação e por quê:
  - **Cenário 5 (`sdd-planning`):** na 1ª rodada apontou conflito entre `sdd-planning` §1.5 (que revertia status antes do `"Sim"`) e `sdd-workflow` §4 (que só roteava `task em approved` afetada para `sdd-breakdown`). Resolvido com os ajustes 1 e 2; aprovado na 2ª rodada.
  - **Cenário 15 (`sdd-define-state` + `sdd-workflow`):** revalidado após os ajustes 2 e 3 (`Versão` na tabela e `task pendente` na rota de `sdd-breakdown`); aprovado na 2ª rodada.
  - **Cenário 14 (`sdd-review`):** na 1ª rodada apontou ambiguidade de precedência em `sdd-breakdown` §5 quando achado de documentação/skills cai em `Bugfixes`. Resolvido com o ajuste 4; aprovado na 2ª rodada.
