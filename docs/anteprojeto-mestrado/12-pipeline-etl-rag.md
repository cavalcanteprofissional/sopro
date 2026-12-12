# Treinamento técnico — pipeline, ETL e RAG do Sopro

> Objetivo: revisar, de forma didática, o que o Sopro faz por dentro — e como isso conecta
> com o anteprojeto. Use como "cola" para perguntas do tipo 3 (currículo/experiência) e para
> mostrar domínio do artefato.

## Como o Sopro funciona em uma frase

**Áudio → VAD → STT → normalização → matcher (glossário) → resolvedor de acepções (RAG) →
pop-up → histórico (SQLite).**

O princípio central: **o LLM não participa de toda frase**. O caminho rápido é dicionário
local; RAG/LLM só entram para desambiguar ou para termos fora do glossário.

---

## Bloco A — Pipeline de runtime

### Q1. Descreva o pipeline fim a fim.

**Resposta didática.**
1. **Áudio:** captura loopback (saída do PC) e/ou microfone, convertido para **PCM 16 kHz,
   mono, 16 bits little-endian**, em quadros de **30 ms** por padrão (`CaptureConfig.frame_ms`,
   configurável em 10–100 ms).
2. **VAD:** detecta início/fim de fala e forma segmentos (com pequena sobreposição); detalhes
   exatos na Q2.
3. **STT:** `STTProvider` transcreve — Whisper local por padrão, Groq opcional.
4. **Normalização:** minúsculas, pontuação, números, hifens e siglas.
5. **Matcher:** busca n-gramas (1–4) no glossário do domínio ativo.
6. **Resolvedor de acepções (RAG):** escolhe o sentido quando há ambiguidade.
7. **Pop-up:** mostra termo, tradução e definição no contexto.
8. **Repository (SQLite):** grava detecções, histórico, cache e configurações.

**Gancho no anteprojeto.** O histórico longitudinal nasce no passo 8 — é o objeto do LDP. O
modo híbrido existe no passo 3 (Groq), e é o objeto da medição de vazão.

**Pegadinha.** "Onde está o gargalo de latência?" Resposta: STT e, quando acionado, LLM. Por
isso o LLM fica fora do caminho comum.

---

### Q2. O que é VAD e por que ele existe?

**Resposta didática.** VAD (*Voice Activity Detection*) separa fala de silêncio/ruído. Ele
reduz o custo de STT (não transcreve silêncio), melhora a segmentação (não corta palavras) e
controla o tamanho dos segmentos. O Sopro usa **VAD por energia (RMS)**: calcula o nível de
cada quadro e marca como fala quando passa de um limiar.

**Parâmetros reais (`VadConfig`).**

| Parâmetro | Padrão | Papel |
|---|---|---|
| `sample_rate` | 16 kHz | Formato único do pipeline |
| `frame_ms` | 30 ms | Granularidade da decisão de fala |
| `energy_threshold` | 0,01 | RMS normalizado que separa fala de silêncio |
| `min_speech_ms` | 250 ms | Descarta estalos/ruídos curtos |
| `min_silence_ms` | 300 ms | Fecha o segmento após uma pausa |
| `max_segment_ms` | 10.000 ms | Divide falas longas em blocos |
| `overlap_ms` | 400 ms | Sobreposição para não cortar palavra na borda |
| `pad_ms` | 100 ms | Folga nas bordas (só no modo offline) |

**Gancho no Sopro.** No modo *streaming* (tempo real), o segmento começa no primeiro quadro
acima do limiar e fecha após 300 ms de silêncio; falas contínuas são cortadas a cada ~10 s com
400 ms de sobreposição. O `pad_ms` não se aplica ao streaming, porque o áudio anterior já foi
descartado.

**Atenção a uma inconsistência de documentação.** O roadmap de captura chama o VAD de
"adaptativo", mas a implementação atual usa **limiar fixo** (`energy_threshold`); o ajuste por
sensibilidade existe apenas no VAD do **hotword**. Não afirme "adaptativo" na banca sem essa
ressalva.

**Pegadinha.** "Por que 30 ms?" Resposta: é curto o suficiente para reagir rápido e longo o
suficiente para o RMS ser estável; quadros menores aumentam o custo por segundo sem ganho
prático.

