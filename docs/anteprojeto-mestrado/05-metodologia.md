# Metodologia

## 1. Desenho de pesquisa

O projeto adota uma abordagem **multimétodo**, com o **Design Science Research (DSR)** como
arcabouço condutor e o **experimento controlado** como método de avaliação.

| Método | Papel | Referência |
|---|---|---|
| Design Science Research | Conduzir o ciclo problema → artefato → avaliação | Hevner et al. (2004); Peffers et al. (2007) |
| Experimento controlado | Comparar braços sob condições controladas | Wohlin et al. (2012) |
| Modelagem de ameaça de privacidade | Definir adversários e superfícies | LINDDUN (Deng et al., 2011) |
| Análise formal | Provar/compor a garantia DP | Dwork & Roth (2014) |
| Mapeamento sistemático | Fundamentar o estado da arte | Kitchenham & Charters (2007) |
| Estudo de caso (opcional) | Validar viabilidade no Sopro | Yin (2018) |

## 2. DSR aplicado ao projeto

| Etapa DSR | Atividade no projeto | Entregável |
|---|---|---|
| 1. Identificação do problema | Caracterizar o vazamento do histórico longitudinal e do modo híbrido | Modelo de ameaça + `01`/`02` |
| 2. Objetivos da solução | Definir consultas-alvo, metas de utilidade e latência | Requisitos + hipóteses |
| 3. Design e desenvolvimento | Adaptar LDP longitudinal + agendamento por época; implementar no Sopro | Mecanismo + protótipo |
| 4. Demonstração | Executar cenários sintéticos e com transcrições públicas | *Notebooks* + *scripts* |
| 5. Avaliação | Comparar braços em privacidade, utilidade e eficiência | Resultados + análise estatística |
| 6. Comunicação | Documentar, publicar e defender | Anteprojeto, artigo, dissertação |

## 3. Modelo formal

### 3.1 Dados

Cada usuário `u` produz um fluxo de eventos:

```
E_u = ⟨e_1, e_2, …, e_n⟩,  e_i = (termo_i, t_i, contexto_i, tradução_i)
```

O histórico é agregado em **janelas/épocas** `W_1, W_2, …` (ex.: diária ou semanal).

### 3.2 Consultas-alvo

- `Q1`: contagem de cada termo em uma janela.
- `Q2`: top-k termos por janela.
- `Q3`: perfil por tópico (agregação por categoria do glossário).
- `Q4`: série temporal de um termo (frequência por época).

### 3.3 Modelo de ameaça (LINDDUN)

| Adversário | Capacidade | Objetivo |
|---|---|---|
| `A1` — provedor de nuvem honesto-mas-curioso | Vê áudio/transcrição no modo Groq | Inferir conteúdo/atributos |
| `A2` — adversário local | Acesso ao SQLite ou a liberações agregadas | Inferir registros/atributos |
| `A3` — adversário de saída | Recebe liberações repetidas ao longo do tempo | Explorar composição |
| `A4` — terceiro no áudio | Fala capturada no ambiente | Exposição involuntária |

Premissas: o adversário conhece o mecanismo e o conjunto de consultas, mas não a
aleatoriedade; não há colusão entre usuários; o agregador no modo LDP é **não confiável**.

## 4. Mecanismo proposto

### 4.1 Visão geral

1. **Randomização local** de cada evento/termo via protocolo de oráculo de frequência
   (OUE/OLH, ou L-OSUE/OLOLOHA para longitudinal).
2. **Agregação por época** com estimação e pós-processamento de consistência.
3. **Agendamento de orçamento**: `ε_total` distribuído entre épocas (uniforme ou adaptativo),
   com *accounting* de composição.
4. **Liberação** apenas de estatísticas agregadas; o histórico bruto nunca sai no modo local.

### 4.2 Decisões de projeto (a validar)

- **Protocolo:** comparar OUE (simples, domínio grande) com L-OSUE/OLOLOHA (longitudinal).
- **Pós-processamento:** `Norm Sub` e `PowerNS` para consistência.
- **Orçamento:** uniforme por época vs. adaptativo (inspirado em ALOQ).
- **Decaimento:** peso temporal opcional para dar mais relevância ao presente.

### 4.3 Baselines

| Baseline | Descrição | Papel |
|---|---|---|
| `B0` | Sem privacidade (ε = ∞) | Limite superior de utilidade |
| `B1` | Laplace por consulta | Comparação ingênua (composição) |
| `B2` | LDP sem agendamento temporal | Mostrar o efeito da composição |
| `B3` | Mecanismo proposto | Proposta |

## 5. Desenho experimental

### 5.1 Braços

- **Braço L (local):** Whisper local, histórico SQLite; mede-se o vazamento por acesso
  local/liberações e o efeito do mecanismo LDP.
- **Braço H (híbrido):** Groq *opt-in*; mede-se o **egresso** (o que sai) e a exposição
  adicional. É uma **medição descritiva**, não uma campanha completa de ataque à nuvem.

**Instrumentação de egresso (braço H):** registrar, por requisição, bytes de
áudio/transcrição/termos e frequência de envio, separando o que é opcional (`opt-in`) do que
ocorre no modo local (idealmente zero áudio).

