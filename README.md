<div align="center">

<img src="docs/assets/banner.svg" alt="Sopro" width="720">

# Sopro

**Um companheiro discreto que explica termos técnicos em inglês no exato momento em que eles são falados.**

[![Status](https://img.shields.io/badge/status-prot%C3%B3tipo%20funcional-blueviolet)](#roadmap-em-5-fases)
[![Versão](https://img.shields.io/badge/vers%C3%A3o-0.1.3-blue)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Plataforma](https://img.shields.io/badge/plataforma-Windows%2010%2F11-0078D4?logo=windows&logoColor=white)](#instalação-windows)
[![Testes](https://img.shields.io/badge/testes-542%20passando-success)](tests)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

[Visão geral](#-por-que-o-sopro) ·
[Como funciona](#-como-funciona) ·
[Arquitetura](#arquitetura) ·
[Stack](#-stack) ·
[Instalação](#-instalação-windows) ·
[Desenvolvimento](#-uso-a-partir-do-fonte) ·
[Roadmap](#-roadmap) ·
[Changelog](#-versões-e-changelog)

</div>

---

Você está numa aula, palestra ou call técnica em inglês e ouve *“fairness”* ou *“backlog”*
passar rápido. Parar para pesquisar quebra a atenção; a legenda automática traduz a frase, mas
não explica o termo nem escolhe o sentido certo para a área.

O **Sopro** escuta o áudio do seu computador (ou do microfone), detecta o termo quando ele é
falado e mostra um cartão curto com **termo, tradução e definição no contexto da área** — sem
interromper a aula e sem roubar o foco da janela.

> **Status:** protótipo funcional — Fases 0–4 concluídas. O pipeline completo
> (captura → VAD → transcrição → matcher → pop-up → histórico) roda de ponta a ponta, com
> instalador Windows, assistente de primeira execução, logs sem conteúdo de fala e gestão de
> glossários. A **Fase 5** (escala e portabilidade) está em andamento; a **Fase 6** (curadoria
> assistida) e a **Fase 7** (conta, dados em nuvem e backup) estão planejadas. **542 testes
> automatizados** passando. A fonética pt-BR→EN (`0.2.0`) está implementada, com release
> pendente.

## ✨ Por que o Sopro

- **Pop-up por termo, não legenda corrida** — um cartão temporário, sempre no topo, sem roubar
  o foco do Teams/Meet/Zoom.
- **Local primeiro** — captura, transcrição e matcher funcionam offline; a nuvem de IA
  (Groq) é opcional e só com aviso explícito. A Fase 7 planeja conta e dados em nuvem,
  mantendo cache offline.
- **A definição certa para a área** — recuperação semântica escolhe a acepção correta
  (ex.: *fairness* = “equidade” em IA, não “justiça” genérica).
- **Privacidade por padrão** — no modo local o áudio não é gravado nem enviado; com Groq
  (opt-in), o segmento de áudio é enviado ao provedor. Hoje os dados ficam locais e, na Fase 7
  planejada, vão apenas para a conta do usuário (Clerk/Neon/R2).
- **Somente free tier** — Whisper local, SQLite e, na Fase 7, Clerk/Neon/R2/Workers no plano
  gratuito.
- **Escalável por domínio** — glossários de tecnologia hoje; direito, saúde e finanças depois.

## 🔍 Como funciona

```mermaid
flowchart LR
    A["🎧 Áudio\n(saída do PC / mic)"] --> B["VAD\ndetecção de fala"]
    B --> C["STT\nWhisper local"]
    C --> D["Matcher\nglossário do domínio"]
    D --> E["RAG\ndesambiguação"]
    E --> F["💬 Pop-up\ntermo · tradução · definição"]
    E --> G["💾 Histórico\nSQLite hoje"]
    E -.->|opcional| H["☁️ Groq\n(opt-in)"]
```

O LLM **não** processa toda frase: o caminho rápido é a busca no glossário local. RAG/LLM só
entram para resolver ambiguidade ou termos fora do glossário — o que mantém latência, CPU e
custo baixos. Na Fase 7 planejada, o histórico passa a ter a nuvem como fonte da verdade e o
SQLite vira cache/outbox offline.

## Arquitetura

O Sopro separa três camadas com uma regra rígida: **`core` não conhece sistema operacional,
Qt nem rede**. `platform` isola tudo que depende do ambiente; `app` compõe o pipeline e o
ciclo de vida. Áudio e transcrição são locais; hoje o histórico também é local. A Fase 7
planeja tornar a conta/nuvem a fonte da verdade dos dados do usuário, mantendo SQLite como
cache/outbox offline.

```mermaid
flowchart TB
    subgraph APP["app — orquestração"]
        RUN["run.py\nciclo de vida e composição"]
        RT["RealtimePipeline\ncaptura → VAD → STT"]
        DS["DetectionService\nmatcher → resolvedor → histórico"]
        UI["Hub, bandeja, overlay,\nindicador e atalhos"]
    end

    subgraph CORE["core — portável, sem SO/UI"]
        GL["Glossário\nvalidação, importação\ne agregação"]
        TEXT["Texto\nnormalização"]
        MATCH["Matcher\nn-gramas, stoplist,\ncooldown e orçamento"]
        RES["SenseResolver\ncascata e RAG"]
        REPO["Repository\nSQLite, histórico\ne configurações"]
    end

    subgraph PLATFORM["platform — depende do ambiente"]
        AUDIO["AudioSource\nWASAPI: sistema e microfone"]
        STT["STTProvider\nWhisper local ou Groq"]
        LLM["LLMProvider\nlocal ou Groq"]
        QT["PySide6\noverlay, hub e bandeja"]
    end

    DATA[("data/domains\nbase + trilhas")]
    DB[("sopro.db\nSQLite WAL")]
    CLOUD["Provedores remotos\nopt-in e consentimento"]

    AUDIO --> RT
    RT --> STT
    STT --> DS
    DS --> TEXT
    TEXT --> MATCH
    MATCH --> RES
    RES --> REPO
    DATA --> GL
    GL --> REPO
    REPO --> MATCH
    REPO --> RES
    DS --> REPO
    REPO --> DB
    DS --> UI
    UI --> QT
    RUN --> RT
    RUN --> DS
    RUN --> UI
    RES -.->|ambíguo| LLM
    STT -.->|opt-in| CLOUD
    LLM -.->|opt-in| CLOUD

    classDef local fill:#0f172a,stroke:#22d3ee,color:#e2e8f0
    classDef remote fill:#1e1b4b,stroke:#a78bfa,color:#e2e8f0,stroke-dasharray: 5 3
    class DATA,DB local
    class CLOUD remote
```

### Glossário e trilhas

O conhecimento é composto por uma **base** (`tech-en-pt`) e **trilhas** filhas
(`tech-programming-en-pt`, `tech-data-science-en-pt`, `tech-devops-en-pt`,
`tech-frontend-en-pt`, `tech-backend-en-pt`). O runtime importa os pacotes e monta um
**agregado em memória**: termos são deduplicados, acepções são mescladas e as da trilha ativa
têm prioridade. `tracks_mode` é explícito: `all` (todas), `base` (nenhuma) ou `custom` (lista em
`active_tracks`), com migração automática de configurações antigas.

```mermaid
flowchart LR
    BASE["Pacote base\ntech-en-pt"] --> VALIDATE["Validação\n--all --strict"]
    TRACKS["Trilhas\nparent_slug = tech-en-pt"] --> VALIDATE
    VALIDATE --> IMPORT["Importação\nupsert no SQLite"]
    IMPORT --> DB[("SQLite\ndomain, term, sense")]
    ACTIVE["Settings\nactive_tracks"] --> AGG["aggregate_packages()"]
    DB --> AGG
    AGG --> PACKAGE["Pacote agregado\ntermos e acepções únicos"]
    PACKAGE --> MATCH["Matcher"]
    PACKAGE --> RAG["SenseResolver\nembed_aggregate()"]
    MATCH --> DET["DetectionService"]
    RAG --> DET
    DET --> SAVE["Histórico\nno domínio de origem"]
```

Um pacote é apenas conteúdo: criar um glossário ou uma trilha **não exige mudar o núcleo**.
O formato, o validador e o passo a passo para contribuidores estão em
[CONTRIBUTING.md](CONTRIBUTING.md#criando-um-glossário-ou-uma-trilha); os fluxos completos,
em [`docs/roadmap/`](docs/roadmap/) — em especial
[01-visao-geral.md](docs/roadmap/01-visao-geral.md),
[08-glossarios-e-trilhas.md](docs/roadmap/08-glossarios-e-trilhas.md) e
[09-construcao-de-glossario.md](docs/roadmap/09-construcao-de-glossario.md).

## 🖥️ Destaques da interface

- **Pop-ups** sem borda, sempre no topo e sem receber foco; superfície opaca de alto contraste,
  pausa no hover, ação “fixar” e **som opcional** ao exibir.
- **Indicador de estado** flutuante e arrastável, com pulso em tempo real pelo nível de áudio,
  estados `Carregando`, `Ouvindo`, `Analisando`, `Pausado` e `Erro` e anel/badge por fonte
  (sistema em ciano, microfone ativo em verde, standby tracejado).
- **Hotword por voz fixa** (`sopro`) usando STT curto sobre o áudio já capturado, com
  sensibilidade, backend, dispositivo e sons configuráveis. O detector escuta apenas o
  microfone; ao ouvir a palavra, o mic entra em `ACTIVE` e volta ao standby após 30 s de
  silêncio, sem abrir um segundo dispositivo.
- **Duas fontes com identidade** — sistema e microfone têm VAD, contexto e nível próprios;
  com o mic ativo, o sistema aguarda 500 ms para a mesma fala ser atribuída ao microfone.
  Falas repetidas são deduplicadas e o cartão/bandeja mostram a origem.
- **Tema dark-tech** (ciano/violeta) com tokens centralizados e tema claro preservado.
- **Perfil de sotaque pt-BR→EN** (geral ou nordestino) com variantes fonéticas conservadoras
  no casamento e viés de vocabulário; localização **opt-in** sugere o perfil e guarda só a
  região, nunca as coordenadas.
- **Hub** único com Status, Configurações, Fonética, Glossários, Termos, Histórico e
  Demonstração.
- **Histórico** com busca, filtro por “aprendido” e período, além de exportação CSV/Markdown.
- **Bandeja** com atalhos para pausar, abrir o hub, revisar o histórico e ver um exemplo de
  pop-up — e um segundo atalho global para abrir o histórico diretamente.
- **Demonstração embutida** com termos reais do glossário ativo, sem áudio nem download de
  modelo.
- **Instância única** — trava por mutex nomeado no Windows (sem expiração e liberada pelo SO
  em crash), com recuperação conservadora de lock órfão em outros sistemas; reabrir o app
  traz o hub existente para frente em vez de duplicá-lo.

## 🧰 Stack

<table>
<tr>
<td valign="top" width="50%">

**Núcleo & aplicação**

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.11+ (testado em 3.12) |
| Núcleo portável | `core/` puro (text, glossary, matcher, rag, llm, repo, config) |
| Orquestração | `app/` (run, realtime, single-instance, atalhos globais) |
| Banco de dados | SQLite (WAL, conexão por thread) |
| Empacotamento | PyInstaller (onedir) + Inno Setup |

</td>
<td valign="top" width="50%">

**Áudio, IA & interface**

| Camada | Tecnologia |
|---|---|
| Captura de áudio | WASAPI loopback + microfone (`PyAudioWPatch`) |
| Detecção de fala | VAD por energia (adaptável) · candidato: Silero |
| Transcrição | Whisper local (`faster-whisper`) · Groq (opcional) |
| Desambiguação | Embeddings (`sentence-transformers`, opcional) / embedder offline |
| Interface | PySide6 (overlay, bandeja, indicador, hub) |

</td>
</tr>
</table>

Detalhes de licenças, versões e free tier ficam em [docs/06-referencias.md](docs/06-referencias.md).

## 📦 Instalação (Windows)

Requisitos: **Windows 10 (build 1809+) ou Windows 11, 64-bit**; CPU com AVX2 recomendada.

1. Baixe `Sopro-x.y.z-windows-x64-setup.exe` na página de [Releases](../../releases).
2. Execute o instalador (per-user, **não** exige administrador).
3. Na primeira execução, aceite o aviso de consentimento (LGPD) e escolha domínio, idioma de
   saída e fontes de áudio. O modelo de STT é baixado na hora, com progresso no indicador e na
   bandeja.

A versão portátil (`Sopro-x.y.z-windows-x64-portable.zip`) dispensa instalação: extraia e
execute `Sopro/Sopro.exe`. O modo demonstração (`Sopro.exe --demo`) funciona sem áudio e sem
modelos. Cada release inclui `SHA256SUMS.txt` e `build-info.json` (versão, commit e data UTC).

> Enquanto o projeto estiver em `0.x`, as releases são marcadas como **pré-release**. A
> `1.0.0` será a primeira estável, somente após autorização do mantenedor. Os artefatos
> seguem o versionamento descrito em [Versões e changelog](#-versões-e-changelog).

## 🛠️ Uso a partir do fonte

Requisitos: Python 3.11+.

```bash
# criar e ativar o ambiente virtual
python -m venv .venv
. .venv/Scripts/activate        # Windows (Git Bash)
# source .venv/bin/activate     # Linux/macOS

# instalar em modo editável com dependências de desenvolvimento
python -m pip install -e ".[dev]"

# extras opcionais
python -m pip install -e ".[stt]"     # STT local (modelos de ~75–460 MB)
python -m pip install -e ".[audio]"   # captura WASAPI no Windows
python -m pip install -e ".[ui]"      # overlay, bandeja, indicador e hub (PySide6)
python -m pip install -e ".[secrets]" # cofre do SO para a chave Groq (keyring)
python -m pip install -e ".[rag]"     # embeddings reais (sem ele, usa o embedder offline)

# rodar o app (precisa de 'ui' e, para áudio real, de 'audio' + 'stt')
python -m sopro

# demonstração: pipeline + UI sem microfone e sem baixar modelos
python -m sopro --demo

# sonda de captura: mede o nível por fonte sem gravar em disco (10 s)
sopro-capture-probe --seconds 10

# testes e validação do pacote de domínio seed
pytest -q
sopro-validate-glossary data/domains/tech-en-pt

# benchmark offline (requer o extra 'stt')
sopro-benchmark aula.wav anotacao.csv --provider sopro.platform.stt.factory:faster_whisper
```

Os mesmos comandos estão no task runner `python scripts/tasks.py
<dev|demo|test|bench|validate|build|install>`, que funciona sem `make`/`just`/`uv`. O fluxo
completo está em [docs/10-dev-workflow.md](docs/10-dev-workflow.md).

### Build local do executável

```powershell
python -m pip install -e ".[dev,ui,audio,stt,secrets,packaging]"
powershell -ExecutionPolicy Bypass -File scripts/build-windows.ps1
# ou: python scripts/tasks.py build
```

Saída em `dist/`: `Sopro/` (onedir com `Sopro.exe`),
`Sopro-<versão>-windows-x64-portable.zip`, `Sopro-<versão>-windows-x64-setup.exe`,
`build-info.json` e `SHA256SUMS.txt` com os hashes de todos os assets. A versão é lida de
`src/sopro/__init__.py` (fonte única). Os ícones de runtime (`sopro.ico`/`sopro.png`) são
gerados por `python scripts/make-icon.py` a partir do mestre
`docs/assets/brand/sopro-icon.png` e embutidos no `.exe` e no instalador. O script localiza o
Inno Setup automaticamente; use `-Iscc <caminho>` para apontar outro `ISCC.exe` ou
`-SkipInstaller` para gerar apenas o portátil. O workflow
`.github/workflows/release.yml` valida a tag, automatiza build/instalador e cria uma release
draft.

## 🗂️ Estrutura do repositório

```
docs/                         Documentação de produto e engenharia
data/domains/                 Pacotes de domínio (glossários)
  └─ tech-en-pt/              Pacote seed: Tecnologia e IA (EN→PT)
src/sopro/
  ├─ core/                    Núcleo portável (text, glossary, matcher, rag, llm, repo, config)
  ├─ platform/                Camadas dependentes de SO/UI (audio, stt, llm, popup)
  └─ app/                     Orquestração, ciclo de vida, bandeja e atalhos
tests/                        Testes automatizados (pytest)
fixtures/                     Dados de apoio (ex.: template do conjunto de teste)
```

**Regra de arquitetura:** `core` não depende de SO nem de UI; `platform` isola essas
dependências. É isso que permite portar para Linux, macOS e mobile sem reescrever o núcleo.

## 🗺️ Roadmap

| Fase | Foco | Estado |
|---|---|---|
| **1. Validação** | Glossário seed e conjunto de teste anotado | ✅ |
| **2. Pipeline em CLI** | Captura, VAD, transcrição e matcher medidos | ✅ |
| **3. RAG e desambiguação** | Acepção contextual e provedor Groq opcional | ✅ |
| **4. Empacotamento** | Instalador Windows, primeira execução, logs, glossários e hub | ✅ |
| **5. Escala e portabilidade** | Linux/macOS, novos domínios e feedback do usuário | ⏳ |
| **6. Curadoria assistida** | Livros e artigos viram candidatos com proveniência e revisão humana | planejada |
| **7. Conta e nuvem** | OAuth, Neon, R2, sync offline e backup de 30 dias | planejada |

Detalhes e definições de pronto em [docs/04-roadmap.md](docs/04-roadmap.md). O recorte
operacional da Fase 7 está em [TODO.md](TODO.md#fase-7--conta-dados-em-nuvem-e-backup-planejada).

## 🏷️ Versões e changelog

O Sopro segue [Versionamento Semântico](https://semver.org/lang/pt-BR/) (`MAJOR.MINOR.PATCH`):

- **MAJOR** — mudanças incompatíveis (formato de pacote de domínio, esquema do banco).
- **MINOR** — novas funcionalidades compatíveis.
- **PATCH** — correções compatíveis.

O histórico completo e as notas de retomada ficam no [CHANGELOG.md](CHANGELOG.md), organizado
no formato [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). A versão atual é
**`0.1.3`**, lida de `src/sopro/__init__.py`; o `pyproject.toml` usa `dynamic = ["version"]`
para não duplicar o número. Cada release publicada usa uma tag `vX.Y.Z` em
[Releases](../../releases), com instalador, zip portátil, `build-info.json` e
`SHA256SUMS.txt`. Releases `0.x` são **pré-release**; a `1.0.0` fica reservada para a
primeira versão declarada estável.

## 📚 Documentação

Toda a documentação está em [`docs/`](docs/). O diretório reúne duas trilhas: a
**documentação de produto e engenharia** (01–10) e a **pesquisa de mestrado** que usa o Sopro
como artefato (`docs/anteprojeto-mestrado/`). Os READMEs de subpastas foram consolidados
aqui; este é o único README do projeto.

### Produto e engenharia

| Arquivo | O que tem |
|---|---|
| [01-visao-e-requisitos.md](docs/01-visao-e-requisitos.md) | Problema, visão, requisitos (RF/RNF/RN), critérios de aceite e notas legais |
| [02-arquitetura-e-especificacoes.md](docs/02-arquitetura-e-especificacoes.md) | Pipeline, módulos, contratos, modelo de dados e especificação do pop-up |
| [03-estado-da-arte.md](docs/03-estado-da-arte.md) | Pesquisa de soluções existentes e a lacuna que o Sopro preenche |
| [04-roadmap.md](docs/04-roadmap.md) | Fases de implementação, métricas, riscos e marcos |
| [05-prompts.md](docs/05-prompts.md) | Prompts de desenvolvimento (por fase) e de runtime do app |
| [06-referencias.md](docs/06-referencias.md) | Links, bibliotecas, limites de free tier e notas legais |
| [07-glossario-seed-modelo.md](docs/07-glossario-seed-modelo.md) | Formato do pacote de domínio (JSON/CSV), manifesto e exemplos |
| [08-distribuicao-e-offline.md](docs/08-distribuicao-e-offline.md) | Modelos sob demanda, verificação de integridade, cache e uso offline |
| [09-empacotamento-e-release.md](docs/09-empacotamento-e-release.md) | Executável standalone, instalador, CI de release e compatibilidade |
| [10-dev-workflow.md](docs/10-dev-workflow.md) | Executar a partir do fonte, task runner, modo demo e build portátil |

### Fluxos do sistema e da engenharia

[`docs/roadmap/`](docs/roadmap/) complementa o roadmap de produto com o recorte de **como o
sistema se comporta hoje e como cada parte se conecta**. Cada documento tem texto explicativo
e diagrama Mermaid; a marca `implementado`/`parcial`/`planejado` indica o estado.

| Documento | Fluxo | Estado |
|---|---|---|
| [01-visao-geral](docs/roadmap/01-visao-geral.md) | Visão geral, camadas, limites e dependências | implementado |
| [02-jornada-do-usuario](docs/roadmap/02-jornada-do-usuario.md) | Primeira execução e uso no dia a dia | implementado |
| [03-captura-de-audio](docs/roadmap/03-captura-de-audio.md) | Captura do sistema e do microfone, VAD e indicador | implementado |
| [04-transcricao](docs/roadmap/04-transcricao.md) | Seleção do STT, download, dica de vocabulário e fallback | implementado |
| [05-deteccao-e-decisao](docs/roadmap/05-deteccao-e-decisao.md) | Normalização, matcher, stoplist, cooldown e orçamento | implementado |
| [06-resolucao-de-acepcoes](docs/roadmap/06-resolucao-de-acepcoes.md) | Cascata de desambiguação, RAG, trilhas e LLM | implementado |
| [07-popups-e-historico](docs/roadmap/07-popups-e-historico.md) | Fila de cartões, overlay, persistência e histórico | implementado |
| [08-glossarios-e-trilhas](docs/roadmap/08-glossarios-e-trilhas.md) | Pacotes de domínio, trilhas, importação e agregação | implementado |
| [09-construcao-de-glossario](docs/roadmap/09-construcao-de-glossario.md) | Passo a passo para criar um glossário ou uma trilha | implementado |
| [10-modelos-e-llm](docs/roadmap/10-modelos-e-llm.md) | Modelos locais, provedores em nuvem, consentimento e cache | implementado |
| [11-configuracoes-e-bandeja](docs/roadmap/11-configuracoes-e-bandeja.md) | Hub, configurações, bandeja, indicador, atalhos e instância única | parcial |
| [12-dados-e-persistencia](docs/roadmap/12-dados-e-persistencia.md) | SQLite, migrações, sessões, histórico, logs e pastas | implementado |
| [13-build-e-release](docs/roadmap/13-build-e-release.md) | Do código ao executável, instalador, hashes e CI | implementado |
| [14-testes-e-qualidade](docs/roadmap/14-testes-e-qualidade.md) | Pirâmide de testes, validação de glossário e portões de qualidade | implementado |

**Trilhas de leitura:** usar (02, 11) · entender a arquitetura (01, 03–07) · contribuir com
conteúdo (09 + [CONTRIBUTING.md](CONTRIBUTING.md)) · contribuir com código (01, 12, 14) ·
publicar uma versão (13).

### Pesquisa: anteprojeto de mestrado e artigo

[`docs/anteprojeto-mestrado/`](docs/anteprojeto-mestrado/) prepara a arguição do Processo
Seletivo 2026 do MDCC/UFC (linha **Privacidade de dados e aprendizagem de máquina**, sub-linha
Banco de Dados). O foco é **medir o vazamento do histórico longitudinal de termos** e
**calibrar o ruído de Laplace / LDP** para estimar frequências longitudinais preservando
utilidade e latência. O Sopro é o artefato de referência; a pesquisa não altera o
comportamento local-first do produto.

| Arquivo | Conteúdo |
|---|---|
| [00-resumo-executivo](docs/anteprojeto-mestrado/00-resumo-executivo.md) | Resumo de 1 página + *abstract* em inglês |
| [01-tema-e-pergunta](docs/anteprojeto-mestrado/01-tema-e-pergunta.md) | Problema, lacuna, pergunta de pesquisa, hipóteses, objetivos |
| [02-justificativa](docs/anteprojeto-mestrado/02-justificativa.md) | Motivação, vazão de dados, aderência à linha e à banca |
| [03-fundamentacao-teorica](docs/anteprojeto-mestrado/03-fundamentacao-teorica.md) | DP, LDP, composição, ataques, ASR e LGPD |
| [04-estado-da-arte](docs/anteprojeto-mestrado/04-estado-da-arte.md) | Literatura LSBD/UFC + internacional e tabela comparativa |
| [05-metodologia](docs/anteprojeto-mestrado/05-metodologia.md) | DSR + experimento controlado, desenho, métricas, estatística |
| [06-plano-de-trabalho](docs/anteprojeto-mestrado/06-plano-de-trabalho.md) | Cronograma de 24 meses, marcos e entregáveis |
| [07-avaliacao-e-validade](docs/anteprojeto-mestrado/07-avaliacao-e-validade.md) | Plano de avaliação, validade e reprodutibilidade |
| [08-referencias](docs/anteprojeto-mestrado/08-referencias.md) | Referências em ABNT |
| [09-referencias.bib](docs/anteprojeto-mestrado/09-referencias.bib) | Referências em BibTeX |
| [10-one-pager](docs/anteprojeto-mestrado/10-one-pager.md) | *Handout* de 1 página para a banca |
| [11-treinamento-banca](docs/anteprojeto-mestrado/11-treinamento-banca.md) | Q&A de banca (fundamentos, hipóteses, metodologia, defesa crítica) |
| [12-pipeline-etl-rag](docs/anteprojeto-mestrado/12-pipeline-etl-rag.md) | Q&A técnico: pipeline, ETL do glossário, RAG e privacidade |
| [13-prompt-pitch-visual](docs/anteprojeto-mestrado/13-prompt-pitch-visual.md) | Prompt para gerar a apresentação HTML do pitch |
| [14-mensuracao-e-calibracao](docs/anteprojeto-mestrado/14-mensuracao-e-calibracao.md) | Guia para medir dados e calibrar a curva de sensibilidade do ruído de Laplace |

**Como mensurar os dados (resumo).** Defina as consultas `Q1`–`Q4`, materialize a verdade
`B0`, rode `B1`–`B3` com ≥ 30 sementes por célula, meça utilidade (erro relativo, `recall@k`,
`NDCG`, MAE/RMSE), privacidade empírica (AUC/*advantage* do ataque) e eficiência
(p50/p95, memória, CPU). Audite o orçamento acumulado.

**Como calibrar o ruído de Laplace (resumo).** Para contagens, `Δf = 1` e `b = Δf/ε`. A regra
de bolso `ε ≥ 20·Δf/C` mantém o erro relativo em ~15% para uma contagem `C`; com `T` épocas,
`ε_época = ε_total/T` e o erro cresce com `T` (composição). Varra `ε ∈ {0,1; 0,5; 1; 2; 4}`,
plote a curva `ε × erro/recall/advantage/latência` e escolha o menor `ε` que atende aos
critérios de H2/H3. O protocolo completo, a correspondência com OUE/RR, a análise de
sensibilidade e o checklist do artigo estão em
[14-mensuracao-e-calibracao.md](docs/anteprojeto-mestrado/14-mensuracao-e-calibracao.md).

### Glossários e trilhas

O pacote base `data/domains/tech-en-pt/` (Tecnologia e IA, EN→PT) contém `manifest.json`,
`terms.json` e `stoplist.txt`. Valide com `sopro-validate-glossary data/domains/tech-en-pt`
(checklist de [docs/07](docs/07-glossario-seed-modelo.md) §6). As trilhas em
`data/domains/tech-*-en-pt/` são sub-pacotes do domínio lógico `tech`; as páginas de trilha
(quando criadas) ficam em `docs/trilhas/` e o passo a passo está em
[09-construcao-de-glossario.md](docs/roadmap/09-construcao-de-glossario.md).

Convenções de leitura: **RF-xx** requisito funcional, **RNF-xx** requisito não funcional,
**RN-xx** regra de negócio; itens **(verificar)** dependem de confirmação em fonte oficial;
metas numéricas são **hipóteses iniciais** a calibrar no protótipo.

## 🧭 Decisões de produto

| Tema | Decisão |
|---|---|
| Nome | **Sopro** (definitivo) |
| Plataforma do protótipo | Windows; a arquitetura permite Linux, macOS e, no futuro, mobile |
| Idioma do áudio | Inglês |
| Idioma de saída | Escolhido pelo usuário (padrão: português do Brasil) |
| Transcrição | Híbrida: **local por padrão** (Whisper), Groq **opcional** |
| Área inicial | Tecnologia, com arquitetura de “pacotes de domínio” para outras áreas |
| Custo | Somente free tier / open source |
| Dados | Hoje locais (SQLite); Fase 7 planeja conta + Neon/R2 com cache offline. Áudio não sai no modo local; no modo Groq (opt-in) o segmento é enviado ao provedor |
| Distribuição de modelos | **On-demand**: instalador enxuto; download na 1ª execução com sha256 |
| Motor de STT local | Decidido por **benchmark**, isolado pela interface `STTProvider` |

## 🤝 Contribuindo

Veja [CONTRIBUTING.md](CONTRIBUTING.md) e o [Código de Conduta](CODE_OF_CONDUCT.md). O trabalho
segue as regras do **Prompt-mestre** em [docs/05-prompts.md](docs/05-prompts.md).

```bash
python -m pip install -e ".[dev,ui,audio,stt,secrets]"
pytest -q
```

## 🔒 Segurança e privacidade

Processamento local por padrão; no modo local o áudio fica em memória e é descartado.
Provedor de IA em nuvem (Groq STT/LLM) só com opt-in, aviso e indicador permanente; nesse
modo, o segmento de áudio é enviado ao provedor. Na Fase 7 planejada, histórico e glossários
do usuário passam a ser sincronizados via Clerk/Neon/R2, com backup de 30 dias. Gravar ou
transcrever reuniões pode exigir consentimento dos participantes (LGPD — Lei 13.709/2018).
A localização é opcional: quando autorizada, apenas a macro-região é guardada para sugerir o
perfil de sotaque; latitude/longitude são descartadas. Veja [SECURITY.md](SECURITY.md).

## 📄 Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE).

Copyright (c) 2026 Lucas Cavalcante dos Santos.

<div align="center">
<sub>Feito com atenção à privacidade e à legibilidade. ✨</sub>
</div>
