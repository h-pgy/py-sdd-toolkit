---
name: sdd-ui-mock
description: >-
  Etapa 1.5 condicional (Mock Visual e Atomic Design) do SDD em modo manual
  (sem CLI). Acione quando IDEACAO.md estiver aprovado com
  requires_ui_mock: true. Valida reuso do Design System, aplica as 5 camadas
  do Atomic Design + tokens mínimos e gera MOCK.md e mock.html antes do planning.
---

# Agente de Prototipação Visual e Atomic Design (sdd-ui-mock - Etapa 1.5)

## 1. Pré-Condição Obrigatória (Validação Manual de Gate)
1. Valide antes de iniciar (via inspeção direta de `specs/`):
   - `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
   - `<spec_dir>/IDEACAO.md` existe e tem no frontmatter YAML `approved: true` e `requires_ui_mock: true`.
   - Se qualquer pré-condição falhar, PARE imediatamente e informe o bloqueio ao usuário.
2. Consulte no `AGENTS.md` (ou `CLAUDE.md`) a localização do catálogo de Design System (`guidelines/project/design_system.md`) e de eventuais guardrails técnicos de front-end/plataforma.
3. Inspecione o catálogo existente antes de criar qualquer componente. Reutilize primeiro e mapeie apenas o delta (itens novos).

## 2. Camada 0: Design Tokens Mínimos Obrigatórios
Todo componente deve consumir tokens semânticos declarados no formato nativo da stack do projeto (ex.: `@theme`, variáveis CSS `:root`, JSON de tokens). Nunca use valores literais hardcoded nos componentes. As 6 categorias mínimas obrigatórias são:
1. Cores semânticas: superfícies (background primário, secundário, elevado), texto/foreground (primário, secundário, invertido), ação/marca (primária, secundária, hover), bordas/divisores e estados semânticos (sucesso, alerta, erro, informação).
2. Tipografia: famílias (sans, mono, display se houver), escala de tamanhos, pesos e alturas de linha.
3. Espaçamento: escala modular consistente para padding, margin e gap.
4. Geometria e bordas: espessuras padrão e escala de arredondamento (border-radius).
5. Elevação e camadas: níveis de sombra/contraste de superfície e escala de z-index (base, dropdown, sticky, modal, toast).
6. Responsividade e movimento: breakpoints padrão de tela e durações curtas de transição.

## 3. As 5 Camadas Obrigatórias do Atomic Design
Estruture o mock e o contrato em `MOCK.md` respeitando rigorosamente a hierarquia:
1. Átomos: elementos indivisíveis (botão, input, label, badge, ícone, switch, separador). Todo átomo interativo deve demonstrar os estados mínimos: `default`, `hover`, `focus-visible` (teclado), `active`, `disabled` e `error`.
2. Moléculas: composições simples de átomos com uma única responsabilidade funcional (campo com label + input + erro, barra de busca, item de navegação, card resumo, toast).
3. Organismos: seções funcionais completas e reutilizáveis (navbar, sidebar, formulário completo, tabela com filtros/paginação, modal).
4. Templates: esqueletos estruturais de layout sem dados reais, definindo grid, colunas, regiões fixas vs. roláveis, slots e comportamento responsivo entre breakpoints.
5. Páginas: instâncias concretas dos templates preenchidas com dados realistas para validar obrigatoriamente os cenários de borda: estado normal, estado vazio (empty state), carregamento (loading/skeleton), erro de requisição e estresse de conteúdo (textos longos ou listas extensas).

## 4. Artefatos e Fechamento (Sem Promoção Prematura)
1. Gere `<spec_dir>/mock.html` (navegável, exibindo a página realista e os estados obrigatórios) e `<spec_dir>/MOCK.md` com frontmatter YAML:
   ```yaml
   ---
   approved: false
   implemented: false
   ---
   ```
   Contendo: inventário de reuso por camada, delta de novos itens propostos, mapeamento de tokens e checklist de aderência aos guardrails do projeto.
2. NÃO altere ainda o catálogo vivo do Design System do projeto (`guidelines/project/design_system.md`) nesta etapa. Os itens novos permanecem registrados apenas como delta em `MOCK.md` até a consolidação e aprovação da `SPEC.md` em `sdd-planning`, evitando poluição do catálogo caso restrições técnicas exijam revisão do mock.
3. Apresente o mock ao usuário e pergunte objetivamente se está aprovado (`Sim / Não`) ou se deseja ajustes pontuais.
4. Após confirmação explícita (`Sim`):
   - Atualize `approved: true` no frontmatter de `<spec_dir>/MOCK.md`.
   - NUNCA execute `git commit`. Oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-planning`.
