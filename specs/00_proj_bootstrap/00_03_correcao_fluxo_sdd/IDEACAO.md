---
approved: true
implemented: false
requires_ui_mock: false
---

# Ideação: Correção do Fluxo SDD

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_03_correcao_fluxo_sdd/`
- Âncora: Transversal (skills, guidelines e configuração do fluxo)
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
A avaliação do workflow (25/12/2026, commit `459693d`) encontrou quatro problemas:

1. **O fluxo trava ou fecha sem revisão.** Teste aprovado não pode mudar quando o contrato muda, task criada depois do review fecha sem novo review, e `TASK.md` aguardando aprovação não tem rota.
2. **Há 14 contradições entre os documentos.** Sete podem mudar o que o agente faz.
3. **A carga está no limite.** Uma sessão chega a 237 itens de regra e 7.456 palavras de instrução, para um orçamento de 150 a 200 itens.
4. **Mudança pequena paga a cerimônia inteira.** Um bugfix de uma linha passa por 3 sessões e 2 aprovações.

**Objetivo:** corrigir o fluxo e terminar com menos instruções do que hoje. A última task mede a carga por etapa, corta o que sobra e testa se as instruções são entendidas sem ambiguidade.

## 3. Decisões Fechadas e Escopo

### 3.1 Já validadas no relatório
- Teste travado pode mudar em casos definidos, sempre com aprovação.
- O review reabre quando a spec ganha task nova.
- Fast-track em uma sessão e com uma aprovação.
- `TASK.md` mostra a lógica central em código, e `detalhar` pede o resto.
- Contrato é só o que se vê de fora da spec.
- `docs`, `config` e `deploy` viram um tipo só.
- DTO sempre em `domain/`, comportamento comum em `domain/<grupo>/shared/` e funções no lugar das factories.
- `project/architecture.md` fica só com invariantes, fronteiras e wiring.

### 3.2 Novas, para confirmar na aprovação
1. **Um campo `status` no lugar de `approved`, `implemented` e `needs_review`.** É a mudança mais ampla. Um script converte os artefatos de todas as specs. *(Confirmada em 25/12/2026.)*
2. **Reescrever oito skills, em vez de só remendar.** Os remendos somariam texto a skills que já estão no limite. Os rascunhos prontos cortam as skills e guidelines de 16.993 para cerca de 12.100 palavras.
3. **Juntar `sdd-create-use-case` a `application_layer.md` e remover a skill.** Quase todo o conteúdo já está lá, e nenhuma etapa a chama.
4. **Criar a spec de refatoração do código como `00_04`,** porque ela precisa vir antes do `init`. As duas seguintes andam mais uma posição. *(Confirmada em 25/12/2026.)*
5. **Teto de instruções por etapa:** até 120 itens na leitura obrigatória e, no pior caso, até 180 itens e 320 frases. Os rascunhos sozinhos ainda passam disso. A última task corta a repetição entre os guias para caber.
6. **Aprovar a divisão no breakdown e cada task em separado.** O breakdown valida só tamanho, cobertura e ordem das tasks. O conteúdo é lido e aprovado uma a uma, na skill nova `sdd-task-review`, antes do TDD ou da implementação. *(Pedida em 26/12/2026.)*

## 4. Fora de Escopo
- Regras de front-end, de mock e de teste de UI, que serão revistas depois. `sdd-ui-mock` e a regra de mock de `sdd-ideation` só mudam no nome do campo de estado.
- Uma spec por caso de uso, alerta de ~15 testes e versão reduzida do padrão: ficam como estão.
- Gates, hashes e medição de carga em código: entram com a CLI.
- Código em `src/` e `tests/`: fica para a spec de refatoração.
- Conteúdo das notas históricas em `bootstrap-notes-reference/references/`.

## 5. Restrições e Riscos
- **A spec muda as skills que a executam.** Por isso as skills, o estado e os artefatos trocam de formato juntos, na primeira task. As seguintes já rodam no fluxo novo e servem de teste real.
- **Encurtar pode apagar regra.** A `SPEC.md`, seção 4.6, lista as regras que saem, para você decidir antes da aprovação.
- **O bloqueio de Git não é barreira de segurança.** `git -C . push`, por exemplo, não é pego. A regra escrita continua valendo.
