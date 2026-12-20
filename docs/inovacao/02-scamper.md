# SCAMPER aplicado ao Sopro

*Ficha do grupo, priorização das ideias e roteiro de pitch*

| **Campo** | **Informação** |
|---|---|
| **Atividade** | SCAMPER: sete perguntas para gerar ideias (PPI TIC Softex, Daniele Zandoná) |
| **Projeto** | Sopro (startup CognitAI): companheiro discreto que mostra tradução e definição de termos técnicos em inglês no momento em que são falados |
| **Equipe** | Maria Leticia de Oliveira Cardoso, Lucas Cavalcante dos Santos e Tony Esaú de Oliveira |
| **Entrega** | Prazo informado no material da atividade: 04/12/2026, por e-mail para d.zandona@sidi.org.br, com o título “SCAMPER Atividade” |
| **Versão** | Revisada em 20/12/2026, alinhada ao Trendslattor. Rascunho para validação do grupo: ideias e notas são propostas a confirmar. |

## 1. Ponto de partida

**A solução em uma frase.** O Sopro escuta a aula ou a reunião em inglês no computador e mostra, no instante em que é falado, um cartão discreto com a tradução e a definição do termo técnico, tudo processado localmente.

**Para quem e que necessidade.** Estudantes de pós-graduação e residência em IA e profissionais de TI que acompanham conteúdo técnico em inglês e perdem o fio da explicação quando param para pesquisar um termo. No board, as proto-personas são Camila (residente e estagiária) e Ana (estudante de ADS).

**Desafio.** Como podemos entregar a definição certa de cada termo técnico no instante em que ele é falado, sem tirar o usuário do foco e sem enviar áudio para fora do computador?

> **Evidências que ancoram o desafio (board do Miro)**
>
> **Barreira linguística:** só 6,4% dos profissionais testados têm inglês avançado; 70% dos profissionais de TI ouvidos têm dificuldade com cursos e documentação.
>
> **Custo da interrupção:** a troca de contexto consome quase 4 horas por semana, cerca de 9% do tempo anual de trabalho (HBR, na desk research).
>
> **Limite das soluções atuais:** legendas automáticas falham com jargão, e ferramentas comerciais como Felo Subtitles e DeepL Voice são cloud-only.
>
> **Insight (referências análogas):** o Sopro não é um dicionário, é um HUD de comunicação; a inovação está na forma invisível e contextual de entregar a informação.
>
> **Maior incerteza (jornada futura):** a latência de 1 a 2 segundos do VAD + Whisper rodando na CPU.
>
> **Cenário em 2026:** o Google Meet traduz fala em 63 idiomas (Gemini 4 Live Translate, 03/12/2026) e a Apple traduz conversas no próprio aparelho. O Sopro deve competir em explicar o termo técnico, não em traduzir a frase.

## 2. Ficha SCAMPER do grupo

Formato da ficha da atividade: uma ideia por pergunta-chave, com nota. A nota é a soma dos sete critérios da seção 4 (máximo 35).

**Desafio: Como podemos entregar a definição certa de cada termo técnico no instante em que ele é falado, sem tirar o usuário do foco e sem enviar áudio para fora do computador?**

|  | **Pergunta-chave** | **Ideia do grupo** | **Nota** |
|---|---|---|---|
| **S** | O que podemos trocar? | Trocar a transcrição da frase inteira por transcrição incremental, que só confirma as palavras estáveis, para reduzir a latência (S2). | 26 |
| **C** | O que podemos juntar? | Juntar histórico e horário dos termos num caderno da sessão em Markdown, sem gravar áudio (C2). | 28 |
| **A** | O que podemos trazer de outro contexto? | Trazer o HUD dos jogos: cartão periférico, translúcido, que se dissipa sozinho (A1). | 30 |
| **M** | O que podemos ampliar ou reduzir? | Modificar o comportamento por situação: modo aula (definição completa) e modo reunião (uma linha, poucos pop-ups) (M3). | 27 |
| **P** | Para que mais isto serviria? | Onboarding de novos funcionários com glossário corporativo, processado localmente (P1). | 26 |
| **E** | O que podemos tirar? | Tirar o caminho da nuvem num modo “somente local”, verificável na tela (E3). | 29 |
| **R** | O que podemos inverter ou reordenar? | Inverter push por pull: atalho que reexibe os termos dos últimos 30 a 60 segundos (R3). | 32 |

