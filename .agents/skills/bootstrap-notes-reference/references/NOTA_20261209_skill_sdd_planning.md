# Skill Abstrata: sdd-planning (Etapa 2 - Especificacao Macro SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-planning, #especificacao, #reuso, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel e agnostica de stack da skill `sdd-planning` empacotada no `py-sdd-toolkit`. Foca exclusivamente no contrato macro da funcionalidade (`SPEC.md`), consultando obrigatoriamente a referencia arquitetural do projeto (`docs/references/architecture.md` via `AGENTS.md` / `CLAUDE.md`) e acionando a skill utilitaria `sdd-code-discovery` para gerar `<spec_dir>/CODIGO_RELACIONADO.md` antes de consolidar a especificacao. O fechamento dos insumos anteriores (`IDEACAO.md` e `MOCK.md`) e o registro de `base_commit` na `SPEC.md` ocorrem de forma atomica via CLI `sdd` somente apos aprovacao humana da `SPEC.md`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-planning
description: >-
  Etapa 2 (Planning e Especificacao Macro) do SDD. Consulta a referencia de
  arquitetura do projeto, aciona sdd-code-discovery para gerar
  CODIGO_RELACIONADO.md e consolida IDEACAO.md (e MOCK.md quando
  requires_ui_mock: true) na SPEC.md formal da funcionalidade, sem detalhar
  tasks individuais nem testes unitarios.
---

# Agente de Planning e Especificacao Macro (sdd-planning - Etapa 2)

## 1. Pre-Condicao Obrigatoria, Arquitetura e Descoberta de Codebase
1. Execute `sdd gate <spec_dir> --stage planning`. Se o gate falhar (branch divergente de `<epico>`, ideacao nao aprovada ou mock obrigatorio ausente/nao aprovado), pare imediatamente.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) na raiz e leia obrigatoriamente `docs/references/architecture.md` (e demais documentos aplicaveis via Progressive Disclosure) para que toda a divisao de modulos, camadas, DTOs, excecoes e fronteiras de dependencia da `SPEC.md` siga rigorosamente a arquitetura do projeto.
3. Antes de redigir a `SPEC.md`, acione a skill utilitaria `sdd-code-discovery` para mapear modulos, servicos, modelos, utilitarios e fixtures ja existentes no repositorio que se relacionam com a demanda e persistir `<spec_dir>/CODIGO_RELACIONADO.md`.

## 2. Escopo da SPEC.md (Nivel Funcionalidade)
Escreva `SPEC.md` de forma direta, tecnica e sem texto prolixo, cobrindo:
1. Objetivo e Escopo: sintese clara do problema, o que entra e o que fica explicitamente fora.
2. Codigo Existente Relacionado: referencie `<spec_dir>/CODIGO_RELACIONADO.md` e indique os principais ponteiros `arquivo:linha` ja existentes que a funcionalidade deve considerar/reutilizar (sem copiar codigo).
3. Arquitetura e Componentes: visao macro dos modulos, subdominios, servicos ou camadas envolvidos, respeitando as regras de fronteira definidas em `docs/references/architecture.md` e como eles interagem com o codigo existente mapeado.
4. Contratos e Modelo de Dados: interfaces publicas, ports, DTOs de entrada/saida, entidades, persistencia e tratamento de erros esperado por dominio.
5. Integracao de Interface (apenas se `requires_ui_mock: true`): referencia ao `MOCK.md`, lista de tokens/componentes do Atomic Design reutilizados e delta a promover ao Design System, e contrato entre UI e backend. Caso alguma restricao tecnica inviabilize o mock, reporte ao usuario antes de fechar a spec para ajuste do mock.
6. Restricoes Nao-Funcionais: seguranca, performance, idempotencia, observabilidade ou limites operacionais aplicaveis.
7. Criterios de Aceite Macro: checklist verificavel que define quando a funcionalidade inteira pode ser considerada pronta.
8. Painel de Tasks (gerenciado pela CLI): mantenha os marcadores `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` vazios para preenchimento automatico pelo `sdd` nas etapas seguintes.

## 3. Limites da Etapa
- NAO quebre em tasks aqui (responsabilidade de `sdd-breakdown`).
- NAO crie `TESTS.md` nem escreva codigo de testes ou implementacao.
- NAO marque `IDEACAO.md` ou `MOCK.md` como implementados antes da aprovacao explicita da `SPEC.md`.

## 4. Aprovacao, Promocao de Design System e Fechamento (via `sdd`)
1. Apresente a `SPEC.md` (e o resumo de `CODIGO_RELACIONADO.md`) ao usuario para revisao e peca aprovacao explicita (`Sim / Nao`).
2. Apos confirmacao explicita (`Sim`):
   - Se `requires_ui_mock: true` e houver delta visual aprovado em `MOCK.md`, promova agora os novos tokens, atomos, moleculas, organismos e templates ao catalogo vivo do Design System do projeto.
   - Execute `sdd approve <spec_dir>/SPEC.md`. A CLI marca `SPEC.md` como `approved: true`, grava `base_commit` (`git rev-parse HEAD`) no frontmatter da `SPEC.md` para o diff consolidado futuro em `sdd-review` e fecha automaticamente os insumos consumidos (`IDEACAO.md` e, se houver, `MOCK.md` -> `implemented: true`) de forma atomica.
   - Sugira ao usuario revisar o diff / realizar checkpoint humano de commit (se desejar) e oriente a limpar o contexto (`/clear`) antes de iniciar `sdd-breakdown`.
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Skill utilitaria de busca no codebase: `NOTA_20261209_skill_sdd_code_discovery`.
