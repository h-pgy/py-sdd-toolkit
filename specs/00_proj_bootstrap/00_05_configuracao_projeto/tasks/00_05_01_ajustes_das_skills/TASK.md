---
status: done
task_type: chore
spec_version: 1
depends_on: []
allowed_existing_files:
  - .agents/skills/sdd-workflow/SKILL.md
  - .agents/skills/sdd-breakdown/SKILL.md
---

# Task 01: Ajustes das skills

## 1. Objetivo
Deixar as skills prontas para ir a outros projetos (seção 4.8 da [SPEC.md](../../SPEC.md)):
- criar a `sdd-architecture-doc-check`;
- tirar a repetição do gate comum na mesma sessão;
- acabar com o ciclo entre `sdd-breakdown` e `sdd-planning`.

## 2. Código relacionado
- `.agents/skills/sdd-workflow/SKILL.md:32`: o gate comum.
- `.agents/skills/sdd-breakdown/SKILL.md:91`: a linha que remete ao `sdd-planning`.
- `.agents/skills/sdd-planning/SKILL.md`, seção 3, item 4: o texto que o breakdown passa a ter.
- `.agents/skills/sdd-architecture-check/SKILL.md`: modelo de tamanho e forma. Ela confere código; a nova confere o documento.

## 3. Arquivos
```text
.agents/skills/
├── sdd-architecture-doc-check/
│   └── SKILL.md             # [C] a skill nova
├── sdd-workflow/SKILL.md    # [A] o gate já conferido não se repete
└── sdd-breakdown/SKILL.md   # [A] a seção 5 diz como tratar as outras specs
```

## 4. Conteúdo

**Skill nova.** Só escreve com o "Sim", e só no documento do projeto.

```markdown
---
name: sdd-architecture-doc-check
description: >-
  Compara guidelines/project/architecture.md com todos os guias de
  guidelines/py_sdd_toolkit/, lista cada contradição com arquivo:linha e propõe
  o ajuste. Só escreve com o "Sim" do usuário. Não confere código: isso é
  sdd-architecture-check. Acione depois do configure-project ou sob demanda.
---

# Revisão do documento de arquitetura (`sdd-architecture-doc-check`)

## 1. Limites
- Só confere o documento. Código é com `sdd-architecture-check`.
- Regra própria do projeto não é contradição. Contradição é o que um guia do SDD proíbe ou define de outro jeito.
- Não altere nada em `guidelines/py_sdd_toolkit/`.

## 2. Comparar
1. Se `guidelines/project/architecture.md` não existe, diga isso e encerre. Não o crie: isso é do `configure-project`.
2. Leia-o inteiro e leia todos os `.md` de `guidelines/py_sdd_toolkit/`, inclusive os das subpastas.
3. Confira se o documento cita o padrão de arquitetura e as convenções de código.
4. Compare cada regra dele com os guias: camadas, dependências, nomes de pasta, contratos base, convenções de código e testes.
5. Aponte também a regra de um guia copiada no documento: a cópia envelhece.

## 3. Propor
1. Liste os achados na tabela abaixo, com o caminho completo dos dois arquivos. Sem achado, diga isso e encerre.
2. Pergunte "Aplico estes ajustes?" e só escreva os que o usuário aceitar.

| Onde (`arquivo:linha`) | O que diz | O que o guia diz (`arquivo:linha`) | Ajuste proposto |
|---|---|---|---|
```

**Gate comum**, em `sdd-workflow`, seção 3. A frase "Se algum `status` mudar depois e ainda houver decisão ou ação na mesma sessão, acione-a de novo." dá lugar a:

> Na mesma sessão, o relatório vale enquanto nenhum `status`, branch ou commit mudar: não o peça de novo ao passar de uma skill para outra. Se algo mudou e ainda há decisão ou ação, acione-a de novo. As condições próprias da etapa são sempre conferidas.

**`sdd-breakdown`, seção 5**, em "Contrato que muda". O último item passa a ser:

> - Com o "Sim", ponha a `SPEC.md` em `approved`. Ponha em `needs_review` as outras specs abertas cujo contrato ou premissa mudou, anote no Registro de Versões de cada uma a origem e o que mudou, e liste-as ao usuário. Só então proponha a divisão.

O `sdd-planning` continua remetendo ao breakdown, agora em uma direção só.

## 5. Critérios de conclusão
- [x] A skill nova existe, o `name` é igual ao da pasta e o texto segue a seção 4.8 da `SPEC.md`.
- [x] `grep -n "sdd-planning" .agents/skills/sdd-breakdown/SKILL.md` não mostra remissão a uma seção dele.
- [x] O gate comum diz quando o relatório da sessão ainda vale e que as condições da etapa são sempre conferidas.
- [x] Nenhuma outra linha das duas skills mudou (`git diff`).
- [x] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
