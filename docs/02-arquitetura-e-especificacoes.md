# 02 — Arquitetura e especificações

## 1. Visão geral do pipeline

```
[Fonte de áudio: loopback | microfone]
        │  PCM 16 kHz mono, frames de 20–30 ms
        ▼
[VAD] ──► segmentos de fala (com sobreposição curta)
        ▼
[STTProvider]  LocalWhisper (padrão)  |  GroqWhisper (opcional)
        ▼
[Normalizador de texto]  minúsculas, pontuação, números, hifens
        ▼
[TermMatcher]  busca no glossário do(s) domínio(s) ativo(s)
   ├─ achou termo conhecido ──► [SenseResolver] ──► [PopupManager]
   └─ candidato desconhecido ─► [RAG + LLM] ─► cache ─► [PopupManager]
        ▼
[Repository SQLite]  detecções, histórico, cache, configurações
```

Princípio central: **o LLM não participa de toda frase.** O caminho rápido é busca em dicionário local; RAG/LLM só resolve ambiguidade ou termos fora do glossário. Isso reduz latência, uso de CPU e consumo de free tier.

## 2. Módulos e responsabilidades

| Módulo | Responsabilidade | Depende de |
|---|---|---|
| `audio` | Abrir fontes, entregar frames PCM etiquetados | SO (camada de plataforma) |
| `vad` | Detectar início/fim de fala, formar segmentos | `audio` |
| `stt` | Interface `STTProvider` + implementações local e Groq | `vad` |
| `text` | Normalização e tokenização | `stt` |
| `matcher` | Detectar termos (n-gramas, aliases, lematização leve) | `text`, `glossary` |
| `glossary` | Carregar/gerenciar pacotes de domínio | SQLite |
| `rag` | Embeddings, busca vetorial, escolha de acepção | `glossary` |
| `llm` | Interface `LLMProvider` (local/Groq) para exceções | `rag` |
| `popup` | Fila, regras de exibição, renderização | UI |
| `repo` | Acesso a dados (SQLite) | — |
| `config` | Preferências, perfis, chaves (armazenadas localmente) | — |
| `app` | Orquestração, bandeja, atalhos, ciclo de vida | todos |

**Roteamento (0.1.3):** `app/routing.py` isola `CaptureRouter` (segmentador, fonte ativa,
nível/saúde e hotword só no microfone) e `SourceArbiter` (prioridade do microfone por ~500 ms).
O `RealtimePipeline` apenas compõe essas classes, mantendo a API pública.

**Regra de arquitetura:** `matcher`, `glossary`, `rag`, `llm`, `repo`, `config` formam o **núcleo** (sem dependência de SO ou UI). `audio` e `popup` são **camadas de plataforma**. Isso viabiliza portar para outros SO e mobile sem reescrever o núcleo.

## 3. Interfaces (contratos)

### 3.1 `STTProvider`
- Entrada: bytes PCM 16 kHz mono, etiqueta da fonte, dica de vocabulário (lista de termos), idioma (`en`).
- Saída: `{text, start_ms, end_ms, confidence?, source}`.
- Operações: `warmup()`, `transcribe(segment)`, `close()`.
- Erros esperados: indisponibilidade, limite de taxa, timeout. O orquestrador deve alternar para o provedor local ou pausar com aviso (RNF-10).

### 3.2 `LLMProvider`
- Entrada: prompt de sistema + contexto estruturado.
- Saída: **JSON válido** conforme esquema da seção 6 (ver prompts em `05-prompts.md`).
- Implementações: local (via servidor local compatível com API de chat) e Groq.

### 3.3 `Matcher`
- Entrada: texto normalizado + janela de contexto.
- Saída: lista de `{term_id, surface, start_idx, end_idx, ambiguity_flag}`.

### 3.4 `SenseResolver`
- Entrada: `term_id`, contexto (últimos N segundos), acepções candidatas.
- Saída: `{sense_id, score, method}` onde `method ∈ {single_sense, domain_tag, vector, llm}`.
- Estratégia em cascata: acepção única → etiqueta de domínio → similaridade vetorial → LLM (só se a pontuação ficar abaixo do limiar).

## 4. Detecção de termos (especificação)

