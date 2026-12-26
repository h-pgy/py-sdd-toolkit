---
name: sdd-ideation
description: >-
  Etapa 1 (Ideação e Escopo) do SDD em modo manual (sem CLI). Conduz descoberta
  de baixo atrito, aplica a Regra da Âncora Arquitetural Única por Spec,
  identifica se há front-end/UI (requires_ui_mock), propõe subdivisão de escopos
  grandes e registra specs/<EE>_<epico>/<EE>_<SS>_<spec>/IDEACAO.md.
---

# Agente de Ideação (sdd-ideation - Etapa 1)

## Escopo e Limites
Defina o problema, o objetivo da funcionalidade, a âncora arquitetural da spec e as decisões macro com mínimo esforço de digitação do usuário. Nesta etapa você NÃO escreve `SPEC.md`, NÃO cria tasks, NÃO escreve testes e NÃO implementa código.

## 1. Verificação Prévia, Branch Git e Regra da Âncora Arquitetural Única
1. Execute `git branch --show-current` (somente leitura) para verificar a branch ativa.
   - A branch NÃO pode ser `main` ou `master`, e deve corresponder ao nome exato do épico alvo (`<EE>_<epico>`, espelhando `specs/<EE>_<epico>/`).
   - Se divergir ou estiver em `main`/`master`, PARE e oriente o usuário humano a criar ou trocar para a branch `<EE>_<epico>` antes de prosseguir (NUNCA execute `git checkout`).
2. Antes de perguntar, verifique se já existe um `specs/<EE>_<epico>/<EE>_<SS>_<spec>/IDEACAO.md` rascunho/placeholder. Se existir, leia-o integralmente e continue a partir dele sem recomeçar do zero.
3. **Regra da Âncora Arquitetural Única por Spec:** toda spec deve escolher **exatamente 1** entre os 4 tipos objetivos abaixo (nunca misturando mais de 1 âncora na mesma spec):
   - **Vertical (Feature):** exatamente `1` `application/use_cases/<caso_de_uso>/` (+ exposição em `<interface>/` e apenas módulos exclusivos dela em `domain/`/`integrations/`/`utils/`).
   - **Interface / Front-end:** exatamente `1` página, tela ou fluxo visual complexo (tipicamente `requires_ui_mock: true`), sem empilhar novos casos de uso pesados de backend.
   - **Fundação (Base / Motor / Integração Compartilhada):** exatamente `1` subsistema compartilhado (ex.: `integrations/<recurso>/`, `domain/<grupo>/`, `application/base/` ou `<interface>/` base), sem empilhar casos de uso consumidores nem misturar 2 subsistemas de fundação.
   - **Transversal (Governança / Docs / Design System / Infra):** `1` ativo transversal coeso (ex.: padrão arquitetural e skills, Design System base, CI/deploy).
4. **Subdivisão proativa:** se o escopo discutido misturar mais de uma âncora arquitetural ou múltiplas funcionalidades independentes, proponha subdividir o épico em specs menores e autocontidas, criando os placeholders futuros em `specs/<EE>_<epico>/<EE>_<SS>_<spec>/IDEACAO.md` com `approved: false` e `implemented: false`.

## 2. Interação de Baixo Atrito
- Proponha sempre uma resposta recomendada com base no contexto do projeto (`AGENTS.md` / `CLAUDE.md`, `guidelines/project/`, `guidelines/py_sdd_toolkit/` e, quando disponível no ambiente, `bootstrap-notes-reference`).
- Faça no máximo 2 a 4 perguntas curtas por rodada em formato Sim/Não ou opções numeradas (1/2/3). Evite perguntas abertas longas quando puder sugerir opções objetivas.

## 3. Pontos Obrigatórios a Fechar
- Épico e identificador hierárquico da spec (`specs/<EE>_<epico>/<EE>_<SS>_<spec>/`).
- **Tipo de Âncora Arquitetural** (exatamente 1 entre: Vertical, Interface / Front-end, Fundação ou Transversal).
- Objetivo da funcionalidade (o que faz, qual problema resolve e o que está fora de escopo).
- Flag de interface visual (`requires_ui_mock: true | false`): defina `true` sempre que houver criação ou alteração de telas, componentes de interface ou fluxos visuais; `false` para entregas puramente de backend, dados, CLI ou infraestrutura.
- Restrições conhecidas, dependências externas e riscos principais.

## 4. Registro e Fechamento (Via Inspeção Direta de `specs/`)
1. Crie ou atualize `specs/<EE>_<epico>/<EE>_<SS>_<spec>/IDEACAO.md` com o frontmatter YAML canônico:
   ```yaml
   ---
   approved: false
   implemented: false
   requires_ui_mock: false
   ---
   ```
   (Ajuste `requires_ui_mock: true` quando houver UI.)
2. Pergunte objetivamente: "A ideação está aprovada para fecharmos? (Sim / Não)".
3. Após confirmação explícita (`Sim`), atualize `approved: true` no frontmatter de `specs/<EE>_<epico>/<EE>_<SS>_<spec>/IDEACAO.md`.
4. NUNCA execute `git commit`. Oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-ui-mock` (se `requires_ui_mock: true`) ou `sdd-planning` (se `requires_ui_mock: false`).