## 3. Ideias por letra

Cada letra recebeu de duas a três ideias. A primeira linha de cada bloco traz a provocação usada na atividade.

### S: Substituir

*Que etapa manual do fluxo poderia ser trocada por outra forma de fazer?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **S1** | **VAD por energia → Silero VAD.** O VAD atual é por energia adaptável e o Silero já é o candidato do projeto; a troca melhora a detecção de fala em ambientes com ruído. | Troca de peça mantendo a função, como incandescente → LED. Desk research: ASR perde precisão com ruído. |
| **S2** | **Transcrição da frase inteira → transcrição incremental.** Em vez de esperar a frase, o Sopro re-transcreve o trecho atual e só confirma as palavras em que duas passagens consecutivas concordam. | Algoritmo LocalAgreement-2, citado na desk research. Ataca a maior incerteza da jornada (latência). |
| **S3** | **Curadoria manual → candidatos assistidos.** Livros e artigos viram termos candidatos com proveniência, e uma pessoa revisa. | Fase 6 do roadmap. Troca a etapa mais lenta de crescer os glossários. |

### C: Combinar

*Que dois serviços o usuário hoje precisa usar separados?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **C1** | **Sopro + flashcards.** Exportar os termos ainda não aprendidos num CSV pronto para apps de revisão espaçada, como o Anki. | O Sopro já exporta CSV e Markdown. Transforma o pop-up em retenção. |
| **C2** | **Sopro + caderno da sessão.** Junta histórico, horário e definição em um resumo em Markdown ao fim da aula, sem gravar áudio. | Modelos mentais do board: oportunidade de um “fichário digital inteligente” que vira plano de estudo. |

### A: Adaptar

*Que solução de outro setor resolveria a dor do usuário?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **A1** | **HUD de jogos.** Cartão periférico, translúcido, ancorado num canto, com cor por trilha e dissipação gradual, lido “pelo canto do olho”. | Referência análoga preenchida no board: informação sem tirar o foco da ação principal. |
| **A2** | **Ritmo de legenda de TV e teleprompter.** O tempo de exibição é proporcional ao tamanho do texto e o cartão some logo após a leitura. | Referência análoga do board: fluxo de palavra e ritmo de leitura. |
| **A3** | **Vocabulário de contexto no reconhecimento de fala.** Passar ao Whisper os termos do glossário ativo como dica, para reconhecer melhor o jargão. A testar com o benchmark do projeto. | Desk research: o ASR falha sistematicamente com jargão técnico. |

### M: Modificar

*E se o tempo de uma tarefa no produto caísse pela metade?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **M1** | **Reduzir a latência fim a fim pela metade.** Meta de 1 segundo ou menos, com modelos menores e trechos curtos. É o critério de sucesso de S2. | Jornada futura: latência de 1 a 2 s é a maior incerteza. O repositório tem benchmark offline. |
| **M2** | **Ampliar os domínios.** De tecnologia (base e cinco trilhas) para direito, saúde e finanças, mantendo o formato de pacote. | Fase 5 do roadmap: novos domínios. |
| **M3** | **Modos por situação.** Modo aula: definição completa e mais tempo na tela. Modo reunião: uma linha, só termos raros e orçamento menor de pop-ups. | Entrevistas: aulas ao vivo, vídeos gravados e reuniões são cenários distintos. |

### P: Propor outros usos