1. Normalizar: minúsculas, remover pontuação, separar hifens, manter siglas.
2. Gerar n-gramas de 1 a 4 tokens e buscar **o maior casamento primeiro**.
3. Casar contra: forma canônica + aliases + flexões comuns (plural, `-ing`, `-ed`, `-er/-ers`)
   por regras simples ou tabela de aliases. Siglas soletradas (`A P I`, `A.I.`, `a-p-i`,
   `ai pi ai`) são reconhecidas como o termo canônico, sem confundir `AI` com `API`.
4. Aplicar **lista de exclusão** para palavras muito comuns, a menos que o contexto confirme o domínio (ex.: "model", "token", "layer" exigem palavras de apoio na janela de contexto ou etiqueta de domínio forte).
5. Aplicar **cooldown** por termo e **orçamento de pop-ups por minuto**.
6. Candidato desconhecido: sintagmas (maior casamento) que não estão no glossário nem na lista de palavras comuns vão ao caminho LLM, com **limite de taxa próprio** (`llm_candidates_per_minute`).
7. **Fuzzy opt-in:** desligado por padrão (`matcher_fuzzy`); quando ativo, aceita aproximação
   conservadora (limiar `0.85` e mínimo de 5 caracteres), nunca para termos curtos/siglas.
8. **Anti-alucinação:** o serviço de detecção descarta transcrições cuja confiança do STT
   fique abaixo de `0.25` (quando o provedor informa confiança) antes de consultar o matcher.

## 5. Transcrição em tempo real (especificação)

- Modelos de partida: Whisper **somente inglês** (`small.en` ou variante destilada), quantizado para CPU. Calibrar no benchmark.
- **Revisão 6ª rodada:** o **modelo padrão** passa a ser `whisper-small-en` (mais preciso para
  termos técnicos); `whisper-tiny-en` fica como opção leve. O campo de modelo deixa de ser texto
  livre e vira **lista do catálogo** (`data/models.json`), evitando IDs inexistentes que
  derrubam o pipeline.
- **Engine e modelo** (faster-whisper vs whisper.cpp; `small.en` vs distilado) são escolhidos por **benchmark** na Fase 0/1. Os modelos são obtidos **sob demanda** na primeira execução, com verificação de integridade (ver `08-distribuicao-e-offline.md`).
- Segmentação por VAD, com limite máximo de segmento (ex.: 8–12 s) e pequena sobreposição (ex.: 0,3–0,5 s) para não cortar palavras.
- **Confiança:** o faster-whisper calcula `Transcript.confidence` combinando `avg_logprob`
  (exponenciado) e `no_speech_prob`; transcrições abaixo de `0.25` são descartadas antes do
  matcher. Provedores sem confiança continuam aceitos (campo `None`).
- Dica de vocabulário: lista dos termos do domínio, truncada ao tamanho permitido pelo modelo
  (**~224 tokens**; inclui todos os termos, não só os de maior prioridade — 6ª rodada). Ver regra
  no `05-prompts.md`.
- Provedor Groq: respeitar os limites do plano gratuito (ver `06-referencias.md`), enviar segmentos de **no mínimo ~10 s** devido à cobrança mínima por requisição, aceitando latência maior; reduzir requisições com VAD.
- Duas fontes simultâneas: cada fonte mantém segmentador, contexto e nível próprios. O
  microfone pode ficar aberto em **standby** (só hotword) sem transcrever; ao ser ativado, o
  segmentador é reiniciado. Com o microfone ativo, trechos do sistema aguardam **500 ms** antes
  de serem processados. Se o microfone produzir a mesma fala nesse intervalo, ela é a aceita e
  a do sistema é descartada; se não houver fala do microfone, o sistema segue normalmente.
  Falas repetidas entre fontes também são deduplicadas por `source_dedup_window_s`
  (padrão 2 s). A análise é separada do commit para permitir essa arbitragem. A leitura e o
  processamento rodam em threads separadas, com **fila por fonte** (microfone prioritário),
  para que a captura continue enquanto o STT transcreve.

### 5.1 Hotword por STT curto (`stt_short`)

- **Palavra fixa e somente no microfone**: a hotword é sempre `sopro`; não é editável na UI
  nem por configuração persistida. Quadros de áudio do sistema são ignorados pelo detector —
  “sopro” no loopback nunca ativa o microfone.
