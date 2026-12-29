---
name: sdd-define-state
description: >-
  Temporária, até a CLI existir. Lê specs/ e o Git, somente leitura, e devolve
  um relatório fixo com o estado do SDD: specs abertas, status de cada artefato,
  tasks liberadas e bloqueios. Acionada pelo gate comum de sdd-workflow. Aceita
  a spec como argumento.
context: fork
agent: Explore
background: false
---

# Estado do SDD (`sdd-define-state`)

## 1. Limites
- Só leitura: não corrija nada, não mude `status` e não escolha a próxima etapa.
- Todo valor sai de um comando da seção 2 (exceto a leitura do Registro de Versões na seção 3.4). Do painel da `SPEC.md`, use só os nomes das tasks, nunca o status.
- Não deduza: arquivo ou campo que falta sai como `ausente`.

## 2. Coletar
Na raiz do repositório, rode o bloco inteiro:
```bash
epico=$(git branch --show-current)
echo "branch: $epico | HEAD: $(git rev-parse HEAD)"
git status --short
grep -nE "SDD_(TEST|CHECK)_CMD:" AGENTS.md CLAUDE.md
find "specs/$epico" -not -path "*/rascunhos/*" -regextype posix-extended \
  -regex ".*/(IDEACAO|MOCK|SPEC|REVIEW|TASK|TESTS)\.md" | sort | xargs -r awk '
  BEGIN { ORS = "" }
  FNR == 1 { dentro = /^---$/; print "\n" FILENAME; next }
  /^---$/ { dentro = 0 }
  dentro && /^[a-z_]+:/ { mostra = /^(status|task_type|spec_version|depends_on|fast_track|requires_ui_mock|base_commit|reviewed_commit):/ }
  dentro && mostra { print " | "; print }
  END { print "\n" }'
```
A spec está aberta se a `SPEC.md` está ausente ou fora de `done`, ou se alguma task está fora de `done`. Detalhe a spec recebida como argumento ou, sem argumento, a aberta de menor número. Nela, rode também:
```bash
spec=specs/<EE>_<epico>/<EE>_<SS>_<spec>
[ -f $spec/REVIEW.md ] && grep -nE "^- \[x\]" $spec/REVIEW.md | grep -v -- "-> "   # aprovados sem task
[ -f $spec/SPEC.md ] && sed -n '/SDD-TASKS-START/,/SDD-TASKS-END/p' $spec/SPEC.md | cut -d'|' -f2 |
  grep -oE "[0-9]{2}_[0-9]{2}_[0-9]{2}_[a-z0-9_]+" | sort -u |
  while read -r task; do [ -f "$spec/tasks/$task/TASK.md" ] || echo "sem TASK.md: $task"; done
[ -f $spec/tests.sha256 ] && sha256sum -c --quiet $spec/tests.sha256 && echo "hashes ok"
```

## 3. Avaliar
Uma task está **liberada** quando tudo isto vale; senão, escreva o primeiro motivo que falhar:
1. a `SPEC.md` está em `approved`;
2. a task está em `approved`;
3. toda task de `depends_on` está em `done`;
4. a `spec_version` da task é igual à da `SPEC.md`. Se for menor, leia o Registro de Versões: ela serve se nenhuma mudança desde então afeta a task.

É **bloqueio**:
- branch `main`, `master` ou fora do formato `<EE>_<epico>`;
- arquivo que existe, mas com `status` ausente ou fora dos valores da seção 2 de `.agents/skills/sdd-workflow/SKILL.md`;
- `depends_on` que cita task inexistente.

## 4. Relatório
Devolva só isto, com todas as linhas:
```text
Branch: <nome> | HEAD: <hash> | Sem commit: <n> arquivos
SDD_TEST_CMD: <declarado ou ausente> | SDD_CHECK_CMD: <declarado ou ausente>
Specs abertas: <lista, ou "nenhuma">
Spec detalhada: <EE>_<SS>_<spec>
- IDEACAO.md: <status>, requires_ui_mock: <valor>
- MOCK.md: <status>
- SPEC.md: <status>, spec_version: <n>, base_commit: <hash>
- REVIEW.md: <status>, reviewed_commit: <hash>, aprovados sem task: <códigos, ou "nenhum">
- Diff do review: <reviewed_commit ou, se vazio, base_commit; sem os dois, "ausente">..<HEAD>
- No painel, sem `TASK.md`: <tasks, ou "nenhuma">
- Hashes dos testes: ok | falhou em <arquivos> | sem arquivo

| Task | Tipo | Versão | fast_track | status | TESTS.md | Liberada |
|---|---|---|---|---|---|---|
| <EE>_<SS>_<TT> | <tipo> | <spec_version> | <sim ou ausente> | <status> | <status, ou "-" em refactor, chore e fast_track> | sim, ou não: <motivo> |

Bloqueios: <lista com o arquivo de cada um, ou "nenhum">
```
