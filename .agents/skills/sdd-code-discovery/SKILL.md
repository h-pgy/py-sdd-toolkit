---
name: sdd-code-discovery
description: >-
  Skill utilitaria transversal para explorar o codebase existente e gerar ou
  atualizar specs/<epico>/<spec>/CODIGO_RELACIONADO.md com ponteiros
  arquivo:linha exclusivamente do codigo relacionado ja existente. Invocada
  por sdd-planning (e sob demanda por sdd-breakdown para complementar o
  levantamento). Nao define o que sera criado, nao mapeia tasks individuais e
  nao possui gate proprio.
---

# Utilitario de Descoberta de Codebase (sdd-code-discovery)

## 1. Natureza e Limites Estritos
- Esta skill e utilitaria, transversal e puramente descritiva do codigo existente (nao e uma etapa da maquina de estados nem exige aprovacao humana separada).
- NUNCA proponha arquitetura nem liste o que deve ser criado: definir o que sera criado ou alterado e responsabilidade exclusiva de `sdd-breakdown` e `sdd-implementation`.
- NAO mapeie codigo por task dentro de `CODIGO_RELACIONADO.md`: cada `TASK.md` e quem referencia `CODIGO_RELACIONADO.md` e seleciona os ponteiros que vai reutilizar.
- NAO faca investigacao de causa raiz de bugs nesta skill.
- NUNCA altera codigo de producao ou de testes do repositorio e NUNCA altera flags de status (`approved`, `implemented`) em artefatos da spec.
- Seu unico arquivo de escrita e `<spec_dir>/CODIGO_RELACIONADO.md` (criado em `sdd-planning` e complementado sob demanda em `sdd-breakdown`).
- Sempre que o ambiente suportar subagentes, execute a varredura em subagente isolado para nao poluir o contexto principal com buscas e leituras descartadas.

## 2. Fluxo de Execucao
1. A partir de `IDEACAO.md` (e `MOCK.md` ou `SPEC.md`, quando existentes) e dos documentos referenciados no `AGENTS.md`, varra o repositorio para localizar modulos, servicos, modelos, repositorios, rotas, componentes, utilitarios e fixtures ja existentes que se relacionam com a funcionalidade.
2. Caso o repositorio esteja em bootstrap inicial (greenfield, sem codigo-fonte ou testes ainda), registre isso objetivamente nas secoes do template sem inventar ponteiros.
3. Crie ou atualize `<spec_dir>/CODIGO_RELACIONADO.md` seguindo rigorosamente o template da secao 3.

## 3. Regras de Preenchimento e Template Obrigatorio (`<spec_dir>/CODIGO_RELACIONADO.md`)
- Use sempre ponteiros enxutos no formato `caminho/arquivo:linha` + nome do simbolo + responsabilidade atual em 1 linha.
- NUNCA cole trechos longos de codigo-fonte (evita obsolescencia e desperdicio de contexto).
- Liste exclusivamente o que ja existe no repositorio e se relaciona com a spec.

Template obrigatorio:

```markdown
---
spec: <epico>/<NN_nome_spec>
updated_at: AAAA-MM-DD
---

# Codigo Relacionado: <Nome da Spec>

## 1. Resumo da Varredura
- Areas / diretorios inspecionados: `<dir1>`, `<dir2>`
- Padroes ja adotados no repositorio observados nessas areas: [1 a 3 linhas objetivas]

## 2. Codigo Existente Relacionado
| Arquivo:Linha | Simbolo / Entidade | Responsabilidade Atual | Relacao com a Spec |
|---|---|---|---|
| `src/modulo/arquivo.py:42` | `ClasseOuFuncao` | [O que faz hoje em 1 linha] | [Por que se relaciona com a demanda] |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suite | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:15` | `fixture_exemplo` | [Setup ou cenario ja existente] |

## 4. Pontos de Atencao e Dependencias de Impacto
- [Acoplamentos, side-effects, contratos compartilhados ou riscos de regressao identificados na leitura]
```
