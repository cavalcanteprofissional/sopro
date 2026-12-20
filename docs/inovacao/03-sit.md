# SIT aplicado ao Sopro

*Pensamento Inventivo Sistemático: ficha do grupo e pitch escrito*

| **Campo** | **Informação** |
|---|---|
| **Atividade** | SIT no projeto do grupo (PPI SiDi Softex, aula “Dentro da Caixa”, Daniele Zandoná) |
| **Projeto** | Sopro (startup CognitAI): companheiro discreto que mostra tradução e definição de termos técnicos em inglês no momento em que são falados |
| **Equipe** | Maria Leticia de Oliveira Cardoso, Lucas Cavalcante dos Santos e Tony Esaú de Oliveira |
| **Prazo do material** | 18/12/2026 (PDF com a ficha e o pitch escrito; não é para apresentar) |
| **Versão** | Revisada em 20/12/2026, alinhada ao Trendslattor. Rascunho para validação do grupo: ideias e critérios de filtro são propostas a confirmar. |

## 1. Ponto de partida

**O projeto em uma frase.** O Sopro é um app desktop para Windows que escuta o áudio do computador ou do microfone, detecta termos técnicos em inglês quando são falados e mostra um cartão curto com termo, tradução e definição no contexto da área, sem roubar o foco da aula e processando tudo localmente.

**Desafio do grupo.** Cada cartão cobra um pouco de atenção do usuário. Como fazer o Sopro entregar a definição certa no instante certo sem se tornar a interrupção que ele quer eliminar?

**Por que o SIT cabe aqui.** O método parte sempre de um produto real e só usa o que ele já tem. O Sopro já é um protótipo funcional (fases 0 a 4 do roadmap concluídas, 487 testes automatizados), então há componentes concretos para subtrair, dividir, multiplicar, unificar e relacionar.

> **Evidências do projeto que orientam a escolha (board do Miro)**
>
> **Barreira real:** só 6,4% dos profissionais testados atingem inglês avançado; 70% dos profissionais de TI ouvidos relataram dificuldade com cursos e documentação técnica.
>
> **Custo da interrupção:** trocar de contexto consome quase 4 horas por semana (estudo da Harvard Business Review citado na desk research).
>
> **Dor da proto-persona Camila:** ouve um termo que não conhece, pausa para pesquisar e perde a explicação seguinte; a legenda automática erra o jargão.
>
> **Maior incerteza declarada na jornada futura:** a latência de 1 a 2 segundos (VAD + Whisper na CPU) pode quebrar o “momento mágico”.
>
> **Cenário em 2026:** a tradução de fala em tempo real virou recurso nativo (Google Meet em 63 idiomas; Apple Live Translation nos AirPods, no aparelho). O espaço do Sopro é explicar o termo técnico em qualquer plataforma, não traduzir a frase.

## 2. Etapa 1: Mundo Fechado do Sopro

Lista montada a partir da arquitetura e do README do projeto. Vale até o óbvio, porque é ele que costuma ser esquecido.

### Componentes

| **Grupo** | **Componentes** |
|---|---|
| **Captura e fala (internos)** | Fonte de áudio do sistema (loopback), microfone, VAD (detecção de fala), STT Whisper local, STT Groq opcional (opt-in) |
| **Conhecimento (internos)** | Glossário base de tecnologia e trilhas (programação, ciência de dados, DevOps, front-end, back-end), matcher (n-gramas, stoplist, cooldown, orçamento de pop-ups), SenseResolver/RAG para escolher a acepção, LLM opcional |
| **Interface (internos)** | Cartão pop-up (termo, tradução, definição), indicador de estado, bandeja, hub (Status, Configurações, Glossários, Termos, Histórico, Demonstração), atalhos globais, som opcional |
| **Dados e sistema (internos)** | Histórico em SQLite com marcação de “aprendido”, exportação CSV/Markdown, assistente de primeira execução com consentimento (LGPD), logs sem conteúdo de fala, instalador e versão portátil, modo demonstração |
| **Externos** | Usuário (estudante de pós-graduação ou profissional de TI), professor ou palestrante, colegas e participantes da call, plataformas de aula e reunião (Teams, Meet, Zoom), vídeos e aulas gravadas, computador do usuário (CPU e RAM), ambiente (ruído, internet instável), contribuidores de glossário |

