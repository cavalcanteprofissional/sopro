# Avaliação e validade

## 1. Plano de avaliação

A avaliação responde às três dimensões da RQ: **privacidade**, **utilidade** e
**eficiência**. Cada experimento é executado com sementes fixas e configurações
versionadas.

### 1.1 Privacidade

| Medida | Procedimento | Saída |
|---|---|---|
| Garantia formal | Prova/composição `(ε, δ)`; *accounting* sequencial/RDP | Tabela de orçamento |
| Attribute inference | Treinar adversário sobre liberações; medir AUC | AUC, advantage, IC 95% |
| Membership inference (opcional) | Adversário binário; medir AUC | AUC, advantage |
| Egresso | Instrumentar envio no modo híbrido; contar bytes/categorias | Relatório de vazão |

**Protocolo do ataque (attribute inference).**
1. Definir atributo-alvo (ex.: área de atuação, nível de proficiência).
2. Gerar usuários sintéticos com atributo conhecido.
3. Liberar estatísticas (com/sem mecanismo).
4. Treinar classificador adversário (treino/teste separados).
5. Reportar AUC e *advantage* com IC bootstrap.

### 1.2 Utilidade

| Consulta | Métrica | Baseline |
|---|---|---|
| `Q1` contagens | Erro relativo médio | `B0` (verdade) |
| `Q2` top-k | `recall@k`, `NDCG@k`, Kendall τ | `B0` |
| `Q3` perfil | MAE por tópico | `B0` |
| `Q4` série temporal | RMSE por época | `B0` |

### 1.3 Eficiência

- Latência p50/p95 por consulta e por época.
- Memória de pico e CPU.
- Custo por liberação (tempo de randomização + agregação).

## 2. Grade experimental

- **Braços:** L (local) e H (híbrido, medição descritiva).
- **Mecanismos:** `B0`, `B1`, `B2`, `B3`.
- **ε:** 0,1; 0,5; 1; 2; 4.
- **Volumes:** 100; 1.000; 10.000 eventos.
- **Sementes:** ≥ 30 por célula.
- **Ablation:** sem decaimento, sem pós-processamento, orçamento uniforme vs adaptativo.

## 3. Análise estatística

- **IC 95%** por bootstrap (1.000+ reamostragens).
- **Permutação** para testar `advantage > 0`.
- **Wilcoxon pareado** para comparar mecanismos.
- **Tamanho de efeito** e correção de **Holm–Bonferroni**.
- **Poder:** justificar número de sementes para detectar diferença mínima relevante.

## 4. Critérios de sucesso

| Dimensão | Critério |
|---|---|
| H1 | AUC > 0,5 (IC exclui 0,5) no `B0`; híbrido expõe mais que local |
| H2 | Erro relativo ≤ 15% e `recall@10` ≥ 0,80 em ε = 1 |
| H3 | p95 ≤ 300 ms; razão utilidade/latência competitiva |
| H4 | Orçamento acumulado ≤ `ε_total` |

## 5. Ameaças à validade

### 5.1 Constructo

- **Risco:** métricas não capturarem a noção de privacidade relevante.
- **Mitigação:** triangulação (garantia formal + ataque + métricas de utilidade); validar
  com especialistas.

### 5.2 Interna

- **Risco:** viés de implementação, hardware ou ordem de execução.
- **Mitigação:** sementes fixas, mesmo hardware, randomização de ordem, *ablation*.

### 5.3 Externa

- **Risco:** dados sintéticos não representarem uso real.
- **Mitigação:** múltiplos *datasets* (sintético + públicos + piloto) e cenários.

### 5.4 Conclusão

- **Risco:** falso positivo por múltiplas comparações.
- **Mitigação:** correção estatística, tamanho de efeito, pré-registro de critérios.

### 5.5 Reprodutibilidade

- **Risco:** resultados não replicáveis.
- **Mitigação:** repositório com *scripts*, configurações, *seeds*, versões de dependências
  e dados sintéticos.

## 6. Limitações

- O ataque é uma aproximação do adversário real; resultados são um limite inferior do risco.
- A medição de vazão no modo híbrido é descritiva, não uma auditoria completa do provedor.
- A generalização para outros idiomas/domínios exige validação futura.

## 7. Ética e LGPD

- Nenhum áudio sensível real nos ataques.
- Dados públicos conforme licença; dados próprios anonimizados e consentidos.
- DP como salvaguarda complementar; não substitui base legal.
- Submissão ao CEP se houver coleta com seres humanos.
