# Padrão Arquitetural SDD (Universal)

Este documento define a **arquitetura padrão obrigatória para projetos Python que adotam o fluxo SDD**.

> [!IMPORTANT]
> **Regra de Extensão Obrigatória por Projeto:**
> - Todo projeto **deve** definir `guidelines/project/architecture.md`, estendendo `guidelines/py_sdd_toolkit/architecture_standard/README.md` e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` sem conflitar com as fronteiras e contratos abaixo.
> - Se definir `guidelines/project/testing.md`, ele **deve** estender `guidelines/py_sdd_toolkit/testing_standard.md` sem conflitar com suas regras.

---

## 1. Princípios Fundamentais

- **Camadas explícitas e rigor graduado:** `<interface>/` (borda fina intercambiável), `application/` (composição e coordenação *stateless*), `domain/` (regras puras com `dtos.py` e `protocols.py`), `integrations/` (clients externos sem cerimônia de DI) e `utils/` (utilitários técnicos pragmáticos).
- **Isolamento de domínio e portas/adaptadores:** `domain/` e `integrations/` não se conhecem; uma operação nunca importa outra operação nem `integrations/`. Quem consome declara o `Protocol` com seus tipos, `composer.py` injeta o client e `adapters.py` converte apenas se os tipos diferirem.
- **Composição e execução *stateless*:** `SharedContext` concentra configuração tipada e recursos compartilhados; `BaseComposer` injeta dependências e devolve `BaseUseCase` *stateless* (ver [application_layer.md](application_layer.md)).
- **Fachada em 1 nível e exceções:** apenas a unidade (com seus subpacotes internos) expõe `__init__.py` com `__all__` (ver [modules_and_layers.md](modules_and_layers.md)); exceções seguem [../code_conventions/exceptions.md](../code_conventions/exceptions.md).
- **Testes espelhando `src/`:** `tests/` espelha diretamente a estrutura de `src/<pacote>/` (ver [../testing_standard.md](../testing_standard.md)).

---

## 2. Topologia Canônica das Camadas

Estrutura canônica de qualquer projeto Python que adota o padrão SDD:

```text
<projeto>/
├── guidelines/
│   ├── project/                       # architecture.md (obrigatório), testing.md, design_system.md
│   └── py_sdd_toolkit/                # architecture_standard/, code_conventions/, testing_standard.md
├── specs/                             # <EE>_<epico>/<EE>_<SS>_<spec>/
├── src/<pacote>/
│   ├── main.py                        # Entrypoint mínimo
│   ├── <interface>/                   # cli/, api/, web/, workers/
│   ├── application/                   # context.py, base.py (ou base/) e use_cases/<caso_de_uso>/
│   ├── domain/                        # <grupo>/<operacao>/ e <grupo>/shared/<nome>/
│   ├── integrations/                  # <recurso>/client.py
│   └── utils/                         # Utilitários técnicos
└── tests/                             # Espelha src/<pacote>/
```

---

## 3. Matriz de Dependências

| Camada | Pode Importar | Proibido Importar |
|---|---|---|
| `<interface>/` | `application/`, `utils/`, stdlib e bibliotecas da interface | `domain/`, `integrations/` |
| `application/` | `domain/`, `integrations/`, `utils/` | `<interface>/` |
| `domain/<grupo>/<operacao>/` | `utils/`, `domain/<grupo>/{models,constants}.py`, `domain/<grupo>/shared/`, stdlib e tipos puros | Outros serviços/operações de `domain/`, `integrations/`, `application/`, `<interface>/` |
| `integrations/` | `utils/`, bibliotecas externas | `domain/`, `application/`, `<interface>/` |
| `utils/` | stdlib, bibliotecas técnicas básicas | `integrations/`, `domain/`, `application/`, `<interface>/` |

---

## 4. Guias Detalhados

Quando ler cada guia: [reading_guide.md](reading_guide.md).
