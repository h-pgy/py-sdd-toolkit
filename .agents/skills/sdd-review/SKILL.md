---
name: sdd-review
description: >-
  Etapa 6 do SDD (review) em modo manual (sem CLI), em sessão limpa, sem alterar
  código nem teste, quando todas as tasks estão prontas. Compara a SPEC.md com o
  diff desde a última revisão, aciona sdd-architecture-check e gera o REVIEW.md.
---

# Review (`sdd-review`, etapa 6)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3) e todas as tasks em `done`.
2. Não altere código nem teste. Escreva só em `REVIEW.md` e, ao fechar a spec, em `SPEC.md`.

## 2. Juntar evidências
1. Leia a `SPEC.md` inteira. Rode `git diff <intervalo> -- ':!specs/'` com o "Diff do review" do relatório de `sdd-define-state`; se a origem estiver `ausente`, pare e peça-a ao usuário.
2. Inclua o que ainda não foi commitado: `git diff HEAD` mostra as mudanças, e `git ls-files --others --exclude-standard` lista os arquivos novos, que o `git diff` não mostra.
3. Revise só o que é desta spec. Deixe de fora arquivo listado apenas em task de outra spec. Arquivo que não está em task nenhuma, só cite ao usuário, sem virar achado.
4. Acima de ~2.000 linhas (`--shortstat`), revise em partes, por camada ou grupo de tasks.
5. Acione `sdd-architecture-check` sobre os mesmos arquivos passando a pasta da spec (para conferir `TASK.md` e `allowed_existing_files`), em subagente se houver, e não repita a auditoria dela.
6. Para cada critério de aceite da `SPEC.md`, ache a evidência: teste, arquivo ou comando. Em UI, compare com o `MOCK.md`.

## 3. Procurar problemas
Desconfie do que leu. Registre só problema real e acionável, que o linter não pega:
- Bugfixes: achados de `Bugfixes` de `sdd-architecture-check`, critério de aceite não atendido, contrato divergente, falha entre tasks, brecha de segurança (entrada sem validação, injeção, segredo exposto, permissão), caso de borda, `chore` com lógica sem teste.
- Refatoração: achados de `Refatoração` de `sdd-architecture-check`, duplicação entre tasks, função longa, código morto, nome confuso.
- Documentação e skills, na seção que couber: contradição entre documentos, estado sem próximo passo, exemplo que não funciona, instrução repetida ou que aumentou sem necessidade.

## 4. `REVIEW.md`
```markdown
---
status: draft
reviewed_commit: ""
---

# Review: <EE>_<SS>_<spec>

## Critérios de aceite
1. atendido | não atendido: <evidência em 1 linha>

## Bugfixes
- [ ] B1. <achado em 1 linha> (`arquivo:linha`)

## Refatoração
- [ ] R1. <achado em 1 linha> (`arquivo:linha`)

Cobertura da arquitetura: <linha de sdd-architecture-check>
```
Sem achado, escreva `- Nenhum achado.`. Com mais de um assunto na mesma seção, agrupe em `### <Tema>`. Se o `draft` tem itens sem escolha e nenhuma task nova, só reapresente. Em nova rodada, continue a numeração e não apague os achados anteriores.

## 5. Decidir
1. Pergunte quais itens o usuário aprova: códigos, "todos" ou "nenhum".
2. Se nenhum item foi aprovado, mas há critério de aceite não atendido, pergunte se o usuário aceita fechar com a pendência. Com o "Sim", anote-a ao lado do critério na `SPEC.md` e siga; senão, mantenha o `REVIEW.md` em `draft` e pare.
3. Sem item aprovado, rode antes `SDD_TEST_CMD` e `SDD_CHECK_CMD`: se falharem, registre a falha em Bugfixes e volte ao passo 1; se passarem, ponha `REVIEW.md` em `approved` (com `reviewed_commit` no commit final do "Diff do review" da seção 2), marque os critérios atendidos na `SPEC.md` e ponha-a em `done`.
4. Com item aprovado, marque `[x]` nos aprovados, ponha `REVIEW.md` em `approved` e grave em `reviewed_commit` o commit final do "Diff do review" da seção 2 (não o HEAD de agora); a próxima etapa é `sdd-breakdown`.
