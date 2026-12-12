# Prompt — pitch visual em HTML (para outra IA)

Use o texto abaixo como prompt para uma IA com capacidade de gerar arquivos. O objetivo é
produzir uma apresentação **autocontida em um único HTML**, aberta direto no navegador, sem
build, sem CDN e sem dependências externas.

---

## Papel

Você é designer de apresentações e desenvolvedor front-end sênior. Crie uma apresentação
visual, elegante e tecnicamente sóbria para a arguição de mestrado de Lucas Cavalcante dos
Santos (MDCC/UFC). O tom é acadêmico, confiante e honesto: demonstra domínio do artefato,
explica por que o problema é difícil e delimita o escopo com clareza.

## Entregável

- **Um único arquivo** `pitch-lucas.html` com HTML, CSS, JavaScript e SVG embutidos.
- Abre com duplo clique no navegador; funciona offline.
- Formato 16:9, pensado para tela cheia e para impressão/PDF.
- Navegação por teclado: `←`/`→`, `PageUp`/`PageDown`, `Espaço`, `Home`/`End`.
- Barra de progresso, contador de slides e indicador discreto de atalhos.
- Sem emojis. Sem bibliotecas externas. Sem fontes externas.
- Se tiver acesso ao sistema de arquivos, salve em
  `D:\BACK UP\TECNOLOGIA\REPOSITORIOS\sopro\docs\anteprojeto-mestrado\pitch-lucas.html`;
  caso contrário, entregue o HTML completo em um único bloco.

## Fatos do projeto (não invente números)

- Candidato: Lucas Cavalcante dos Santos. Programa: MDCC/UFC, Turma 2027.1.
- Linha: Privacidade de dados e aprendizagem de máquina (sub-linha Banco de Dados).
- Orientador pretendido: Prof. Dr. Javam de Castro Machado (LSBD).
- Artefato: Sopro, assistente local-first de tradução de termos técnicos.
- Título: "Vazamento de dados e privacidade diferencial local em assistentes de voz
  local-first: medição de exposição e estimação longitudinal privada do histórico de termos."
- Pergunta: quanto um assistente local-first expõe (local vs híbrido) e como estimar
  estatísticas longitudinais do histórico de termos com LDP, preservando utilidade e latência.
- Hipóteses:
  - H1 (vazão): liberações sem proteção permitem inferência (AUC > 0,5) e o híbrido expõe
    mais que o local.
  - H2 (mecanismo): LDP longitudinal mantém erro relativo ≤ 15% e `recall@10` ≥ 0,80 em ε = 1.
  - H3 (trade-off): o mecanismo local mantém p95 ≤ 300 ms e é competitivo com a nuvem.
  - H4 (correção): *accounting* acumulado mantém `ε_total` sob liberações repetidas.
- Método: Design Science Research + experimento controlado + LINDDUN + composição DP.
  Braço L (Whisper local + histórico; baseline não privado vs LDP-local) e braço H (Groq
  opt-in; medição descritiva do egresso). Baselines B0 (ε = ∞), B1 (Laplace por consulta),
  B2 (LDP sem agendamento), B3 (proposto). ε ∈ {0,1; 0,5; 1; 2; 4}; ≥ 30 sementes;
  bootstrap, permutação, Wilcoxon pareado, Holm–Bonferroni.
- Ataque: attribute inference (um), com AUC, *advantage* = 2·AUC − 1 e acurácia balanceada.
- Métricas: AUC/advantage; erro relativo, `recall@k`, `NDCG`; latência p50/p95.
- Cronograma 24 meses: fundamentação/SOTA (M1–M3) → modelo e mecanismo (M4–M9) → garantia
  formal (M10–M12) → medição de vazão (M13–M15) → experimentos (M16–M18) → análise e artigo
  (M19–M21) → dissertação e defesa (M22–M24).
- Banca próxima do tema: Javam Machado (BD/LDP longitudinal), César Lincoln Mattos (ML + DP),
  Windson Viana (ES/voz), José Maria Monteiro e Angelo Brayner (BD/LGPD).
- Referências-chave: Marreiras Neto et al. (SBBD 2024); Duarte Neto (2025); Arcolezi et al.
  (PVLDB 2023); Chaves et al. (S&P 2025); Farias et al. (VLDB J 2023); Iqbal et al. (IMC
  2023); Kennedy et al. (CNS 2019); Dwork & Roth (2014).

### Parâmetros reais do Sopro (use em um slide técnico)

