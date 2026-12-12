# Fundamentação teórica

## 1. Privacidade e dados pessoais

A LGPD (Lei 13.709/2018) define dado pessoal como informação relacionada a pessoa natural
identificada ou identificável, e dado pessoal sensível como aquele que revela origem racial
ou étnica, convicção religiosa, opinião política, filiação sindical, dados de saúde, vida
sexual, dados genéticos e biométricos. O histórico de termos pode não ser sensível por
natureza, mas **torna-se sensível por agregação e contexto**: a coocorrência de termos pode
revelar condições de saúde, religião ou orientação.

Princípios relevantes: **finalidade, adequação, necessidade (minimização), segurança,
transparência e prestação de contas**. Privacidade diferencial é uma **salvaguarda técnica**
que contribui para segurança e minimização, mas **não substitui** base legal, consentimento
ou avaliação de impacto.

## 2. Privacidade diferencial (DP)

### 2.1 Definição

Um mecanismo aleatório `M` é `(ε, δ)`-diferencialmente privado se, para quaisquer bases
vizinhas `D` e `D'` que diferem em um registro e para todo conjunto de saídas `S`:

```
Pr[M(D) ∈ S] ≤ e^ε · Pr[M(D') ∈ S] + δ
```

`ε` é o **orçamento de privacidade** (quanto menor, mais privado); `δ` é a probabilidade de
falha (usualmente `δ ≪ 1/n`). DP é uma garantia sobre **distribuições de saída**, não sobre
um resultado particular.

### 2.2 Mecanismos básicos

- **Laplace:** para consulta de sensibilidade `Δf`, adiciona ruído `Lap(Δf/ε)`; garante
  `ε`-DP.
- **Gaussiano:** garante `(ε, δ)`-DP com ruído proporcional a `Δf · √(2 ln(1,25/δ)) / ε`.
- **Resposta aleatória (RR):** para domínio binário ou categórico, responde corretamente com
  probabilidade `p` e aleatoriamente caso contrário.
- **Exponencial:** seleciona uma saída com probabilidade proporcional a `exp(ε·u(x)/2Δu)`.

### 2.3 Sensibilidade

A **sensibilidade global** `Δf` é o máximo de `|f(D) − f(D')|` sobre bases vizinhas. Para
contagens, `Δf = 1`. Para top-k e seleção, a sensibilidade depende do mecanismo de seleção
(ver seleção por sensibilidade suave e *local dampening*).

### 2.4 Composição

Duas liberações `ε₁` e `ε₂` sobre o **mesmo** dado compõem, no pior caso, `ε₁ + ε₂`
(composição sequencial). Composição paralela sobre partições disjuntas não soma. Técnicas de
*accounting* mais justas incluem **RDP** (Rényi DP) e **zCDP** (zero-concentrated DP). Em
dados longitudinais, a composição ao longo do tempo é o desafio central.

## 3. Privacidade diferencial local (LDP)

Na LDP, cada usuário randomiza **localmente** antes de enviar, e um agregador não confiável
não vê o dado bruto. Definição: um mecanismo local `R` é `ε`-LDP se, para quaisquer dois
itens `v, v'` do usuário e toda saída `y`:

```
Pr[R(v) = y] ≤ e^ε · Pr[R(v') = y]
```

### 3.1 Protocolos de oráculo de frequência

- **RR (Randomized Response):** simples, bom para domínios pequenos.
- **OUE (Optimized Unary Encoding):** melhor para domínios grandes, com *perturbation*
  ótima por item.
- **OLH (Optimized Local Hashing):** comprime domínio grande em domínio menor.
- **OLOLOHA / L-OSUE:** variantes usadas em estimação de frequência longitudinal
  (Marreiras Neto et al., SBBD 2024), com **pós-processamento** para consistência
  (ex.: `Norm Sub`, `PowerNS`).

### 3.2 Estimação de frequência

O agregador recebe respostas ruidosas e **estima** frequências por **debias** e
normalização. A qualidade é medida por erro absoluto/médio, erro relativo e `recall@k`.
Pós-processamento (projeção no simplex, *power*) melhora consistência e utilidade.

## 4. Dados longitudinais

Dados longitudinais têm uma dimensão temporal: cada usuário contribui com uma sequência de
observações. Isso traz três problemas:

1. **Composição no tempo:** cada liberação consome orçamento; muitas liberações esgotam
   `ε` rapidamente (composição sequencial ingênua: `T` liberações de `ε` → `T·ε`).
2. **Cancelamento do ruído pela média:** se o usuário randomiza de forma **independente** a
   cada época, o agregador observa `y_t = p + r_t`, com `E[r_t] = 0`. Em `T` épocas,
   `(1/T)·Σ y_t = p + (1/T)·Σ r_t → p`: a média remove o ruído e recupera o valor real. Uma
   liberação isolada é pouco informativa; **a repetição é que quebra a privacidade**.
3. **Não estacionariedade:** interesses mudam; dados antigos podem ser menos relevantes.

### 4.1 Por que "adicionar ruído" não resolve

