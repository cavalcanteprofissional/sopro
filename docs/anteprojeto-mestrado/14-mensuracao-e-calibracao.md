# Mensuração de dados e calibração do ruído de Laplace

> **Status:** guia metodológico de apoio ao anteprojeto/artigo. Não contém resultados; define
> como produzi-los de forma reproduzível. Complementa `05-metodologia.md`,
> `07-avaliacao-e-validade.md` e `03-fundamentacao-teorica.md`.

## 1. Para que serve este guia

Este documento responde a três perguntas práticas:

1. **O que medir** no histórico longitudinal de termos do Sopro para sustentar as hipóteses
   H1–H4.
2. **Como calibrar** o nível de ruído (escala de Laplace por consulta e protocolos LDP por
   usuário) em função de `ε`, da sensibilidade `Δf` e do número de épocas `T`.
3. **Como transformar** essas medições em um artigo científico e/ou no anteprojeto de
   qualificação, com dados, scripts e critérios de aceite versionados.

Terminologia: neste guia, **curva de sensibilidade** tem dois sentidos, sempre explicitados:

- **Sensibilidade formal** `Δf`: o quanto uma consulta pode mudar quando um único registro
  muda (para contagens, `Δf = 1`).
- **Análise de sensibilidade**: a curva empírica de utilidade/privacidade/latência em função
  de `ε`, `T`, tamanho do domínio e volume de eventos.

## 2. Vocabulário mínimo

| Símbolo | Significado |
|---|---|
| `ε` | Orçamento de privacidade (menor = mais privado). |
| `δ` | Probabilidade de falha da garantia `(ε, δ)`; use `δ ≪ 1/n`. |
| `Δf` | Sensibilidade global da consulta; `1` para contagens de um evento por usuário. |
| `b` | Escala do ruído de Laplace: `b = Δf / ε`. |
| `T` | Número de épocas (janelas) do histórico longitudinal. |
| `ε_época` | Orçamento por época; com alocação uniforme, `ε_época = ε_total / T`. |
| `C` | Contagem verdadeira de um termo (na janela considerada). |
| `d` | Tamanho do domínio (número de termos candidatos). |
| `q` | Probabilidade de ruído em protocolos LDP categóricos (ex.: OUE). |

## 3. O que medir

### 3.1 Unidade de dado

O histórico é uma sequência de eventos por usuário:

```
E_u = ⟨e_1, e_2, …, e_n⟩,   e_i = (termo_i, t_i, contexto_i, tradução_i)
```

Para os experimentos, o **contexto** e a **tradução** podem ser descartados; o que importa é
`(termo, instante)` distribuído em épocas.

### 3.2 Consultas-alvo

| Consulta | Definição | Métrica de utilidade |
|---|---|---|
| `Q1` contagem | Frequência de cada termo na janela | Erro absoluto médio, erro relativo médio |
| `Q2` top-k | Os `k` termos mais frequentes | `recall@k`, `NDCG@k`, Kendall τ |
| `Q3` perfil | Agregação por tópico/trilha do glossário | MAE por tópico |
| `Q4` série temporal | Frequência de um termo por época | RMSE por época |

### 3.3 Baselines

| Baseline | O que é | Para que serve |
|---|---|---|
| `B0` | Sem privacidade (`ε = ∞`) | Limite superior de utilidade (verdade). |
| `B1` | Laplace por consulta (agregador confiável) | Referência “ingênua” e ponte para a calibração de `b`. |
| `B2` | LDP sem agendamento temporal | Mostra o efeito da composição. |
| `B3` | Mecanismo proposto (LDP + agendamento + memoização) | Proposta avaliada. |

## 4. Protocolo de mensuração (passo a passo)

1. **Fixar o modelo de ameaça e o não-escopo** a partir de `05-metodologia.md` §3 e `01`.
2. **Gerar ou selecionar dados**:
   - sintéticos: distribuição Zipf com deriva temporal e atributo-alvo controlado;
   - públicos: transcrições de palestras com licença permissiva, termos extraídos pelo
     `matcher` do Sopro;
   - piloto: logs consentidos e pseudonimizados (se houver aprovação).
3. **Definir as épocas** (ex.: diária ou semanal) e a matriz de volumes: `100`, `1.000`,
   `10.000` eventos.
4. **Materializar a verdade** `B0` para cada consulta e cada célula.
5. **Aplicar cada mecanismo** (`B1`, `B2`, `B3`) com `≥ 30` sementes por célula.
6. **Medir utilidade** contra `B0` (`Q1`–`Q4`).
7. **Executar o ataque de inferência de atributo** sobre as liberações e reportar AUC,
   *advantage* e acurácia balanceada, com IC 95% por bootstrap.
8. **Medir eficiência**: latência p50/p95 (fim a fim, isolada do STT e em escala), memória e
   CPU.
9. **Auditar o orçamento**: verificar `ε_total` acumulado (composição sequencial, RDP ou zCDP).
10. **Exportar resultados** em CSV/JSON com seed, configuração e versão do código; gerar as
    curvas e tabelas do artigo a partir desses arquivos (nunca de números copiados à mão).