**Pegadinha.** "Por que energia e não um VAD neural (WebRTC/Silero)?" Resposta: determinismo,
zero dependência extra e explicabilidade. O custo é sensibilidade a ruído não estacionário e
música; um VAD neural é trabalho futuro e não muda a tese (o objeto é o histórico, não o VAD).

**Pegadinha.** "O VAD detecta voz ou fala?" Resposta: detecta **energia**, não voz. Ruído
alto, música e teclado podem passar; fala muito baixa pode ser perdida. Isso é uma ameaça à
validade, não um detalhe escondido.

**Pegadinha.** "Por que não transcrever o áudio inteiro?" Resposta: latência, custo e
desperdício; o VAD foca no que importa e define a unidade de contexto da desambiguação.

---

### Q3. Por que dois provedores de STT? Qual o trade-off?

**Resposta didática.** **Local (Whisper):** privacidade e offline; custo zero; latência
dependente da CPU (faster-whisper, CPU `int8`, `beam_size=1`). **Groq (nuvem):** mais
rápido/acurado, mas **envia o segmento de áudio** e tem limites de free tier. O contrato
`STTProvider` isola os dois, permitindo *fallback*.

**Gancho no Sopro.** O modo Groq só roda com **opt-in, aviso e indicador permanente**; o modo
local é o padrão. Para respeitar a cobrança mínima, o Groq **acumula segmentos até 10 s** (máx.
30 s) por fonte antes de enviar — troca latência por custo. Falha de rede, 429 ou resposta
inválida caem para o Whisper local.

**Pegadinha.** "Então o áudio nunca sai?" Resposta: no modo local, não; **no modo Groq, o
segmento é enviado** — o README foi corrigido para deixar isso explícito.

---

### Q4. O que a normalização faz e por que importa?

**Resposta didática.** Padroniza o texto para o matcher: minúsculas; hífen e sublinhado viram
espaço; pontuação é removida; espaços são recolhidos; os tokens são `[a-z0-9]+`. Sem isso,
"API", "A.P.I." e "a-p-i" não seriam reconhecidos como o mesmo termo.

**Gancho no Sopro.** Siglas soletradas ("A P I") são remontadas para o termo canônico, sem
confundir `AI` com `API`.

**Pegadinha.** "Normalizar demais não perde informação?" Resposta: sim. A normalização atual é
**ASCII**: remove acentos e pontuação, o que é uma limitação para termos em português; stoplist
e contexto entram depois para reduzir falsos positivos.

---

### Q5. Como o matcher decide que um termo foi falado?

**Resposta didática.** Gera **n-gramas de 1 a 4 tokens** e busca **o maior casamento
primeiro**, contra forma canônica, aliases e flexões comuns (plural e `-ing/-ed/-er` por regra).
Aplica **stoplist** (palavras comuns) e exige contexto/etiqueta de domínio para termos
genéricos. Usa **cooldown** por termo e **orçamento de pop-ups por minuto** para não saturar.

**Gancho no Sopro.** Exemplo: "model" e "token" só disparam com apoio de contexto; "backlog"
casa direto no domínio de tecnologia. No app, o padrão é **30 s de cooldown** e **6 pop-ups por
minuto** (configuráveis); o default interno do matcher é 120 s, sobrescrito pelas preferências.

**Pegadinha.** "E se o STT errar o termo?" Resposta: há *fuzzy* opt-in (limiar 0,85, mínimo 5
caracteres, nunca para siglas) e descarte de transcrições com confiança < 0,25
(anti-alucinação).

**Pegadinha.** "Por que o maior n-grama primeiro?" Resposta: para não quebrar termos compostos:
"machine learning" deve casar inteiro, não "machine" + "learning".

---

### Q6. O que é *fuzzy opt-in* e *anti-alucinação*?

**Resposta didática.** **Fuzzy** aceita aproximação conservadora (limiar 0,85, mínimo 5
caracteres), desligado por padrão, e nunca para termos curtos/siglas. **Anti-alucinação**
descarta transcrições com confiança baixa (`< 0,25`) antes de consultar o matcher.

**Gancho no Sopro.** Evita pop-up errado — que é pior que não mostrar nada.

**Pegadinha.** "Por que não ligar fuzzy sempre?" Resposta: falso positivo destrói a confiança
do usuário; opt-in e conservador é deliberado.

---

### Q7. O que é o `SenseResolver` e como funciona a cascata?

