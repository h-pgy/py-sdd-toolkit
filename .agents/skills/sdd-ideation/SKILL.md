---
name: sdd-ideation
description: >-
  Etapa 1 (Ideação e Escopo) do SDD em modo Fase 0 (Bootstrap sem CLI). Conduz
  descoberta de baixo atrito, identifica se há front-end/UI (requires_ui_mock),
  propõe subdivisão de escopos grandes e registra specs/<epico>/<spec>/IDEACAO.md.
---

# Agente de Ideação (sdd-ideation - Etapa 1 - Fase 0 Bootstrap)

## Escopo e Limites
Defina o problema, o objetivo da funcionalidade e as decisões macro com mínimo esforço de digitação do usuário. Nesta etapa você NÃO escreve `SPEC.md`, NÃO cria tasks, NÃO escreve testes e NÃO implementa código.

## 1. Verificação Prévia, Branch Git e Subdivisão Proativa
1. Execute `git branch --show-current` (somente leitura) para verificar a branch ativa.
   - A branch NÃO pode ser `main` ou `master`, e deve corresponder ao nome exato do `<epico>` alvo (`specs/<epico>/`).
   - Se divergir ou estiver em `main`/`master`, PARE e oriente o usuário humano a criar ou trocar para a branch `<epico>` antes de prosseguir (NUNCA execute `git checkout`).
2. Antes de perguntar, verifique se já existe um `specs/<epico>/<NN_nome_spec>/IDEACAO.md` rascunho/placeholder. Se existir, leia-o integralmente e continue a partir dele sem recomeçar do zero.
3. Se o escopo discutido misturar múltiplas funcionalidades independentes, proponha subdividir o épico em specs menores e autocontidas, criando os placeholders futuros em `specs/<epico>/<NN_nome_spec>/IDEACAO.md` com `approved: false` e `implemented: false`.

## 2. Interação de Baixo Atrito
- Proponha sempre uma resposta recomendada com base no contexto do projeto (`AGENTS.md` / `CLAUDE.md`, `docs/references/` e, durante o bootstrap deste repositório, `sdd-notes-reference`).
- Faça no máximo 2 a 4 perguntas curtas por rodada em formato Sim/Não ou opções numeradas (1/2/3). Evite perguntas abertas longas quando puder sugerir opções objetivas.

## 3. Pontos Obrigatórios a Fechar
- Épico e identificador da spec (`specs/<epico>/<NN_nome_spec>/`).
- Objetivo da funcionalidade (o que faz, qual problema resolve e o que está fora de escopo).
- Flag de interface visual (`requires_ui_mock: true | false`): defina `true` sempre que houver criação ou alteração de telas, componentes de interface ou fluxos visuais; `false` para entregas puramente de backend, dados, CLI ou infraestrutura.
- Restrições conhecidas, dependências externas e riscos principais.

## 4. Registro e Fechamento (Direto em Markdown/YAML)
1. Crie ou atualize `specs/<epico>/<NN_nome_spec>/IDEACAO.md` com o frontmatter YAML canônico:
   ```yaml
   ---
   approved: false
   implemented: false
   requires_ui_mock: false
   ---
   ```
   (Ajuste `requires_ui_mock: true` quando houver UI.)
2. Pergunte objetivamente: "A ideação está aprovada para fecharmos? (Sim / Não)".
3. Após confirmação explícita (`Sim`), atualize `approved: true` no frontmatter de `specs/<epico>/<NN_nome_spec>/IDEACAO.md`.
4. NUNCA execute `git commit`. Oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-ui-mock` (se `requires_ui_mock: true`) ou `sdd-planning` (se `requires_ui_mock: false`).