- **Microfone em standby**: com a hotword habilitada, o microfone abre mesmo fora de
  `audio_sources`, apenas para ouvir a palavra, com aviso explícito. Ao ouvir “sopro”, entra
  em `ACTIVE` e passa a alimentar VAD/STT; volta a `STANDBY` após 30 s de silêncio
  (`mic_wake_timeout_s`, 10–300 s). Um novo “sopro” reinicia o contador.
- **Trecho e dica**: antes de transcrever, o segmento recebe 100 ms de silêncio nas bordas e a
  frase fixa vai como `vocabulary_hint`; o casamento normaliza o texto e ignora espaços
  (`“So pro”` também casa com `“sopro”`). Modelo leve (`whisper-tiny-en`).
- **Sem auto-disparo**: antes de tocar qualquer efeito, o detector descarta a fila e ignora
  áudio por **2 s**. Como a hotword só escuta o microfone e os efeitos não são reproduzidos
  nele, o som do pop-up não se transcreve como “sopro”.
- **Debounce** de 1,5 s entre disparos; o log registra apenas a ativação, nunca o conteúdo
  da fala.

### 5.2 Fonética pt-BR→EN e localização (`0.2.0`, implementado)

- **Objetivo:** melhorar o reconhecimento de inglês técnico falado por brasileiros (sobretudo
  nordestinos) por meio de um **perfil de sotaque** que ajusta o viés de vocabulário e as
  variantes aceitas pelo matcher.
- **Perfis iniciais:** `off`, `pt-br-general` e `pt-br-northeast`. `accent_source` indica
  `auto` (detectado) ou `manual` (override na UI).
- **Localização (opt-in, LGPD):** Windows Geolocation (WinRT/`winsdk`, extra opcional `geo`)
  fornece coordenadas; o mapeamento para região é **offline** (bounding boxes do Brasil) e
  **apenas a região grosseira** é persistida (`location_region`) — latitude/longitude nunca são
  gravadas. Fallback para o locale/região do sistema quando a permissão é negada ou o extra não
  está instalado; sem dados, o perfil fica `off`.
- **A localização não mede fonética real:** ela apenas pré-seleciona o perfil; a adaptação vem
  de listas conservadoras de variantes (epêntese “eschool”→`school`, queda de `-ing`→`-in`,
  `-ed`→`-edi` e, no perfil nordestino, `th`→`t/d`)
  e, no futuro, de correções do usuário.
- **Integração:** `core/location.py` (região→perfil), `core/text/phonetics.py` (variantes),
  `MatcherConfig.accent_profile` (índice fonético determinístico, comprimento mínimo, siglas
  fora) e `vocabulary_hint` regional no `initial_prompt`. UI em página própria **“Fonética”** no
  hub, com consentimento no assistente de primeira execução e botão “Detectar novamente”.

## 6. Modelo de dados (SQLite)

Arquivo único por usuário, em pasta de dados do aplicativo.

### Tabelas principais

| Tabela | Campos principais |
|---|---|
| `domain` | `id`, `slug`, `name`, `version`, `license`, `active` |
| `term` | `id`, `domain_id`, `canonical_en`, `pos`, `priority`, `is_ambiguous`, `stoplisted` |
| `term_alias` | `term_id`, `alias`, `kind` (plural, sigla, variação) |
| `sense` | `id`, `term_id`, `ordinal`, `domain_tag`, `translation_pt`, `definition_pt`, `register` (ex.: arcaico), `example_en` |
| `term_i18n` | `sense_id`, `lang`, `translation`, `definition` (para outros idiomas de saída) |
| `term_fts` | índice FTS5 sobre termos e aliases |
| `sense_vec` | embedding por acepção (`BLOB` float32) |
| `session` | `id`, `started_at`, `ended_at`, `title`, `audio_sources` |
| `detection` | `id`, `session_id`, `term_id`, `sense_id`, `at`, `source`, `method`, `context_snippet?`, `learned` |
| `generated_entry` | `id`, `term`, `definition`, `translation`, `confidence`, `model`, `created_at`, `approved` |
| `setting` | `key`, `value` |

Observações:
- `context_snippet` é **opcional** e desligado por padrão (privacidade).
- Entradas geradas ficam separadas de `term/sense` até o usuário aprová-las.
- Migrações versionadas desde o início.

## 7. Pacote de domínio (formato de distribuição)

