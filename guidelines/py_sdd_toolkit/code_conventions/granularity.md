# Granularidade de Arquivos e Promoção a Subpacote

Regras para manter módulos coesos, evitando tanto arquivos monolíticos quanto sobre-fragmentação artificial:

- **Critério primário — SRP + OCP:** cada arquivo `.py` deve concentrar **uma responsabilidade coesa e uma única razão para mudar**, sendo aberto para extensão sem obrigar reescrita de responsabilidades não relacionadas. Organização e divisão de arquivos seguem coesão conceitual, não cotas numéricas arbitrárias.
- **Promoção a subpacote:** qualquer arquivo da anatomia de uma unidade (`dtos.py`, `models.py`, `protocols.py`, `constants.py`, `exceptions.py`, `service.py`, `client.py`, `use_case.py`) pode — e deve — ser promovido a um **subpacote** (diretório com `__init__.py` reexportando a interface pública via `__all__`) quando acumular sub-responsabilidades distintas, preservando exatamente os mesmos imports para quem consome a unidade (ver [../architecture_standard/modules_and_layers.md](../architecture_standard/modules_and_layers.md)).
- **Tamanho como sinal de alerta (não regra rígida):**
  - **Arquivos acima de ~250 linhas:** sinal de alerta para revisar se há responsabilidades misturadas que devem ser separadas ou promovidas a subpacote.
  - **Micro-arquivos de ~10–15 linhas fragmentando a mesma responsabilidade:** sinal de sobre-fragmentação (ex.: quebrar passos internos de um mesmo fluxo ou helpers indissociáveis em vários arquivos triviais por mera simetria). Mantenha lógica fortemente coesa junta no mesmo arquivo (ver [classes.md](classes.md)).
- **Arquivos canônicos curtos de papel distinto são válidos:** o alerta contra sobre-fragmentação **não** proíbe arquivos canônicos curtos com papel conceitual distinto (`exceptions.py`, `constants.py`, `protocols.py`, `dtos.py`, `models.py`), que continuam perfeitamente válidos quando o conceito realmente existir — nunca crie arquivos vazios ou artificiais apenas para espelhar uma estrutura.
