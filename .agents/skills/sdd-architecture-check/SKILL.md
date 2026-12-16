---
name: sdd-architecture-check
description: >-
  Skill utilitária transversal de auditoria arquitetural em modo estritamente
  somente leitura. Valida código ou diff contra o checklist objetivo em
  docs/references/architecture_standard/checklist.md e a especialização em
  docs/references/architecture.md. Invocada por sdd-review (Etapa 6) e também
  acionável sob demanda. Não altera arquivos e não possui gate próprio.
---

# Auditoria de Conformidade Arquitetural (sdd-architecture-check)

## 1. Natureza e Limites Estritos
- Esta skill é utilitária, transversal e **estritamente somente leitura** (não é uma etapa da máquina de estados nem exige aprovação humana separada).
- NUNCA altere código de produção, arquivos de teste, `SPEC.md`, `REVIEW.md` ou flags YAML (`approved`, `implemented`).
- NUNCA crie arquivos novos no repositório: devolva o resultado estruturado diretamente ao chamador (ex.: `sdd-review` ou o usuário).
- NUNCA reporte nitpicks de estilo ou formatação já cobertos por linter/typechecker (`SDD_CHECK_CMD`), nem sugestões especulativas fora do checklist.
- Sempre que o ambiente suportar subagentes, execute a auditoria em subagente isolado (somente leitura) para não poluir o contexto principal.

## 2. Insumos Obrigatórios
1. Leia obrigatoriamente `docs/references/architecture_standard/checklist.md` (critério primário de auditoria) e verifique se existe `docs/references/architecture.md` no projeto (e, caso exista, leia-o para checar alinhamento e diretrizes locais).
2. Consulte os demais guias de `docs/references/architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`) apenas sob demanda quando precisar tirar dúvida sobre um item específico do checklist.
3. Determine o escopo de auditoria:
   - **Quando invocada por `sdd-review`:** audite o diff consolidado da rodada (`git diff <base_commit>..HEAD -- ':!specs/'`, mais `git status --short` e `git diff -- ':!specs/'` se houver alterações locais não commitadas) e os arquivos criados/alterados correspondentes.
   - **Quando invocada sob demanda:** audite os arquivos, módulos ou diff indicados pelo usuário (ou o diff atual da branch quando não especificado).

## 3. Fluxo de Auditoria
1. Verifique o alinhamento estrutural da seção 1 do checklist (`docs/references/architecture.md` existe, estende `architecture_standard/README.md` e não possui conflito com o padrão).
2. Percorra sistematicamente todas as seções aplicáveis de `docs/references/architecture_standard/checklist.md` (seções 1 a 6) sobre os arquivos no escopo, classificando mentalmente cada item como **OK**, **Violação** ou **N/A**.
3. Registre **exclusivamente** violações reais, objetivas e acionáveis, sempre com:
   - ponteiro `arquivo:linha` exato;
   - descrição objetiva em 1 linha;
   - referência à seção/item do `checklist.md` (ou diretriz de `docs/references/architecture.md`) violado.
4. Classifique cada achado para consumo direto pelo `sdd-review`:
   - `Refatoração (Arquitetura)`: regra geral para violações estruturais, fronteiras de camadas, DI/orquestração, fachadas, DTOs ou espelhamento de testes.
   - `Bugfixes (Arquitetura / Contrato)`: use apenas se a violação arquitetural quebrar diretamente um contrato de execução ou integridade (ex.: exceção de domínio não mapeada corretamente ou pré-condição obrigatória do `BaseOrchestrator` violada).

## 4. Formato de Saída Estruturada
Retorne o resultado de forma direta e fácil de consolidar em `REVIEW.md`:

```markdown
## Auditoria Arquitetural (`sdd-architecture-check`)

- Escopo inspecionado: <diff base_commit..HEAD | caminhos>
- Referências: `docs/references/architecture_standard/checklist.md`, `docs/references/architecture.md`
- Alinhamento `architecture.md` vs `architecture_standard`: OK | Conflito (<detalhe>)

### Achados -> Refatoração (Arquitetura)
- <achado objetivo em 1 linha — Checklist Seção X> (`arquivo:linha`)

### Achados -> Bugfixes (Arquitetura / Contrato)
- <achado objetivo em 1 linha — Checklist Seção X> (`arquivo:linha`)
```

Se uma seção não tiver violações, escreva `- Nenhum achado.`. Se nenhuma violação for encontrada em todo o checklist, retorne apenas o resumo de escopo/alinhamento seguido de `- Nenhum achado arquitetural.`.
