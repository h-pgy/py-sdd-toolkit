# Granularidade de Arquivos e Promoção a Subpacote

Regras para evitar arquivos `.py` monolíticos e manter módulos coesos:

- **Proibição de arquivos monolíticos:** qualquer arquivo da anatomia de um submódulo (`models.py`, `service.py`, `ports.py`, `exceptions.py`) pode — e deve — ser promovido a um **subpacote** (diretório com `__init__.py` reexportando a interface pública via `__all__`) assim que começar a crescer, preservando exatamente os mesmos imports para quem consome o submódulo.
- **Classes de operação / comportamento (`service.py`, adapters, helpers):** idealmente **1 classe por arquivo** (no máximo **2**, apenas quando forem fortemente coesas e indissociáveis).
- **Estruturas de dados (`models.py`: DTOs, dataclasses, entidades) e exceções:** podem ser agrupadas no mesmo arquivo quando diretamente relacionadas, respeitando o limite prático de **4 a 5 definições por arquivo**; acima disso, dividir em um subpacote (ex.: `models/input.py`, `models/output.py`, `models/entities.py` reexportados em `models/__init__.py`).