*Que dado ou recurso que vocês já têm poderia atender outro público?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **P1** | **Onboarding corporativo.** Glossário com siglas, produtos e sistemas internos para novos contratados em reuniões, com processamento local. | Felo e DeepL Voice são cloud; empresas com dados sensíveis tendem a precisar de local. |
| **P2** | **Apoio a docentes.** Resumo agregado e anônimo, só com consentimento, dos termos mais exibidos na turma, para o professor saber onde reforçar. | Exige cuidado com privacidade: contagens exportadas pelo aluno, nunca fala. |
| **P3** | **Preparação para certificações e cursos em inglês** (cloud, dados, IA), com trilha por certificação e uso em vídeo gravado. | O mesmo produto faz outro “trabalho”, como o bicarbonato na geladeira. |

### E: Eliminar

*Que campo, clique ou aprovação o usuário nem sentiria falta?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **E1** | **Eliminar a escolha manual de domínio.** O Sopro deduz a trilha pelos termos que vai detectando. | Hoje “trilhas ativas” vazio já significa todas; a ideia remove um passo de configuração. |
| **E2** | **Eliminar a espera do download do modelo.** Oferecer, além do instalador enxuto, uma versão completa com o modelo pequeno embutido. | Modelos de STT têm de 75 a 460 MB. Troca tamanho do instalador por uso imediato offline. |
| **E3** | **Eliminar o caminho da nuvem num modo “somente local”.** O Groq opcional some da interface e um selo permanente confirma que nada sai do computador. | PESTEL do board: desconfiança de app que “escuta” o tempo todo, mesmo offline. |

Ressalva: eliminar não vale para o aviso de consentimento (LGPD) nem para o indicador de que o Sopro está ouvindo. São salvaguardas, não atrito.

### R: Reorganizar ou inverter

*E se o usuário recebesse o resultado antes de preencher o cadastro?*

| **Ideia** | **O que muda no Sopro** | **Referência ou evidência** |
|---|---|---|
| **R1** | **Inverter a ordem: estudar antes.** Importar slides ou PDF da aula, extrair termos candidatos e mostrar “os termos de hoje” antes de começar; a detecção ganha vocabulário prioritário. | Usa a curadoria assistida (S3). Reduz ambiguidade e antecipa a definição. |
| **R2** | **Inverter quem faz o quê.** No primeiro uso, o usuário marca em uma lista rápida os termos que já domina e, em troca, o Sopro não repete o óbvio. | Como na IKEA: o cliente faz uma etapa em troca de um benefício. |
| **R3** | **Inverter push por pull.** Hoje o Sopro empurra o cartão. Um atalho global reexibe os termos dos últimos 30 a 60 segundos para quem perdeu o cartão. | Usa histórico e atalhos globais já existentes. Rede de segurança para fala rápida e latência. |

## 4. Priorização

Foi escolhida a ideia de maior potencial de cada letra e avaliada nos sete critérios do funil (1 = não ajuda, 3 = em parte, 5 = totalmente). As notas são propostas e devem ser conferidas pelo grupo.

| **Ideia** | **Alinh.** | **Téc.** | **Econ.** | **Impac.** | **Orig.** | **Simpl.** | **Atrat.** | **Total** |
|---|---|---|---|---|---|---|---|---|
| **R3 Replay dos termos** | 5 | 5 | 5 | 4 | 3 | 5 | 5 | 32 |
| **A1 HUD periférico** | 5 | 4 | 5 | 4 | 4 | 3 | 5 | 30 |
| **E3 Modo somente local** | 4 | 5 | 5 | 3 | 3 | 5 | 4 | 29 |
| **C2 Caderno da sessão** | 4 | 5 | 5 | 3 | 3 | 4 | 4 | 28 |
| **M3 Modos aula e reunião** | 4 | 4 | 5 | 3 | 3 | 4 | 4 | 27 |
| **S2 Transcrição incremental** | 5 | 3 | 5 | 5 | 2 | 2 | 4 | 26 |
| **P1 Glossário corporativo** | 3 | 4 | 4 | 4 | 4 | 3 | 4 | 26 |

