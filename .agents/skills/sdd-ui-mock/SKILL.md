---
name: sdd-ui-mock
description: >-
  Etapa 1.5 condicional (Mock Visual e Atomic Design) do SDD em modo Fase 0
  (Bootstrap sem CLI). Acione quando IDEACAO.md estiver aprovado com
  requires_ui_mock: true. Valida reuso do Design System, aplica as 5 camadas
  do Atomic Design + tokens minimos e gera MOCK.md e mock.html antes do planning.
---

# Agente de Prototipacao Visual e Atomic Design (sdd-ui-mock - Etapa 1.5 - Fase 0 Bootstrap)

## 1. Pre-Condicao Obrigatoria (Validacao Manual de Gate)
1. Valide antes de iniciar:
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<spec_dir>/IDEACAO.md` existe e tem no frontmatter YAML `approved: true` e `requires_ui_mock: true`.
   - Se qualquer pre-condicao falhar, PARE imediatamente e informe o bloqueio ao usuario.
2. Consulte no `AGENTS.md` (ou `CLAUDE.md`) a localizacao do catalogo de Design System (`docs/references/design-system.md`) e de eventuais guardrails tecnicos de front-end/plataforma.
3. Inspecione o catalogo existente antes de criar qualquer componente. Reutilize primeiro e mapeie apenas o delta (itens novos).

## 2. Camada 0: Design Tokens Minimos Obrigatorios
Todo componente deve consumir tokens semanticos declarados no formato nativo da stack do projeto (ex.: `@theme`, variaveis CSS `:root`, JSON de tokens). Nunca use valores literais hardcoded nos componentes. As 6 categorias minimas obrigatorias sao:
1. Cores semanticas: superficies (background primario, secundario, elevado), texto/foreground (primario, secundario, invertido), acao/marca (primaria, secundaria, hover), bordas/divisores e estados semanticos (sucesso, alerta, erro, informacao).
2. Tipografia: familias (sans, mono, display se houver), escala de tamanhos, pesos e alturas de linha.
3. Espacamento: escala modular consistente para padding, margin e gap.
4. Geometria e bordas: espessuras padrao e escala de arredondamento (border-radius).
5. Elevacao e camadas: niveis de sombra/contraste de superficie e escala de z-index (base, dropdown, sticky, modal, toast).
6. Responsividade e movimento: breakpoints padrao de tela e duracoes curtas de transicao.

## 3. As 5 Camadas Obrigatorias do Atomic Design
Estruture o mock e o contrato em `MOCK.md` respeitando rigorosamente a hierarquia:
1. Atomos: elementos indivisiveis (botao, input, label, badge, icone, switch, separador). Todo atomo interativo deve demonstrar os estados minimos: `default`, `hover`, `focus-visible` (teclado), `active`, `disabled` e `error`.
2. Moleculas: composicoes simples de atomos com uma unica responsabilidade funcional (campo com label + input + erro, barra de busca, item de navegacao, card resumo, toast).
3. Organismos: secoes funcionais completas e reutilizaveis (navbar, sidebar, formulario completo, tabela com filtros/paginacao, modal).
4. Templates: esqueletos estruturais de layout sem dados reais, definindo grid, colunas, regioes fixas vs. rolaveis, slots e comportamento responsivo entre breakpoints.
5. Paginas: instancias concretas dos templates preenchidas com dados realistas para validar obrigatoriamente os cenarios de borda: estado normal, estado vazio (empty state), carregamento (loading/skeleton), erro de requisicao e estresse de conteudo (textos longos ou listas extensas).

## 4. Artefatos e Fechamento (Sem Promocao Prematura)
1. Gere `<spec_dir>/mock.html` (navegavel, exibindo a pagina realista e os estados obrigatorios) e `<spec_dir>/MOCK.md` com frontmatter YAML:
   ```yaml
   ---
   approved: false
   implemented: false
   ---
   ```
   Contendo: inventario de reuso por camada, delta de novos itens propostos, mapeamento de tokens e checklist de aderencia aos guardrails do projeto.
2. NAO altere ainda o catalogo vivo do Design System do projeto nesta etapa. Os itens novos permanecem registrados apenas como delta em `MOCK.md` ate a consolidacao e aprovacao da `SPEC.md` em `sdd-planning`, evitando poluicao do catalogo caso restricoes tecnicas exijam revisao do mock.
3. Apresente o mock ao usuario e pergunte objetivamente se esta aprovado (`Sim / Nao`) ou se deseja ajustes pontuais.
4. Apos confirmacao explicita (`Sim`):
   - Atualize `approved: true` no frontmatter de `<spec_dir>/MOCK.md`.
   - NUNCA execute `git commit`. Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-planning`.
