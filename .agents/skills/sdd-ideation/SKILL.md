---
name: sdd-ideation
description: >-
  Etapa 1 (Ideacao e Escopo) do SDD em modo Fase 0 (Bootstrap sem CLI). Conduz
  descoberta de baixo atrito, identifica se ha front-end/UI (requires_ui_mock),
  propoe subdivisao de escopos grandes e registra specs/<epico>/<spec>/IDEACAO.md.
---

# Agente de Ideacao (sdd-ideation - Etapa 1 - Fase 0 Bootstrap)

## Escopo e Limites
Defina o problema, o objetivo da funcionalidade e as decisoes macro com minimo esforco de digitacao do usuario. Nesta etapa voce NAO escreve `SPEC.md`, NAO cria tasks, NAO escreve testes e NAO implementa codigo.

## 1. Verificacao Previa, Branch Git e Subdivisao Proativa
1. Execute `git branch --show-current` (somente leitura) para verificar a branch ativa.
   - A branch NAO pode ser `main` ou `master`, e deve corresponder ao nome exato do `<epico>` alvo (`specs/<epico>/`).
   - Se divergir ou estiver em `main`/`master`, PARE e oriente o usuario humano a criar ou trocar para a branch `<epico>` antes de prosseguir (NUNCA execute `git checkout`).
2. Antes de perguntar, verifique se ja existe um `specs/<epico>/<NN_nome_spec>/IDEACAO.md` rascunho/placeholder. Se existir, leia-o integralmente e continue a partir dele sem recomecar do zero.
3. Se o escopo discutido misturar multiplas funcionalidades independentes, proponha subdividir o epico em specs menores e autocontidas, criando os placeholders futuros em `specs/<epico>/<NN_nome_spec>/IDEACAO.md` com `approved: false` e `implemented: false`.

## 2. Interacao de Baixo Atrito
- Proponha sempre uma resposta recomendada com base no contexto do projeto (`AGENTS.md` / `CLAUDE.md`, `docs/references/` e, durante o bootstrap deste repositorio, `sdd-notes-reference`).
- Faca no maximo 2 a 4 perguntas curtas por rodada em formato Sim/Nao ou opcoes numeradas (1/2/3). Evite perguntas abertas longas quando puder sugerir opcoes objetivas.

## 3. Pontos Obrigatorios a Fechar
- Epico e identificador da spec (`specs/<epico>/<NN_nome_spec>/`).
- Objetivo da funcionalidade (o que faz, qual problema resolve e o que esta fora de escopo).
- Flag de interface visual (`requires_ui_mock: true | false`): defina `true` sempre que houver criacao ou alteracao de telas, componentes de interface ou fluxos visuais; `false` para entregas puramente de backend, dados, CLI ou infraestrutura.
- Restricoes conhecidas, dependencias externas e riscos principais.

## 4. Registro e Fechamento (Direto em Markdown/YAML)
1. Crie ou atualize `specs/<epico>/<NN_nome_spec>/IDEACAO.md` com o frontmatter YAML canonico:
   ```yaml
   ---
   approved: false
   implemented: false
   requires_ui_mock: false
   ---
   ```
   (Ajuste `requires_ui_mock: true` quando houver UI.)
2. Pergunte objetivamente: "A ideacao esta aprovada para fecharmos? (Sim / Nao)".
3. Apos confirmacao explicita (`Sim`), atualize `approved: true` no frontmatter de `specs/<epico>/<NN_nome_spec>/IDEACAO.md`.
4. NUNCA execute `git commit`. Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-ui-mock` (se `requires_ui_mock: true`) ou `sdd-planning` (se `requires_ui_mock: false`).
