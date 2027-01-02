---
status: needs_review
spec_version: 1
base_commit: ""
---

# Spec: Autodocumentacao via README.md em Dois Niveis

## 1. Objetivo e Escopo

### Objetivo
Estabelecer e governar o padrao de autodocumentacao em dois niveis via `README.md` para toda a arvore de codigo em `src/py_sdd_toolkit/` (`services/domain/`, `services/integrations/`, `services/utils/`, `app/` e `cli/`), **e entregar a primeira funcionalidade executavel da CLI** no padrao Ports & Adapters: duas funcoes de dominio expostas via CLI que (1) **geram** o `README.md` no template correto a partir de uma entrada JSON e (2) **validam** se um `README.md` existente esta no padrao, usando JSON simples de entrada/saida nesta etapa inicial.

### O que Entra
- **Governanca e Documentacao:**
  - Definicao normativa do padrao de `README.md` em dois niveis para `services/<camada>/<grupo>/`, `app/`, `app/orchestrators/`, `cli/` e `cli/commands/` (Nivel 1: 3 secoes) e suas unidades (`services/<camada>/<grupo>/<unidade>/`, `app/orchestrators/<caso_de_uso>/`, `cli/commands/<comando>/` — Nivel 2: 4 secoes, incluindo `## Entradas e Saidas` em linguagem simples sem citar codigo).
  - Atualizacao de `docs/references/architecture.md` (incluindo o `README.md` do agrupador pai em `allowed_wiring_files`), das skills (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) e da nota de referencia de `architecture.md.template` / `sdd check-arch` (F17).
- **Implementacao Python (Ports & Adapters + CLI inicial):**
  - Submodulo de dominio para **gerar `README.md`** (`services/domain/scaffold/gerar_readme_servico/`) a partir de entrada JSON validada, renderizando o template Markdown correto (Nivel 1 ou Nivel 2), persistindo via porta e retornando JSON simples de sucesso.
  - Submodulo de dominio para **validar `README.md`** (`services/domain/quality/validar_readme_servico/`), verificando secoes obrigatorias, ausencia de codigo/links para `specs/` e sincronia de `## O que Contem` no Nivel 1, retornando JSON simples com o resultado.
  - Adapter de filesystem em `services/integrations/storage/` implementando as portas (`typing.Protocol`) de leitura, escrita e listagem de subdiretorios.
  - Composicao em `app/` (`container.py` e orchestrators) e exposicao minima em `cli/` + `main.py` (`sdd`), recebendo JSON de entrada e emitindo JSON simples de saida.
  - **Dogfooding:** todos os novos agrupadores e unidades criados em `services/`, `app/` e `cli/` ja nascem com seus proprios `README.md` de Nivel 1 e Nivel 2 validos.

### O que Fica Fora
- Inclusao de links para `specs/` nos `README.md` de codigo.
- Envelope JSON ACI completo de 8 chaves (`schema_version`, `context`, `next_action`, etc.) — sera adotado em spec propria de CLI/ACI; aqui usa-se JSON simples.
- Analise AST completa do `sdd check-arch` (F17).

---

## 2. Codigo Existente Relacionado

Ver levantamento completo em [`CODIGO_RELACIONADO.md`](./CODIGO_RELACIONADO.md). Principais ponteiros:
- `pyproject.toml:19-21`: entrypoints `sdd` (`py_sdd_toolkit.main:main`) e `sdd_agent` (`py_sdd_toolkit.main:main_agent`).
- `src/py_sdd_toolkit/__init__.py:1-5`: raiz do pacote Python.
- `docs/references/architecture.md:7-43`: estrutura de diretorios (`cli/`, `app/`, `services/domain/`, `services/integrations/`, `services/utils/`).
- `docs/references/architecture.md:47-82`: fronteiras de dependencia, submodulos granulares (`__call__`, `models.py`, `ports.py`, `exceptions.py`, `service.py`) e fachadas em dois niveis (`__init__.py` + `__all__`).
- `docs/references/architecture.md:98-107`: isolamento fisico por task (`allowed_wiring_files`) e marcador `# sdd-task:`.
- `.agents/skills/sdd-planning/SKILL.md:33-36`, `sdd-breakdown/SKILL.md:31-42`, `sdd-implementation/SKILL.md:25-26`, `sdd-review/SKILL.md:22-28`: pontos de integracao dos gatilhos de governanca.
- `.agents/skills/sdd-notes-reference/references/NOTA_20261210_padroes_arquitetura_python_e_comandos_cli_sdd.md:16-45,94`: referencia de `architecture.md.template` e `sdd check-arch` (F17).

---

## 3. Arquitetura e Componentes

Seguindo rigorosamente `docs/references/architecture.md`:

