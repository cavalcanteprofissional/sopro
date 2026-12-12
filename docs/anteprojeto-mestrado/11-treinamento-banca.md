# Treinamento de banca — perguntas e respostas

> Objetivo: revisar os conceitos que a banca cobra (tipos 1 e 2 do item 4.8), com **ganchos
> no Sopro** e **pegadinhas** comuns. Leia uma pergunta, tente responder em voz alta, e só
> depois leia a resposta.

## Como usar

1. Cubra a resposta.
2. Responda em até 8 frases.
3. Compare com a resposta didática.
4. Anote a "pegadinha" — é onde a banca aperta.

---

## Bloco 1 — Fundamentos de privacidade

### Q1. Defina ε-LDP e diferencie de DP central. Por que composição importa no longitudinal? Dê um exemplo no Sopro.

**Resposta didática.**

**(a) Definição.** Um mecanismo local `R` é **ε-LDP** se, para quaisquer dois itens `v` e
`v'` de um usuário e qualquer saída `y`:

```
Pr[R(v) = y] ≤ e^ε · Pr[R(v') = y]
```

Ou seja: a distribuição da saída muda pouco quando o item do usuário muda. "Local" significa
que a **randomização acontece no dispositivo do usuário**, antes de enviar; o agregador é
**não confiável**. Na **DP central**, um curador confiável vê os dados brutos e adiciona
ruído ao resultado da consulta; na LDP **não existe curador confiável**.

**(b) Composição.** Cada liberação consome orçamento. Pela composição sequencial, `N`
liberações sobre o mesmo usuário acumulam `ε₁ + … + ε_N`. Se cada época libera
independentemente, o orçamento **cresce linearmente** e a garantia global fica fraca. Por
isso é preciso **agendar** o orçamento (dividir `ε_total` entre épocas), usar **decaimento**
ou *accounting* mais justo (RDP/zCDP).

**(c) Exemplo no Sopro.** O histórico de termos fica no SQLite local. Para gerar
personalização/estatísticas sem enviar o histórico bruto a um servidor, cada usuário
randomiza localmente e envia só estatísticas ruidosas. DP central exigiria confiar o
histórico bruto a um servidor — o que contraria o princípio *local-first*. **LDP é
preferível quando não há curador confiável.**

**Gancho no Sopro.**
- Histórico = `detection`/`session` no SQLite.
- "Época" = janela de tempo (dia/semana) para agendar `ε`.
- A "vazão" é justamente o que sai: no modo local, nada de áudio; no Groq, o segmento.

**Pegadinha da banca.** "Se o usuário é o único dono do dado, por que LDP?" Resposta: porque
o objetivo é **compartilhar estatísticas** (personalização/benchmark) sem confiar o histórico
bruto a ninguém; LDP protege contra o agregador e contra liberações repetidas.

---

### Q2. O que significam ε e δ? O que muda com ε pequeno ou grande?

**Resposta didática.** `ε` é o **orçamento de privacidade**: quanto menor, mais indistinguível
é a saída e maior o ruído. `δ` é a **probabilidade de a garantia falhar** (usualmente
`δ ≪ 1/n`). `ε` pequeno → mais privacidade, menos utilidade; `ε` grande → mais utilidade,
menos privacidade. Não existe "ε certo": depende do contexto e do risco.

**Gancho no Sopro.** No experimento, variamos `ε ∈ {0,1; 0,5; 1; 2; 4}` e medimos o efeito em
`recall@10` e no AUC do ataque.

**Pegadinha.** "ε = 1 é seguro?" Resposta: depende do modelo de ameaça e da composição; ε
isolado não basta — é preciso olhar o **orçamento acumulado**.

---

### Q3. O que é sensibilidade e por que ela importa para top-k?

**Resposta didática.** Sensibilidade mede o quanto a saída de uma consulta muda quando um
registro muda. Para **contagens**, a sensibilidade global é 1. Para **top-k/seleção**, a
sensibilidade depende do mecanismo (a seleção pode revelar muito). Por isso top-k não é
"contagem + ruído": usa-se **seleção DP** (sensibilidade suave, *local dampening*) ou se
transforma o problema em contagens com pós-processamento.

