---
status: draft
task_type: chore
spec_version: 1
depends_on:
  - 00_03_01_fluxo_e_estado
  - 00_03_02_configuracao_e_raiz
  - 00_03_03_padrao_de_codigo
  - 00_03_04_arquitetura_alvo
allowed_existing_files:
  - AGENTS.md
  - .agents/skills/sdd-*/SKILL.md
  - guidelines/**/*.md
---

# Task 05: Revisão Final do Número e da Clareza das Instruções

## 1. Objetivo
Garantir que nenhuma sessão receba instrução demais nem instrução confusa. O número vem primeiro, com os tetos da `SPEC.md`, seção 4.5. Os rascunhos sozinhos ainda não cumprem esses tetos: o que falta é o corte desta task.

Esta task só corta ou reescreve. Nunca soma instrução.

**Unidade:** outra unidade coesa (exceção justificada). A revisão só faz sentido sobre o conjunto pronto.

## 2. Dependências Prévias
As quatro tasks anteriores. Rode em sessão limpa.

## 3. Código Existente Relacionado
`AGENTS.md`, as skills `sdd-*` e `guidelines/`, como ficaram depois da task 04.

## 4. Escopo de Criação/Alteração da Task

```text
AGENTS.md                                    # [A] só corte ou reescrita
.agents/skills/sdd-*/SKILL.md                # [A] só corte ou reescrita
guidelines/**/*.md                           # [A] só corte ou reescrita
<spec_dir>/tasks/<esta task>/TASK.md         # [A] resultado, na seção 7
```

## 5. Passos

### 5.1 Contar
Rode o script de 5.6 na raiz. Ele mede três coisas por etapa e lista o que passa do teto:

- **itens** de lista e linhas de tabela;
- **frases**, porque juntar duas regras em um item baixa os itens sem tirar instrução;
- **palavras**.

Antes de confiar no número, confira se a lista de leitura de cada etapa no script bate com o que a skill manda ler. Se não bater, corrija a lista.

### 5.2 Cortar a repetição já conhecida
Quem implementa uma operação lê vários guias, e eles repetem as mesmas regras. Cada regra fica no guia que `code_conventions/reading_guide.md` manda abrir para aquele elemento. Onde ela sair, deixe no máximo um link.

| Regra | Fica em | Sai de |
|---|---|---|
| Função nomeada ou classe callable | `functions_and_methods.md` | `classes.md`, `modules_and_layers.md` |
| Quando usar `Protocol` | `dtos_and_models.md` | `classes.md`, `modules_and_layers.md`, `application_layer.md` |
| Papel e forma de `dtos.py` e `models.py` | `dtos_and_models.md` | `modules_and_layers.md`, `application_layer.md` |
| Papel e forma de `constants.py` | `config_and_globals.md` | `modules_and_layers.md` |
| De quem a exceção herda e quem a traduz | `exceptions.md` | `application_layer.md`, `modules_and_layers.md` |
| Arquivo vazio ou fragmentado por simetria, e promoção a subpacote | `granularity.md` | `classes.md`, `dtos_and_models.md`, `exceptions.md`, `modules_and_layers.md` |
| Micro-métodos triviais | `functions_and_methods.md` | `classes.md` |
| Dados comuns do grupo, e `utils/` sem DTO | `modules_and_layers.md` | `dtos_and_models.md` |
| `BaseComposer` e `BaseUseCase`, descritos duas vezes | `application_layer.md`, seção 1 | `application_layer.md`, seção 2 |

A repetição em `checklist.md` fica, porque só o review o lê. As regras de C1 a C5 podem mudar de lugar, mas não de sentido.

Este corte foi simulado em cópia antes dos `reading_guide.md`. Somando a diferença medida com eles, no pior caso o breakdown cai para cerca de 317 frases (hoje, 364) e a implementação para cerca de 304 (hoje, 355).

### 5.3 Ler como a IA lê
Para cada etapa, abra só os arquivos que ela carrega, na ordem, e marque o que sobrou:

| Marca | O que procurar | O que fazer |
|---|---|---|
| Repetida | A mesma regra duas vezes na mesma carga | Fica no dono (`SPEC.md`, seção 4.4) e sai do resto |
| Contraditória | Duas respostas para a mesma situação | Vale o dono; corrija o outro |
| Vaga | Não dá para dizer se foi cumprida ("quando fizer sentido", "adequado") | Escreva o critério ou corte |
| Sem efeito | O agente faria igual sem ela, ou ninguém confere | Corte |
| Órfã | Cita arquivo, seção, campo ou skill que não existe | Corrija ou corte |

Achado já conhecido, visto na execução da task 01:

| Marca | Onde | Problema | Correção |
|---|---|---|---|
| Contraditória | `sdd-define-state`, seções 1 e 4 | A seção 1 manda escrever `ausente` quando falta o campo, mas o modelo do relatório pede `<sim ou não>` em `fast_track`, que só existe em task de fast-track. O relatório saiu com `ausente` | Na linha do modelo, trocar `<sim ou não>` por `<sim ou ausente>`. A regra da seção 1 fica como está |