## 5. Calibração formal do ruído de Laplace

### 5.1 Mecanismo e sensibilidade

Para uma consulta `f` de contagem, a sensibilidade global é `Δf = 1`. O mecanismo de Laplace
libera:

```
M(D) = f(D) + Lap(b),   com   b = Δf / ε
```

Quanto menor `ε`, maior `b` e mais ruído; a garantia é `ε`-DP (para `δ = 0`).

| `ε` | `b = Δf/ε` (Δf = 1) | Leitura |
|---|---|---|
| 0,1 | 10,0 | ruído muito alto |
| 0,5 | 2,0 | ruído alto |
| 1 | 1,0 | referência |
| 2 | 0,5 | ruído moderado |
| 4 | 0,25 | ruído baixo |

### 5.2 Regra de bolso para a curva utilidade × ε

Para Laplace, `P(|ruído| > t) = e^(−t/b)`. Com 95% de confiança, `t ≈ 3b`. O erro relativo
aproximado é:

```
erro_rel ≈ 3·b / C = 3·Δf / (ε·C)
```

Para exigir `erro_rel ≤ 15%` em uma contagem `C`:

```
ε ≥ 20·Δf / C
```

Consequências práticas:

- `C = 1.000` → `ε ≥ 0,02`;
- `C = 100` → `ε ≥ 0,20`;
- `C = 10` → `ε ≥ 2,00`;
- `C = 3` → `ε ≥ 6,67` (inviável na grade usual).

Ou seja, **termos raros exigem `ε` alto ou pós-processamento/agrupamento**; isso precisa
aparecer na discussão de resultados, não ser escondido por médias globais.

### 5.3 Composição por época (o ponto crítico)

Com alocação uniforme, `ε_época = ε_total / T` e, portanto, `b_época = T·Δf / ε_total`. O
erro cresce com `T`. Para uma contagem por época `C_época`, a mesma regra de bolso fica:

```
ε_total ≥ 20·T·Δf / C_época
```

Exemplo: `T = 30`, `C_época = 3`, `Δf = 1` → `ε_total ≥ 200`. Isso mostra por que a
composição ingênua é inviável em dados longitudinais e por que o projeto investiga
**memoização (sticky randomization)**, **agendamento de orçamento** e **decaimento** (ver
`03-fundamentacao-teorica.md` §4.1).

> Essas fórmulas são heurísticas de planejamento, não teoremas de utilidade. A curva final
> deve vir da simulação com as consultas reais (`Q1`–`Q4`) e do ataque empírico.

### 5.4 Procedimento de calibração

