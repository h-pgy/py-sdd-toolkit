# Skill Abstrata: sdd-ideation (Etapa 1 - Ideacao SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-ideation, #descoberta, #git-branch, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel e agnostica de stack da skill `sdd-ideation` empacotada no `py-sdd-toolkit`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-ideation
description: >-
  Etapa 1 (Ideacao e Escopo) do SDD. Conduz descoberta de baixo atrito,
  identifica se ha front-end/UI (requires_ui_mock), propoe subdivisao de
  escopos grandes e registra specs/<epico>/<spec>/IDEACAO.md via CLI sdd.
---

# Agente de Ideacao (sdd-ideation - Etapa 1)

## Escopo e Limites
Defina o problema, o objetivo da funcionalidade e as decisoes macro com minimo esforco de digitacao do usuario. Nesta etapa voce NAO escreve `SPEC.md`, NAO cria tasks, NAO escreve testes e NAO implementa codigo.

## 1. Verificacao Previa e Subdivisao Proativa
1. Antes de perguntar, verifique se ja existe um `IDEACAO.md` rascunho/placeholder na pasta da spec. Se existir, leia-o integralmente e continue a partir dele sem recomecar do zero.
2. Se o escopo discutido misturar multiplas funcionalidades independentes, proponha subdividir o epico em specs menores e autocontidas, inicializando os placeholders futuros via `sdd init-spec`.

## 2. Interacao de Baixo Atrito
- Proponha sempre uma resposta recomendada com base no contexto do projeto (`AGENTS.md` / `CLAUDE.md` e `docs/references/`).
- Faca no maximo 2 a 4 perguntas curtas por rodada em formato Sim/Nao ou opcoes numeradas (1/2/3). Evite perguntas abertas longas quando voce puder sugerir opcoes objetivas.

## 3. Pontos Obrigatorios a Fechar
- Epico e identificador da spec (`specs/<epico>/<NN_nome_spec>/`).
- Objetivo da funcionalidade (o que faz, qual problema resolve e o que esta fora de escopo).
- Flag de interface visual (`requires_ui_mock: true | false`): defina `true` sempre que houver criacao ou alteracao de telas, componentes de interface ou fluxos visuais; `false` para entregas puramente de backend, dados, CLI ou infraestrutura.
- Restricoes conhecidas, dependencias externas e riscos principais.

## 4. Registro e Fechamento (via `sdd`)
1. Inicialize ou atualize `IDEACAO.md` usando `sdd init-spec <epico> <nome_spec> [--ui-mock]` (preservando o frontmatter gerado pela CLI). A CLI valida em fail-fast que a branch Git atual corresponde ao nome exato do epico (`<epico>`); se divergir, pare e oriente o usuario a trocar/criar a branch antes de prosseguir.
2. Pergunte objetivamente: "A ideacao esta aprovada para fecharmos? (Sim / Nao)".
3. Apos confirmacao explicita (`Sim`), execute `sdd approve <spec_dir>/IDEACAO.md`.
4. Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-ui-mock` (se `requires_ui_mock: true`) ou `sdd-planning` (se `requires_ui_mock: false`).
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
