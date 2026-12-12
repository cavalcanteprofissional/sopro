# Estado da arte

A literatura relevante se organiza em duas frentes que o projeto conecta:

- **Frente A — Privacidade de assistentes de voz e ASR:** o que vaza, quanto vaza e o que se
  consegue inferir.
- **Frente B — LDP para dados longitudinais:** como estimar frequências ao longo do tempo
  com garantia formal (linha LSBD/UFC).

## 1. Frente A — Vazamento em assistentes de voz e ASR

### 1.1 Medição de vazamento em assistentes comerciais

- **Iqbal et al. (IMC 2023)** — estudo de medição do ecossistema Alexa: habilidades de
  terceiros, coleta e compartilhamento de dados, lacunas de transparência.
- **Bispham et al. (CUI 2022)** — percepção e comportamento de usuários sobre privacidade de
  assistentes de voz; distância entre expectativa e prática.
- **Kennedy et al. (CNS 2019)** — *fingerprinting* de comandos de voz a partir de padrões de
  tráfego, mesmo com criptografia.

**Leitura para o projeto:** a medição é feita majoritariamente sobre plataformas
centralizadas; o objeto é o que a nuvem coleta/infere. Falta medir arquiteturas
*local-first*/híbridas e o histórico longitudinal de termos.

### 1.2 Ataques de inferência em fala/ASR

- **Shah et al. (Interspeech 2021)** — *membership inference* sobre modelos ASR.
- **Audio Auditor (PoPETs 2021)** — MIA em nível de usuário contra serviços de voz (ex.:
  Siri), com taxa de sucesso relevante.
- **Tseng et al. (2021)** — MIA em modelos de fala auto-supervisionados.
- **Aloufi et al. (CCSW 2020)** — inferência de atributos a partir de representações de fala
  com aprendizado desembaraçado.
- **Al-Ali et al. (2025)** — vazamento de atributos pessoais em modelos de fala federados,
  incluindo Whisper.
- **Feng et al. (2021)** — inferência de gênero em aprendizado federado para reconhecimento
  de emoção.

**Leitura para o projeto:** há instrumentos maduros (MIA, attribute inference) que podem ser
usados como **medida** de vazamento no histórico de termos.

### 1.3 Defesas DP/FL para ASR

- **Apple (2024)** — treinamento federado com DP para ASR.
- **pfl4asr (2025)** — *personalized federated learning* para ASR.
- **Amazon PATE (2023)** — PATE aplicado a RNN-T.
- **Sotto Voce (2022)** — privacidade em assistentes de voz.
- **DP PEFT (2024)** — *fine-tuning* eficiente com DP para Whisper.

**Leitura para o projeto:** defesas no **treinamento** do modelo são caras e fora do escopo;
o projeto atua na **liberação de estatísticas** do histórico, que é mais leve e compatível
com *local-first*.

### 1.4 Fronteira privacidade × utilidade × latência

- **Qin, Wang & Qiu (2023)** — *A Survey of Local Differential Privacy and Its Variants*
  (arXiv:2309.00861): organiza o *trade-off* privacidade–utilidade e variantes de LDP; mostra
  que o eixo utilidade é bem caracterizado, mas a **latência** raramente entra como dimensão
  de avaliação.
- **Xiong et al. (2020)** — *A Comprehensive Survey on Local Differential Privacy*: compara
  protocolos por erro (MAE/MSE) e estabelece que LDP precisa de Ω(√n/ε) usuários para
  aproximar o que DP central faz com O(1/ε) — o custo de utilidade é estrutural, não um bug.
- **Tsaprazlis et al. (2026)** — *Can We Share Speech Data With Differential Privacy?*
  (arXiv:2611.38236): DP para dados de fala, majoritariamente no treinamento; não trata do
  histórico de termos nem da latência de liberação em tempo real.
- **Federated Query Rewriting for Conversational AI (2025)** — DP opcional em reescrita de
  consultas conversacionais; aproxima privacidade e resposta, mas não é local-first nem
  longitudinal.
- **Sotto Voce (2022)** — privacidade em assistentes de voz; foco em arquitetura/proteção,
  sem benchmark de latência de mecanismos LDP sobre histórico.

**Leitura para o projeto:** a fronteira **privacidade×utilidade** já está bem mapeada; a
**latência** costuma ser tratada como detalhe de implementação. O projeto trata a latência
como **variável de primeira classe** no domínio do histórico local-first — é aí que está o
diferencial, não no protocolo.

## 2. Frente B — LDP para dados longitudinais (LSBD/UFC)

- **Marreiras Neto, Rodrigues, Costa & Machado (SBBD 2024)** — *Locally Differentially
  Private and Consistent Frequency Estimation of Longitudinal Data*. Protocolos de oráculo
  de frequência (L-OSUE, OLOLOHA) e pós-processamento para consistência em dados
  longitudinais. **Base direta do mecanismo.**
- **Duarte Neto (2025)** — *Longitudinal Geospatial Frequency Estimation under Adaptive Local
  Differential Privacy* (ALOQ). Alocação adaptativa de orçamento ao longo do tempo.