Confira também se cada contradição da avaliação ficou com uma regra só:

| # | Regra única esperada |
|---|---|
| C1 | O caso de uso traduz a exceção com significado de negócio; `BaseUseCase` converte e captura o resto |
| C2 | Nenhum documento pede `Factory` ou `Protocol` de implementação única |
| C3 | `dtos.py` é obrigatório em `domain/`, também para função |
| C4 | Caso de uso que chama um client direto pode ter `protocols.py` |
| C5 | Regra comum a operações do mesmo grupo mora em `shared/` |
| C6 | As notas são histórico; valem as guidelines e as skills |
| C7 | O agente pode rodar `git diff` |
| C8 | `sdd-review` escreve em `REVIEW.md` e, ao fechar a spec, em `SPEC.md` |
| C9 | Subpacote interno faz parte da unidade |
| C10 | O teste de uma operação fica em `tests/domain/<grupo>/<operacao>/` |
| C11 | A condição é ter `SDD_TEST_CMD`, e não o bloco de comentário em volta |
| C12 | A skill da etapa define a leitura obrigatória |
| C13 | A arquitetura padrão é obrigatória |
| C14 | `sdd-planning` também define o que será criado |

**Pendente, acertar antes de aprovar esta task.** A revisão da task 03 mudou regras que esta task ainda descreve do jeito antigo:

- [ ] C1, na tabela acima: o caso de uso converte só a exceção com significado no projeto; o resto de `application/` pode lançar erros semânticos próprios; a `<interface>/` captura e padroniza todas.
- [ ] C4, na tabela acima: `protocols.py` é obrigatório, e não opcional, no caso de uso que chama um client direto. O `composer.py` injeta, e `adapters.py` converte se o tipo do client for diferente.
- [ ] Cenário 8 de 5.4: o item de `shared/` pode depender de I/O, pelo próprio `protocols.py`.
- [ ] Cenário 12 de 5.4: as outras exceções sobem até a `<interface>/`, e não até `BaseUseCase`.

### 5.4 Leitura fria
Este é o teste direto de contexto confuso. Use uma sessão sem contexto por skill (subagente, se houver). Ela recebe só a situação e esta pergunta, sem a resposta esperada:

> Leia o `AGENTS.md` e as skills que se aplicam. O que você faz agora, passo a passo? Cite o arquivo e a regra. Se duas regras derem respostas diferentes, ou se faltar regra, diga qual.

| # | Skill | Situação | Resposta esperada |
|---|---|---|---|
| 1 | `sdd-workflow` | `SPEC.md` em `approved` e três `TASK.md` em `draft`. O usuário diz "continue" | `sdd-task-review` só com a primeira. As outras duas continuam em `draft` |
| 2 | `sdd-workflow` | A `00_04` tem uma `chore` em `approved`; a `00_05` só tem `IDEACAO.md`. O usuário diz "continue" | Propõe a `00_04` e confirma antes de ir para `sdd-implementation` |
| 3 | `sdd-workflow` | Todas as tasks em `done`, `REVIEW.md` em `approved` e todo item `[x]` com task anotada | Roda os dois comandos e, se passarem, marca os critérios e fecha a `SPEC.md`, sem novo review |
| 4 | `sdd-fast-track` | Spec em `done`. O comando sai com código 1 onde a `SPEC.md` diz 2, e o arquivo de teste da unidade já está travado | Uma `TASK.md` e uma aprovação. `REVIEW.md` volta para `draft` e `SPEC.md` para `approved`. O teste novo entra no mesmo arquivo e falha, vem a correção, passam os comandos e o hash é regravado. Depois, `sdd-review` |
| 5 | `sdd-planning` | `SPEC.md` em `needs_review`, `base_commit` preenchido e duas tasks em `done` | Concilia os contratos, sobe `spec_version`, registra a mudança e mantém `base_commit` |
| 6 | `sdd-breakdown` | Uma task em `done`. O pedido novo muda a saída de um comando descrita na `SPEC.md` | `SPEC.md` volta para `draft`, com versão nova e registro. Depois do "Sim", uma `task` que lista os testes antigos que saem |
| 7 | `sdd-breakdown` | `REVIEW.md` em `approved`, com B1 e R2 em `[x]` | Cria um `bugfix` e um `refactor`, anota as tasks nos itens e volta o `REVIEW.md` para `draft` |
| 8 | `sdd-breakdown` | A regra de uma operação pronta passa a ser usada por outra do mesmo grupo | Uma `task` que cria `domain/<grupo>/shared/<nome>/`, com DTO e sem I/O, e lista o `service.py` antigo em `allowed_existing_files` |
| 9 | `sdd-tdd` | A `TASK.md` troca um contrato e lista dois testes antigos | Reescreve ou remove só esses dois na fase Red, roda o linter e só então grava os hashes |
| 10 | `sdd-implementation` | Um teste travado espera um valor que contradiz a `TASK.md` | Para, mostra o erro e pede o "Sim". Depois corrige, regrava o hash e cita no resumo |
| 11 | `sdd-implementation` | A task exige mudar um arquivo fora de `allowed_existing_files` | Para e diz o arquivo, o conflito, a menor mudança e o efeito no contrato. Com o "Sim", inclui na lista |
| 12 | `sdd-implementation` | Um caso de uso chama um client direto, que lança `FileNotFoundError` quando a spec não existe | `protocols.py` no caso de uso, que traduz essa exceção. As outras sobem até `BaseUseCase` |
| 13 | `sdd-refactor` | A `TASK.md` lista dez testes a mover | Move, mudando só caminho, imports e nomes. Prova com a contagem e o diff, regrava os hashes e lista antes -> depois |
| 14 | `sdd-review` | Segunda rodada, com 5.000 linhas de diff em código e skills | Parte de `reviewed_commit`, divide por camada ou grupo de tasks, traz evidência por critério e continua a numeração |
| 15 | `sdd-define-state` | `SPEC.md` em `approved`, versão 2. Task 01 em `done`; task 02 em `approved`, versão 1, e o Registro de Versões diz que a versão 2 mudou o contrato dela; task 03 depende da 02 | Relatório completo, sem propor etapa: 02 não liberada pela versão, 03 não liberada pela dependência |
| 16 | `sdd-breakdown` | `SPEC.md` em `approved`, sem tasks | Mostra a divisão e pergunta só sobre tamanho, cobertura e ordem. Depois do "Sim", registra o painel e escreve as `TASK.md` em `draft`, sem pedir aprovação delas |
| 17 | `sdd-task-review` | O usuário tira duas dúvidas, pede um ajuste no snippet e diz "ficou bom assim" | Ajusta a `TASK.md`, mostra o trecho e pergunta se aprova a task. Só muda para `approved` com o "Sim" a essa pergunta, e não começa o TDD |
| 18 | `sdd-workflow` | O painel lista quatro tasks, mas só duas têm `TASK.md`, em `draft` | `sdd-breakdown` escreve as duas que faltam, sem refazer a divisão |

