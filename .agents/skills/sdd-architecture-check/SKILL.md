---
name: sdd-architecture-check
description: >-
  Auditoria de arquitetura do SDD, somente leitura. Compara código ou diff com o
  checklist.md do padrão e com guidelines/project/architecture.md e devolve as
  violações e a cobertura. Acionada por sdd-review ou sob demanda.
---

# Auditoria de arquitetura (`sdd-architecture-check`)

## 1. Limites
- Só leitura: não crie nem altere arquivo. Devolva o resultado a quem chamou.
- Não repita o que o linter já aponta nem sugira nada fora do checklist.
- Rode em subagente, se houver.

## 2. Auditar
1. Leia `guidelines/py_sdd_toolkit/architecture_standard/checklist.md`, `guidelines/project/architecture.md` e, se existir, `guidelines/project/testing.md`. Abra outro guia só para tirar dúvida sobre um item.
2. Escopo: o diff e a pasta da spec (vale a união dos `allowed_existing_files` das tasks) que `sdd-review` passar, ou os arquivos que o usuário indicar; sem indicação, o diff da branch.
3. Percorra todas as seções do checklist e classifique cada item como OK, violação ou N/A.
4. Registre só violação real, em 1 linha, com `arquivo:linha` e o item do checklist.
5. Violação vai para `Refatoração`. Só vai para `Bugfixes` a que quebra a execução ou um contrato, como exceção que vaza, estado que sobra entre chamadas ou pré-condição ignorada.

## 3. Saída
```markdown
Cobertura: <n> OK, <n> violações, <n> N/A. Não conferido: <o quê e por quê, ou "nada">

### Refatoração
- <achado> (`arquivo:linha`, checklist <seção>)

### Bugfixes
- Nenhum achado.
```