Alinh. = alinhamento com o desafio; Téc. = viabilidade técnica; Econ. = viabilidade econômica; Impac. = impacto; Orig. = originalidade; Simpl. = simplicidade; Atrat. = atratividade para o usuário.

### Leitura do resultado

- **R3 Replay dos termos (32)** lidera por ser simples, barato e atender a duas dores do board: o cartão que some rápido e a latência.
- **A1 HUD periférico (30)** traduz o insight central do projeto em decisão de design da interface.
- **E3 Modo somente local (29)** responde à desconfiança com apps que escutam e reforça o diferencial de privacidade.
- **S2 Transcrição incremental (26)** tem nota menor por ser técnica e pouco original, mas é o habilitador de maior impacto sobre a incerteza da latência. Deve correr em paralelo, como trilha técnica.
- **P1 Glossário corporativo** muda o público e depende de um modelo de negócio; fica para depois da validação com estudantes.

### Recomendação

Levar R3, A1 e E3 para validação com usuários e tratar S2 como trabalho técnico paralelo, medido com o benchmark offline do repositório. Em conjunto com a ideia escolhida no SIT (o cartão que perde detalhe à medida que o usuário aprende), formam um conjunto coerente: A1 define a forma do cartão, o SIT define quanto detalhe ele mostra ao longo do tempo e R3 recupera o que o usuário perdeu. As ideias seguem para a Matriz de Ideias do Trendslattor (R3 é a ideia #18).

### Como validar

| **Ideia** | **Hipótese a testar** | **Onde medir** |
|---|---|---|
| **R3** | Se o usuário puder rever os últimos termos por atalho, a sensação de “perder o fio” diminui. | Pergunta nova no Bloco 6 do questionário e tarefa no teste com protótipo. |
| **A1** | Um cartão periférico e translúcido ajuda sem distrair (hipótese crítica 4 da proto-persona). | Teste A/B no modo demonstração, com nota de quebra de foco de 1 a 5. |
| **E3** | O processamento 100% local é fator decisivo ou diferencial importante para pelo menos metade dos respondentes (hipótese crítica 3). | Pergunta sobre offline já prevista no Bloco 6. |
| **S2** | A transcrição incremental leva a latência fim a fim a 1 segundo ou menos. | Benchmark offline do repositório, com áudio anotado. |

## 5. Roteiro do pitch

- **Projeto e desafio (30 s):** o Sopro mostra tradução e definição de termos técnicos no momento em que são falados; o desafio é fazer isso sem tirar o usuário do foco e sem enviar áudio para fora do computador.
- **Método (30 s):** aplicamos as sete perguntas do SCAMPER ao Sopro e geramos 20 ideias, de duas a três por letra.
- **As sete direções (60 s):** trocar a transcrição por uma incremental (S); juntar histórico num caderno da sessão (C); adaptar o HUD dos jogos (A); criar modos aula e reunião (M); levar o glossário a empresas (P); oferecer um modo somente local (E); e dar ao usuário um replay dos termos (R).
- **Ideias priorizadas (45 s):** replay, HUD periférico e modo somente local, com a transcrição incremental em paralelo para atacar a latência.
- **Maior incerteza e próximo passo (30 s):** a latência de 1 a 2 segundos; vamos medi-la no benchmark e validar as três ideias no questionário e no protótipo.

Fontes: material das aulas “SCAMPER: sete perguntas para gerar ideias” e do slide “Ficha SCAMPER do grupo”; README e documentação do repositório cavalcanteprofissional/sopro; board do Miro CognitAI (desk research, benchmarking, entrevistas, questionário, proto-persona, jornada e referências análogas). Cenário de 2026: Google Workspace Updates (03/12/2026) e Apple Newsroom (05/11/2025). Algumas páginas do board estavam ilegíveis na exportação e não foram usadas.
