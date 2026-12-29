---
name: sdd-planning
description: >-
  Etapa 2 do SDD (planning) em modo manual (sem CLI). Aciona sdd-code-discovery
  e transforma a IDEACAO.md aprovada (e o MOCK.md, se houver) na SPEC.md da
  funcionalidade, com âncora, componentes e contratos, sem quebrar em tasks.
---

# Planning (`sdd-planning`, etapa 2)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3), `IDEACAO.md` em `approved` e, com `requires_ui_mock: true`, `MOCK.md` em `approved`.
2. Leia `guidelines/project/architecture.md` e os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` indicar para esta spec.
3. Se `guidelines/project/architecture.md` não existir ou contradisser o padrão, avise e espere a decisão do usuário antes de escrever a `SPEC.md`.
4. Acione `sdd-code-discovery` para criar ou atualizar `CODIGO_RELACIONADO.md`.
5. Se a `SPEC.md` já existe, parta dela e use o caso que couber:
   - em `draft`, complete e reapresente;
   - em `needs_review`, leia no Registro de Versões qual spec causou a revisão e o que mudou, e concilie os contratos com ela e com o repositório;
   - se o contrato mudar e já houver tasks, registre a mudança como diz `sdd-breakdown`, seção 5, em "Contrato que muda".

## 2. Escrever a `SPEC.md`
```yaml
---
status: draft
spec_version: 1
base_commit: ""
---
```
Escreva curto e direto. Nos blocos de código, informe a linguagem na abertura (ex.: ```` ```python ````). Seções:
1. Objetivo e escopo: o problema, o que entra e o que fica fora.
2. Código relacionado: link para `CODIGO_RELACIONADO.md` e os principais ponteiros `arquivo:linha`.
3. Arquitetura: o tipo de âncora da `IDEACAO.md` e os componentes por camada, dentro das fronteiras do projeto, com a responsabilidade de cada um em 1 linha.
4. Contratos: só o que se vê de fora da spec, como comandos e saídas, formatos gravados, assinaturas que outra spec usa e erros que chegam ao usuário. Classe, arquivo e constante internos ficam na `TASK.md` e mudam sem nova versão.
5. Interface (só com `requires_ui_mock: true`): referência ao `MOCK.md`, itens do Design System reutilizados, delta a promover e contrato entre UI e backend. Se uma restrição técnica inviabilizar o mock, avise; com o "Sim", volte `MOCK.md` para `draft` e pare: a próxima etapa é `sdd-ui-mock`.
6. Restrições não funcionais que se aplicam.
7. Critérios de aceite, no formato `- [ ] 1. ...`, cada um verificável por teste, comando ou inspeção.
8. Painel de tasks: marcadores `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->`, vazios (em revisão, preserve o painel existente).
9. Registro de versões: tabela `Versão | Data | Alterações` entre `<!-- SDD-VERSIONS-START -->` e `<!-- SDD-VERSIONS-END -->`. A `SPEC.md` é sempre um arquivo só.

Não quebre em tasks nem escreva teste ou código nesta etapa.

## 3. Aprovar
1. Apresente a `SPEC.md` e peça `Sim / Não`.
2. Com o "Sim", ponha a `SPEC.md` em `approved` e grave `base_commit` (`git rev-parse HEAD`) só se vazio (em revisão, preserve o original). Se mudou contrato, volte para `draft` o `REVIEW.md` em `approved` (preservando `reviewed_commit`); as tasks são acertadas em `sdd-breakdown`.
3. Com `requires_ui_mock: true`, promova agora o delta do `MOCK.md` para `guidelines/project/design_system.md`, criando-o se não existir.
4. Ponha em `needs_review` as outras specs abertas cujo contrato ou premissa esta spec mudou, anote no Registro de Versões de cada uma a origem e o que mudou, e liste-as ao usuário.