> O recorte evita transformar o projeto em duas teses: o braço H caracteriza a vazão; o
> braço L sustenta o mecanismo.

### 5.2 Fatores e níveis

| Fator | Níveis |
|---|---|
| Arquitetura | L (local), H (híbrido) |
| Mecanismo | `B0`, `B1`, `B2`, `B3` |
| `ε` | 0,1; 0,5; 1; 2; 4 |
| Carga de consulta | `Q1`–`Q4` |
| Volume de eventos | 100; 1.000; 10.000 |
| Sementes | ≥ 30 por célula |

### 5.3 Protocolo

1. Gerar/carregar fluxo de eventos por usuário sintético.
2. Aplicar o mecanismo e liberar estatísticas.
3. Medir utilidade contra `B0` (verdade).
4. Executar o **ataque de inferência** sobre as liberações (e sobre o modelo/representação,
   quando aplicável).
5. Medir latência/memória/CPU.
6. Repetir por semente e agregar.

### 5.4 Operacionalização da latência

A latência entra como **terceira dimensão** do tripé e é medida em três recortes:

1. **Fim a fim (produto):** do fim da fala ao pop-up, com o Sopro completo; compara modo local
   vs híbrido.
2. **Isolada (mecanismo):** custo de randomização + agregação + pós-processamento por época,
   **descontando** o custo do STT, para não confundir o efeito do LDP com o do Whisper.
3. **Escala:** como p95 cresce com o volume de eventos e o número de termos (domínio), que é
   onde protocolos de oráculo de frequência (OUE/OLH) sentem o custo.

Reporta-se p50/p95 e a **razão utilidade/latência** (ganho de `recall@k` por ms adicional), que
é o que permite dizer se vale pagar o custo do mecanismo.

## 6. Dados

- **Sintéticos:** gerador calibrado com distribuições de termos (Zipf) e deriva temporal;
  permite controlar atributos e medir ataques com verdade conhecida.
- **Públicos:** transcrições de palestras técnicas (ex.: OpenCourseWare e *talks* com
  licença permissiva), das quais se extraem termos via o *matcher* do Sopro.
- **Próprios (piloto):** logs de uso do candidato, consentidos e pseudonimizados.

**Ética:** nenhum áudio sensível real é usado nos ataques; dados públicos são tratados
conforme licença; dados próprios são anonimizados.

## 7. Métricas e procedimentos

### Privacidade

- Garantia formal `(ε, δ)` e orçamento acumulado (via *accounting*).
- **Ataque de inferência de atributo:** AUC, *advantage* = 2·AUC − 1, acurácia balanceada.
- **MIA (se adotado):** AUC e *advantage*.
- **Egresso:** bytes e categorias por modo (local vs híbrido).

### Utilidade

- Erro relativo médio (contagens).
- `recall@k`, `NDCG@k`, Kendall τ (top-k).
- MAE por tópico (perfil).

### Eficiência

- Latência p50/p95 (ms) nos três recortes de §5.4; memória (MB); CPU (%).
- *Overhead* do mecanismo vs `B0` (mesmo hardware, mesmas sementes).
- Razão utilidade/latência (ganho de `recall@k` por ms adicional).

## 8. Análise estatística

- **Bootstrap** (≥ 1.000 reamostragens) para IC 95%.
- **Teste de permutação** para `advantage` vs. 0,5.
- **Wilcoxon pareado** entre mecanismos/braços (mesmas sementes).
- **Tamanho de efeito** (Cliff's δ ou Cohen's d) e correção de **Holm–Bonferroni**.
- **Poder estatístico:** justificar ≥ 30 sementes por célula.

## 9. Ameaças à validade (Wohlin)

| Tipo | Risco | Mitigação |
|---|---|---|
| Constructo | Métricas não representam privacidade/utilidade | Triangulação (formal + ataque + métricas de utilidade) |
| Interna | Viés de implementação/hardware | Sementes fixas, mesmo hardware, *ablation* |
| Instrumentação | VAD por energia e STT introduzem erro de segmentação/transcrição | Mesma configuração entre braços; validação manual de amostra; análise de sensibilidade ao limiar |
| Externa | Generalização de dados sintéticos | Múltiplos *datasets* e cenários |
| Conclusão | Falso positivo | Testes + correção + tamanho de efeito |
| Reprodutibilidade | Resultados não replicáveis | *Scripts*, configurações e *seeds* versionados |

## 10. Ética e LGPD

- Minimização e *local-first* por padrão.
- Consentimento para dados do piloto; anonimização.
- DP como salvaguarda **complementar**, não substituta de base legal.
- Se houver seres humanos no piloto, submeter ao CEP.

## 11. Critérios de falsificação (resumo)

| Hipótese | Sucesso | Falsificação |
|---|---|---|
| H1 | AUC > 0,5 (IC exclui 0,5) no `B0`; híbrido > local | AUC ≈ 0,5 ou híbrido ≤ local |
| H2 | Erro rel. ≤ 15%; `recall@10` ≥ 0,80 em ε=1 | Garantia violada ou utilidade abaixo |
| H3 | p95 ≤ 300 ms; razão utilidade/latência competitiva | p95 > 300 ms ou pior além da margem |
| H4 | Orçamento acumulado ≤ ε_total | Orçamento excedido |