**Resposta didática.** É quem escolhe **qual acepção** mostrar quando o termo tem vários
sentidos. A cascata é "barata primeiro":
`single_sense` → `track` (trilha ativa) → `domain_tag` → `vector` (embeddings) → `llm` (só se
o vetor ficar abaixo do limiar). O método escolhido é gravado.

**Gancho no Sopro.** "Fairness" em IA = "equidade", não "justiça" genérica — esse é o exemplo
canônico.

**Pegadinha.** "Por que não chamar o LLM direto?" Resposta: latência, custo e free tier;
vetor resolve a maioria.

---

### Q8. O que vai para o SQLite e o que isso tem a ver com privacidade?

**Resposta didática.** Vão: domínios, termos, aliases, acepções, vetores, sessões, detecções,
entradas geradas e configurações. `context_snippet` é **opcional e desligado por padrão**;
entradas geradas ficam separadas até aprovação; logs não guardam conteúdo de fala.

**Gancho no anteprojeto.** Esse é o dado que o LDP protege: o **histórico de detecções**
(`detection`/`session`).

**Pegadinha.** "O histórico é sensível mesmo sem áudio?" Resposta: sim; a sequência de termos
revela interesses/área e, por agregação, atributos.

---

## Bloco B — ETL do glossário

> O Sopro não tem um "ETL clássico" de data warehouse. O que existe é um **pipeline de
> construção e importação de glossários** que, didaticamente, é um E-T-V-L: **Extract →
> Transform → Validate → Load**.

### Q9. O que é o "ETL" do Sopro?

**Resposta didática.** É o fluxo que transforma **fontes de termos** em um **pacote de
domínio** instalável no SQLite. Não é ETL de BI; é curadoria de conteúdo com validação e carga
no banco.

**Gancho no Sopro.** Pacote em `data/domains/<slug>/` com `manifest.json`, `terms.json` e
`stoplist.txt`.

**Pegadinha.** "Isso é ciência de dados?" Resposta: é engenharia de dados/conteúdo; no
anteprojeto, é o que dá realismo ao histórico.

---

### Q10. Extract — de onde vêm os termos?

**Resposta didática.**
- **Curadoria humana** de fontes (documentação, cursos, glossários abertos com licença).
- **Geração assistida por IA** de candidatos (prompts), sempre marcada e revisada.
- **Entradas do usuário** (termos fora do glossário), que ficam em `generated_entry` até
  aprovação.

**Gancho no Sopro.** Trilhas por nicho (ex.: `tech-devops-en-pt`) permitem recortes menores.

**Pegadinha.** "Conteúdo de terceiros pode ser copiado?" Resposta: só com licença verificada
e atribuição; o checklist está no CONTRIBUTING.

---

### Q11. Transform — o que é feito com os termos?

**Resposta didática.**
- **Canônico + aliases** (plural, sigla, variação).
- **Acepções** separadas, com tradução, definição curta (≤ 25 palavras), etiqueta de domínio e
  exemplo.
- **Trilhas**: `tracks` no termo e `track` na acepção.
- **Stoplist/context hints** para palavras comuns.
- **Embeddings** por acepção (texto = tradução + definição + etiqueta + exemplo).

**Gancho no Sopro.** É o que alimenta o matcher (n-gramas/aliases) e o resolvedor (vetores).

**Pegadinha.** "Por que limitar a 25 palavras?" Resposta: legibilidade no pop-up e
consistência de curadoria.

---

### Q12. Validate — como garantir qualidade antes de carregar?

**Resposta didática.**
1. `sopro-validate-glossary data/domains --all --strict` (erros/avisos).
2. Importação em **banco isolado** (`SOPRO_HOME=/tmp/...`) para não contaminar o real.
3. Teste de **agregação** com trilhas ativas.
4. `--demo` para revisar termos/acepções no cartão.
5. **Revisão humana** de amostra (≥ 20 termos); só então `needs_review=false`.

**Gancho no Sopro.** O validador checa duplicatas, campos obrigatórios, `track_order` e
`parent_slug`.

**Pegadinha.** "IA pode marcar como curado?" Resposta: não; conteúdo gerado por IA exige
revisão humana antes de virar curado.

---

### Q13. Load — o que acontece ao instalar um pacote?

