# Tema, problema e pergunta de pesquisa

## 1. Tema

Privacidade de dados e aprendizagem de máquina aplicada a **assistentes de voz
local-first**: medição do vazamento de dados e **privacidade diferencial local (LDP)** para
estatísticas longitudinais do histórico de termos.

## 2. Contexto e problema

O Sopro escuta o áudio do computador, transcreve com Whisper local e mostra um cartão com
termo, tradução e definição. Ao longo do uso, forma-se um **histórico longitudinal de
termos** — uma sequência de eventos `(termo, instante, contexto, tradução)`. Esse histórico
é:

- **pessoal** (identifica hábitos, área, interesses);
- **longitudinal** (o risco cresce com o número de liberações, por composição);
- **sensível por agregação** (a coocorrência de termos pode revelar atributos não ditos).

Personalizar o assistente a partir desse histórico (priorizar glossário, desambiguar
acepções, sugerir trilhas) exige liberar **estatísticas agregadas** (top-k termos, contagens
por janela, perfis por tópico). Sem proteção, essas liberações repetidas permitem
**inferência de atributo** e **reidentificação**. Além disso, no modo híbrido o áudio do
segmento é enviado a um provedor de nuvem (Groq *opt-in*), ampliando a exposição.

**Lacuna.** A maior parte da medição de vazamento concentra-se em assistentes centralizados
(Alexa/Siri/Google) e em modelos ASR centrais. Há pouca evidência sobre (i) arquiteturas
*local-first*/híbridas e (ii) LDP aplicada ao **histórico longitudinal de termos** com
garantia formal e avaliação empírica por ataque.

## 3. Pergunta de pesquisa

**RQ central.** *Quanto um assistente de voz local-first expõe — comparando o modo local com
o híbrido — e como estimar estatísticas longitudinais do seu histórico de termos com
privacidade diferencial local, preservando utilidade e latência?*

Desdobramentos:

- **RQ1 (vazão/ameaça).** Qual é a exposição diferencial entre o modo local e o híbrido, e
  que informação um adversário consegue inferir a partir de liberações agregadas e do
  histórico longitudinal?
- **RQ2 (mecanismo).** Um mecanismo de LDP com composição temporal responde consultas de
  frequência longitudinal com garantia formal e utilidade aceitável?
- **RQ3 (trade-off).** Qual é o custo em utilidade e latência do mecanismo LDP-local frente
  ao *baseline* não privado e à variante híbrida?

## 4. Hipóteses

> Todas as hipóteses são **falsificáveis** e possuem métrica e critério de decisão
> pré-registrados (ver `07-avaliacao-e-validade.md`).

### H1 — Necessidade (vazão/ameaça)

Liberações agregadas não protegidas sobre o histórico longitudinal permitem inferência de
atributo acima do acaso, e a variante híbrida expõe mais que a local.

- **Métrica:** AUC do ataque de inferência de atributo; *advantage* = 2·AUC − 1; métricas
  descritivas de egresso (bytes, categoria de conteúdo, retenção).
- **Critério:** AUC significativamente > 0,5 (IC 95% bootstrap excluindo 0,5) no *baseline*
  não privado, e exposição da variante híbrida > local.
- **Falsificação:** ataque não difere de 0,5 ou híbrida não amplia a exposição.

### H2 — Eficácia do mecanismo

O mecanismo LDP proposto, com orçamento global `(ε, δ)` e composição temporal por épocas,
preserva a utilidade das consultas-alvo sob garantia formal.

- **Métrica:** erro relativo médio (contagens), `recall@k` e `NDCG@k` (top-k), MAE (perfil).
- **Critério:** erro relativo médio ≤ 15% e `recall@10` ≥ 0,80 para `ε = 1`.
- **Falsificação:** violação da garantia formal ou utilidade abaixo dos limites.

### H3 — Viabilidade (trade-off)

O mecanismo LDP-local mantém a interação responsiva e é competitivo com a variante híbrida
em utilidade por unidade de latência.

- **Métrica:** latência p50/p95, memória, CPU; razão utilidade/latência.
- **Critério:** p95 ≤ 300 ms no desktop-alvo e razão utilidade/latência não inferior à
  híbrida além da margem pré-definida.
- **Falsificação:** p95 > 300 ms ou desempenho relativo pior que a margem.

### H4 — Correção longitudinal (auxiliar)

Mecanismos que tratam cada liberação isoladamente violam o orçamento total após uma
sequência de liberações, enquanto o mecanismo com *accounting* acumulado mantém
`ε_total` dentro do limite.

- **Métrica:** orçamento acumulado auditado; número de liberações até violação.
- **Falsificação:** orçamento acumulado excede `ε_total` sob o mecanismo proposto.

**Fio lógico.** H1 estabelece a **necessidade**; H2 a **suficiência** do mecanismo; H3 a
**implantabilidade**; H4 a **correção sob liberações repetidas**. Confirmadas H1–H4, a RQ
central é respondida com *trade-offs* quantificados.

## 5. Objetivos

**Geral.** Projetar, implementar e avaliar um mecanismo de LDP para estatísticas
longitudinais do histórico de termos de um assistente local-first, acompanhado de uma
medição de vazamento local vs híbrido.

**Específicos.**

1. Caracterizar o modelo de dados, as consultas-alvo e o modelo de ameaça.
2. Adaptar um mecanismo de LDP para frequência longitudinal com agendamento de orçamento por
   época e *accounting* de composição.
3. Implementar o mecanismo no Sopro, atrás de uma interface configurável.
4. Medir o vazamento (local vs híbrido) com um ataque de inferência e métricas de egresso.
5. Avaliar utilidade, privacidade e latência contra *baselines*.
6. Produzir *benchmark* e artefatos reproduzíveis (dados sintéticos, *scripts*, configurações).

## 6. Contribuições esperadas

1. **Mecanismo** de LDP longitudinal aplicado a histórico de termos, com política de
   orçamento por época.
2. **Medição** do vazamento em arquitetura local-first vs híbrida, com protocolo de ataque.
3. **Benchmark** privacidade × utilidade × latência e artefatos abertos.

## 7. Definições operacionais

- **Histórico longitudinal de termos:** sequência temporal de eventos de termos detectados,
  com contexto e tradução, persistida localmente.
- **Vazão/vazamento de dados:** volume e natureza dos dados que saem do dispositivo
  (áudio, transcrição, termos, estatísticas) por unidade de uso.
- **LDP:** garantia de que a saída de um mecanismo local, para cada usuário, é
  indistinguível sob a troca de um item do seu histórico (formalizada em `03`).

## 8. Escopo e não-escopo

**Dentro do escopo:** LDP para frequência longitudinal; medição de vazamento local vs
híbrido; um ataque de inferência; avaliação em dados sintéticos e públicos; protótipo no
Sopro.

**Fora do escopo:** treinamento de ASR com DP/FL; múltiplas famílias de ataque; *deployment*
em larga escala; estudo longitudinal com muitos usuários; certificação LGPD.
