---
approved: true
implemented: false
requires_ui_mock: false
---

# Ideacao: Autodocumentacao via README.md em Dois Niveis de Dominio

## 1. Epico e Identificador
- Epico: `proj_bootstrap`
- Spec: `specs/proj_bootstrap/01_autodocumentacao_readme_dominio/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Facilitar a leitura do codigo por humanos e agentes de IA (e alimentar a autodocumentacao do projeto) garantindo que ambos os niveis da arvore fixa de dominio (`services/domain/<grupo>/` e `services/domain/<grupo>/<operacao>/`) possuam arquivos `README.md` curtos, padronizados e sempre sincronizados — separando o papel de **indice de coesao** (no agrupador) do papel de **cartao operacional** (no submodulo que executa a regra).

## 3. Escopo (O que Entra)
1. **Nivel 1 — Agrupador de Dominio (`services/domain/<grupo>/README.md`):**
   - Papel: explicar a coesao do namespace e listar seus submodulos (nao executa logica propria).
   - Estrutura enxuta fixa (3 secoes, sem trechos de codigo e sem links para `specs/`):
     - `## Logica de Agrupamento`: criterio que une os submodulos neste agrupador (2 a 3 linhas).
     - `## O que Contem`: lista enxuta de 1 linha por submodulo granular (`- \`<submodulo>\`: <responsabilidade em 1 linha>`).
     - `## O que Nao Contem`: responsabilidades facilmente confundiveis que pertencem a outros agrupadores.
   - Orcamento de tamanho: alvo ~15–30 linhas (crescendo apenas 1 linha por novo submodulo).

2. **Nivel 2 — Submodulo Executavel (`services/domain/<grupo>/<operacao>/README.md`):**
   - Papel: cartao operacional da unidade que executa a regra de negocio (`service.py` / `__call__`).
   - Estrutura enxuta fixa (3 secoes, sem trechos de codigo, sem campos de DTO e sem links para `specs/`):
     - `## Responsabilidade`: o que a operacao faz e por que existe (2 a 3 linhas).
     - `## Fora de Escopo`: o que ela explicitamente nao faz (desambiguacao).
     - `## Quando Usar`: 2 a 3 bullets objetivos com os cenarios/gatilhos de uso.
   - Orcamento de tamanho: alvo ~15–25 linhas.

3. **Gatilhos de governanca e sincronizacao (para nunca ficar desatualizado):**
   - Atualizar `docs/references/architecture.md` com o padrao de `README.md` nos dois niveis de `services/domain/`, incluindo `services/domain/<grupo>/README.md` como arquivo elegivel em `allowed_wiring_files` quando um submodulo novo nasce ou e removido.
   - Atualizar as skills relevantes (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) com os gatilhos obrigatorios:
     - Criar `README.md` no agrupador quando surgir um novo agrupador de dominio e atualizar `## O que Contem` sempre que um submodulo for criado ou removido.
     - Criar `README.md` no submodulo sempre que nascer uma nova operacao em `services/domain/<grupo>/<operacao>/`.
   - Registrar o requisito para futura fiscalizacao estatica no `sdd check-arch` (F17) e no `architecture.md.template`: presenca do `README.md` nos dois niveis, presenca das secoes obrigatorias e sincronia exata entre as pastas de submodulos existentes e a secao `## O que Contem` do agrupador (sem itens faltantes nem orfaos).

## 4. Fora de Escopo
- Nao exigir `README.md` em `services/integrations/` ou `services/utils/` nesta spec.
- Nao incluir links para `specs/` nos `README.md` de dominio (evita obsolescencia; a rastreabilidade permanece nos comentarios `# sdd-task:` do codigo).
- Nao implementar o codigo Python do `sdd check-arch` (F17) nesta spec (apenas registrar o requisito na documentacao/referencia para a Onda 2).

## 5. Restricoes e Riscos
- **Risco de defasagem de `## O que Contem` no agrupador:** mitigado pelos gatilhos obrigatorios nas skills (`allowed_wiring_files` em `sdd-breakdown`, atualizacao em `sdd-implementation`, checagem em `sdd-review`) e pela futura auditoria deterministica no `sdd check-arch` (F17).
- **Risco de proliferacao de texto longo:** mitigado pela proibicao de snippets de codigo/DTOs e pelo formato fixo enxuto de 3 secoes em cada nivel.
