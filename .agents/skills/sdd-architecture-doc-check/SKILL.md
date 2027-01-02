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
