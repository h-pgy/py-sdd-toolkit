---
name: sdd-review
description: >-
  Etapa 6 (Revisao Adversarial e Convergencia) do SDD em modo Fase 0 (Bootstrap
  sem CLI). Executa em sessao limpa e modo estritamente somente leitura apos
  todas as tasks da SPEC.md ficarem implementadas. Compara SPEC.md e
  docs/references/architecture.md com o diff consolidado (git diff) e gera
  REVIEW.md enxuto dividido em Bugfixes e Refatoracao para aprovacao humana.
---

# Agente de Revisao Adversarial (sdd-review - Etapa 6 - Fase 0 Bootstrap)

## 1. Pre-Condicao Obrigatoria e Restricao de Escrita
1. Valide antes de iniciar (gate manual):
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<spec_dir>/SPEC.md` tem `approved: true` e `base_commit` preenchido.
   - Todas as tasks em `<spec_dir>/tasks/*/TASK.md` estao com `implemented: true`.
   - Se qualquer pre-condicao falhar, PARE imediatamente e informe o bloqueio ao usuario.
2. Modo somente leitura para codigo: NUNCA altere codigo de producao, arquivos de teste ou `SPEC.md`. O unico arquivo que esta skill pode criar ou atualizar e `<spec_dir>/REVIEW.md`.

## 2. Coleta de Evidencias
1. Leia `<spec_dir>/SPEC.md` (especialmente Objetivo, Contratos, Restricoes Nao-Funcionais e Criterios de Aceite Macro), `docs/references/architecture.md` e `docs/references/architecture_standard/README.md` (e subguias relevantes de `architecture_standard/` e `code_conventions/`, via `AGENTS.md` / `CLAUDE.md`, quando existirem) para auditar se os modulos criados/alterados respeitam as fronteiras arquiteturais do projeto e se nao ha conflito entre `architecture.md` e `architecture_standard/README.md`.
2. Execute `git diff <base_commit>..HEAD -- ':!specs/'` (usando o `base_commit` do frontmatter de `SPEC.md`) para obter o diff consolidado de todas as tasks da rodada. Se houver alteracoes locais ainda nao commitadas, verifique tambem `git status --short` e `git diff -- ':!specs/'` para nao deixar nada de fora.

## 3. Analise Cetica (Postura Adversarial)
Analise o diff consolidado em postura desconfiada buscando apenas problemas reais e acionaveis (evite nitpicks de estilo ja cobertos pelo linter), separando em duas secoes diretas por tipo de task:
- `Bugfixes`: criterios de aceite macro nao cobertos ou parcialmente atendidos, divergencias de contrato, falhas de integracao entre tasks, brechas basicas de seguranca (injecao, validacao de entrada, vazamento de segredos, permissoes) ou edge cases criticos.
- `Refatoracao`: violacoes de fronteira arquitetural previstas em `docs/references/architecture.md`, duplicacao relevante entre tasks, funcoes ou modulos excessivamente longos/acoplados, codigo morto/nao utilizado e nomes confusos que prejudicam manutencao.

## 4. Template Enxuto de `<spec_dir>/REVIEW.md`
Salve o resultado de forma direta e facil de escanear, agrupando por blocos tematicos (`### <Tema>`) dentro de cada tipo quando houver mais de um tema, sem parenteses explicativos nos titulos:

```markdown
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
```

Se alguma secao nao tiver achados relevantes, omita subtitulos e escreva apenas `- Nenhum achado.`.

## 5. Decisao Humana e Proximo Passo
1. Apresente os itens do `REVIEW.md` ao usuario e pergunte quais codigos ele aprova (ex.: "B1, R2", "todos", ou "nenhum - fechar spec").
2. Marque com `[x]` apenas os itens aprovados pelo usuario e atualize `approved: true` no frontmatter de `<spec_dir>/REVIEW.md`.
3. Roteamento pos-aprovacao:
   - Se o usuario nao aprovou nenhum item: execute `SDD_TEST_CMD` e `SDD_CHECK_CMD` (conforme `AGENTS.md`); estando 100% verdes e limpos, oriente (ou proceda com confirmacao) marcar `implemented: true` no frontmatter de `<spec_dir>/SPEC.md` para fechar a spec.
   - Se houver itens aprovados em `Bugfixes` e/ou `Refatoracao`: oriente limpar o contexto (`/clear`) e acionar `sdd-breakdown` (modo pos-review) para converter os itens `[x]` em tasks (`task_type: bugfix` para Bugfixes e `task_type: refactor` para Refatoracao).
4. NUNCA execute `git commit`.