### Variáveis

O que pode mudar em cada componente. Serão usadas na Dependência de Atributos.

| **Tipo** | **Variáveis** |
|---|---|
| **Do cartão** | Tempo na tela, posição, tamanho, opacidade, nível de detalhe da definição, volume do som |
| **Do conhecimento** | Trilha ativa, idioma de saída, limite de confiança do matcher, cooldown por termo, orçamento de pop-ups por minuto |
| **Do desempenho** | Modelo de STT (tamanho), latência fim a fim, carga da CPU, nível de áudio, ritmo da fala |
| **Do usuário e do contexto** | Número de vezes que o termo já foi visto, status “aprendido”, tipo de situação (aula, reunião, vídeo gravado), perfil do usuário |

## 3. Etapa 2: as cinco técnicas aplicadas

Regra seguida em todas: primeiro muda-se a forma, depois se procura a função. As ideias estranhas foram mantidas sem “consertar”; a pergunta é sempre quem as quereria.

### 3.1 Subtração: tirar um componente essencial

*Pergunta-guia: E se o Sopro não tivesse [componente essencial]?*

| **Ideia** | **Forma nova (o que muda)** | **Quem quereria e por quê** |
|---|---|---|
| **SUB-1** | **Sem o pop-up.** O Sopro escuta e detecta, mas não mostra nada durante a aula. Ao fim da sessão entrega um caderno com os termos, traduções e definições na ordem em que apareceram. | Quem não tolera nenhuma interrupção (aula intensa, prova, apresentação ao vivo) e quer estudar depois. O professor também veria o vocabulário da aula. |
| **SUB-2** | **Sem o áudio.** Saem captura, VAD e STT. Ficam matcher, glossário e cartão aplicados a texto que o usuário seleciona ou cola (documentação, artigos, legendas). | Quem lê documentação técnica em inglês, dor relatada por 70% dos profissionais de TI da pesquisa. Vira um “Sopro de leitura”. |
| **SUB-3** | **Sem a tradução.** O cartão mostra só o termo e uma definição curta em inglês simples. | Quem quer aprender o idioma da área em vez de depender do português. Ideia estranha, mantida como opção de configuração. |

### 3.2 Divisão: separar e reorganizar no espaço ou no tempo

*Pergunta-guia: E se [função] acontecesse em outro lugar ou momento?*

| **Ideia** | **Forma nova (o que muda)** | **Quem quereria e por quê** |
|---|---|---|
| **DIV-1** | **Cartão em camadas.** A tela mostra só termo e tradução curta (uma linha). A definição completa fica no hub, em segunda tela ou num painel que abre por atalho global. | Quem está em reunião com a tela cheia e quer a menor carga visual possível. |
| **DIV-2** | **Pop-up na pausa.** O termo é detectado na hora, mas o cartão só aparece na próxima pausa da fala, que o VAD já identifica. | Quem acompanha professor que fala rápido: o cartão não compete com a frase seguinte e mascara parte dos 1 a 2 segundos de latência. |
| **DIV-3** | **Definição em duas etapas.** O matcher local mostra termo e tradução imediatamente; a desambiguação por RAG roda depois e, se a acepção mudar, atualiza o cartão ou o histórico. | Todos os usuários: mantém a velocidade sem abrir mão da acepção certa (por exemplo, fairness como “equidade” em IA). |

### 3.3 Multiplicação: copiar um componente e mudar a cópia

*Pergunta-guia: E se houvesse mais de um [componente], cada um diferente?*

