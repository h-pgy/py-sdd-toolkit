# Skill Abstrata: sdd-ui-mock (Etapa 1.5 - Atomic Design e Mock Visual SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-ui-mock, #atomic-design, #design-system, #frontend, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel e agnostica de stack da skill `sdd-ui-mock` empacotada no `py-sdd-toolkit`, incorporando a metodologia completa de Atomic Design (Camada 0 de tokens minimos + 5 camadas), desacoplando restricoes especificas de plataforma para `docs/references/design-system.md` e adiando a promocao efetiva ao catalogo vivo do Design System para depois da aprovacao do `sdd-planning`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-ui-mock
description: >-
  Etapa 1.5 condicional (Mock Visual e Atomic Design) do SDD. Acione quando
  IDEACAO.md estiver aprovado com requires_ui_mock: true. Valida reuso do
  Design System, aplica as 5 camadas do Atomic Design + tokens minimos e gera
  MOCK.md e mock.html antes do planning.
---

# Agente de Prototipacao Visual e Atomic Design (sdd-ui-mock - Etapa 1.5)

## 1. Pre-Condicao Obrigatoria
1. Execute `sdd gate <spec_dir> --stage mock`. Se o gate falhar (`IDEACAO.md` nao aprovado ou `requires_ui_mock: false`), pare imediatamente.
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
1. Gere `mock.html` (navegavel, exibindo a pagina realista e os estados obrigatorios) e `MOCK.md` contendo: inventario de reuso por camada, delta de novos itens propostos, mapeamento de tokens e checklist de aderencia aos guardrails do projeto.
2. NAO altere ainda o catalogo vivo do Design System do projeto nesta etapa. Os itens novos permanecem registrados apenas como delta em `MOCK.md` ate a consolidacao e aprovacao da `SPEC.md` em `sdd-planning`, evitando poluicao do catalogo caso restricoes tecnicas exijam revisao do mock.
3. Apresente o mock ao usuario e pergunte objetivamente se esta aprovado (`Sim / Nao`) ou se deseja ajustes pontuais.
4. Apos confirmacao explicita (`Sim`):
   - Execute `sdd approve <spec_dir>/MOCK.md`.
   - Oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-planning`.
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
