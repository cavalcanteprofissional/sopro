# Resumo executivo

## Resumo (português)

Assistentes de voz *local-first* — como o Sopro — acumulam um **histórico longitudinal de
termos** (termo, instante, contexto e tradução) que é dado pessoal e revela interesses,
área de atuação, nível de proficiência e, potencialmente, condições sensíveis. Esse
histórico é valioso para personalização (priorizar glossário, desambiguar acepções), mas
cria uma superfície de **vazamento** quando consultas agregadas são liberadas repetidamente
ou quando o áudio é enviado a um provedor de nuvem (Groq *opt-in*). A literatura mede
vazamento sobretudo em assistentes centralizados (Alexa/Siri/Google) e em modelos ASR
centrais; há pouca evidência para arquiteturas *local-first*/híbridas e para o histórico
longitudinal de termos como objeto de proteção.

Este projeto investiga duas questões acopladas: **(i) quanto** um assistente *local-first*
expõe — comparando o modo local com o híbrido — e **(ii) como** estimar estatísticas
longitudinais desse histórico com **privacidade diferencial local (LDP)**, preservando
utilidade e latência. O núcleo da contribuição é um mecanismo de LDP para **estimação de
frequência longitudinal** com agendamento de orçamento por época, construído sobre a linha
do LSBD/UFC (Marreiras Neto et al., SBBD 2024; ALOQ, 2025). A medição de vazamento é
operacionalizada por **um ataque de inferência** (atributo ou *membership*) e por métricas
descritivas de egresso de dados. A avaliação compara um *baseline* local não privado com a
variante LDP-local, em termos de privacidade, utilidade e eficiência, sob um modelo de
ameaça explícito.

## Abstract (English)

Local-first voice assistants such as Sopro accumulate a **longitudinal term history**
(term, timestamp, context, translation) that is personal data and may reveal interests,
expertise, language proficiency, and potentially sensitive conditions. This history is
valuable for personalization (glossary prioritization, sense disambiguation) but creates a
**leakage** surface when aggregate query results are released repeatedly or when audio is
sent to a cloud provider (opt-in Groq). Prior work measures leakage mostly on centralized
assistants (Alexa/Siri/Google) and central ASR models; there is little evidence for
local-first/hybrid architectures and for the longitudinal term history as the protected
object.

This project investigates two coupled questions: **(i) how much** a local-first assistant
exposes — comparing local against hybrid mode — and **(ii) how** to estimate longitudinal
statistics over this history under **local differential privacy (LDP)** while preserving
utility and latency. The core contribution is an LDP mechanism for **longitudinal frequency
estimation** with per-epoch budget scheduling, building on the LSBD/UFC line (Marreiras Neto
et al., SBBD 2024; ALOQ, 2025). Leakage measurement is operationalized through **one
inference attack** (attribute or membership) plus descriptive egress metrics. Evaluation
compares a non-private local baseline against the LDP-local variant in terms of privacy,
utility, and efficiency under an explicit threat model.

## Em uma frase

**Quanto um assistente de voz local-first vaza, e como estimar estatísticas longitudinais
do seu histórico de termos com privacidade diferencial local sem perder utilidade nem
latência?**

## Contribuições esperadas

1. **Mecanismo:** adaptação e avaliação de LDP longitudinal para o histórico de termos, com
   agendamento de orçamento por época e *accounting* de composição.
2. **Medição:** caracterização do vazamento/vazão de dados em arquitetura *local-first* vs
   híbrida, com modelo de ameaça e protocolo de ataque reproduzível.
3. **Benchmark:** *pipeline* de avaliação privacidade × utilidade × latência sobre o Sopro,
   com *datasets* sintéticos e públicos e *scripts* reproduzíveis.

## Público e aderência

- **Linha:** Privacidade de dados e aprendizagem de máquina (BD).
- **Grupo:** LSBD/UFC — LDP, dados longitudinais, seleção DP, LGPD em bancos de dados.
- **Banca:** Javam Machado (BD/LDP), César Lincoln Mattos (LOGIA/ML + DP), Windson Viana
  (ES/voz), José Maria Monteiro e Angelo Brayner (BD/LGPD).
