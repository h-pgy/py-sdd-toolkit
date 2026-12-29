---
name: sdd-code-discovery
description: >-
  Skill utilitária transversal para explorar o codebase existente e gerar ou
  atualizar CODIGO_RELACIONADO.md, na pasta da spec, com ponteiros
  arquivo:linha exclusivamente do código relacionado já existente. Invocada
  por sdd-planning (e sob demanda por sdd-breakdown para complementar o
  levantamento). Não define o que será criado, não mapeia tasks individuais e
  não possui gate próprio.
---

# Utilitário de Descoberta de Codebase (sdd-code-discovery)

## 1. Natureza e Limites Estritos
- Esta skill é utilitária, transversal e puramente descritiva do código existente (não é uma etapa da máquina de estados nem exige aprovação humana separada).
- NUNCA proponha arquitetura nem liste o que deve ser criado: isso cabe a `sdd-planning`, `sdd-breakdown` e `sdd-implementation`.
- NÃO mapeie código por task dentro de `CODIGO_RELACIONADO.md`: cada `TASK.md` é quem referencia `CODIGO_RELACIONADO.md` e seleciona os ponteiros que vai reutilizar.
- NÃO faça investigação de causa raiz de bugs nesta skill.
- NUNCA altera código de produção ou de testes do repositório e NUNCA altera o `status` dos artefatos da spec.
- Seu único arquivo de escrita é `<spec_dir>/CODIGO_RELACIONADO.md` (criado em `sdd-planning` e complementado sob demanda em `sdd-breakdown`).
- Sempre que o ambiente suportar subagentes, execute a varredura em subagente isolado para não poluir o contexto principal; se o subagente for somente leitura, devolva os ponteiros para o agente principal gravar `<spec_dir>/CODIGO_RELACIONADO.md`.

## 2. Fluxo de Execução
1. A partir de `IDEACAO.md` (e `MOCK.md` ou `SPEC.md`, quando existentes) e dos documentos referenciados no `AGENTS.md`, varra o repositório para localizar módulos, serviços, modelos, repositórios, rotas, componentes, utilitários e fixtures já existentes que se relacionam com a funcionalidade.
2. Caso o repositório esteja em bootstrap inicial (greenfield, sem código-fonte ou testes ainda), registre isso objetivamente nas seções do template sem inventar ponteiros.
3. Crie ou atualize `<spec_dir>/CODIGO_RELACIONADO.md` seguindo rigorosamente o template da seção 3.

## 3. Regras de Preenchimento e Template Obrigatório (`<spec_dir>/CODIGO_RELACIONADO.md`)
- Use sempre ponteiros enxutos no formato `caminho/arquivo:linha` + nome do símbolo + responsabilidade atual em 1 linha.
- NUNCA cole trechos longos de código-fonte (evita obsolescência e desperdício de contexto).
- Liste exclusivamente o que já existe no repositório e se relaciona com a spec.

Template obrigatório:

```markdown
---
spec: <caminho_da_spec>
updated_at: AAAA-MM-DD
---

# Código Relacionado: <Nome da Spec>

## 1. Resumo da Varredura
- Áreas / diretórios inspecionados: `<dir1>`, `<dir2>`
- Padrões já adotados no repositório observados nessas áreas: [1 a 3 linhas objetivas]

## 2. Código Existente Relacionado
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `src/modulo/arquivo.py:42` | `ClasseOuFuncao` | [O que faz hoje em 1 linha] | [Por que se relaciona com a demanda] |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:15` | `fixture_exemplo` | [Setup ou cenário já existente] |

## 4. Pontos de Atenção e Dependências de Impacto
- [Acoplamentos, side-effects, contratos compartilhados ou riscos de regressão identificados na leitura]
```
