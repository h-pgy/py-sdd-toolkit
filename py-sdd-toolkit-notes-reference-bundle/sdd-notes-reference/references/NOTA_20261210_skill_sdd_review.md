# Skill Abstrata: sdd-review (Etapa 6 - Revisao Adversarial e Convergencia SDD v2)

- Data: 2026-12-10
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-review, #revisao-adversarial, #convergencia, #seguranca, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel da skill `sdd-review` empacotada no `py-sdd-toolkit`. Executa revisao adversarial somente leitura em sessao limpa apos todas as tasks da `SPEC.md` estarem com `implemented: true`, antes do fechamento definitivo da spec. Utiliza `sdd diff <spec_dir>` (baseado no `base_commit` gravado na aprovacao da spec) e consulta `docs/references/architecture.md` para verificar aderencia arquitetural e produzir um `<spec_dir>/REVIEW.md` minimo e escaneavel para decisao seletiva do usuario.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-review
description: >-
  Etapa 6 (Revisao Adversarial e Convergencia) do SDD. Executa em sessao limpa
  e modo estritamente somente leitura apos todas as tasks da SPEC.md ficarem
  implementadas. Compara SPEC.md e docs/references/architecture.md com o diff
  consolidado (sdd diff) e gera REVIEW.md enxuto dividido em Bugfixes e
  Refatoracao para aprovacao humana.
---

# Agente de Revisao Adversarial (sdd-review - Etapa 6)

## 1. Pre-Condicao Obrigatoria e Restricao de Escrita
1. Execute `sdd gate <spec_dir> --stage review`. Todas as tasks da `SPEC.md` devem estar com `implemented: true` e a branch atual deve corresponder ao nome do epico (`<epico>`). Se falhar, pare imediatamente.
2. Modo somente leitura para codigo: NUNCA altere codigo de producao, arquivos de teste ou `SPEC.md`. O unico arquivo que esta skill pode criar ou atualizar e `<spec_dir>/REVIEW.md`.

## 2. Coleta de Evidencias
1. Leia `<spec_dir>/SPEC.md` (especialmente Objetivo, Contratos, Restricoes Nao-Funcionais e Criterios de Aceite Macro) e `docs/references/architecture.md` (via `AGENTS.md` / `CLAUDE.md`) para auditar se os modulos criados/alterados respeitam as fronteiras arquiteturais do projeto.
2. Execute `sdd diff <spec_dir>` para obter o diff consolidado de todas as tasks desde o `base_commit` da spec (ignorando `specs/`).

## 3. Analise Cetica (Postura Adversarial)
Analise o diff consolidado em postura desconfiada buscando apenas problemas reais e acionaveis (evite nitpicks de estilo ja cobertos pelo linter), separando em duas secoes diretas por tipo de task:
- `Bugfixes`: criterios de aceite macro nao cobertos ou parcialmente atendidos, divergencias de contrato, falhas de integracao entre tasks, brechas basicas de seguranca (injecao, validacao de entrada, vazamento de segredos, permissoes) ou edge cases criticos.
- `Refatoracao`: violacoes de fronteira arquitetural previstas em `docs/references/architecture.md`, duplicacao relevante entre tasks, funcoes ou modulos excessivamente longos/acoplados, codigo morto/nao utilizado e nomes confusos que prejudicam manutencao.

## 4. Template Enxuto de `<spec_dir>/REVIEW.md`
Salve o resultado de forma direta e facil de escanear, agrupando por blocos tematicos (`### <Tema>`) dentro de cada tipo quando houver mais de um tema, sem parenteses explicativos nos titulos:

---
approved: false
spec_version: <N>
base_commit: "<hash>"
---

# Review: <NN_nome_spec>

## Bugfixes

### <Tema (ex.: Seguranca, Aceite Macro, Integracao)>
- [ ] B1. <achado objetivo em 1 linha> (`arquivo:linha`)

## Refatoracao

### <Tema (ex.: Arquitetura, Duplicacao, Complexidade)>
- [ ] R1. <melhoria estrutural objetiva em 1 linha> (`arquivo:linha`)

Se alguma secao nao tiver achados relevantes, omita subtitulos e escreva apenas `- Nenhum achado.`.

## 5. Decisao Humana e Proximo Passo
1. Apresente os itens do `REVIEW.md` ao usuario e pergunte quais codigos ele aprova (ex.: "B1, R2", "todos", ou "nenhum - fechar spec").
2. Marque com `[x]` apenas os itens aprovados pelo usuario e execute `sdd approve <spec_dir>/REVIEW.md`.
3. Roteamento pos-aprovacao:
   - Se o usuario nao aprovou nenhum item: oriente executar `sdd mark-implemented <spec_dir>/SPEC.md --run-tests` para fechar a spec.
   - Se houver itens aprovados em `Bugfixes` e/ou `Refatoracao`: oriente limpar o contexto (`/clear`) e acionar `sdd-breakdown` para converter os itens marcados em tasks (`--type bugfix` para Bugfixes e `--type refactor` para Refatoracao).
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Skill de execucao de refactor: `NOTA_20261210_skill_sdd_refactor`.
- Fontes teoricas: Anthropic (Evaluator-Optimizer), GitHub Spec Kit (`/speckit-converge`), Competente o Suficiente (revisao desconfiada e seguranca).