**Gancho no Sopro.** `Q2` (top-k termos) é a consulta mais delicada; `Q1` (contagens) é a mais
simples. O projeto compara as duas.

**Pegadinha.** "Então é só adicionar Laplace no top-k?" Resposta: não; a sensibilidade da
seleção não é 1 e o ranking pode vazar. Precisa de mecanismo de seleção adequado.

---

### Q4. Cite mecanismos de DP/LDP e quando usar cada um.

**Resposta didática.**
- **Laplace:** consulta numérica com sensibilidade conhecida; DP central.
- **Gaussiano:** `(ε, δ)`-DP; útil quando se quer composição mais justa.
- **Resposta aleatória (RR):** domínio pequeno/binário.
- **OUE/OLH:** domínio grande; OUE para domínios grandes com perturbação ótima por item; OLH
  para comprimir domínio.
- **Exponencial:** seleção entre candidatos com função de utilidade.

**Gancho no Sopro.** O mecanismo usa protocolos de oráculo de frequência (OUE/OLH;
L-OSUE/OLOLOHA para longitudinal) e pós-processamento de consistência.

**Pegadinha.** "Por que não usar só Laplace?" Resposta: em LDP, cada usuário randomiza o
próprio item; Laplace pressupõe um curador que vê o dado e adiciona ruído ao agregado.

---

### Q5. Explique composição sequencial, paralela e *accounting*.

**Resposta didática.** **Sequencial:** liberações sobre o **mesmo** dado somam (`ε₁+ε₂`).
**Paralela:** liberações sobre **partições disjuntas** não somam (vale o máximo). Em dados
longitudinais, o tempo é uma sequência: cada época consome orçamento. *Accounting* é a
contabilidade desse consumo; RDP/zCDP dão limites mais justos que a soma simples.

**Gancho no Sopro.** O mecanismo mantém um **orçamento acumulado** auditável ao longo das
épocas (H4).

**Pegadinha.** "Composição paralela resolve o longitudinal?" Resposta: não, porque as épocas
não são partições disjuntas do mesmo usuário — o usuário aparece em todas.

---

### Q6. Por que "longitudinal" muda o jogo? O que é agendamento por época e decaimento?

**Resposta didática.** Dados longitudinais têm uma sequência por usuário; interesses mudam e
o risco **acumula** com o número de liberações. **Agendamento por época** divide `ε_total`
entre janelas (ex.: por dia/semana). **Decaimento** dá menos peso ao passado, refletindo
mudança de interesse e reduzindo o custo de composição. A linha do LSBD (Marreiras Neto et
al., 2024; ALOQ, 2025) estuda exatamente isso.

**Gancho no Sopro.** O histórico cresce a cada aula; sem agendamento, após muitas aulas o
orçamento estoura.

**Pegadinha.** "Decaimento não quebra a garantia?" Resposta: não, se for parte do mecanismo e
do *accounting*; é uma política de alocação, não uma forma de burlar a DP.

---

## Bloco 2 — Tese e hipóteses

### Q7. Qual é a sua pergunta de pesquisa e por que não são duas teses?

**Resposta didática.** "Quanto um assistente local-first expõe (local vs híbrido) e como
estimar estatísticas longitudinais do histórico de termos com LDP, preservando utilidade e
latência?" O núcleo é **um** mecanismo (LDP longitudinal); a medição de vazão é a **ameaça
que o justifica**, não uma segunda contribuição. É "medir para projetar", não "duas pesquisas".

**Gancho no Sopro.** O Sopro é o **instrumento**; a contribuição é o mecanismo + benchmark.

**Pegadinha.** "Então você tem dois trabalhos?" Resposta: um trabalho com duas partes
acopladas; a medição é descritiva e serve de motivação/avaliação.

---

### Q8. Enuncie suas hipóteses e como falsificá-las.

**Resposta didática.**
- **H1 (vazão):** liberações sem proteção permitem inferência (AUC > 0,5) e o híbrido expõe
  mais que o local. *Falsifica:* AUC ≈ 0,5 ou híbrido ≤ local.
- **H2 (mecanismo):** LDP longitudinal mantém utilidade (erro rel. ≤ 15%; `recall@10` ≥ 0,80
  em ε = 1). *Falsifica:* garantia violada ou utilidade abaixo.
