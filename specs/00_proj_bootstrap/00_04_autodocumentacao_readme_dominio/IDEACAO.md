---
approved: true
implemented: false
requires_ui_mock: false
---

# Ideacao: Autodocumentacao via README.md em Dois Niveis

## 1. Epico e Identificador
- Epico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_04_autodocumentacao_readme_dominio/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Facilitar a leitura do codigo por humanos e agentes de IA (e alimentar a autodocumentacao do projeto) garantindo que toda a arvore de codigo em `src/py_sdd_toolkit/` (`services/domain/`, `services/integrations/`, `services/utils/`, `app/` e `cli/`) possua arquivos `README.md` curtos, padronizados e sempre sincronizados em dois niveis — separando o papel de **indice de coesao** (no agrupador) do papel de **cartao operacional** (na unidade/caso de uso/comando).

## 3. Escopo (O que Entra)
1. **Nivel 1 — Agrupador (`services/<camada>/<grupo>/README.md`, `app/README.md`, `app/orchestrators/README.md`, `cli/README.md`, `cli/commands/README.md`):**
   - Papel: explicar a coesao do namespace/camada e listar seus submodulos, unidades ou arquivos de composicao (nao executa logica propria).
   - Estrutura enxuta fixa (3 secoes, sem trechos de codigo e sem links para `specs/`):
     - `## Logica de Agrupamento`: criterio que une os itens neste agrupador (2 a 3 linhas).
     - `## O que Contem`: lista enxuta de 1 linha por unidade/subpasta ou modulo (`- \`<item>\`: <responsabilidade em 1 linha>`).
     - `## O que Nao Contem`: responsabilidades facilmente confundiveis que pertencem a outros agrupadores ou camadas.
   - Orcamento de tamanho: alvo ~15–30 linhas (crescendo apenas 1 linha por novo item).

2. **Nivel 2 — Unidade Executavel (`services/<camada>/<grupo>/<unidade>/README.md`, `app/orchestrators/<caso_de_uso>/README.md`, `cli/commands/<comando>/README.md`):**
   - Papel: cartao operacional da unidade (regra de negocio em `domain`, adapter em `integrations`, utilitario em `utils`, caso de uso/orquestracao em `app` ou comando em `cli`).
   - Estrutura enxuta fixa (4 secoes, sem trechos de codigo, sem nomes de classes/campos de DTO e sem links para `specs/`):
     - `## Responsabilidade`: o que a unidade faz e por que existe (2 a 3 linhas).
     - `## Entradas e Saidas`: descricao simples e direta do que entra e do que sai da unidade, sem citar codigo, tipos ou campos de DTO (2 a 4 linhas).
     - `## Fora de Escopo`: o que ela explicitamente nao faz (desambiguacao).
     - `## Quando Usar`: 2 a 3 bullets objetivos com os cenarios/gatilhos de uso.
   - Orcamento de tamanho: alvo ~18–30 linhas.

3. **Gatilhos de governanca e sincronizacao (para nunca ficar desatualizado):**
   - Atualizar `docs/references/architecture.md` com o padrao de `README.md` nos dois niveis para `services/` (`domain`, `integrations`, `utils`), `app/` e `cli/`, incluindo o `README.md` do agrupador pai como arquivo elegivel em `allowed_wiring_files` quando uma unidade/caso de uso/comando novo nasce ou e removido.
   - Atualizar as skills relevantes (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) com os gatilhos obrigatorios:
     - Criar `README.md` no agrupador quando surgir um novo agrupador/camada e atualizar `## O que Contem` sempre que uma unidade for criada ou removida.
     - Criar `README.md` de Nivel 2 sempre que nascer uma nova unidade em `services/<camada>/<grupo>/<unidade>/`, `app/orchestrators/<caso_de_uso>/` ou `cli/commands/<comando>/`.
   - Registrar o requisito para futura fiscalizacao estatica no `sdd check-arch` (F17) e no `architecture.md.template`: presenca do `README.md` nos dois niveis em `services/`, `app/` e `cli/`, presenca das secoes obrigatorias (3 no Nivel 1, 4 no Nivel 2) e sincronia exata entre as pastas/modulos existentes e a secao `## O que Contem` do agrupador (sem itens faltantes nem orfaos).

4. **Primeira entrega executavel da CLI (Ports & Adapters + JSON simples):**
   - Implementar a funcao/submodulo que **gera o `README.md`** no template correto (Nivel 1 ou Nivel 2) a partir de uma entrada JSON, validando tipo/campos via DTOs e portas (`typing.Protocol`) no padrao Ports & Adapters, e retornando um JSON simples de sucesso.
   - Implementar a funcao/submodulo que **verifica o `README.md`** para validar se ele foi criado no padrao correto (secoes obrigatorias, ausencia de codigo/links para `specs/` e sincronia de `## O que Contem` no Nivel 1), retornando um JSON simples com o resultado.
   - Expor ambos na camada `app/` + `cli/` (`main.py`) como ponto de partida da CLI, usando JSON simples nesta primeira entrega (com evolucao futura para o envelope JSON ACI completo de 8 chaves).
   - Aplicar dogfooding: os proprios novos agrupadores e unidades em `services/`, `app/` e `cli/` ja nascem com seus `README.md` de Nivel 1 e Nivel 2 no padrao.

## 4. Fora de Escopo
- Nao incluir links para `specs/` nos `README.md` de codigo (evita obsolescencia; a rastreabilidade permanece nos comentarios `# sdd-task:` do codigo).
- Nao implementar o envelope JSON ACI completo de 8 chaves nem a analise AST completa do `sdd check-arch` (F17) nesta spec — o foco e o JSON simples de entrada/saida para geracao e validacao dos `README.md`.

## 5. Restricoes e Riscos
- **Risco de defasagem de `## O que Contem` no agrupador:** mitigado pelos gatilhos obrigatorios nas skills (`allowed_wiring_files` em `sdd-breakdown`, atualizacao em `sdd-implementation`, checagem em `sdd-review`) e pela futura auditoria deterministica no `sdd check-arch` (F17).
- **Risco de proliferacao de texto longo ou vazamento de detalhes de codigo:** mitigado pela proibicao de snippets de codigo/tipos/DTOs (inclusive em `## Entradas e Saidas`) e pelo formato fixo enxuto em cada nivel.