**Resposta didática.** O importador insere nas tabelas `domain`, `term`, `term_alias`,
`sense`, `term_i18n`, `term_fts` e `sense_vec`. Se o **modelo de embedding** mudar, os vetores
são recalculados. A agregação renumera ordinais e mapeia cada acepção de volta à origem.

**Gancho no Sopro.** `embed_aggregate` mapeia por `(canônico, tradução, track)` antes de
gravar o vetor.

**Pegadinha.** "Posso misturar pacotes com modelos de embedding diferentes?" Resposta: não
sem recalcular; o manifesto registra `embedding_model`.

---

### Q14. Quais são os principais riscos de qualidade e licença?

**Resposta didática.** Termos duplicados, definições longas/opinativas, trilha sem
`track_order`, pacote base com `track`, conteúdo de terceiros sem licença e IA marcada como
curada. Mitigação: validador *strict*, checklist, revisão humana e documentação de fontes.

**Gancho no Sopro.** `docs/trilhas/<trilha>.md` registra fontes e licença.

**Pegadinha.** "E se o formato precisar mudar?" Resposta: aí sim mexe no código (mínimo:
`package.py`, `models.py`, `migrations.py`, `repository.py`, `importer.py`, `validate.py`).

---

## Bloco C — RAG

### Q15. O que é "RAG" no Sopro?

**Resposta didática.** É o uso de **recuperação semântica** para escolher a acepção certa: em
vez de gerar texto livre, o sistema **recupera** as acepções candidatas (via embeddings) e
decide qual usar. Para termos **fora** do glossário, aí sim o LLM pode **gerar** uma definição
curta (marcada como gerada e guardada em `generated_entry`).

**Gancho no Sopro.** `SenseResolver` + `sense_vec`; método `vector` ou `llm` registrado na
detecção.

**Pegadinha.** "RAG não é sempre geração aumentada?" Resposta: aqui o foco é **retrieval para
decisão**; geração livre é exceção (termo desconhecido).

---

### Q16. Como funcionam os embeddings e o `sense_vec`?

**Resposta didática.** Cada acepção vira um vetor `float32` persistido em `sense_vec`. O texto
vetorizado combina **tradução + definição + etiqueta de domínio + exemplo**. O embedder padrão
é offline; `sentence-transformers` é opcional.

**Gancho no Sopro.** A busca compara o **embedding do contexto** (últimos N segundos) com os
vetores das acepções.

**Pegadinha.** "Por que incluir a etiqueta de domínio no texto?" Resposta: separa sentidos de
áreas diferentes (ex.: "fairness" em IA vs direito).

---

### Q17. Como é a busca vetorial e o limiar?

**Resposta didática.** Calcula similaridade de cosseno entre o contexto e cada acepção
candidata; escolhe a melhor. Se o score ficar **abaixo de `resolution_threshold`**, o LLM pode
ser consultado (se habilitado). A janela de contexto é `resolution_window_s`.

**Gancho no Sopro.** Sem contexto e sem LLM, o resolvedor ainda devolve a melhor acepção
vetorial — **nunca bloqueia o cartão**.

**Pegadinha.** "O que acontece se o LLM devolver índice inválido?" Resposta: cai para a
acepção vetorial (`vector`), mantendo robustez.

---

### Q18. Quando o LLM entra e por que não em toda frase?

**Resposta didática.** Só em dois casos: (i) acepção ambígua com vetor abaixo do limiar; (ii)
termo fora do glossário (com limite de taxa próprio). Fora disso, o caminho é local. Isso
reduz latência, CPU e consumo de free tier — e reduz exposição (menos dados para a nuvem).

**Gancho no Sopro.** `llm_candidates_per_minute` limita candidatos; o LLM não participa de
toda frase.

**Pegadinha.** "Isso não piora a qualidade?" Resposta: o dicionário cobre a maioria; o LLM é
reserva para o caso difícil.

---

### Q19. Como o Sopro evita alucinação e latência excessiva?

**Resposta didática.** Anti-alucinação: descarta STT com confiança < 0,25; valida o índice
escolhido pelo LLM; marca conteúdo gerado; cache de definições. Latência: cascata barata
primeiro, VAD para não transcrever silêncio e LLM só na exceção.

**Gancho no Sopro.** `RNF-01`: P95 ≤ 3 s do fim da fala ao pop-up no caminho local.