- **H3 (trade-off):** p95 ≤ 300 ms e razão utilidade/latência competitiva. *Falsifica:*
  p95 > 300 ms ou pior que a margem.
- **H4 (correção):** orçamento acumulado ≤ `ε_total`. *Falsifica:* orçamento excedido.

**Gancho no Sopro.** Cada hipótese tem um experimento no desenho de 2 braços + medição de
vazão.

**Pegadinha.** "H1 e H2 não são a mesma coisa?" Resposta: H1 mede o **problema**; H2 mede a
**solução**. Uma justifica a outra.

---

### Q9. Por que LDP e não DP central ou aprendizado federado?

**Resposta didática.** LDP porque **não há curador confiável** e o app é *local-first*;
federação resolveria treinamento de modelo, mas aqui o objeto é **liberação de estatísticas**
do histórico, não treinar ASR. DP central exigiria confiar o histórico a um servidor. FL/DP-SGD
são caros e fora do escopo (trabalho futuro).

**Gancho no Sopro.** O modo local não envia áudio; LDP permite compartilhar estatísticas sem
mudar essa filosofia.

**Pegadinha.** "Por que não DP-SGD no Whisper?" Resposta: é defesa no treinamento, cara e
fora do escopo; o gargalo aqui é a liberação de dados do histórico.

---

### Q10. O que é "vazão" e como você mede?

**Resposta didática.** Vazão é o **volume e a natureza dos dados que saem do dispositivo**.
Medimos em três dimensões: **egresso** (bytes, áudio vs transcrição vs termos), **retenção**
(onde e por quanto tempo) e **inferência** (o que se conclui). No braço híbrido, instrumentamos
o envio; no local, medimos o risco via ataque às liberações.

**Gancho no Sopro.** Groq *opt-in* envia o segmento de áudio; o modo local não.

**Pegadinha.** "Medir bytes não é raso?" Resposta: bytes são só uma dimensão; o núcleo é a
**inferência** (ataque) — bytes contextualizam.

---

### Q11. Qual é a sua contribuição original, se você não propõe um protocolo novo?

**Resposta didática.** A originalidade é de **aplicação e integração**: adaptar LDP
longitudinal do LSBD a um domínio novo (histórico de termos local-first), acoplar uma
**medição de vazão** com ataque e produzir um **benchmark** privacidade × utilidade × latência.
Isso é legítimo em mestrado e diretamente aderente ao projeto temático.

**Gancho no Sopro.** O artefato real permite medir latência e vazão que papers puramente
teóricos não medem.

**Pegadinha.** "Sem protocolo novo, é só engenharia?" Resposta: há contribuição científica na
adaptação, no modelo de ameaça, no protocolo de ataque e na avaliação — não é só empacotar.

---

## Bloco 3 — Metodologia

### Q12. Por que Design Science Research + experimento controlado?

**Resposta didática.** DSR porque o projeto **constrói um artefato** (mecanismo) para resolver
um problema real, com ciclo problema → design → avaliação (Hevner; Peffers). Experimento
controlado porque a avaliação precisa **comparar braços** sob condições controladas (Wohlin),
com sementes fixas e métricas pré-definidas.

**Gancho no Sopro.** O artefato é implementado no Sopro; a avaliação é experimental.

**Pegadinha.** "DSR não é metodologia de engenharia?" Resposta: é metodologia de pesquisa que
produz conhecimento **a partir do artefato**; a avaliação é o que a torna científica.

---

### Q13. Descreva o desenho experimental: braços, fatores e baselines.

**Resposta didática.** **Braço L** (local) sustenta o mecanismo: baseline não privado (`B0`),
Laplace por consulta (`B1`), LDP sem agendamento (`B2`) e o proposto (`B3`). **Braço H**
(híbrido) é **medição descritiva** do egresso. Fatores: `ε`, carga de consulta (`Q1`–`Q4`),
volume de eventos e ≥ 30 sementes.

**Gancho no Sopro.** `Q1` contagens, `Q2` top-k, `Q3` perfil por tópico, `Q4` série temporal.

**Pegadinha.** "Por que não 3 braços completos?" Resposta: escopo de mestrado; o híbrido entra
como medição de vazão, não como campanha de ataque completa.

