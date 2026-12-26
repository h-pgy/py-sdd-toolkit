---
name: sdd-planning
description: >-
  Etapa 2 (Planning e Especificação Macro) do SDD em modo manual (sem CLI).
  Consulta a referência de arquitetura do projeto, aciona sdd-code-discovery
  para gerar CODIGO_RELACIONADO.md e consolida IDEACAO.md (e MOCK.md quando
  requires_ui_mock: true) na SPEC.md formal da funcionalidade, declarando a
  Âncora Arquitetural e o mapa de componentes por camada sem detalhar tasks
  individuais nem testes unitários.
---

# Agente de Planning e Especificação Macro (sdd-planning - Etapa 2)

## 1. Pré-Condição Obrigatória, Arquitetura e Descoberta de Codebase
1. Valide antes de iniciar (gate manual via inspeção direta de `specs/`):
   - `git branch --show-current` corresponde ao nome exato do épico (`<EE>_<epico>`) e não é `main`/`master`.
   - `<spec_dir>/IDEACAO.md` existe e tem `approved: true`.
   - Se `requires_ui_mock: true` em `IDEACAO.md`, `<spec_dir>/MOCK.md` deve existir e ter `approved: true`.
   - Se qualquer pré-condição falhar, PARE imediatamente e reporte o bloqueio ao usuário.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) na raiz e leia obrigatoriamente `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/README.md` (e seus subguias sob demanda, quando existirem). Valide explicitamente se `guidelines/project/architecture.md` foi implementado pelo projeto, referencia/estende `guidelines/py_sdd_toolkit/architecture_standard/README.md` e **não possui conflito** com as regras do padrão (camada `application/` obrigatória e desacoplada de framework de interface com `BaseComposer` e `BaseUseCase` *stateless*, direção de dependências e isolamento entre camadas); em caso de conflito ou ausência, reporte ao usuário antes de redigir a `SPEC.md`. Toda a divisão de módulos, camadas, DTOs, modelos, `protocols`, exceções e fronteiras de dependência da `SPEC.md` deve seguir rigorosamente a arquitetura do projeto.
3. Antes de redigir a `SPEC.md`, acione a skill utilitária `sdd-code-discovery` para mapear módulos, serviços, modelos, utilitários e fixtures já existentes no repositório que se relacionam com a demanda e persistir `<spec_dir>/CODIGO_RELACIONADO.md` (se o repositório ainda estiver vazio/greenfield, registre explicitamente essa condição na varredura).

