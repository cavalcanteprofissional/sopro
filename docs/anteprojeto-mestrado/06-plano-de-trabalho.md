# Plano de trabalho (24 meses)

## 1. Visão geral

O cronograma assume dedicação de mestrado em 24 meses, com marcos semestrais e entregáveis
verificáveis. As atividades foram desenhadas para caber no recorte enxuto (LDP longitudinal
como núcleo + medição de vazão).

## 2. Cronograma

| Período | Atividades | Entregáveis | Marco |
|---|---|---|---|
| **M1–M3** | Fundamentação (DP/LDP/composição), mapeamento sistemático, modelo de ameaça | `03`, `04`, modelo de ameaça | Qualificação do problema |
| **M4–M6** | Modelo formal (eventos, consultas), escolha de protocolos, gerador sintético | Especificação do mecanismo + gerador | Proposta aprovada |
| **M7–M9** | Implementação do mecanismo no Sopro (interface `PrivacyProvider`) | Protótipo v1 + testes | Mecanismo funcional |
| **M10–M12** | Prova/composição, *accounting*, ajuste de pós-processamento | Relatório de garantia + `ablation` | Garantia formal |
| **M13–M15** | Medição de vazão (braço H), protocolo de ataque, coleta de transcrições | Relatório de medição | Ataque reprodutível |
| **M16–M18** | Experimentos principais (ε, workloads, volumes, sementes) | *Dataset* de resultados | Resultados completos |
| **M19–M21** | Análise estatística, validade, *ablation*, redação de artigo | Artigo submetido (SBBD/SBSeg/BRACIS) | Submissão |
| **M22–M24** | Escrita da dissertação, revisão, defesa | Dissertação + defesa | Defesa |

## 3. Marcos e critérios de progresso

- **M3:** modelo de ameaça e lacuna documentados; RQ e hipóteses congeladas.
- **M6:** especificação do mecanismo e gerador sintético validados por *pair review*.
- **M9:** protótipo roda ponta a ponta no Sopro com testes automatizados.
- **M12:** garantia formal demonstrada; orçamento auditável.
- **M15:** medição de vazão concluída com protocolo reproduzível.
- **M18:** grade experimental completa (≥ 30 sementes/célula).
- **M21:** artigo submetido.
- **M24:** dissertação defendida.

## 4. Entregáveis

1. Mecanismo de LDP longitudinal implementado e documentado.
2. *Benchmark* privacidade × utilidade × latência.
3. Protocolo de ataque e *scripts* reproduzíveis.
4. Artigo científico.
5. Dissertação.

## 5. Riscos e mitigação

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| Utilidade cair muito em ε baixo | Média | Alto | Pós-processamento, agendamento adaptativo, ajuste de protocolo |
| Ataque não convergir | Média | Médio | Usar ataque consolidado (attribute inference), calibrar em sintético |
| Dados públicos insuficientes | Média | Médio | Gerador sintético como espinha dorsal |
| Latência acima da meta | Baixa | Médio | Otimização, *caching*, processamento assíncrono |
| Escopo crescer | Alta | Alto | Congelar não-escopo; revisão mensal |

## 6. Publicações-alvo

- **SBBD** (Simpósio Brasileiro de Bancos de Dados) — aderência direta a BD/LSBD.
- **SBSeg** (Simpósio Brasileiro de Segurança) — privacidade e ataques.
- **BRACIS** (Inteligência Artificial) — ML e privacidade.
- Periódicos: *Journal of Information and Data Management* (JIDM), *Computing*.

## 7. Alinhamento com o edital

O cronograma cobre os tipos de pergunta da arguição:

- **Tipo 1 (fundamentos):** M1–M3 e M10–M12.
- **Tipo 2 (estado da arte):** M1–M3 (`04`).
- **Tipo 3 (currículo/pesquisa):** M7–M18 (implementação e experimentos).