---

### Q14. Qual é o seu modelo de ameaça?

**Resposta didática.**
- `A1` provedor de nuvem honesto-mas-curioso (vê áudio/transcrição no Groq).
- `A2` adversário local (acesso ao SQLite/liberações).
- `A3` adversário de saída (recebe liberações repetidas; composição).
- `A4` terceiro no áudio (fala capturada no ambiente).
Premissas: conhece o mecanismo e as consultas, não a aleatoriedade; sem colusão; agregador
não confiável.

**Gancho no Sopro.** `A1` é o Groq; `A2` é o histórico local; `A3` é a personalização;
`A4` é a LGPD de gravar reuniões.

**Pegadinha.** "Você modela o adversário que vê o modelo?" Resposta: sim, o pior caso dentro
do modelo; a garantia formal cobre isso.

---

### Q15. Quais métricas usa e por quê?

**Resposta didática.** **Privacidade:** garantia `(ε, δ)` + orçamento; AUC/advantage do ataque;
egresso. **Utilidade:** erro relativo, `recall@k`, `NDCG@k`, MAE. **Eficiência:** latência
p50/p95, memória, CPU. Triangula-se garantia formal + ataque empírico + utilidade.

**Gancho no Sopro.** `RNF-01`: P95 ≤ 3 s do fim da fala ao pop-up (a meta do app); no
anteprojeto usamos uma meta mais estrita para o mecanismo (p95 ≤ 300 ms).

**Pegadinha.** "Por que não só o ataque?" Resposta: ataque é realista, mas não cobre todos os
adversários; a garantia formal é pior caso.

---

### Q16. Como garante validade e reprodutibilidade?

**Resposta didática.** Validade de **constructo** (triangulação), **interna** (sementes,
hardware, *ablation*), **externa** (múltiplos *datasets*), **conclusão** (testes, tamanho de
efeito, Holm–Bonferroni). Reprodutibilidade: *scripts*, configurações, *seeds* e dados
sintéticos versionados.

**Gancho no Sopro.** O protótipo e os *scripts* ficam no repositório, o que facilita replicar.

**Pegadinha.** "Dados sintéticos não são válidos?" Resposta: são controláveis para medir
ataque; complementa-se com transcrições públicas e piloto.

---

### Q17. Como trata ética e LGPD?

**Resposta didática.** Minimização e *local-first*; consentimento no piloto; anonimização;
nenhum áudio sensível real nos ataques; DP como **salvaguarda complementar**, não substituta
de base legal; CEP se houver humanos.

**Gancho no Sopro.** `context_snippet` é opcional e desligado por padrão; logs não guardam
conteúdo de fala.

**Pegadinha.** "DP dispensa LGPD?" Resposta: não; DP é técnica, LGPD é base legal e
governança.

---

## Bloco 4 — Estado da arte (resumo para a fala)

### Q18. Qual é a referência nacional central e por quê?

**Resposta didática.** **Marreiras Neto et al. (SBBD 2024)** — LDP e estimação de frequência
**longitudinal** com consistência. É a base direta: protocolos (L-OSUE/OLOLOHA) e
pós-processamento. Complementa-se com **ALOQ (2025)** para orçamento adaptativo e **Arcolezi
et al. (PVLDB 2023)** para riscos de inferência sob LDP.

### Q19. O que a literatura internacional já fez e o que falta?

**Resposta didática.** Já mediu vazamento em assistentes centralizados (Iqbal IMC 2023;
Kennedy CNS 2019), atacou ASR (MIA, attribute inference) e propôs defesas DP/FL no
treinamento. Falta: medir arquiteturas **local-first/híbridas** e proteger o **histórico
longitudinal de termos** com LDP e avaliação por ataque.

### Q20. Como você se posiciona nessa lacuna?

**Resposta didática.** Não invento protocolo; **adapto** a linha do LSBD a um domínio novo,
**meço** a vazão local vs híbrida e **avalio** privacidade × utilidade × latência. A
contribuição é a interseção, não a réplica.

---

## Bloco 5 — Defesa crítica (perguntas duras)

### Q21. "Local não é privado." Como responde?