| **Ideia** | **Forma nova (o que muda)** | **Quem quereria e por quê** |
|---|---|---|
| **MUL-1** | **Dois cartões por termo ambíguo.** O principal traz a acepção mais provável da trilha ativa; um segundo, menor e de outra cor, traz a alternativa. | Quem encontra termos que mudam de sentido entre áreas (fairness, bias, pipeline). Reduz o risco de a desambiguação errar. |
| **MUL-2** | **Vários glossários, cada um diferente.** Além do glossário da área, um glossário pessoal (termos que o usuário adiciona) e um da turma ou da equipe, compartilhado como pacote. | Pós-graduandos e times com jargão próprio. Atende ao desejo de personalizar o glossário, levantado no roteiro de entrevista. |
| **MUL-3** | **Segunda cópia do pipeline, com a direção invertida.** A cópia 1 escuta o professor (inglês para português); a cópia 2 escuta o microfone do usuário em português e sugere como dizer o termo em inglês. | Profissionais em reuniões com colegas estrangeiros que querem ganhar confiança para falar, objetivo da proto-persona Camila. |

### 3.4 Unificação de Tarefas: dar uma nova tarefa a algo que já existe

*Pergunta-guia: E se [componente] também fizesse [nova tarefa]?*

| **Ideia** | **Forma nova (o que muda)** | **Quem quereria e por quê** |
|---|---|---|
| **UNI-1** | **O histórico também ensina.** Hoje só registra. Com o status “aprendido” e a frequência, propõe uma revisão curta dos termos mais difíceis ao fim da sessão. | Estudantes: transforma registro em estudo, sem app novo. |
| **UNI-2** | **O usuário também cura o glossário.** Um atalho no cartão marca “definição não ajudou” ou “termo faltando”; as marcações viram candidatos à curadoria (Fase 6 do roadmap). | O próprio usuário e quem mantém os glossários. É o caso dos cirurgiões que passaram a treinar vendedores no exemplo da aula. |
| **UNI-3** | **O professor também alimenta o Sopro.** Antes da aula, envia uma lista de termos no formato de pacote de domínio; a aula passa a ter glossário sob medida. | Docentes e organizadores de eventos. Não muda o núcleo, porque o pacote é só conteúdo. |

### 3.5 Dependência de Atributos: fazer uma variável mudar conforme outra

*Pergunta-guia: E se [variável] mudasse conforme [outra variável]? Só valem variáveis que o próprio Sopro controla.*

| **Ideia** | **Forma nova (o que muda)** | **Quem quereria e por quê** |
|---|---|---|
| **DEP-1** | **Nível de detalhe do cartão depende de quantas vezes o termo já foi visto.** Primeira vez: termo, tradução e definição completa. Segunda e terceira: termo e tradução. Depois: um indicador mínimo. O Sopro “desbota” à medida que o usuário aprende. | Quem usa o Sopro todo dia: a interrupção diminui com o tempo e o produto acompanha o aprendizado. Ideia escolhida (seção 4). |
| **DEP-2** | **Tempo do cartão na tela depende do ritmo da fala.** Fala acelerada, cartão curto e compacto; fala lenta ou pausa, cartão mais demorado com a definição. | Quem acompanha palestras rápidas. Ambas as variáveis são medidas pelo próprio pipeline (VAD e STT). |
| **DEP-3** | **Tamanho do modelo de STT depende da carga da CPU.** Com a CPU alta (call de vídeo aberta) o Sopro usa o modelo menor; com a CPU livre, o maior. | Quem tem computador modesto. O PESTEL do board já aponta memória e PCs mais caros em 2026 (Gartner). |

## 4. Etapa 3: filtro de benefício e viabilidade

Para cada ideia: quem iria querer e por quê (benefício), se dá para fazer de verdade e como ajustar (viabilidade). A coluna final é a decisão proposta.