- Captura: PCM 16 kHz, mono, 16 bits little-endian; quadros de 30 ms (10–100 configurável).
- VAD: energia RMS, limiar fixo 0,01; fala mínima 250 ms; silêncio de 300 ms fecha o
  segmento; máximo 10 s; sobreposição de 400 ms; padding de 100 ms apenas no modo offline.
- Hotword "sopro": VAD próprio, limiar 0,02 − 0,015·sensibilidade; debounce 1,5 s; mute 2 s.
- STT local: faster-whisper, CPU int8, beam 1, temperature 0; dica de vocabulário ~220 tokens;
  descarta transcrição com confiança < 0,25.
- STT Groq (opt-in): acumula 10 s (máx. 30 s) por fonte antes de enviar; fallback local em
  erro/429.
- Matcher: n-gramas 1–4, maior primeiro; siglas soletradas; cooldown de 30 s no app; orçamento
  de 6 pop-ups/min; fuzzy opt-in 0,85 e mínimo 5 caracteres.
- Resolvedor: cascata single_sense → track → domain_tag → vector → llm; limiar 0,30 no app.
- Persistência: SQLite WAL; histórico gravado antes do pop-up; transcrição completa não é
  salva; `context_snippet` opcional e desligado por padrão.
- Egresso: áudio apenas no modo Groq opt-in; LLM Groq para desambiguação/termos novos; no modo
  local o áudio não sai, mas o histórico permanece.

## Narrativa obrigatória (10 slides)

### 1. Capa

- Título do projeto.
- Nome, linha, programa, orientador pretendido, data da arguição.
- Subtítulo curto: "Privacidade não termina quando o áudio é descartado."
- Elemento visual: uma onda de áudio que se transforma em uma grade de pontos/termos
  (SVG simples), sugerindo "áudio efêmero → histórico persistente".

### 2. O artefato: o que o Sopro faz

- Headline: "Eu conheço o sistema por dentro."
- Diagrama horizontal: Captura → VAD → STT → Normalização → Matcher → Resolvedor → Pop-up →
  SQLite.
- Três etiquetas de destaque: "PCM 16 kHz / quadros de 30 ms", "VAD por energia (limiar
  0,01)", "local por padrão; Groq opt-in".
- Rodapé: "O Sopro não é a contribuição; é o instrumento que dá realismo à pesquisa."

### 3. O problema: o resíduo que continua exposto

- Headline: "O áudio é o começo da exposição, não o fim."
- Três cards: (a) histórico persistente em SQLite; (b) personalização exige liberar
  estatísticas; (c) no híbrido, o áudio também sai.
- Frase de impacto: "Local-first desloca o risco; não o elimina."
- Visual: um retângulo "áudio" que se apaga e um bloco "histórico" que permanece aceso.

### 4. Por que é difícil (e ótimo para mestrado)

- Headline: "Ruído independente não sobrevive à repetição."
- Fórmula visual: `y_t = p + r_t` e `(1/T)·Σ y_t → p`.
- Gráfico SVG: três linhas ruidosas convergindo para uma linha tracejada "verdade" conforme T
  cresce; ao lado, uma barra de orçamento `ε` enchendo com `T·ε`.
- Dois cards: "Composição corrói a garantia formal" e "Média corrói a privacidade empírica".
- Card de resposta: "Memoização (sticky randomization) + agendamento por época + decaimento +
  accounting (RDP/zCDP)".
- Fecho: "É por isso que o problema é de pesquisa, não de biblioteca."

### 5. Motivação ético-científica

- Headline: "Compliance formal não é privacidade substancial."
- Texto: "Práticas formalmente legais podem ser eticamente questionáveis quando finalidade e
  minimização viram cláusula de contrato, não restrição de arquitetura."
- Contraste em duas colunas: "Produto orientado a coleta" vs "Pesquisa com método, orientação,
  banca e reprodutibilidade".
- Frase: "O mestrado produz evidência auditável sobre como proteger o dado na arquitetura."
- Guardrail: não acusar empresas de ilegalidade; não usar linguagem panfletária.

### 6. Contribuição e hipóteses

- Headline: "Medir, proteger e comparar — no mesmo artefato."
- Três contribuições: (1) mecanismo LDP longitudinal aplicado ao histórico de termos;
  (2) medição de vazamento local vs híbrido com protocolo de ataque; (3) benchmark
  privacidade × utilidade × latência reproduzível.
- Quatro chips: H1 vazão, H2 mecanismo, H3 trade-off, H4 composição.
- Nota: "Adaptação e avaliação em domínio novo, não invenção de protocolo."