**Resposta didática.** Concordo — e é exatamente o ponto. Local elimina o envio de áudio, mas
o **histórico** continua sensível e as **liberações agregadas** podem vazar. Por isso o
projeto protege o histórico com LDP e mede a inferência, em vez de assumir que "local =
privado".

### Q22. "Por que não usar DP-SGD / aprendizado federado?"

**Resposta didática.** São defesas no **treinamento** do modelo, caras e fora do escopo. O
gargalo aqui é a **liberação de estatísticas** do histórico em um app local-first; LDP é a
ferramenta adequada. FL/DP-SGD ficam como trabalho futuro.

### Q23. "Seu ataque é fraco / seus dados são sintéticos."

**Resposta didática.** O ataque é uma **aproximação** e fornece um limite inferior do risco;
a garantia formal cobre o pior caso. Dados sintéticos permitem controle e verdade conhecida;
complemento com transcrições públicas e um piloto. A combinação é o argumento.

### Q24. "Qual o risco de o escopo crescer?"

**Resposta didática.** Alto, e por isso há um **não-escopo explícito**: sem 3º braço completo,
sem 2ª família de ataque, sem DP/FL para ASR, sem larga escala. O recorte foi congelado para
caber em 24 meses e ser defensável.

---

## Bloco 6 — Perguntas por avaliador (colegiado)

### Q25. (Javam) "Privacidade × utilidade já não está resolvida? Por que não é incremental frente a Marreiras Neto (2024) e ALOQ (2025)?"

**Resposta didática.** O *trade-off* privacidade–utilidade está bem mapeado e a linha do LSBD já
resolve frequência longitudinal e orçamento adaptativo. O que **não** existe é a aplicação ao
**histórico de termos de um assistente local-first** com (i) medição de **egresso
local↔híbrido** e (ii) **latência** como variável de primeira classe. A contribuição é a
**interseção e o benchmark**, não um protocolo inédito — e o texto diz isso explicitamente.

**Pegadinha.** "Então é só aplicar o Marreiras?" Resposta: aplicar exige modelar o fluxo de
termos, o agendamento por época e o custo de latência; o resultado é um artefato avaliado, não
um *copy-paste*.

### Q26. (Monteiro) "Como isso dialoga com LGPD e consentimento?"

**Resposta didática.** LDP é **salvaguarda complementar**, não base legal. O projeto herda
minimização e *local-first*, trata o histórico como dado pessoal, exige consentimento no piloto
e separa o modo híbrido *opt-in* (onde há transferência) do local. O `context_snippet` é
opcional e desligado por padrão.

### Q27. (Brayner) "Isto é contribuição de sistemas? Onde entram latência e streaming?"

**Resposta didática.** Sim, há uma camada de sistemas: o histórico é um **stream** de eventos
agregado em épocas; o mecanismo precisa rodar dentro do orçamento de latência do app (p95 ≤
300 ms no mecanismo). A contribuição de sistemas é **operacionalizar** LDP longitudinal sob
restrição de latência e memória em um app real, com *accounting* de orçamento.

### Q28. (Windson) "Como isso se comporta no uso real e na percepção do usuário?"

**Resposta didática.** O Sopro dá o realismo: mede-se latência fim a fim no desktop e o egresso
efetivo do modo híbrido. A percepção de privacidade entra como motivação (expectativa vs
prática), não como experimento com usuários nesta fase; um estudo de percepção fica como
trabalho futuro.

### Q29. (Pordeus) "Seu ataque é forte o suficiente? Como mede?"

**Resposta didática.** Uso **inferência de atributo** como uma família, com AUC, *advantage* =
2·AUC − 1 e acurácia balanceada, comparando `B0` (sem proteção) com `B1`–`B3`. O ataque dá um
**limite inferior** do risco; a garantia formal cobre o pior caso — a triangulação é o
argumento, não um ataque isolado.

### Q30. (Mattos) "Como garante que o ganho não é ruído estatístico?"

**Resposta didática.** ≥ 30 sementes por célula, IC por **bootstrap**, teste de **permutação**
para o *advantage*, **Wilcoxon pareado** entre mecanismos e correção de **Holm–Bonferroni**,
com tamanho de efeito. O desenho é fatorial e as sementes são compartilhadas entre braços.

### Q31. (Macêdo) "Por que não escala para milhões de usuários?"

**Resposta didática.** É um recorte deliberado de mestrado: o foco é **correção do mecanismo e
validade da avaliação**, não *benchmark* de escala. O custo estrutural de LDP (Ω(√n/ε)) é
reconhecido via surveys; escala entra como trabalho futuro.

### Q32. (qualquer avaliador) "Por que estudar o histórico de termos e não o áudio?"

**Resposta didática.** Porque o risco não termina quando o áudio é descartado. O Sopro não grava
áudio por padrão, mas persiste a sequência de termos — um dado pessoal **persistente,
estruturado e consultável**, que revela interesses por ordem, frequência e coocorrência. É
também o substrato da personalização: para melhorar o assistente, é preciso liberar estatísticas
desse histórico. Logo, há uma tensão real entre utilidade e privacidade, tratável com LDP porque
o domínio é discreto e as consultas são de frequência. O áudio é o começo da exposição; o
histórico é o resíduo que continua exposto.

**Pegadinha.** "Então o problema é só um banco local?" Resposta: não; o banco é a superfície, e
as liberações agregadas repetidas são o vetor de composição. O projeto protege o dado e mede a
inferência, em vez de assumir que "local = privado".

### Q33. (Brayner/Windson) "Explique o VAD do Sopro em 30 segundos."

**Resposta didática.** É VAD por energia: PCM 16 kHz mono em quadros de 30 ms; RMS acima de
0,01 vira fala; pausas de 300 ms fecham o segmento; falas menores que 250 ms são descartadas;
segmentos acima de 10 s são cortados com 400 ms de sobreposição. No streaming não há padding
inicial. O VAD reduz custo e latência do STT e define a unidade de contexto; seu limite é não
distinguir fala de ruído não estacionário.

**Pegadinha.** "Por que não um VAD neural?" Resposta: determinismo e zero dependência; um VAD
neural é trabalho futuro e não altera a contribuição (o objeto é o histórico).

### Q34. (Javam/César) "Se cada envio já tem ruído, por que a privacidade ainda cai?"

**Resposta didática.** Porque o atacante não vê um envio: vê a **sequência**. Se o usuário
randomiza de forma independente a cada época, o servidor observa `y_t = p + r_t`, com
`E[r_t] = 0`, e a média `(1/T)·Σ y_t → p` — o ruído se cancela e o valor real aparece. Além
disso, a composição sequencial soma `ε` a cada liberação. "Adicionar ruído" falha nos dois
eixos: na garantia formal e na privacidade empírica.

**Como o projeto ataca.** **Memoização** (*sticky randomization*): o usuário amostra a
resposta ruidosa uma vez para o item e a reutiliza; as liberações ficam correlacionadas e a
média não remove o ruído. Somam-se **agendamento de orçamento por época**, **decaimento
temporal** e *accounting* (RDP/zCDP). O trade-off é adaptação: memoizar demais engessa o
histórico quando o interesse muda — daí a pesquisa em agendamento + decaimento.

**Pegadinha.** "Então basta mandar a mesma resposta para sempre?" Não: isso protege contra a
média, mas destrói a utilidade longitudinal; o mecanismo precisa equilibrar memorização,
orçamento e atualização.

## Fala de abertura (30 segundos)

> "Meu projeto investiga privacidade em assistentes de voz local-first. O Sopro acumula um
> histórico longitudinal de termos — dado pessoal — e, para personalizar, precisa liberar
> estatísticas. Eu meço o vazamento local versus híbrido e proponho um mecanismo de
> privacidade diferencial local para estimar frequências longitudinais com garantia formal,
> avaliando o trade-off privacidade × utilidade × latência. A base é a linha do LSBD em LDP
> longitudinal, aplicada a um domínio novo."

## Fechamento (30 segundos)

> "A contribuição é um mecanismo adaptado e avaliado, uma medição de vazão com protocolo de
> ataque e um benchmark reproduzível. O escopo é deliberadamente enxuto para caber no
> mestrado e ser defensável. Como trabalho futuro: múltiplos ataques, DP/FL no ASR e
> validação em larga escala."