1. Fixe `Δf = 1` e a grade `ε ∈ {0,1; 0,5; 1; 2; 4}`.
2. Para cada `ε`, calcule `b = Δf/ε` (Laplace) e registre a escala usada.
3. Rode o mecanismo com `≥ 30` sementes por célula (volume × consulta × mecanismo).
4. Para cada semente, calcule utilidade (`Q1`–`Q4`) e privacidade empírica (AUC do ataque).
5. Agregue com média e IC 95% bootstrap; teste `advantage > 0` por permutação.
6. Plote a **curva de sensibilidade** com `ε` no eixo x (escala log) e, no eixo y:
   - erro relativo médio;
   - `recall@10` e `NDCG@10`;
   - AUC/*advantage*;
   - latência p95.
7. Escolha o `ε` de operação como o menor valor que satisfaz os critérios de H2/H3
   (`erro_rel ≤ 15%`, `recall@10 ≥ 0,80`, p95 ≤ 300 ms), mantendo o orçamento auditável.
8. Documente a escolha e a margem de segurança; não ajuste `ε` depois de ver o resultado do
   ataque sem registrar a decisão (evita *p-hacking*).

## 6. De Laplace para LDP (quando o agregador não é confiável)

No modo LDP, cada usuário randomiza localmente; não se adiciona Laplace a uma contagem
central. Os protocolos usuais são RR/OUE/OLH. Para OUE, a “curva de ruído” é parametrizada por
`ε` na probabilidade de ruído:

```
p = 1/2,          q = 1 / (e^ε + 1)
freq_estimada = (contagem_de_1s − n·q) / (p − q)
```

| `ε` | `q` (OUE) | Leitura |
|---|---|---|
| 0,1 | 0,475 | quase aleatório |
| 0,5 | 0,378 | muito ruído |
| 1 | 0,269 | referência |
| 2 | 0,119 | ruído moderado |
| 4 | 0,018 | ruído baixo |

A calibração é a mesma: varrer `ε`, medir utilidade e ataque, e escolher o ponto de operação.
A diferença é que a garantia é local e o estimador precisa de *debias* e pós-processamento
(`Norm Sub`, `PowerNS`). O `B1` (Laplace) permanece útil como **linha de referência** e para
conectar a intuição de `b = Δf/ε` à implementação LDP.

## 7. Métricas e critérios de decisão

| Dimensão | Métrica | Critério (pré-registrado) |
|---|---|---|
| Utilidade | Erro relativo médio (`Q1`) | ≤ 15% em `ε = 1` |
| Utilidade | `recall@10` (`Q2`) | ≥ 0,80 em `ε = 1` |
| Utilidade | MAE por tópico (`Q3`) | reportar e comparar com `B0` |
| Utilidade | RMSE por época (`Q4`) | reportar e comparar com `B0` |
| Privacidade | AUC / *advantage* | AUC > 0,5 (IC exclui 0,5) no `B0`; queda com o mecanismo |
| Privacidade | Orçamento auditado | `ε_total` ≤ limite declarado |
| Eficiência | Latência p95 | ≤ 300 ms no desktop-alvo |
| Eficiência | Razão utilidade/latência | não pior que a híbrida além da margem |

## 8. Como construir o artigo e/ou o anteprojeto

### 8.1 Estrutura mínima do artigo (8–10 páginas)

1. **Título, resumo e abstract.**
2. **Introdução**: problema, lacuna, pergunta, contribuições (3 itens).
3. **Trabalhos relacionados**: LSBD/UFC, LDP longitudinal, ataques a assistentes de voz.
4. **Fundamentação**: DP/LDP, sensibilidade, composição, memoização.
5. **Modelo de ameaça e consultas-alvo**.
6. **Mecanismo**: randomização, agendamento por época, pós-processamento, *accounting*.
7. **Metodologia experimental**: dados, baselines, grade, seeds, métricas, estatística.
8. **Resultados**: curvas `ε × utilidade`, ataque, latência; *ablation*.
9. **Ameaças à validade e limitações**.
10. **Conclusão e trabalhos futuros**.
11. **Disponibilidade de artefatos** (scripts, seeds, configurações, dados sintéticos).

### 8.2 Ordem de escrita recomendada

1. Fixe figuras e tabelas a partir dos CSVs de resultado.
2. Escreva método e desenho experimental (o que você controla).
3. Escreva resultados em torno das figuras (sem adjetivos; só evidência).
4. Escreva introdução e conclusão por último, alinhando às contribuições.
5. Faça uma revisão de *threats to validity* antes de submeter.

### 8.3 Veículos e formato

- **SBBD** (BD/LSBD): aderência direta ao núcleo de LDP longitudinal.
- **SBSeg** (segurança/privacidade): ataque e medição de vazamento.
- **BRACIS** (IA/ML): componente de aprendizado e avaliação.
- **JIDM** e periódicos de computação para a versão estendida.

Verifique o *call for papers* do ano, o limite de páginas e o formato (SBC). Para o
anteprojeto, siga o modelo do programa (MDCC/UFC) e o roteiro de arguição do edital.

### 8.4 Checklist de submissão

- [ ] Pergunta e hipóteses falsificáveis, com critérios pré-registrados.
- [ ] Modelo de ameaça explícito e não-escopo declarado.
- [ ] Baselines reproduzíveis (`B0`–`B3`) e seeds fixas.
- [ ] Métricas de privacidade **e** utilidade **e** latência.
- [ ] Estatística com IC, teste e correção de múltiplas comparações.
- [ ] *Ablation* dos componentes (sem decaimento, sem pós-processamento, orçamento uniforme).
- [ ] Limitações honestas (dados sintéticos, um ataque, sem escala massiva).
- [ ] Artefato disponível (scripts + dados sintéticos + configurações).
- [ ] Ética/LGPD: nenhum áudio sensível real; dados públicos conforme licença.

## 9. Implementação no Sopro (proposta)

O mecanismo deve entrar atrás de uma interface, sem alterar o comportamento padrão do produto:

- `src/sopro/core/privacy/mechanism.py`: protocolo `PrivacyMechanism` + `LaplaceMechanism` e
  `OUEMechanism`;
- `src/sopro/core/privacy/budget.py`: `BudgetAccountant` (sequencial/RDP) e
  `EpochScheduler`;
- `src/sopro/core/privacy/estimator.py`: estimador com *debias* e pós-processamento;
- `scripts/experiments/`: gerador sintético, grade experimental, métricas e ataque;
- flag de configuração desligada por padrão; áudio continua **nunca** sendo gravado ou
  enviado no modo local.

Saídas esperadas dos experimentos: `results/<data>/<config>/metrics.csv`,
`results/.../budget.json` e figuras geradas por script, todas versionáveis (ou publicadas como
artefato).

## 10. Reprodutibilidade e ética

- Versione seeds, configurações, versão do código e versões de dependências.
- Congele os critérios de decisão **antes** de rodar a grade final.
- Não use áudio sensível real; dados públicos conforme licença; piloto com consentimento e
  pseudonimização.
- DP é salvaguarda complementar; não substitui base legal, consentimento ou avaliação de
  impacto (LGPD).

## 11. Próximos passos

1. Implementar o gerador sintético e o runner da grade (mesmo sem o mecanismo completo).
2. Reproduzir `B0` e `B1` e validar a regra de bolso de §5.2 com simulação.
3. Implementar `OUEMechanism` + estimador e comparar com `B1`.
4. Adicionar memoização/agendamento (`B3`) e rodar a *ablation*.
5. Produzir as curvas e escrever a seção de resultados do artigo/anteprojeto.
