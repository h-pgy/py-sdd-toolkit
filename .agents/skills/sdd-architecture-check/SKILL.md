---
name: sdd-architecture-check
description: >-
  Skill utilitária transversal de auditoria arquitetural em modo estritamente
  somente leitura. Valida código ou diff contra o checklist objetivo (Seções
  1–7, incluindo Simplicidade e Anti-Overengineering) em
  guidelines/py_sdd_toolkit/architecture_standard/checklist.md e a
  especialização em guidelines/project/architecture.md. Invocada por sdd-review
  (Etapa 6) e também acionável sob demanda. Não altera arquivos e não possui
  gate próprio.
---

# Auditoria de Conformidade Arquitetural (sdd-architecture-check)

## 1. Natureza e Limites Estritos
- Esta skill é utilitária, transversal e **estritamente somente leitura** (não é uma etapa da máquina de estados nem exige aprovação humana separada).
- NUNCA altere código de produção, arquivos de teste, `SPEC.md`, `REVIEW.md` ou flags YAML (`approved`, `implemented`).
- NUNCA crie arquivos novos no repositório: devolva o resultado estruturado diretamente ao chamador (ex.: `sdd-review` ou o usuário).
- NUNCA reporte nitpicks de estilo ou formatação já cobertos por linter/typechecker (`SDD_CHECK_CMD`), nem sugestões especulativas fora do checklist.
- Sempre que o ambiente suportar subagentes, execute a auditoria em subagente isolado (somente leitura) para não poluir o contexto principal.

## 2. Insumos Obrigatórios
1. Leia obrigatoriamente `guidelines/py_sdd_toolkit/architecture_standard/checklist.md` (critério primário de auditoria) e verifique `guidelines/project/architecture.md` (e `guidelines/project/testing.md`, quando existir) para checar a regra de extensão obrigatória e as diretrizes locais.
2. Consulte os demais guias de `guidelines/py_sdd_toolkit/architecture_standard/` (`README.md`, `application_layer.md`, `modules_and_layers.md`) e `guidelines/py_sdd_toolkit/code_conventions/` apenas sob demanda quando precisar tirar dúvida sobre um item específico do checklist.
3. Determine o escopo de auditoria:
   - **Quando invocada por `sdd-review`:** audite o diff consolidado da rodada (`git diff <base_commit>..HEAD -- ':!specs/'`, mais `git status --short` e `git diff -- ':!specs/'` se houver alterações locais não commitadas) e os arquivos criados/alterados correspondentes.
   - **Quando invocada sob demanda:** audite os arquivos, módulos ou diff indicados pelo usuário (ou o diff atual da branch quando não especificado).

## 3. Fluxo de Auditoria
1. Verifique o alinhamento estrutural da Seção 1 do checklist:
   - `guidelines/project/architecture.md` existe, referencia e estende obrigatoriamente `guidelines/py_sdd_toolkit/architecture_standard/README.md` (e `guidelines/py_sdd_toolkit/code_conventions/README.md`) sem conflito com as fronteiras e contratos do padrão;
   - quando `guidelines/project/testing.md` existir no projeto, ele referencia e estende obrigatoriamente `guidelines/py_sdd_toolkit/testing_standard.md` sem conflito com as regras de testes atômicos e isolamento.
2. Percorra sistematicamente todas as seções aplicáveis de `guidelines/py_sdd_toolkit/architecture_standard/checklist.md` (**Seções 1 a 7**, incluindo a **Seção 7 — Simplicidade e Anti-Overengineering**) sobre os arquivos no escopo, classificando mentalmente cada item como **OK**, **Violação** ou **N/A**.
3. Registre **exclusivamente** violações reais, objetivas e acionáveis, sempre com:
   - ponteiro `arquivo:linha` exato;
   - descrição objetiva em 1 linha;
   - referência à seção/item do `checklist.md` (ou diretriz de `guidelines/project/architecture.md`) violado.
4. Classifique cada achado para consumo direto pelo `sdd-review`:
   - `Refatoração (Arquitetura)`: regra geral para violações estruturais, fronteiras de camadas, composição e execução (`BaseComposer`/`BaseUseCase` *stateless*), fachada em 1 nível, separação `dtos.py`/`models.py`/`protocols.py`/`constants.py`, espelhamento de testes e violações de **Simplicidade e Anti-Overengineering** (Checklist Seção 7 — ex.: classe `__call__` curta sem DI, wrappers vazios de stdlib, `Protocol`/`Factory`/`Null Object` de implementação única fora de fronteira de I/O, micro-arquivos ou micro-métodos `_build_*` triviais, DTOs ou protocolos desnecessários em `utils/`).
   - `Bugfixes (Arquitetura / Contrato)`: use apenas se a violação arquitetural quebrar diretamente um contrato de execução ou integridade (ex.: exceção de `domain/` ou `integrations/` não mapeada corretamente, vazamento de estado mutável entre chamadas de `BaseUseCase` ou pré-condição obrigatória do `BaseUseCase` violada).

## 4. Formato de Saída Estruturada
Retorne o resultado de forma direta e fácil de consolidar em `REVIEW.md`:

```markdown
## Auditoria Arquitetural (`sdd-architecture-check`)

- Escopo inspecionado: <diff base_commit..HEAD | caminhos>
- Referências: `guidelines/py_sdd_toolkit/architecture_standard/checklist.md`, `guidelines/project/architecture.md`
- Alinhamento `guidelines/project/` vs padrão universal: OK | Conflito (<detalhe>)

### Achados -> Refatoração (Arquitetura)
- <achado objetivo em 1 linha — Checklist Seção X> (`arquivo:linha`)

### Achados -> Bugfixes (Arquitetura / Contrato)
- <achado objetivo em 1 linha — Checklist Seção X> (`arquivo:linha`)
```

Se uma seção não tiver violações, escreva `- Nenhum achado.`. Se nenhuma violação for encontrada em todo o checklist (Seções 1–7), retorne apenas o resumo de escopo/alinhamento seguido de `- Nenhum achado arquitetural.`.