**Pegadinha.** "E se o modelo local for lento?" Resposta: o benchmark escolhe o modelo e o
`STTProvider` permite *fallback*/ajuste.

---

### Q20. Como auditar a decisão de acepção?

**Resposta didática.** O método (`single_sense`, `track`, `domain_tag`, `vector`, `llm`) e o
score são persistidos na detecção e aparecem no histórico. Isso permite medir qualidade e
depurar erros.

**Gancho no Sopro.** É também uma fonte para o anteprojeto: o histórico registra **como** a
decisão foi tomada, não só o resultado.

**Pegadinha.** "Isso não aumenta o dado sensível?" Resposta: o método é metadado, não conteúdo;
`context_snippet` continua opcional/off.

---

## Bloco D — Privacidade no pipeline (liga com o anteprojeto)

### Q21. Onde o áudio pode vazar?

**Resposta didática.** No modo local, o áudio fica em memória e é descartado — não é gravado
nem enviado. No modo **Groq**, o segmento é enviado ao provedor. Além disso, o áudio pode
capturar **terceiros** no ambiente (A4), o que é questão de consentimento/LGPD.

**Gancho no anteprojeto.** É a dimensão "egresso" da vazão.

---

### Q22. O que exatamente o Groq recebe?

**Resposta didática.** No modo Groq STT, o **segmento de áudio** (mínimo ~10 s por causa da
cobrança mínima). No modo LLM, o **texto/contexto** necessário à consulta. Sempre com
opt-in, aviso e indicador.

**Gancho no anteprojeto.** Medimos bytes e categorias por modo; o ataque A1 modela esse
provedor.

---

### Q23. O que fica no SQLite e como minimizar?

**Resposta didática.** Histórico de detecções, sessões, cache, configurações, glossários.
Minimização: `context_snippet` off por padrão, logs sem conteúdo de fala, entradas geradas
separadas até aprovação, retenção configurável.

**Gancho no anteprojeto.** É o dado que o mecanismo LDP protege; a "vazão local" é o risco
de A2/A3.

---

### Q24. Como o anteprojeto usa esse pipeline?

**Resposta didática.** O Sopro fornece (i) o **histórico longitudinal** real para modelar e
avaliar o LDP; (ii) o **modo híbrido** para medir vazão; (iii) a **latência real** para a
hipótese H3. O pipeline não é a contribuição — é o **instrumento** que dá realismo à pesquisa.

**Gancho no anteprojeto.** Braço L = pipeline local; braço H = medição de egresso no Groq.

---

### Q25. Como o histórico vira dataset de pesquisa?

**Resposta didática.** Cada linha de `detection` tem `session_id`, `term_id`, `sense_id`, `at`,
`source`, `method`, `context_snippet` e `learned`. Juntando com `term` e `sense`, obtém-se o
evento `(usuário, termo, instante, fonte, método)` — a matéria-prima do histórico longitudinal.
No experimento, esse esquema é replicado em dados sintéticos (Zipf + deriva temporal) e em
transcrições públicas, permitindo verdade conhecida para medir erro e treinar o ataque.

**Gancho no anteprojeto.** O `context_snippet` é opcional e desligado por padrão; o experimento
usa apenas o evento, não a frase — o que já é uma decisão de minimização.

**Pegadinha.** "O histórico não é pequeno demais para LDP?" Resposta: cada usuário gera muitos
eventos ao longo do tempo; o regime longitudinal é justamente onde a composição morde e onde a
estimação por época faz sentido.

## Mapa mental para a arguição

```
Áudio → VAD → STT (local | Groq) → Normalização → Matcher → SenseResolver (RAG) → Popup → SQLite
                                      │                         │
                                      └── glossário (E-T-V-L) ──┘
                                                                 │
                                              histórico longitudinal ──► LDP (anteprojeto)
```

## Três frases para decorar

1. "O LLM não participa de toda frase: o caminho rápido é dicionário local; RAG/LLM só
   desambiguam ou tratam termos fora do glossário."
2. "O glossário é um ETL de conteúdo: extrai termos, transforma em acepções canônicas com
   aliases/trilhas, valida com `--strict` e importa no SQLite."
3. "O modo local não envia áudio; o Groq é opt-in e envia o segmento — é esse trade-off que o
   anteprojeto mede e mitiga com LDP sobre o histórico."
