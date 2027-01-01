---
status: draft
requires_ui_mock: false
---

# Ideação: Inicialização de Projeto (`sdd init-project`)

Criada em 01/01/2027, na divisão da antiga `00_05_init_projeto`.

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_07_init_projeto/`
- Âncora: **Vertical**, com um caso de uso, `application/use_cases/init_project/`.
- Interface visual (`requires_ui_mock`): `false`
- Depende de `00_05_configuracao_projeto` e `00_06_scaffold_projeto` prontas.

## 2. Problema e Objetivo
Preparar um projeto para o fluxo SDD com um comando só, executando em ordem as ações que já existem. Deve ser fácil acrescentar outro passo depois.

## 3. O que Entra

### 3.1 Passos
- Lista ordenada, hoje com dois: `configure-project` e `scaffold-project`.
- Cada passo é um comando (`application/commands/`) que executa uma ação do `ActionRegistry`, que já existe. Não há um segundo registry.
- Passo novo: registrar a ação e acrescentá-la à lista.
- `--no-scaffold` tira o `scaffold-project` da execução. `--package` é repassado a ele.

### 3.2 Falha em um passo
- Cada ação desfaz só o que é dela. Os passos já concluídos ficam, e os seguintes não rodam.
- Um aviso bem claro, em texto e em JSON, diz:
  - que a inicialização ficou incompleta;
  - quais passos foram concluídos e continuam no projeto;
  - qual falhou e quais não rodaram;
  - que rodar `init-project` de novo, depois de corrigir a causa, continua de onde parou.
- O erro do passo que falhou aparece como está, com o código e os avisos dele.
- Rodar de novo é seguro, porque as duas ações pulam o que já está pronto.

### 3.3 Regra de arquitetura
- O padrão não diz se um caso de uso pode executar outro. Esta spec registra a regra em `guidelines/project/architecture.md`: só por ação registrada, sem importar o outro caso de uso.
- Os exemplos desse documento que usam `init` passam a usar o nome real da ação.

### 3.4 CLI
- `sdd init-project [--package <nome>] [--no-scaffold] [--path <diretorio>] [--json]` e `sdd_agent init-project [--input <json>]`.
- A resposta traz o resultado de cada passo e junta os avisos de todos.

## 4. Fora de Escopo
- Desfazer passos já concluídos.
- Escolher os passos por configuração ou por plugin.

## 5. Restrições e Riscos
- **Aviso perdido:** hoje `BaseUseCase.run()` troca os avisos do erro pelos da própria execução. Num caso de uso que executa outro, os avisos do passo que falhou sumiriam. O planning precisa resolver isso.
- **Aviso genérico:** o rollback de um comando irreversível já gera um aviso, mas ele só cita o nome da classe. O aviso de 3.2 precisa de texto próprio.
- **Ctrl+C e erro inesperado:** nesses casos os avisos do rollback vão só para o log. O planning define como o aviso de 3.2 chega à pessoa.

## 6. Decisões (01/01/2027)

| Tema | Decisão |
|---|---|
| Nome da ação | `init-project` |
| Passo que falha | Os anteriores ficam, com aviso bem claro |
| Registry | O `ActionRegistry` atual, com uma lista ordenada de passos |