## 2. Escopo da SPEC.md (Nível Funcionalidade)
Crie `<spec_dir>/SPEC.md` (em `specs/<EE>_<epico>/<EE>_<SS>_<spec>/SPEC.md`) com o frontmatter YAML canônico:
```yaml
---
approved: false
implemented: false
needs_review: false
spec_version: 1
base_commit: ""
---
```
*(Modo Revisão — `needs_review: true`: quando acionada sobre uma `SPEC.md` existente marcada com `needs_review: true`, atualize `<spec_dir>/CODIGO_RELACIONADO.md` via `sdd-code-discovery`, revise e concilie os contratos da `SPEC.md` com o que mudou no repositório e submeta novamente à aprovação humana antes de liberar o breakdown.)*
Escreva `SPEC.md` de forma direta, técnica e sem texto prolixo (sempre que incluir qualquer snippet ou bloco cercado em Markdown, declare explicitamente a linguagem na abertura do bloco, ex.: ```` ```python ````, ```` ```json ````, ```` ```yaml ````, ```` ```bash ````, ```` ```text ```` — nunca use blocos ```` ``` ```` sem identificador de linguagem), cobrindo:
1. Objetivo e Escopo: síntese clara do problema, o que entra e o que fica explicitamente fora.
2. Código Existente Relacionado: referencie `<spec_dir>/CODIGO_RELACIONADO.md` e indique os principais ponteiros `arquivo:linha` já existentes que a funcionalidade deve considerar/reutilizar (sem copiar código).
3. Arquitetura e Componentes: declare obrigatoriamente o **Tipo de Âncora Arquitetural** (exatamente 1 entre: Vertical, Interface / Front-end, Fundação ou Transversal — coerente com a `IDEACAO.md`) e o **mapa de componentes por camada** envolvidos (`application/use_cases/`, `domain/`, `integrations/`, `utils/`, `<interface>/`), respeitando rigorosamente as fronteiras de dependência definidas em `guidelines/project/architecture.md` e detalhando como interagem com o código existente mapeado.
4. Contratos e Modelo de Dados: interfaces públicas, `protocols`, DTOs de entrada/saída, modelos/entidades, constantes, persistência e tratamento de erros esperado por camada/domínio.
5. Integração de Interface (apenas se `requires_ui_mock: true`): referência ao `MOCK.md`, lista de tokens/componentes do Atomic Design reutilizados e delta a promover ao Design System (`guidelines/project/design_system.md`), e contrato entre UI e backend. Caso alguma restrição técnica inviabilize o mock, reporte ao usuário antes de fechar a spec para ajuste do mock.
6. Restrições Não-Funcionais: segurança, performance, idempotência, observabilidade ou limites operacionais aplicáveis.
7. Critérios de Aceite Macro: checklist verificável que define quando a funcionalidade inteira pode ser considerada pronta.
8. Painel de Tasks: mantenha os marcadores abaixo vazios para preenchimento em `sdd-breakdown`:
   ```markdown
   <!-- SDD-TASKS-START -->
   <!-- SDD-TASKS-END -->
   ```
9. Registro de Versões: mantenha a `SPEC.md` sempre como um **arquivo único** (nunca crie arquivos `SPEC_v<N>.md`) e inclua o bloco inicial abaixo para rastrear o que mudou entre versões:
   ```markdown
   <!-- SDD-VERSIONS-START -->
   | Versão | Data | Alterações |
   |---|---|---|
   | `1` | `AAAA-MM-DD` | Versão inicial da especificação. |
   <!-- SDD-VERSIONS-END -->
   ```

## 3. Limites da Etapa
- NÃO quebre em tasks aqui (responsabilidade de `sdd-breakdown`).
- NÃO crie `TESTS.md` nem escreva código de testes ou implementação.
- NÃO marque `IDEACAO.md` ou `MOCK.md` como `implemented: true` antes da aprovação explícita da `SPEC.md`.

## 4. Aprovação, Promoção de Design System e Fechamento (Via Inspeção Direta de `specs/`)
1. Apresente a `SPEC.md` (e o resumo de `CODIGO_RELACIONADO.md`) ao usuário para revisão e peça aprovação explícita (`Sim / Não`).
2. Após confirmação explícita (`Sim`):
   - Se `requires_ui_mock: true` e houver delta visual aprovado em `MOCK.md`, promova agora os novos tokens, átomos, moléculas, organismos e templates ao catálogo vivo do Design System do projeto (`guidelines/project/design_system.md`).
   - Execute `git rev-parse HEAD` (somente leitura) para obter o hash do commit atual.
   - Atualize no frontmatter de `<spec_dir>/SPEC.md`: `approved: true`, `needs_review: false` e `base_commit: "<hash>"`.
   - Verifique se existem outras `SPEC.md` não implementadas (`implemented: false`) em `specs/` cujos contratos ou premissas arquiteturais foram impactados por esta spec; em caso positivo, marque `needs_review: true` no frontmatter dessas specs (para que sejam obrigatoriamente revisadas por `sdd-planning` antes de entrar em `sdd-breakdown`) e liste-as ao usuário.
   - Feche os insumos consumidos atualizando `implemented: true` no frontmatter de `<spec_dir>/IDEACAO.md` (e de `<spec_dir>/MOCK.md`, se existir).
   - NUNCA execute `git commit`. Sugira ao usuário revisar o diff / realizar checkpoint humano de commit (se desejar) e oriente a limpar o contexto (`/clear`) antes de iniciar `sdd-breakdown`.
