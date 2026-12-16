# Arquitetura do Projeto: py-sdd-toolkit

Este documento especializa a arquitetura do repositório `py-sdd-toolkit`, adotando e estendendo [architecture_standard/README.md](architecture_standard/README.md) e [code_conventions/README.md](code_conventions/README.md). Abaixo estão registradas apenas as decisões específicas deste projeto.

---

## 1. Visão Geral

O `py-sdd-toolkit` é um motor de governança para o fluxo SDD (*Spec-Driven Development*) composto por **skills e templates** e uma **CLI unificada** (`cli/`). As skills orientam o trabalho dos agentes de IA, enquanto a CLI fornece código determinístico para garantir que as etapas da metodologia sejam seguidas na ordem correta. A CLI opera em **dois modos** sobre os mesmos casos de uso de `app/`, alterando apenas o despacho e a formatação na camada de interface: o modo humano retorna saída formatada no terminal, e o modo agente recebe entrada em JSON e emite apenas JSON no stdout, distinguindo sucesso, bloqueio de fluxo, estado corrompido e erro. A execução é controlada por uma **máquina de estados** integrada ao orquestrador base, que deriva o estado atual a partir da branch Git e dos artefatos do repositório (sem arquivo de estado paralelo) e bloqueia operações fora da etapa esperada ou em estado corrompido.

---

## 2. Skills e Ativos (`resources/`)

O diretório `resources/` reúne as skills SDD, templates de artefatos e documentos de referência distribuídos aos projetos usuários. As skills conduzem o agente no processo; a CLI executa as validações e transições de governança.

---

## 3. Máquina de Estados e Orquestrador Base

- **Estado derivado sob demanda:** o estado do fluxo é inferido em tempo de execução a partir da branch Git ativa e dos artefatos do repositório, sem arquivo de estado paralelo.
- **Pré-condições no orquestrador base:** todo comando declara em quais estados do fluxo pode ser executado; comandos autorizados a rodar em estados corrompidos declaram essa exceção.
- **Validação em duas fases:** antes de executar o comando, o orquestrador base verifica primeiro a integridade dos artefatos (rejeitando estados corrompidos) e depois se o estado atual satisfaz as pré-condições do comando (bloqueando execuções fora de ordem).

---

## 4. Arquivos de Wiring Permitidos (`allowed_wiring_files`)

Pela regra de isolamento por task ([code_conventions/task_isolation.md](code_conventions/task_isolation.md)), tasks de implementação criam apenas arquivos `.py` novos, com exceção dos arquivos de composição e roteamento (*wiring*) necessários para conectar o novo código ao restante da aplicação. Neste repositório, os arquivos autorizados para esse papel são:

- `__init__.py` de pacotes agrupadores (para reexportar novos submódulos na fachada do pacote, ex.: `services/domain/<grupo>/__init__.py`);
- contexto compartilhado de `app/` (registro de novos recursos ou adapters compartilhados);
- roteamento/entrypoint de `cli/` (registro de novos comandos).
