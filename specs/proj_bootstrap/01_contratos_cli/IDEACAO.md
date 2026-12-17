---
approved: false
implemented: false
requires_ui_mock: false
---

# Ideação: Contratos da CLI e dos Comandos (`sdd` e `sdd_agent`)

## 1. Épico e Identificador
- Épico: `proj_bootstrap`
- Spec: `specs/proj_bootstrap/01_contratos_cli/`
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
Definir e implementar a fundação de contratos compartilhados por **todos** os comandos da CLI do `py-sdd-toolkit` (`sdd` para humanos e `sdd_agent` para agentes de IA) antes da implementação do primeiro comando funcional (`02_init_projeto`). Isso inclui a camada base de orquestração (`app/context.py`, `app/base.py`), o contrato de despacho e entrada/saída da CLI (`main.py`, `cli/router.py`, `cli/formatter.py`), o envelope JSON ACI, a tabela de códigos de saída (*exit codes*), o catálogo de códigos de erro e o protocolo de interação quando um comando precisa de entrada adicional do usuário (`needs_input` / prompt interativo).

## 3. Pontos em Aberto para Fechar na Ideação
- Escopo exato do envelope JSON ACI nesta fundação (envelope completo de 8 chaves + exit codes `0/1/2/3` conforme `NOTA_20261214_contrato_json_aci_e_codigos_erro.md` ou versão enxuta inicial).
- Protocolo de entrada em `sdd_agent` (flags CLI vs. JSON via `--input`/`stdin`) e protocolo de `needs_input` (prompt no modo humano vs. instrução JSON no modo agente).
- Contrato do `BaseOrchestrator` / `BaseContainer` / `SharedContext` em `app/` (incluindo como prepara os ganchos para a futura máquina de estados sem acoplá-la ainda).
- Quais exceções/códigos de erro base nascem nesta spec.

## 4. Fora de Escopo (Preliminar)
- Implementação de comandos funcionais específicos como `init` (`02_init_projeto`), `update`, `doctor`, `gate`, `status`, etc.
- Implementação completa da máquina de estados (`services/domain/state_machine/`).