Arquivo compactado contendo:
- `manifest` (slug, nome, versão, idioma-fonte, idiomas disponíveis, licença, autores, data);
- `terms` (JSON/CSV conforme `07-glossario-seed-modelo.md`);
- `vectors` (opcional, embeddings pré-calculados com o modelo e versão declarados);
- `stoplist` e `context_hints` do domínio.

Instalar um pacote = inserir nas tabelas acima e recalcular vetores se o modelo de embedding for diferente.

### 7.1 Nichos (trilhas) do glossário

Um domínio pode ter **trilhas** (nichos) — sub-pacotes do mesmo domínio lógico. O slug
`tech-<trilha>-en-pt` mantém `domain_tag == "tech"`, então o matcher, o resolvedor e o
validador não mudam de comportamento.

- Manifesto: `parent_slug`, `track`, `track_label`, `track_order` (`docs/07 §7`).
- Termo: `tracks` (trilhas a que pertence); acepção: `track` (sentido específico da trilha).
- O app carrega **base + trilhas ativas** e monta um **pacote agregado**
  (`core/glossary/aggregate.py`): dedup por `canonical_en`, senses com ordinals finais únicos,
  stoplist unificada e preferência de resolução *trilha ativa → genérica → demais*.
- Vários domínios/troncos podem coexistir; cada pacote vira uma linha em `domain`
  (com `parent_slug`/`track`), e a detecção é persistida no domínio de origem do termo.

## 8. Especificação do pop-up