```text
cli/ (parse de JSON de entrada + impressao de JSON simples de saida)
  └──► app/ (container.py injeta adapters nas ports + orchestrators)
         ├──► services/domain/scaffold/gerar_readme_servico/   (Ports & Adapters, __call__)
         ├──► services/domain/quality/validar_readme_servico/  (Ports & Adapters, __call__)
         └──► services/integrations/storage/                   (Driven Adapter de filesystem)
```

1. **Dominio — Geracao (`services/domain/scaffold/gerar_readme_servico/`):**
   - `models.py`: DTOs imutaveis (`@dataclass(frozen=True)`) validando tipo/nivel (`1` ou `2`) e campos obrigatorios de entrada e saida.
   - `ports.py`: `ReadmeWriterPort` (`typing.Protocol`) para escrita do arquivo `README.md`.
   - `exceptions.py`: erros tipados de validacao de entrada/template (ex.: nivel invalido, campo obrigatorio ausente, conteudo com bloco de codigo ou link proibido para `specs/`).
   - `service.py`: classe callable unica (`__call__`) que valida a entrada, gera o Markdown no padrao exato do nivel e persiste via `ReadmeWriterPort`.
2. **Dominio — Validacao (`services/domain/quality/validar_readme_servico/`):**
   - `models.py`: DTOs imutaveis de entrada (caminho alvo e nivel esperado) e saida (status booleano + lista de violacoes).
   - `ports.py`: `ReadmeReaderPort` (`typing.Protocol`) para leitura de `README.md` e listagem de subdiretorios irmaos no caso de Nivel 1.
   - `exceptions.py`: erros tipados de leitura/alvo inexistente ou nivel invalido.
   - `service.py`: classe callable unica (`__call__`) que verifica presenca das secoes obrigatorias, ausencia de blocos de codigo e links para `specs/`, e sincronia de `## O que Contem` no Nivel 1.
3. **Integracoes (`services/integrations/storage/`):**
   - Adapter concreto de filesystem implementando as portas de leitura, escrita e listagem de diretorios (sem importar `domain/`, `app/` ou `cli/`).
4. **Aplicacao e CLI (`app/` e `cli/` + `main.py`):**
   - `app/container.py` instancia o adapter de `storage` e injeta nos servicos de dominio.
   - `cli/` + `main.py` expoem comandos iniciais (ex.: `sdd readme-generate` e `sdd readme-validate`, ou subcomandos equivalentes) que recebem payload JSON (via argumento ou stdin), acionam o orchestrator e imprimem JSON simples em stdout.
5. **Governanca (`docs/references/architecture.md` e `.agents/skills/`):**
   - Atualiza `architecture.md`, as 4 skills (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) e a nota de referencia de `check-arch` (F17).

---

## 4. Contratos e Modelo de Dados

### 4.1 Padrao Markdown do Nivel 1 — Agrupador
- Aplicavel a diretorios agrupadores e de camada: `services/domain/<grupo>/`, `services/integrations/<grupo>/`, `services/utils/<grupo>/`, `app/`, `app/orchestrators/`, `cli/` e `cli/commands/`.
- **3 secoes obrigatorias:**
  1. `## Logica de Agrupamento` (2 a 3 linhas)
  2. `## O que Contem` (`- \`<item>\`: <responsabilidade em 1 linha>`)
  3. `## O que Nao Contem`

### 4.2 Padrao Markdown do Nivel 2 — Unidade Executavel
- Aplicavel a unidades/submodulos: `services/domain/<grupo>/<unidade>/`, `services/integrations/<grupo>/<unidade>/`, `services/utils/<grupo>/<unidade>/`, `app/orchestrators/<caso_de_uso>/` e `cli/commands/<comando>/`.
- **4 secoes obrigatorias:**
  1. `## Responsabilidade` (2 a 3 linhas)
  2. `## Entradas e Saidas` (descricao simples do que entra e sai, sem citar codigo, tipos, classes ou campos de DTO; 2 a 4 linhas)
  3. `## Fora de Escopo`
  4. `## Quando Usar` (2 a 3 bullets)

### 4.3 Contratos JSON Simples (Entrada e Saida da CLI Inicial)
- **Geracao de `README.md`:**
  - Entrada JSON: `target_path` (caminho do `README.md` ou diretorio), `level` (`1` ou `2`) e os campos correspondentes ao nivel (`logica_agrupamento`, `o_que_contem`, `o_que_nao_contem` para Nivel 1; `responsabilidade`, `entradas_e_saidas`, `fora_de_escopo`, `quando_usar` para Nivel 2).
  - Saida JSON (sucesso): `{"status": "ok", "action": "generate", "level": 1|2, "path": "..."}`.
  - Saida JSON (erro de validacao): `{"status": "error", "error": "..."}`.