| **Ideia** | **Benefício** | **Viabilidade** | **Decisão proposta** |
|---|---|---|---|
| **SUB-1** | Alto: nenhuma interrupção e revisão pós-aula. | Alta: histórico e exportação Markdown já existem; falta consolidar o resumo. | Avança como modo “só caderno”. |
| **SUB-2** | Médio a alto: documentação técnica é dor relatada. | Média: o matcher é portável, mas falta captura de texto selecionado. | Guardar para depois do MVP. |
| **SUB-3** | Baixo a médio: nicho avançado. | Alta: é só conteúdo e configuração. | Guardar como opção. |
| **DIV-1** | Médio a alto: menos carga visual. | Alta: cartão, hub e atalhos globais existem. | Ajustar e combinar com DEP-1. |
| **DIV-2** | Alto: alivia a latência percebida. | Alta: VAD e serviço de detecção existem; falta uma fila de exibição. | Avança para teste. |
| **DIV-3** | Alto: velocidade com acepção correta. | Média: atualizar um cartão já exibido pode confundir. | Ajustar: atualizar só o histórico se o cartão já sumiu. |
| **MUL-1** | Médio: cobre ambiguidade. | Média: dois cartões aumentam o ruído visual. | Ajustar: segunda acepção só ao pausar o mouse sobre o cartão. |
| **MUL-2** | Alto: personalização pedida nas entrevistas. | Alta: pacotes de domínio são conteúdo. | Avança. |
| **MUL-3** | Alto: abre um público novo (fala). | Baixa a média: exige STT em português e glossário invertido. | Guardar no roadmap pós-Fase 5. |
| **UNI-1** | Médio a alto: registro vira estudo. | Média: precisa de lógica de revisão. | Ajustar: lista simples, sem repetição espaçada completa. |
| **UNI-2** | Alto: melhora a qualidade do glossário. | Média a alta: botão e tabela local de feedback, sem nuvem. | Avança. |
| **UNI-3** | Médio a alto: glossário sob medida da aula. | Alta: usa o formato de pacote existente. | Avança como piloto com um professor. |
| **DEP-1** | **Alto: reduz a interrupção ao longo do tempo e personaliza sem configuração.** | **Alta: o histórico já registra termos exibidos e o status “aprendido”; a regra de contagem é simples.** | **Escolhida.** |
| **DEP-2** | Médio: adapta o cartão à fala. | Média: exige medir o ritmo (palavras por segundo) a partir do STT. | Experimentar depois de DEP-1. |
| **DEP-3** | Médio a alto: protege quem tem PC modesto. | Média: trocar de modelo em execução recarrega o STT. | Ajustar: escolher o modelo na inicialização, pelo hardware. |

### Por que DEP-1

- **Ataca a dor central.** O custo de cada cartão cai à medida que o usuário aprende, em vez de repetir a mesma interrupção para sempre.
- **Usa só o Mundo Fechado.** Precisa apenas do cartão, do histórico e do status “aprendido”, que já existem.
- **Diferencia o Sopro no benchmarking.** As soluções comparadas no board (Voxwire, Felo Subtitles e DeepL Voice) são descritas como tradução de fala e legendas; nenhuma aparece adaptando o nível de detalhe ao que o usuário já aprendeu.

### Ajuste para ficar prático

- Regra inicial (hipótese a calibrar no protótipo): 1ª exibição, cartão completo; 2ª e 3ª, termo e tradução; da 4ª em diante, indicador mínimo e sugestão de marcar como “aprendido”.
- A marcação manual de “aprendido” prevalece sobre a regra automática, e um atalho “mostrar tudo” restaura o cartão completo.
- A contagem é por termo e acepção, então um termo que muda de sentido em outra trilha volta a aparecer completo.
- Os contadores ficam só no histórico local; nenhum dado de fala é guardado.

### Como testar

**Hipótese:** se o detalhe do cartão diminui com a repetição, a nota de “quebra de foco” (escala de 1 a 5 do questionário, Bloco 4) cai sem piorar a compreensão. **Protótipo:** usar o modo demonstração com termos reais do glossário e comparar a sessão com e sem o efeito, com checagem de compreensão em entrevista curta.

## 5. Etapa 4: ficha do grupo