### Visual (referência: print de dicionário do projeto)
- Cartão compacto, fundo claro e cor de destaque quente; **termo** em negrito e cor de destaque; linha de **classe** (ex.: "substantivo") em cor secundária; **acepções numeradas**, com a relevante em destaque e as demais opcionais (expandir por clique); rótulos de registro como *arcaico* em itálico e cor distinta.
- Tamanho máximo configurável (ex.: 360×200 px), cantos arredondados, sombra leve.
- Posição configurável (canto inferior direito por padrão), com margem da borda.
- Modo claro/escuro.
- **Revisão 5ª rodada:** tema **dark tecnológico** como padrão (fundo `#0B1120`/`#0F172A`,
  accent ciano/violeta); *badge* de classe (pos) no cabeçalho; **chip de fonte** ("Áudio do
  sistema" / "Microfone") a partir de `Detection.source` (setting `show_source`); sombra
  adaptativa ao tema; hierarquia tipográfica reforçada. `theme="system"` passa a resolver o
  modo escuro do SO de verdade.
- **Ícone de marca** (`platform/popup/assets/sopro.ico`): aplicado à janela
  (`setWindowIcon`), ao `.exe` e ao instalador (`sopro.spec`, `installer.iss`). A bandeja
  mantém o **disco de estado** colorido. Os mestres ficam em `docs/assets/brand/`
  (`sopro-icon.ai`, `.svg` e `.png`); os arquivos de runtime (`sopro.ico` multi-resolução e
  `sopro.png`) são gerados por `scripts/make-icon.py` a partir de `sopro-icon.png`.

### Comportamento
- Janela sem borda, **sempre no topo**, **sem receber foco** e **sem ativar** ao aparecer.
- Opção de "transparente a cliques" enquanto não há hover.
- Entrada/saída com animação curta (≤ 200 ms), desativável. *(implementado na 5ª rodada via
  `QPropertyAnimation`: fade + slide.)*
- Tempo de exibição padrão 6–8 s; pausa no hover; clique fecha; ação "fixar".
- Fila: no máximo N cartões simultâneos (padrão 3); novos substituem os mais antigos.
- Respeitar múltiplos monitores e DPI.
- **Alta legibilidade**: superfície 100% opaca (a translucidez da janela fica restrita aos
  cantos e à sombra), texto com contraste reforçado e tamanhos maiores; nunca deixar texto
  sobre o vídeo.
- **Efeito sonoro opcional** (`popup_sound`): bolha suave sintetizada (180 ms, volume padrão
  `0.18` em `popup_volume`), abaixo da fala mínima do VAD. Sons distintos de ativação e
  standby da hotword (`hotword_sound`, `hotword_volume`) são sintetizados em memória. A
  reprodução acontece em worker serializado, sem bloquear a UI, e falha de áudio não impede
  o cartão.

### Superfícies de interface

- **Indicador de estado** (`platform/popup/status_indicator.py`): bolinha flutuante, sem
  borda, sempre no topo e **sem foco**, ocultável e com duas ações: **clique único**
  pausa/retoma (mesma ação do atalho) e **arraste** acima de 5 px move e persiste a posição
  sem alternar. Tooltip e cursor refletem o estado. Estados: `loading` (download/warmup,
  pulso pela fração), `listening`, `analyzing` (pulso em tempo real pelo nível de áudio),
  `paused` e `error`. Anel/badge de fonte: sistema em ciano, microfone ativo em verde,
  standby em cinza tracejado, combinação dos dois e destaque âmbar ao analisar. O tooltip
  mostra dispositivo e tempo restante do microfone. Nunca rouba foco.
- **Hub** (`platform/popup/hub.py` + `pages.py`): janela única com navegação entre Status,
  Configurações, Glossários, Termos, Histórico, Demonstração e **Sobre**. Configurações e
  Glossários são páginas reutilizáveis, também hospedadas nos diálogos antigos (`PageHost`).
  Fechar qualquer tela **não** encerra o app (ele vive na bandeja).
- **Sobre / Licença** (6ª rodada, `pages.py::AboutPage`): página informativa com a licença do
  software (**MIT**), avisos de licenças de terceiros (Whisper/faster-whisper MIT; PySide6
  LGPL-3.0), o **aviso/consentimento** (LGPD — sem gravação de áudio, nuvem opt-in, sem
  garantia) e os créditos do desenvolvedor com links. Não é editável (`Aplicar` desabilitado).
- **Histórico** (RF-22): busca por texto, filtro por "aprendido" e por período, além de
  exportação CSV/Markdown. Segundo atalho global abre o hub direto no histórico (RF-25).
- **Termos** (RF-23): busca, edição de canônico/classe/aliases/prioridade/ambíguo e tabela de
  acepções; criar e excluir termos. Excluir preserva as detecções do histórico (apenas
  desvincula `term_id`/`sense_id`).
- **Demonstração**: `--demo` usa áudio/transcrição falsos; "Ver exemplo de pop-up" monta
  detecções **reais do glossário ativo** e as injeta no overlay, sem modelo nem áudio.

## 9. Configuração (campos)

- Fontes de áudio, dispositivos de sistema/microfone e ganho/limiar do VAD.
- Provedor de STT (local/Groq), modelo e chave Groq. A chave é digitada na UI, nunca vai
  para `Settings`/SQLite e é salva no cofre do SO (`keyring`, extra `secrets`); sem cofre, vale
  apenas para a sessão.
- Provedor de LLM (local/Groq/desligado), modelo e URL base (servidor OpenAI-compatível).
- Domínios ativos, idioma de saída, cooldown, orçamento por minuto, duração, posição, tema.
- Detecção tolerante: `matcher_fuzzy` (padrão desligado) com limiar `0.85` e mínimo de 5
  caracteres; siglas soletradas/aliases fonéticos são sempre reconhecidos.
- Trilhas (`tracks_mode` + `active_tracks`): sub-nichos do domínio escolhido. `all` carrega
  todas as trilhas, `base` nenhuma e `custom` apenas a lista de `active_tracks`. Várias
  trilhas podem ser ativas ao mesmo tempo.
- Hotword: ativar/desativar, palavra fixa `sopro`, backend `stt_short`, sensibilidade,
  dispositivo de escuta, sons de ativação/standby e volumes. O campo de frase não é editável;
  valores antigos são normalizados para `sopro`, e configurações com backend legado migram
  para `stt_short`. O detector reaproveita os quadros do pipeline, escuta apenas o microfone
  e não abre um segundo dispositivo (ver §5.1).
- Microfone por voz: `mic_wake_timeout_s` (10–300 s) e `source_dedup_window_s` (0–10 s,
  padrão 2 s) para deduplicação entre fontes.
- Desambiguação: limiar do resolvedor (`resolution_threshold`) e janela de contexto
  (`resolution_window_s`).
- Termos fora do glossário: ativar candidatos (`llm_candidates`) e limite de taxa próprio
  (`llm_candidates_per_minute`).
- Privacidade: salvar contexto (sim/não), salvar transcrição (padrão não), limpar histórico;
  consentimento de nuvem persistido (`remote_consent`), revogável.
- Atalhos globais: pausar/retomar e abrir o histórico (`shortcut_history`).
- Indicador de estado: mostrar/ocultar (`indicator_enabled`) e posição persistida
  (`indicator_x`/`indicator_y`).
- Fonética (`0.2.0`, implementado): `accent_profile` (`off`/`pt-br-general`/`pt-br-northeast`),
  `accent_source` (`auto`/`manual`), `location_opt_in` e `location_region` (região grosseira,
  nunca coordenadas).

## 10. Privacidade e segurança

- Processamento local por padrão; áudio mantido em memória e descartado após uso.
- Provedor de IA em nuvem **opt-in**, com aviso, indicador permanente e possibilidade de
  revogar a qualquer momento.
- Chaves de API nunca em texto puro nos logs; logs sem conteúdo de fala por padrão.
- Aviso de consentimento na primeira execução (LGPD/uso em reuniões).
- **Localização (`0.2.0`, implementado, opt-in):** a geolocalização do Windows só é consultada com
  consentimento explícito; o app persiste apenas a **região grosseira** e nunca latitude,
  longitude ou endereço. O mapeamento região→sotaque é local; recusar ou remover a permissão
  limpa `location_region` e volta o perfil para `off`/manual.
- Hoje os dados do usuário ficam no SQLite local. A **Fase 7 planejada** move histórico,
  configurações e glossários para Clerk/Neon/R2, com isolamento por `user_id`, cache/outbox
  offline e backup de 30 dias no R2. Áudio continua **nunca** saindo do computador.

## 11. Portabilidade

| Plataforma | Captura de áudio de saída | Observações |
|---|---|---|
| Windows | Loopback WASAPI | Alvo do protótipo |
| Linux | Fonte "monitor" do PipeWire/PulseAudio | Direto |
| macOS | Dispositivo virtual (ex.: BlackHole) ou API de captura de tela/áudio do sistema | Exige permissão do usuário (verificar versão do SO) |
| Android | Captura de áudio de reprodução com restrições por app (verificar) | Provável apenas microfone na prática |
| iOS | Muito restrito | Provável apenas microfone |

## 12. Observabilidade

- Log local com níveis; métricas de sessão: latência por etapa, taxa de pop-ups, falsos positivos marcados pelo usuário (botão "irrelevante").
- Modo "benchmark" que processa um arquivo de áudio e compara com anotações (ver `04-roadmap.md`).

## 13. Decisões

### 13.1 Fechadas

| Tema | Decisão | Onde |
|---|---|---|
| Distribuição dos modelos | **On-demand**: instalador enxuto; download na primeira execução com verificação de integridade (sha256) e cache local | `08-distribuicao-e-offline.md` |
| Motor de STT local | Decidido por **benchmark** (faster-whisper vs whisper.cpp); interface `STTProvider` isola a escolha | `02 §3.1`, `04` Fase 0/1 |
| Sistema do protótipo | Windows; Linux e macOS na Fase 5 | `01`, `04` Fase 5 |
| Captura de áudio (Windows) | **PyAudioWPatch** (loopback WASAPI + microfone), atrás da interface `AudioSource`; extra `audio` | `02 §11`, `05` A2 |
| UI do protótipo | **PySide6** (`platform/popup`), com páginas reutilizáveis (`hub`, `pages`) | `02 §8`, `04` Fase 2/4 |
| Feedback de inicialização | Sem diálogo modal: indicador/tray em `LOADING` com fração; falha em `ERROR` com "Tentar de novo" | `02 §8`, `08 §4` |
| Janela principal | **Hub** com Status/Configurações/Glossários/Termos/Histórico/Demonstração; fechar telas não encerra o app | `02 §8` |
| Demonstração embutida | "Ver exemplo de pop-up" usa **termos reais** do glossário ativo; sem dispositivo/áudio/modelo | `02 §8`, `05` A3 |

### 13.2 Em aberto

1. Modelo de embedding exato (tamanho vs. qualidade em inglês técnico + português).
2. LLM local mínimo viável e se vale incluí-lo no instalador ou baixar sob demanda.
3. Estratégia de lematização leve sem dependências pesadas.
4. Distribuição do glossário seed (licença e curadoria).
5. Framework de UI definitivo se o instalador ficar grande.
