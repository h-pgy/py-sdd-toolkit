---
name: sdd-planning
description: >-
  Etapa 2 (Planning e Especificacao Macro) do SDD em modo Fase 0 (Bootstrap sem
  CLI). Consulta a referencia de arquitetura do projeto, aciona
  sdd-code-discovery para gerar CODIGO_RELACIONADO.md e consolida IDEACAO.md (e
  MOCK.md quando requires_ui_mock: true) na SPEC.md formal da funcionalidade,
  sem detalhar tasks individuais nem testes unitarios.
---

# Agente de Planning e Especificacao Macro (sdd-planning - Etapa 2 - Fase 0 Bootstrap)

## 1. Pre-Condicao Obrigatoria, Arquitetura e Descoberta de Codebase
1. Valide antes de iniciar (gate manual):
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<spec_dir>/IDEACAO.md` existe e tem `approved: true`.
   - Se `requires_ui_mock: true` em `IDEACAO.md`, `<spec_dir>/MOCK.md` deve existir e ter `approved: true`.
   - Se qualquer pre-condicao falhar, PARE imediatamente e reporte o bloqueio ao usuario.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) na raiz e leia obrigatoriamente `docs/references/architecture.md` e `docs/references/architecture_standard/README.md` (e seus subguias sob demanda, quando existirem; durante o bootstrap inicial deste repositorio, consulte tambem `sdd-notes-reference`). Valide explicitamente se `docs/references/architecture.md` foi implementado pelo projeto, referencia/estende `architecture_standard/README.md` e **nao possui conflito** com as regras do padrao (camada `app/` obrigatoria e desacoplada de framework de interface com orquestrador base, direcao de dependencias e isolamento); em caso de conflito ou ausencia, reporte ao usuario antes de redigir a `SPEC.md`. Toda a divisao de modulos, camadas, DTOs, excecoes e fronteiras de dependencia da `SPEC.md` deve seguir rigorosamente a arquitetura do projeto.
3. Antes de redigir a `SPEC.md`, acione a skill utilitaria `sdd-code-discovery` para mapear modulos, servicos, modelos, utilitarios e fixtures ja existentes no repositorio que se relacionam com a demanda e persistir `<spec_dir>/CODIGO_RELACIONADO.md` (se o repositorio ainda estiver vazio/greenfield, registre explicitamente essa condicao na varredura).

## 2. Escopo da SPEC.md (Nivel Funcionalidade)
Crie `<spec_dir>/SPEC.md` com o frontmatter YAML canonico:
```yaml
---
approved: false
implemented: false
spec_version: 1
base_commit: ""
---
```
Escreva `SPEC.md` de forma direta, tecnica e sem texto prolixo (sempre que incluir qualquer snippet ou bloco cercado em Markdown, declare explicitamente a linguagem na abertura do bloco, ex.: ```` ```python ````, ```` ```json ````, ```` ```yaml ````, ```` ```bash ````, ```` ```text ```` — nunca use blocos ```` ``` ```` sem identificador de linguagem), cobrindo:
1. Objetivo e Escopo: sintese clara do problema, o que entra e o que fica explicitamente fora.
2. Codigo Existente Relacionado: referencie `<spec_dir>/CODIGO_RELACIONADO.md` e indique os principais ponteiros `arquivo:linha` ja existentes que a funcionalidade deve considerar/reutilizar (sem copiar codigo).
3. Arquitetura e Componentes: visao macro dos modulos, subdominios, servicos ou camadas envolvidos, respeitando as regras de fronteira definidas em `docs/references/architecture.md` e como eles interagem com o codigo existente mapeado.
4. Contratos e Modelo de Dados: interfaces publicas, ports, DTOs de entrada/saida, entidades, persistencia e tratamento de erros esperado por dominio.
5. Integracao de Interface (apenas se `requires_ui_mock: true`): referencia ao `MOCK.md`, lista de tokens/componentes do Atomic Design reutilizados e delta a promover ao Design System, e contrato entre UI e backend. Caso alguma restricao tecnica inviabilize o mock, reporte ao usuario antes de fechar a spec para ajuste do mock.
6. Restricoes Nao-Funcionais: seguranca, performance, idempotencia, observabilidade ou limites operacionais aplicaveis.
7. Criterios de Aceite Macro: checklist verificavel que define quando a funcionalidade inteira pode ser considerada pronta.
8. Painel de Tasks: mantenha os marcadores abaixo vazios para preenchimento em `sdd-breakdown`:
   ```markdown
   <!-- SDD-TASKS-START -->
   <!-- SDD-TASKS-END -->
   ```

## 3. Limites da Etapa
- NAO quebre em tasks aqui (responsabilidade de `sdd-breakdown`).
- NAO crie `TESTS.md` nem escreva codigo de testes ou implementacao.
- NAO marque `IDEACAO.md` ou `MOCK.md` como `implemented: true` antes da aprovacao explicita da `SPEC.md`.

## 4. Aprovacao, Promocao de Design System e Fechamento (Direto em Markdown/YAML)
1. Apresente a `SPEC.md` (e o resumo de `CODIGO_RELACIONADO.md`) ao usuario para revisao e peca aprovacao explicita (`Sim / Nao`).
2. Apos confirmacao explicita (`Sim`):
   - Se `requires_ui_mock: true` e houver delta visual aprovado em `MOCK.md`, promova agora os novos tokens, atomos, moleculas, organismos e templates ao catalogo vivo do Design System do projeto.
   - Execute `git rev-parse HEAD` (somente leitura) para obter o hash do commit atual.
   - Atualize no frontmatter de `<spec_dir>/SPEC.md`: `approved: true` e `base_commit: "<hash>"`.
   - Feche os insumos consumidos atualizando `implemented: true` no frontmatter de `<spec_dir>/IDEACAO.md` (e de `<spec_dir>/MOCK.md`, se existir).
   - NUNCA execute `git commit`. Sugira ao usuario revisar o diff / realizar checkpoint humano de commit (se desejar) e oriente a limpar o contexto (`/clear`) antes de iniciar `sdd-breakdown`.