| **Item** | **Registro** |
|---|---|
| **Mundo Fechado** | Componentes internos (captura, conhecimento, interface, dados) e externos (usuário, professor, colegas, plataformas, computador, ambiente); variáveis do cartão, do conhecimento, do desempenho e do contexto (seção 2). |
| **Subtração** | Sem pop-up, só caderno pós-aula (SUB-1); Sopro de leitura sem áudio (SUB-2); sem tradução (SUB-3). |
| **Divisão** | Cartão em camadas (DIV-1); pop-up na pausa da fala (DIV-2); definição em duas etapas (DIV-3). |
| **Multiplicação** | Dois cartões por termo ambíguo (MUL-1); glossário pessoal e da turma (MUL-2); segunda cópia do pipeline em português para inglês (MUL-3). |
| **Unificação de Tarefas** | Histórico que ensina (UNI-1); usuário que cura o glossário (UNI-2); professor que envia o glossário da aula (UNI-3). |
| **Dependência de Atributos** | Detalhe do cartão conforme a familiaridade com o termo (DEP-1); tempo do cartão conforme o ritmo da fala (DEP-2); modelo de STT conforme a CPU (DEP-3). |
| **Ideia escolhida (forma nova)** | **Sopro que desbota:** o cartão perde detalhe a cada vez que o termo reaparece, até virar um indicador mínimo. |
| **Técnica que gerou** | Dependência de Atributos: nível de detalhe do cartão ligado ao número de exibições do termo. |
| **Benefício** | Menos interrupção ao longo do tempo, aprendizado acompanhado e diferencial frente a ferramentas de legenda e tradução. |
| **Viabilidade** | Alta. Usa cartão, histórico e status “aprendido” existentes; regra simples, com contadores locais e calibragem no protótipo. |

## 6. Pitch escrito

O Sopro é um app local para Windows que detecta termos técnicos em inglês durante aulas e reuniões e mostra um cartão curto com tradução e definição, sem tirar o foco de quem está ouvindo. O nosso desafio é que cada cartão cobra um pouco de atenção: o benefício só compensa se a interrupção for menor do que a pesquisa manual que ele substitui.

Aplicamos as cinco técnicas do SIT ao Mundo Fechado do Sopro, usando só o que o produto já tem: pipeline de áudio, glossários, cartão, histórico e atalhos. A ideia escolhida nasceu da Dependência de Atributos. Ligamos o nível de detalhe do cartão ao número de vezes que o termo já apareceu. Na primeira vez, o cartão traz termo, tradução e definição; nas seguintes, só termo e tradução; depois, quase some. O Sopro desbota à medida que você aprende.

Com essa mudança, o produto deixa de ser um dicionário que repete sempre a mesma resposta e passa a acompanhar o aprendizado de quem o usa. Ganham os estudantes de pós-graduação e os profissionais de TI que enfrentam jargão em inglês todos os dias, porque o custo de atenção cai com o tempo. Ganha o projeto, porque nenhuma das soluções do nosso benchmarking adapta o detalhe ao que o usuário já sabe, e porque a ideia é viável hoje, com o que o Sopro já tem.

## 7. Verificação das regras e próximos passos

#### Regras da rodada

- **Forma antes da função:** cada ideia descreve a mudança de forma antes de dizer para que serve.
- **Sem consertar a ideia estranha:** SUB-3 e MUL-3 foram mantidas como estavam; a viabilidade só aparece no filtro.
- **Mundo Fechado:** todas as ideias usam componentes existentes. Duas exigem um acréscimo pequeno e foram sinalizadas: SUB-2 (captura de texto) e MUL-3 (STT em português).
- **Componentes essenciais e variáveis controladas:** Subtração mexeu em pop-up, áudio e tradução; Dependência usou só variáveis que o Sopro mede.

#### Próximos passos

- Confirmar com o grupo a lista de componentes e a ideia escolhida.
- Implementar DEP-1 no modo demonstração e medir a quebra de foco com e sem o efeito.
- Incluir no questionário uma pergunta sobre preferir cartões que reduzem o detalhe com a repetição.
- Guardar DIV-2 e UNI-3 como segundo ciclo, por usarem componentes que já existem.
- Levar DEP-1 e as demais ideias à Matriz de Ideias do Trendslattor (DEP-1 é a ideia #13 e foi a escolhida lá também).

Fontes: material das aulas “SIT: Como inovar pensando dentro da caixa” e “Atividade SIT no projeto do grupo”; README e documentação do repositório cavalcanteprofissional/sopro; board do Miro CognitAI (desk research, benchmarking, entrevistas, questionário, proto-persona e jornada). Cenário de 2026: Google Workspace Updates (22/10/2026) e Apple Newsroom (05/11/2025). Algumas páginas do board estavam ilegíveis na exportação e não foram usadas.