- **Validacao de `README.md`:**
  - Entrada JSON: `target_path` (caminho do `README.md` ou diretorio) e `level` (`1` ou `2`).
  - Saida JSON (sucesso/valido): `{"status": "ok", "action": "validate", "level": 1|2, "path": "...", "valid": true, "errors": []}`.
  - Saida JSON (invalido/erro): `{"status": "ok", "action": "validate", ..., "valid": false, "errors": ["..."]}` (ou `{"status": "error", "error": "..."}` se JSON/alvo invalido).

### 4.4 Contrato de Governanca e `allowed_wiring_files`
- O `README.md` do agrupador pai (`services/<camada>/<grupo>/README.md`, `app/README.md`, `app/orchestrators/README.md`, `cli/README.md`, `cli/commands/README.md`) passa a ser arquivo elegivel em `allowed_wiring_files` sempre que uma task cria ou remove uma unidade/caso de uso/comando.
- Requisitos para `sdd check-arch` (F17): presenca de `README.md` nos dois niveis em `services/`, `app/` e `cli/`, presenca das secoes obrigatorias (3 no Nivel 1, 4 no Nivel 2) e sincronia exata entre itens existentes e `## O que Contem`.

---

## 5. Restricoes Nao-Funcionais

- **Validacao estrita de tipos e fronteiras:** `mypy` strict limpo, `ruff check .` limpo e `pytest` 100% verde (`AGENTS.md`).
- **Isolamento de dominio:** `gerar_readme_servico` e `validar_readme_servico` nao importam `services/integrations/`, `app/`, `cli/` nem submodulos irmaos; comunicam-se com filesystem exclusivamente via `ports.py` (`typing.Protocol`).
- **Orcamento e pureza dos `README.md`:** alvo ~15–30 linhas (Nivel 1) e ~18–30 linhas (Nivel 2); proibido incluir blocos de codigo, assinaturas, campos de DTO ou links para `specs/`.
- **Rastreabilidade:** toda `class` e `def` nova em Python carrega `# sdd-task: specs/00_proj_bootstrap/00_08_autodocumentacao_readme_dominio/tasks/<task>/TASK.md`.

---

## 6. Criterios de Aceite Macro

- [ ] `docs/references/architecture.md`, as 4 skills (`sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review`) e a nota de referencia de `check-arch` (F17) estao atualizadas com o padrao de `README.md` em dois niveis para `services/`, `app/` e `cli/`.
- [ ] Submodulo `gerar_readme_servico` implementado no padrao Ports & Adapters (`__call__`, DTOs tipados, `ports.py`, `exceptions.py`), validando entrada JSON e gerando `README.md` valido de Nivel 1 e Nivel 2.
- [ ] Submodulo `validar_readme_servico` implementado no padrao Ports & Adapters, validando secoes obrigatorias, ausencia de codigo/links proibidos e sincronia de `## O que Contem` no Nivel 1.
- [ ] Adapter de filesystem em `services/integrations/storage/`, composicao em `app/` e comandos iniciais na CLI (`cli/` + `main.py`) funcionando com entrada e saida em JSON simples.
- [ ] Todos os agrupadores e unidades criados em `services/`, `app/` e `cli/` possuem seus proprios `README.md` validos (dogfooding validado pela propria funcao de verificacao).
- [ ] Suite completa (`uv run pytest -q --tb=short --no-header`) e checks (`uv run ruff check . && uv run mypy .`) 100% verdes.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-15` | Versão inicial da especificação. |
| `1` | `2026-12-29` | Revisão pedida pela `00_04_refatoracao_application` (versões `1` a `6`): `app/` vira `application/`, e `BaseComposer` substitui container e orchestrator. Os caminhos `app/`, `app/orchestrators/` e `app/container.py` deixam de valer. Na versão `2`, `ActionDescriptor` recebe a classe do composer em `composer`, e cada composer declara `use_case`; na `3`, o registro declara o tipo da entrada, `ActionDescriptor[<Input>](...)`; na `4`, de `2026-12-30`, chave que a entrada da ação não tem é recusada com `INVALID_ARGUMENT`, sem a ação declarar nada; na `5`, do mesmo dia, `stdin` fechado no `sdd_agent` vale como `{}`; na `6`, de `2026-12-31`, os quatro parâmetros de `BaseUseCase.__init__` são obrigatórios, e o composer passa todos, com `None` no que não tiver. Contratos na `SPEC.md` dela, seção 4. |
| `1` | `2027-01-01` | Revisão pedida pela `00_05_configuracao_projeto` (versão `1`): a primeira ação da CLI passa a ser o `configure-project`; arquivo só é escrito por command com `undo`, que fica em `application/commands/` e usa `utils/files`, e não por adapter de escrita; `guidelines/py_sdd_toolkit/` e as skills `sdd-*` passam a ser distribuídas, então regra nova nelas chega a todo projeto. Contratos na `SPEC.md` dela, seção 4. |
<!-- SDD-VERSIONS-END -->