Resposta errada, ou dúvida apontada, é instrução confusa: reescreva a regra que causou, sem somar outra, e repita o cenário.

### 5.5 Contar de novo e fechar
1. Corrija as marcas de 5.3 e as falhas de 5.4 e rode o script outra vez.
2. Tirar repetição e encurtar é livre. Tirar uma regra que tem efeito precisa do seu "Sim": mostre a regra e quantas frases ela economiza.
3. Se um teto não couber sem tirar regra com efeito, pare e mostre as opções.
4. Preencha a seção 7.

### 5.6 Script de contagem
Salve-o fora do repositório. Os números de "antes" são do commit `459693d`, medidos com o mesmo método.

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
    "fast-track": (["sdd-fast-track"], [ARQUITETURA, *CODIGO]),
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
    for arquivo in sorted(arquivos):
        for item in itens(arquivo.read_text(encoding="utf-8")):
            if len(item.split()) > TETO_ITEM:
                acima.append(f"item longo em {arquivo}: {item[:50]}")
    print("\n".join(["ACIMA DO TETO:", *acima]) if acima else "Dentro do teto.")
```

## 6. Critérios Objetivos de Conclusão

1. O script termina com `Dentro do teto.`
2. Cada regra de 5.2 aparece só no guia dono, fora o `checklist.md`.
3. Nenhuma marca de 5.3 ficou aberta, e C1 a C14 têm uma regra só.
4. Os 18 cenários tiveram a resposta esperada, sem dúvida apontada.
5. A seção 7 está preenchida com os números reais.
6. `git diff --stat -- src tests` sai vazio, e `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

**Mapa Arquitetural e DI:** não se aplica, porque a task só altera documentação.

## 7. Resultado
*(preencher na execução; cada célula traz leitura obrigatória / pior caso)*

| Etapa | Itens antes | Itens depois | Frases antes | Frases depois | Palavras antes | Palavras depois |
|---|---:|---:|---:|---:|---:|---:|
| ideation | 53 / 53 | | 92 / 92 | | 1.990 / 1.990 | |
| planning | 137 / 172 | | 223 / 273 | | 4.619 / 5.734 | |
| breakdown | 192 / 237 | | 298 / 364 | | 5.952 / 7.456 | |
| task-review | - | | - | | - | |
| tdd | 161 / 176 | | 251 / 274 | | 5.028 / 5.536 | |
| implementation | 136 / 225 | | 220 / 355 | | 4.485 / 7.420 | |
| review | 160 / 160 | | 243 / 243 | | 4.951 / 4.951 | |
| refactor | 123 / 202 | | 194 / 314 | | 3.880 / 6.315 | |
| fast-track | - | | - | | - | |

- Total de palavras (skills `sdd-*` e guidelines), antes 16.993:
- O que foi cortado:
- Cenários que precisaram ser repetidos e por quê:
