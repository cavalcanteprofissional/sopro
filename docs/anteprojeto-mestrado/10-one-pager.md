# One-pager — Arguição MDCC/UFC

**Candidato:** Lucas Cavalcante dos Santos · **Linha:** Privacidade de dados e aprendizagem
de máquina (BD) · **Projeto temático:** Privacidade de dados e aprendizagem de máquina

## Tema

**Vazamento de dados e privacidade diferencial local em assistentes de voz local-first:
medição de exposição e estimação longitudinal privada do histórico de termos.**

## Problema

Assistentes local-first acumulam um **histórico longitudinal de termos** (dado pessoal) e, para
personalizar, liberam **estatísticas agregadas**. Liberações repetidas permitem
**inferência de atributo**; no modo híbrido (Groq *opt-in*), o **áudio** também sai. A
literatura mede vazamento em assistentes centralizados; falta medir arquiteturas local-first
e proteger o histórico longitudinal. A LGPD formal não garante privacidade substancial; o
projeto produz evidência técnica para além do compliance de fachada.

## Por que é difícil (e ótimo para mestrado)

- **Ruído independente não sobrevive à repetição:** se cada época randomiza de novo, a média
  `(1/T)·Σ y_t → p` cancela o ruído e revela o valor real.
- **Composição:** `T` liberações de `ε` somam `T·ε`; a garantia formal também erode.
- **Resposta:** **memoização** (reutilizar a resposta ruidosa do item), agendamento por época,
  decaimento e *accounting* (RDP/zCDP) — com trade-off de adaptação.

## Pergunta

*Quanto um assistente local-first expõe — local vs híbrido — e como estimar estatísticas
longitudinais do histórico de termos com LDP, preservando utilidade e latência?*

## Hipóteses

- **H1 (vazão):** liberações sem proteção permitem inferência (AUC > 0,5) e o híbrido expõe
  mais que o local.
- **H2 (mecanismo):** LDP longitudinal mantém utilidade (erro ≤ 15%; `recall@10` ≥ 0,80 em
  ε = 1) sob garantia formal.
- **H3 (trade-off):** o mecanismo local mantém p95 ≤ 300 ms e é competitivo com a nuvem.
- **H4 (correção):** *accounting* acumulado mantém `ε_total` sob liberações repetidas.

## Método

**Design Science Research** + experimento controlado + modelagem de ameaça (LINDDUN) +
composição DP.

- **Braço L:** Whisper local + histórico; baseline não privado vs LDP-local.
- **Braço H:** Groq *opt-in*; medição descritiva do egresso (vazão).
- **Mecanismo:** randomização local (OUE/OLH; L-OSUE/OLOLOHA) + agregação por época +
  agendamento de orçamento + pós-processamento.
- **Ataque:** attribute inference (um) + métricas de egresso.
- **Métricas:** AUC/advantage; erro relativo, `recall@k`, `NDCG`; latência p50/p95.
- **Estatística:** bootstrap, permutação, Wilcoxon pareado, Holm–Bonferroni, ≥ 30 sementes.

## Contribuições

1. Mecanismo LDP longitudinal aplicado a histórico de termos.
2. Medição de vazamento local vs híbrido com protocolo de ataque.
3. *Benchmark* privacidade × utilidade × latência reproduzível.

## Aderência à banca

Javam Machado (BD/LDP longitudinal) · César Lincoln Mattos (LOGIA/ML + DP) · Windson Viana
(ES/voz) · José Maria Monteiro e Angelo Brayner (BD/LGPD).

## Cronograma (24 meses)

Fundamentação e SOTA (M1–M3) → modelo e mecanismo (M4–M9) → garantia formal (M10–M12) →
medição de vazão (M13–M15) → experimentos (M16–M18) → análise e artigo (M19–M21) → dissertação
e defesa (M22–M24).

## Referências-chave

Marreiras Neto et al. (SBBD 2024) · Duarte Neto (2025) · Arcolezi et al. (PVLDB 2023) ·
Chaves et al. (S&P 2025) · Farias et al. (VLDB J 2023) · Iqbal et al. (IMC 2023) ·
Kennedy et al. (CNS 2019) · Al-Ali et al. (2025) · Dwork & Roth (2014).