### 7. Método e avaliação

- Headline: "Um desenho experimental defensável."
- Diagrama de dois braços: L (local) e H (Groq opt-in), com baselines B0–B3.
- Métricas em três colunas: privacidade (AUC/advantage), utilidade (erro relativo,
  recall@k, NDCG), eficiência (p50/p95).
- Estatística: ≥ 30 sementes, bootstrap, permutação, Wilcoxon, Holm–Bonferroni.
- Visual: triângulo "privacidade × utilidade × latência" com os três vértices destacados.

### 8. Limites do projeto

- Headline: "O que eu deliberadamente não vou fazer."
- Lista honesta: 2 braços (não 3); 1 ataque (não duas famílias); sem DP/FL para treinar ASR;
  sem prova autoral de protocolo; dados sintéticos + transcrições públicas, não escala
  massiva; piloto de latência em desktop; VAD por energia tem limites; normalização ASCII
  remove acentos.
- Fecho: "Escopo enxuto é condição de rigor, não falta de ambição."

### 9. Gancho para o anteprojeto

- Headline: "O que quero defender daqui a dois anos."
- Linha do tempo M1–M24 com quatro marcos: fundamentação, mecanismo, garantia formal,
  experimentos + dissertação.
- Entregáveis: mecanismo adaptado e avaliado, medição de vazão com ataque, benchmark
  reproduzível.
- Frase de gancho: "Se o Sopro já mostra o problema, a dissertação mostra como medi-lo,
  protege-lo e compará-lo com rigor."

### 10. Fechamento

- Repetir a pergunta de pesquisa em uma linha.
- Três números-chave: 2 braços, 1 ataque, ε ∈ {0,1; 0,5; 1; 2; 4}.
- Referências-chave em rodapé, em fonte pequena.
- Chamada final: "Obrigado. Estou à disposição para aprofundar qualquer etapa."

## Sistema visual

- Fundo: azul-marinho profundo (`#0B1220` a `#111C2E`), texto branco-quente (`#F5F1E8`).
- Acento principal: verde-água (`#2DD4BF`); alerta/destaque: âmbar (`#F59E0B`); apoio:
  azul suave (`#60A5FA`).
- Tipografia: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`; títulos grandes,
  corpo legível; evitar mais de duas famílias.
- Layout: grid de 12 colunas, margens generosas, no máximo 5 bullets por slide, muito espaço
  em branco. Cada slide deve ter **uma ideia central**.
- Diagramas em SVG inline: pipeline, convergência do ruído, orçamento ε, triângulo
  privacidade×utilidade×latência, linha do tempo.
- Animação discreta: fade + translate de 200–300 ms; respeitar
  `prefers-reduced-motion: reduce`.
- Impressão: `@media print` com uma página por slide, sem barras de navegação, fundo
  preservado (`print-color-adjust: exact`).

## Interação e acessibilidade

- Navegação por teclado e por clique nas laterais; sem autoplay.
- `aria-live="polite"` para anunciar o slide atual; foco visível; contraste AA.
- Hash de URL por slide (`#1`, `#2`, ...) para abrir direto em um ponto.
- Botão discreto de tela cheia e de impressão.
- Funcionar bem em 1366×768, 1920×1080 e projetor 4:3 (sem cortar conteúdo).

## Guardrails de conteúdo

- Não afirmar que empresas "violam a lei" ou que a iniciativa privada "viola a LGPD".
  Formular como "práticas formalmente legais, eticamente questionáveis" e "compliance formal
  não garante privacidade substancial".
- Não afirmar que o protocolo LDP é inédito; posicionar como adaptação/avaliação em domínio
  novo, com eixo de latência e medição de egresso.
- Não inventar resultados, percentuais, amostras ou números de usuários.
- Não usar imagens de terceiros nem logos de empresas.
- Incluir o slide de limites; ele é parte da demonstração de maturidade.
- Escrever em português do Brasil; manter termos técnicos consagrados em inglês quando fizer
  sentido (ex.: *local-first*, *trade-off*, *accounting*).

## Critérios de aceite

- [ ] Um único HTML, sem dependências externas, abre offline.
- [ ] 10 slides na ordem narrativa acima.
- [ ] Navegação por teclado, barra de progresso e contador funcionando.
- [ ] Pipeline, convergência do ruído e orçamento ε representados visualmente.
- [ ] Slide de limites presente e específico.
- [ ] Nenhuma afirmação de ilegalidade generalizada.
- [ ] Nenhum número inventado.
- [ ] Layout legível em tela cheia e na impressão.
