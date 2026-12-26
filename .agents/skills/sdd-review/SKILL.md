---
name: sdd-review
description: >-
  Etapa 6 (Revisão Adversarial e Convergência) do SDD em modo manual (sem CLI).
  Executa em sessão limpa e modo estritamente somente leitura após todas as
  tasks da SPEC.md ficarem implementadas. Compara SPEC.md com o diff
  consolidado (git diff), aciona sdd-architecture-check para auditoria
  arquitetural e anti-overengineering e gera REVIEW.md enxuto dividido em
  Bugfixes e Refatoração para aprovação humana.
---

# Agente de Revisão Adversarial (sdd-review - Etapa 6)

## 1. Pré-Condição Obrigatória e Restrição de Escrita
1. Valide antes de iniciar (gate manual via inspeção direta de `specs/`):
   - `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
   - `<spec_dir>/SPEC.md` tem `approved: true` e `base_commit` preenchido.
   - Todas as tasks em `<spec_dir>/tasks/*/TASK.md` estão com `implemented: true`.
   - Se qualquer pré-condição falhar, PARE imediatamente e informe o bloqueio ao usuário.
2. Modo somente leitura para código: NUNCA altere código de produção, arquivos de teste ou `SPEC.md`. O único arquivo que esta skill pode criar ou atualizar é `<spec_dir>/REVIEW.md`.

## 2. Coleta de Evidências e Auditoria Arquitetural
1. Leia `<spec_dir>/SPEC.md` (especialmente Objetivo, Contratos, Restrições Não-Funcionais e Critérios de Aceite Macro).
2. Execute `git diff <base_commit>..HEAD -- ':!specs/'` (usando o `base_commit` do frontmatter de `SPEC.md`) para obter o diff consolidado de todas as tasks da rodada. Se houver alterações locais ainda não commitadas, verifique também `git status --short` e `git diff -- ':!specs/'` para não deixar nada de fora.
3. Acione a skill utilitária `sdd-architecture-check` (preferencialmente em subagente isolado somente leitura, quando suportado) sobre o diff consolidado e arquivos alterados para auditar a conformidade com `guidelines/py_sdd_toolkit/architecture_standard/checklist.md` (Seções 1–7, incluindo Simplicidade e Anti-Overengineering) e `guidelines/project/architecture.md`. Não repita manualmente a auditoria do checklist arquitetural fora dessa skill.

## 3. Análise Cética (Postura Adversarial)
Analise o diff consolidado em postura desconfiada buscando apenas problemas reais e acionáveis (evite nitpicks de estilo já cobertos pelo linter), consolidando sua revisão com o retorno de `sdd-architecture-check` em duas seções diretas por tipo de task (sem sobreposição de escopo):
- `Bugfixes`: critérios de aceite macro não cobertos ou parcialmente atendidos, divergências de contrato, falhas de integração entre tasks, brechas básicas de segurança (injeção, validação de entrada, vazamento de segredos, permissões), edge cases críticos, eventual uso indevido de `task_type: docs | config | deploy` com `requires_tests: false` introduzindo lógica executável de produção sem testes, e eventuais achados de `Bugfixes` retornados por `sdd-architecture-check`.
- `Refatoração`: incorpora integralmente os achados de `Refatoração (Arquitetura)` retornados por `sdd-architecture-check` — incluindo os achados de **Simplicidade e Anti-Overengineering** da Seção 7 do checklist (sob `### Arquitetura` e/ou `### Anti-Overengineering`) — e complementa apenas com problemas transversais entre tasks fora do checklist arquitetural (duplicação relevante entre tasks, funções excessivamente longas/complexas, código morto/não utilizado e nomes confusos que prejudicam manutenção).

## 4. Template Enxuto de `<spec_dir>/REVIEW.md`
Salve o resultado de forma direta e fácil de escanear, agrupando por blocos temáticos (`### <Tema>`) dentro de cada tipo quando houver mais de um tema, sem parênteses explicativos nos títulos:

```markdown
---
approved: false
spec_version: <N>
base_commit: "<hash>"
---

# Review: <EE>_<SS>_<nome_spec>

## Bugfixes

### <Tema (ex.: Segurança, Aceite Macro, Integração)>
- [ ] B1. <achado objetivo em 1 linha> (`arquivo:linha`)

## Refatoração

### <Tema (ex.: Arquitetura, Anti-Overengineering, Duplicação, Complexidade)>
- [ ] R1. <melhoria estrutural objetiva em 1 linha> (`arquivo:linha`)
```

Se alguma seção não tiver achados relevantes, omita subtítulos e escreva apenas `- Nenhum achado.`.

## 5. Decisão Humana e Próximo Passo
1. Apresente os itens do `REVIEW.md` ao usuário e pergunte quais códigos ele aprova (ex.: "B1, R2", "todos", ou "nenhum - fechar spec").
2. Marque com `[x]` apenas os itens aprovados pelo usuário e atualize `approved: true` no frontmatter de `<spec_dir>/REVIEW.md`.
3. Roteamento pós-aprovação:
   - Se o usuário não aprovou nenhum item: execute `SDD_TEST_CMD` e `SDD_CHECK_CMD` (conforme `AGENTS.md`); estando 100% verdes e limpos, oriente (ou proceda com confirmação) marcar `implemented: true` no frontmatter de `<spec_dir>/SPEC.md` para fechar a spec.
   - Se houver itens aprovados em `Bugfixes` e/ou `Refatoração`: oriente limpar o contexto (`/clear`) e acionar `sdd-breakdown` (modo pós-review) para converter os itens `[x]` em tasks (`task_type: bugfix` para Bugfixes e `task_type: refactor` para Refatoração).
4. NUNCA execute `git commit`.