Os problemas 1 e 2 são distintos e complementares: o primeiro corrói a **garantia formal**;
o segundo corrói a **privacidade empírica** mesmo quando cada resposta individual parece
segura. Um mecanismo longitudinal precisa controlar simultaneamente o orçamento acumulado e
a **correlação entre liberações repetidas**.

A estratégia central é a **memoização** (*sticky randomization*): para o mesmo item, o
usuário amostra uma resposta randomizada **uma vez** e a reutiliza nas épocas seguintes. As
observações deixam de ser independentes — é o mesmo ruído que se repete — e a média não o
elimina. Em paralelo, usa-se **agendamento de orçamento por época** (dividir `ε_total` entre
janelas), **decaimento temporal** (menos peso ao passado), **supressão de consultas
repetidas** e **composição adaptativa** com *accounting* (RDP/zCDP). O LSBD/UFC estuda
exatamente esse problema (ALOQ — *Adaptive Local Differential Privacy for Longitudinal
Geospatial Frequency Estimation*, 2025; Marreiras Neto et al., 2024).

**Trade-off:** memoizar protege e melhora a consistência para termos frequentes, mas
prejudica a adaptação quando o interesse muda. É por isso que a combinação
memoização + agendamento + decaimento é objeto de pesquisa, e não apenas uma escolha de
implementação.

## 5. Ataques a modelos e dados

### 5.1 Membership inference (MIA)

Dado um modelo ou uma saída, decidir se um registro estava no conjunto de treino/consulta.
Métrica: AUC; `advantage = 2·AUC − 1`. Em ASR, MIA já foi demonstrada em nível de
usuário (ex.: *Audio Auditor*, PoPETs 2021).

### 5.2 Attribute inference

Inferir um atributo sensível (gênero, idade, sotaque, condição) a partir de dados ou
representações. Em fala, trabalhos mostram inferência de atributos a partir de embeddings e
de modelos federados (Aloufi et al., CCSW 2020; Al-Ali et al., 2025).

### 5.3 Reconstrução e fingerprinting

Reconstruir trechos de áudio/transcrição ou identificar comandos por padrões de tráfego
(Kennedy et al., CNS 2019). Em assistentes de voz, estudos de vazamento medem o que a
plataforma coleta e infere (Iqbal et al., IMC 2023; Bispham et al., CUI 2022).

### 5.4 Risco sob LDP

LDP não elimina todos os riscos: com dados multidimensionais e correlações, ataques de
inferência de atributo ainda funcionam (Arcolezi et al., PVLDB 2023). Por isso a avaliação
combina **garantia formal + ataque empírico**.

## 6. ASR e assistentes de voz

O *pipeline* típico: captura → VAD → ASR → NLU → resposta. Cada etapa pode vazar:

- **Áudio:** enviado a provedores de nuvem; pode conter fala de terceiros e ruído de fundo.
- **Transcrição:** texto rico, fácil de perfilhar.
- **Termos/histórico:** representação compacta, mas longitudinal e altamente reveladora.
- **Estatísticas:** agregados que parecem inofensivos, mas compõem risco.

O Sopro usa **Whisper local** por padrão e **Groq** como opção. No modo Groq, o segmento de
áudio é enviado ao provedor; no modo local, o áudio não sai, mas o histórico permanece.

## 7. Métricas

### Privacidade

- **Formal:** `(ε, δ)` e orçamento acumulado; verificação por *accounting*.
- **Empírica:** AUC do ataque, *advantage*, erro de reconstrução, taxa de sucesso.

### Utilidade

- **Contagens:** erro absoluto médio, erro relativo médio.
- **Top-k:** `recall@k`, `NDCG@k`, distância de ranking (Kendall τ).
- **Perfil:** MAE por tópico.

### Eficiência

- Latência p50/p95, memória, CPU, custo por consulta.

## 8. Garantia formal vs. ataque empírico

As duas avaliações são **complementares**:

- A garantia formal vale para **qualquer** adversário dentro do modelo (pior caso).
- O ataque empírico mostra o risco **realista** para um adversário concreto e calibra a
  utilidade.

Um resultado forte reporta ambos: "o mecanismo é `(ε, δ)`-LDP e, sob o ataque X, a AUC cai
de `a` para `b` com perda de utilidade `c`".

## 9. Glossário rápido

| Termo | Definição |
|---|---|
| DP | Privacidade diferencial (garantia sobre saídas) |
| LDP | DP local (randomização no cliente) |
| ε | Orçamento de privacidade |
| δ | Probabilidade de falha da garantia |
| FO | *Frequency oracle* (oráculo de frequência) |
| RR/OUE/OLH | Protocolos de randomização local |
| MIA | *Membership inference attack* |
| Composição | Acúmulo de orçamento entre liberações |
| Época | Janela temporal de agendamento de orçamento |
| Memoização | Reutilização da resposta randomizada do mesmo item ao longo do tempo; evita que a média cancele o ruído |
| Vazão/vazamento | Volume e natureza dos dados que saem do dispositivo |