- **Costa Filho (2025)** — *Answering Differentially Private Multi-Dimensional Queries*.
  Consultas multidimensionais com seleção adaptativa de oráculos e modelo de correlação.
- **Chaves et al. (IEEE S&P 2025)** — *Differentially Private Selection Using Smooth
  Sensitivity*. Seleção DP via sensibilidade suave (SNM), com aplicação a árvores de decisão.
- **Farias et al. (VLDB Journal 2023)** — *Local Dampening*: DP para consultas não numéricas
  via sensibilidade local.
- **Alves et al. (SBBD 2024)** — DP em *gradient boosting decision trees* para dados
  categóricos.
- **Silva & Machado (SBBD-Estendido 2021)** — equidade e DP; tensões entre justiça e
  privacidade.
- **Barros, Monteiro, Machado & Brayner (SBBD 2024)** — requisitos da LGPD no projeto de
  bancos de dados.
- **Machado (Computação Brasil, 2021)** — artigo de divulgação: "É possível aprender sobre as
  pessoas sem lhes escancarar a privacidade?".
- **Arcolezi et al. (PVLDB 2023)** — *On the Risks of Collecting Multidimensional Data Under
  Local Differential Privacy*: ataques de reidentificação e inferência de atributo contra
  protocolos LDP.

**Leitura para o projeto:** o grupo domina o mecanismo (B) e tem o instrumento de ataque (A).
A contribuição é **aplicar B a um domínio novo (histórico de termos) com medição de A**.

## 3. Tabela comparativa

| Trabalho | Contexto | Mecanismo | Garantia | Avaliação | Lacuna para o projeto |
|---|---|---|---|---|---|
| Marreiras Neto et al. 2024 | Frequência longitudinal | L-OSUE/OLOLOHA + pós-processamento | LDP | Erro de frequência | Não aplica a histórico de termos/assistente |
| Duarte Neto 2025 (ALOQ) | Geoespacial longitudinal | Orçamento adaptativo | LDP | Erro geográfico | Domínio geoespacial, não termos |
| Costa Filho 2025 | Consultas multidimensionais | Seleção adaptativa de FO | DP | Erro multidimensional | Não é longitudinal/local-first |
| Chaves et al. 2025 | Seleção DP | Smooth sensitivity (SNM) | DP | Utilidade de seleção | Seleção, não frequência longitudinal |
| Farias et al. 2023 | Consultas não numéricas | Local dampening | DP | Utilidade | Não é LDP longitudinal |
| Arcolezi et al. 2023 | Dados multidimensionais sob LDP | Ataques | — | Reidentificação/inferência | Não propõe mecanismo para histórico |
| Iqbal et al. 2023 | Alexa | Medição | — | Egresso/coleta | Nuvem centralizada |
| Kennedy et al. 2019 | Comandos de voz | Fingerprinting | — | Ataque de tráfego | Não é histórico local-first |
| Al-Ali et al. 2025 | Modelos de fala federados | Attribute inference | — | Vazamento de atributos | Treinamento, não liberação de estatísticas |
| Qin et al. 2023 (survey) | LDP geral | Survey | LDP | Trade-off privacidade–utilidade | Não avalia latência nem local-first |
| Xiong et al. 2020 (survey) | LDP geral | Survey | LDP | Erro (MAE/MSE) | Não é domínio de voz/histórico |
| Tsaprazlis et al. 2026 | Dados de fala | DP no treinamento | DP | Vazamento de fala | Não é liberação longitudinal/local-first |
| Federated Query Rewriting 2025 | Consultas conversacionais | DP opcional | (ε, δ)-DP | Utilidade de resposta | Não é local-first nem longitudinal |
| **Este projeto** | **Histórico de termos local-first** | **LDP longitudinal + medição** | **LDP** | **Privacidade × utilidade × latência** | **Lacuna preenchida** |

## 4. Posicionamento e lacuna

O projeto **não** propõe um protocolo LDP novo do zero; propõe **adaptar, integrar e
avaliar** a linha do LSBD/UFC em um domínio novo — o histórico longitudinal de um assistente
de voz *local-first* — e **medir** o vazamento local vs híbrido com um ataque de inferência.
Essa combinação é defensável em nível de mestrado e diretamente aderente ao projeto temático.

Em outras palavras: o *trade-off* privacidade–utilidade é maduro na literatura; o que falta é
medi-lo **junto do egresso e da latência** no domínio local-first, com um benchmark
reproduzível.

## 5. Referências-chave para a arguição (tipos 1 e 2)

- **Fundamentos:** Dwork & Roth (2014); Kairouz et al. (2019).
- **Fronteira (surveys/tripé):** Qin, Wang & Qiu (2023); Xiong et al. (2020); Tsaprazlis et
  al. (2026).
- **LDP longitudinal:** Marreiras Neto et al. (2024); Duarte Neto (2025); Arcolezi et al.
  (2023).
- **Seleção/DP:** Chaves et al. (2025); Farias et al. (2023).
- **Vazamento em voz:** Iqbal et al. (2023); Kennedy et al. (2019); Audio Auditor (PoPETs
  2021); Al-Ali et al. (2025).
- **LGPD/BD:** Barros et al. (2024); Machado (2021).
