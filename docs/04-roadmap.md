# 04 — Roadmap de implementação (free tier)

Estimativas em semanas de trabalho parcial; ajuste conforme sua disponibilidade. Cada fase termina com uma **definição de pronto (DoD)** verificável.

> Os fluxos de usuário, sistema e engenharia — como cada parte funciona hoje e como se
> conecta — estão no [mapa de fluxos](../README.md#fluxos-do-sistema-e-da-engenharia), em
> [`docs/roadmap/`](roadmap/). Este documento trata da **ordem cronológica** das fases; ele
> não substitui os fluxos.

## Fase 0 — Validação (1 semana)

**Objetivo:** provar que o conceito funciona antes de construir.

- Montar o glossário seed com ~200 termos de tecnologia no formato do `07-glossario-seed-modelo.md` (JSON/CSV), em lotes de ~50 entradas via prompts `A1`/`B2` até chegar a ~200.
- Revisar amostra de ≥20 termos (promover `needs_review=false`), preencher o manifesto do pacote (`tech-en-pt` v0.1.0: versão, licença, autores) e validar com o checklist do `07` §6.
- Fixar a stoplist inicial com as candidatas do `07` §4.
- Gravar 3 aulas/vídeos de ~10 min em inglês (IA/tecnologia) e **anotar manualmente** os termos falados com marcação de tempo (conjunto de referência).
- Transcrever com Whisper local e medir quantos termos do glossário aparecem corretos no texto.
- Escolher a máquina de referência (CPU, RAM) para as metas de desempenho.

**DoD:** planilha com taxa de acerto dos termos na transcrição; decisão sobre modelo inicial; pacote `tech-en-pt` v0.1.0 com manifesto preenchido e checklist do `07` §6 aprovado.

## Fase 1 — Pipeline em linha de comando (2 semanas)

- Captura de loopback e microfone no Windows com etiquetas de fonte.
- VAD + segmentação.
- `STTProvider` local funcionando com dica de vocabulário.
- Matcher básico (n-gramas + aliases + stoplist do `07` §4) imprimindo termos no terminal com marcação de tempo; fixtures de teste a partir das entradas de exemplo do `07` (fairness, token, bias, transformer…).
- Modo benchmark: processa arquivo de áudio e compara com a anotação.

**DoD:** recall e precisão medidos no conjunto da Fase 0; latência por etapa registrada.

## Fase 2 — Overlay e persistência (2 semanas)

- Pop-up conforme especificação (sem foco, sempre no topo, fila, cooldown).
- SQLite com esquema e migrações; histórico por sessão.
- Importador de pacotes de domínio JSON/CSV (formato do `07`) para as tabelas do `02` §6, com validação do checklist; exportação no mesmo formato (RF-23).
- Tela mínima de configurações (fontes, idioma de saída, duração, posição).
- Ícone na bandeja e atalhos globais.

**DoD:** 30 min de uso em chamada real sem roubar foco; histórico exporta em CSV; pacote seed importado via JSON/CSV sem erros.

## Fase 3 — RAG e desambiguação (2–3 semanas)

- Embeddings locais e índice vetorial das acepções, calculados por versão do pacote e registrados em `embedding_model` no manifesto (07); reinstalar recalcula se o modelo de embedding mudar (`02` §7).
- `SenseResolver` em cascata (acepção única → domínio → vetor → LLM).
- Caminho de termo fora do glossário com LLM local, cache e aprovação pelo usuário.
- Provedor Groq opcional (STT e LLM) com aviso de privacidade e tratamento de limites.

**DoD:** em termos ambíguos do conjunto de teste, a acepção correta é escolhida em ≥ 85% dos casos (meta a calibrar); queda de rede não derruba o app.

## Fase 4 — Empacotamento e experiência (1–2 semanas)

- Instalador para Windows; modelos baixados no primeiro uso com progresso no indicador e na
  bandeja (sem diálogo modal), incluindo “Tentar de novo” em falha.
- Primeira execução: aviso de consentimento, escolha de domínio e idioma.
- Tratamento de erros amigável; logs sem conteúdo de fala.
- Tela de gerenciamento de glossários (importar/exportar).
- Hub com Status, Configurações, Glossários, Termos, Histórico e Demonstração; indicador de
  estado flutuante e arrastável com pulso em tempo real; edição de termos; histórico com
  filtros e exportação; segundo atalho global para o histórico; demonstração embutida.

**DoD:** instalação em máquina limpa sem dependências manuais; checklist de aceite do `01`
cumprido. *Estado: concluída (inclui a terceira rodada de ajustes A4.0–A4.7).*

## Fase 5 — Escala e portabilidade (contínua)

- Pacotes de domínio adicionais (direito, saúde, finanças) com curadoria e licenças claras.
- Camadas de plataforma para Linux e macOS.
- Avaliar versão mobile (microfone) reutilizando o núcleo.
- Feedback de usuário: botão "irrelevante" alimentando a lista de exclusão.

## Fase 6 — Curadoria assistida por IA (futura)

Objetivo: acelerar a criação de trilhas a partir de livros e artigos, **sem publicar conteúdo
gerado automaticamente**. A curadoria humana continua sendo o portão de entrada.

1. **Proveniência**: registrar obra, edição, página/capítulo, licença e hash da fonte.
2. **Candidatos**: BoW/TF-IDF e n-gramas para levantar termos recorrentes.
3. **Agrupamento**: embeddings e clusters (BERTopic/HDBSCAN) para sugerir trilhas e temas.
4. **Rótulos e definições**: LLM propõe nome, tradução e definição curta por acepção.
5. **Revisão humana**: aprovar, editar ou rejeitar; `needs_review=false` só após revisão.
6. **Publicação**: gerar pacote, página em `docs/trilhas/` e registro de fontes.

O detalhamento operacional fica em [CONTRIBUTING.md](../CONTRIBUTING.md#curadoria-assistida-por-ia--fase-futura).

## Fase 7 — Conta, dados em nuvem e backup (planejada)

Objetivo: substituir o SQLite local como fonte da verdade por uma conta de usuário e
armazenamento em nuvem, mantendo cache/outbox local para funcionar offline. **Áudio nunca é
gravado nem enviado.**

1. **Conta e OAuth:** Clerk Hobby com GitHub ativo; Google, Microsoft, Discord e magic link
   presentes na UI, porém desabilitados. Login OAuth 2.0 + PKCE com callback de loopback e
   tokens no cofre do SO.
2. **Dados:** Neon Postgres para histórico, configurações, glossários próprios, candidatos,
   transcrições/contexto autorizados; Cloudflare R2 privado para pacotes, exportações e
   backups. Todas as linhas e objetos isolados por `user_id`.
3. **API:** Cloudflare Worker valida o JWT do Clerk, aplica o escopo do usuário e assina
   acessos curtos ao R2. Nenhuma credencial de banco ou bucket fica no cliente.
4. **Offline e sync:** cache local + outbox com idempotência, pull por cursor, resolução de
   conflitos por `updated_at` e tombstones. Glossários oficiais são versionados no R2 e
   cacheados com SHA-256.
5. **Migração:** no primeiro login, exportar o SQLite, deduplicar e enviar; só depois marcar
   `migrated_at` e rebaixar o banco local a cache.
6. **Backup:** GitHub Actions diário gera dump comprimido no R2; lifecycle de **30 dias**,
   restauração testada e exportação por usuário sob demanda.
7. **Free tier:** Neon 1 GB/100 CU-hours, R2 10 GB, Worker 100 mil req/dia (10 ms CPU),
   Clerk 50 mil MRU e 3 conexões sociais. Monitorar e degradar para offline antes de cobrar.

**DoD:** login GitHub no executável congelado; usuário A não acessa dados de B; histórico e
glossários sobrevivem à reinstalação; offline enfileira e sincroniza; migração idempotente;
backup de 30 dias restaurável; nenhum token ou áudio em logs/SQLite/R2.

O recorte operacional, critérios de aceite e riscos estão em
[TODO.md](../TODO.md#fase-7--conta-dados-em-nuvem-e-backup-planejada).

## Incremento 0.2.0 — Fonética pt-BR→EN por localização (implementado; release pendente)

Objetivo: melhorar o reconhecimento de inglês técnico falado por brasileiros por um **perfil de
sotaque** que ajusta viés de vocabulário e variantes fonéticas, sem gravar áudio nem
coordenadas. Implementado como incremento **MINOR** após o fechamento `0.1.3`.

1. **Perfis:** `off`, `pt-br-general`, `pt-br-northeast`; `accent_source` `auto`/`manual`.
2. **Localização opt-in:** Windows Geolocation (WinRT/`winsdk`, extra `geo`) + fallback de
   locale; mapeamento região→perfil **offline** e persistência apenas da região grosseira.
3. **Núcleo:** `core/location.py` (região→perfil) e `core/text/phonetics.py` (variantes
   conservadoras de epêntese/`th`/`-ed`), índice fonético no matcher e `vocabulary_hint` regional.
4. **UI:** página **“Fonética”** no hub, consentimento no assistente de primeira execução e
   botão “Detectar novamente”; aplicar o perfil reconstrói o pipeline.
5. **Privacidade:** recusar/remover a permissão limpa a região e volta a `off`/manual; nunca
   latitude/longitude/endereço em disco ou em log.

**DoD:** região e perfil persistidos e aplicados; variantes casam em transcrições acentuadas
anotadas sem aumentar falsos positivos; fallback sem `winsdk`; testes de região, provider,
matcher, hint e UI; docs/CHANGELOG atualizados.

## Métricas de acompanhamento

| Métrica | Como medir | Meta inicial |
|---|---|---|
| Latência fim-da-fala → pop-up (P95) | Timestamps por etapa | ≤ 3 s |
| Recall de termos | Conjunto anotado | ≥ 85% |
| Precisão | Conjunto anotado + marcação "irrelevante" | ≥ 90% |
| Pop-ups falsos/min | Contagem em sessões reais | ≤ 2 |
| CPU/RAM | Monitor do SO na máquina de referência | ≤ 30% / ≤ 2 GB |
| Acerto de acepção | Casos ambíguos anotados | ≥ 85% |

## Conjunto de teste (especificação)

- 3 a 5 áudios de 10 min, sotaques variados, temas diferentes dentro de tecnologia.
- Anotação em CSV: `inicio_s, fim_s, termo_canonico, acepcao_esperada`.
- Reservar um áudio **somente para validação final** (não ajustar regras nele).

## Riscos e mitigação

| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| STT erra termos técnicos | Alta | Alto | Dica de vocabulário, aliases fonéticos, modelo maior se a CPU permitir |
| Excesso de pop-ups | Média | Alto | Cooldown, orçamento/min, lista de exclusão, feedback do usuário |
| Latência alta em CPU fraca | Média | Alto | Modelo menor, quantização, opção Groq |
| Free tier muda ou limita | Média | Médio | Local como padrão, camada de provedores |
| Captura de áudio varia por SO | Média | Médio | Isolar em camada de plataforma |
| Consentimento/LGPD em calls | Média | Alto | Aviso inicial, sem gravação de áudio, sem contexto por padrão |
| Licença de glossários externos | Média | Médio | Curadoria própria, registrar licença por pacote |
| Instalador grande | Média | Médio | Modelos sob demanda, componentes opcionais |
| Pop-up rouba foco em reuniões | Baixa | Alto | Flags de janela sem ativação e teste dedicado |
| Dados do usuário em nuvem / LGPD | Média | Alto | Isolamento por `user_id`, RLS, R2 privado, consentimento, exportação e exclusão |
| Lock-in ou limite de free tier | Média | Alto | Portabilidade, exportação, cache offline e degradação graciosa |
| Backup maior que o R2 free | Média | Médio | Compressão, monitoramento em 70% e dump incremental se necessário |

## Marcos

1. **M0** conceito validado (fim da Fase 0).
2. **M1** pipeline medido (Fase 1).
3. **M2** protótipo usável em aula real (Fase 2).
4. **M3** pop-ups com acepção contextual (Fase 3).
5. **M4** versão instalável 0.1 (Fase 4).
6. **M5** escala e portabilidade (Fase 5).
7. **M6** curadoria assistida com revisão humana (Fase 6).
8. **M7** conta, dados em nuvem e backup free tier (Fase 7).
