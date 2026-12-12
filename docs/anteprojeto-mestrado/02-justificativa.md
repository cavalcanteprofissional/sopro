# Justificativa

## 1. Motivação

Assistentes de voz se tornaram interface comum de aprendizagem e trabalho. Quando são
*local-first*, prometem reduzir a exposição: o áudio fica no dispositivo por padrão. Mas a
promessa não encerra o problema de privacidade — ela o **desloca**:

- o **histórico longitudinal** de termos permanece local, mas é dado pessoal e pode ser
  consultado por *malware*, por outros aplicativos ou por qualquer processo com acesso ao
  banco;
- a **personalização** exige liberar estatísticas agregadas, e liberações repetidas ao longo
  do tempo compõem risco;
- o **modo híbrido** (Groq *opt-in*) envia segmentos de áudio ao provedor, criando uma
  superfície de vazamento adicional e assimétrica em relação ao modo local.

O Sopro torna esse cenário concreto e instrumentável: há captura, transcrição, detecção de
termos, histórico em SQLite e um caminho híbrido opcional. Isso permite estudar privacidade
**no artefato**, não apenas em simulação.

## 2. O que é "vazão de dados" neste projeto

"Vazão" é usada aqui como sinônimo informal de **vazamento/exposição**. Para torná-la
mensurável, operacionalizamos em três dimensões:

1. **Egresso:** quanto e o quê sai do dispositivo (bytes, áudio vs transcrição vs termos,
   frequência de envio).
2. **Retenção:** por quanto tempo e onde os dados persistem (local, nuvem, backup).
3. **Inferência:** o que um adversário consegue concluir a partir do que é liberado
   (atributo, pertinência, reconstrução parcial).

Essa decomposição evita comparações "maçã com laranja" (produto vs produto) e ancora a
comparação em **arquiteturas sob um modelo de ameaça comum**.

## 3. Lacuna e relevância

A literatura de vazamento de assistentes de voz concentra-se em plataformas centralizadas
(Alexa/Siri/Google). A literatura de LDP longitudinal do LSBD/UFC é forte, mas ainda não foi
aplicada ao **histórico de termos de um assistente local-first**. A fronteira
privacidade×utilidade, isoladamente, já é madura (surveys de LDP); a lacuna não é o *trade-off*
clássico, e sim o **tripé** aplicado a este domínio — falta medir o **egresso local↔híbrido** e
tratar a **latência** como dimensão de avaliação. A interseção é original e útil:

- **Científica:** combina medição de vazamento com garantia formal em um domínio novo.
- **Prática:** oferece um caminho para personalização privada em assistentes locais.
- **Social/legal:** dialoga com a LGPD (minimização, finalidade, segurança, transparência).

### 3.1 Motivação ético-científica

A LGPD costuma ser reduzida a um checklist de conformidade: consentimento, aviso de
privacidade, base legal. O cumprimento **formal** da lei, porém, não garante privacidade
**substancial**: modelos de negócio baseados em coleta, retenção e correlação de dados
operam com frequência em uma zona cinzenta — práticas **formalmente legais, mas eticamente
questionáveis**, nas quais finalidade e minimização viram cláusulas de contrato em vez de
restrições de arquitetura. O projeto não acusa empresas de ilegalidade; ele ataca o problema
técnico que o compliance formal não resolve.

É nesse ponto que o rigor científico faz diferença. A produção de tecnologia orientada
apenas ao retorno monetário otimiza engajamento e coleta; a pesquisa acadêmica, com método,
orientação, banca e reprodutibilidade, pode produzir **conhecimento verificável** sobre como
proteger o dado **na arquitetura** — e não apenas no Termo de Uso. O mestrado é o espaço para
essa mudança de regime: sair da entrega de produto para a construção de evidência pública e
auditável. O Sopro é o artefato que torna essa evidência possível.

## 4. Aderência ao projeto temático

O projeto temático "Privacidade de dados e aprendizagem de máquina" (sub-linha BD) pede
pesquisa na fronteira entre **gestão de dados** e **aprendizagem de máquina** com foco em
privacidade. O anteprojeto se encaixa em três frentes:

- **BD:** modelagem do histórico longitudinal, consultas de frequência, orçamento de
  privacidade, *accounting* de composição.
- **ML:** inferência de atributo, personalização a partir de histórico, avaliação empírica.
- **Privacidade:** LDP, modelo de ameaça, composição, LGPD.

## 5. Aderência à banca (colegiado MDCC)

A banca do processo seletivo é composta pelo colegiado do MDCC. Os avaliadores mais próximos
do tema e o que cada um agrega:

| Docente | Área | Aderência ao anteprojeto |
|---|---|---|
| **Javam de Castro Machado** | BD (LSBD) | LDP longitudinal, estimação de frequência, seleção DP, LGPD em BD — **núcleo do mecanismo** |
| **César Lincoln Mattos** | LOGIA (ML) | ML + consultas DP multidimensionais — **avaliação e modelagem** |
| **Windson Viana** | ES | Assistentes de voz, computação ubíqua, HCI — **uso real e percepção de privacidade** |
| **José Maria Monteiro** | BD | Gestão de dados, LGPD, dados responsáveis — **governança e ética** |
| **Angelo Brayner** | BD | Sistemas de dados, transações, *streaming*, segurança — **latência e modelo de ameaça** |
| **João Paulo Pordeus** | LOGIA | ML aplicado — **ataques de inferência** |
| **José Antonio Macêdo** | LOGIA | Ciência de dados — **análise experimental** |

O recorte foi escolhido para conversar com todos: um **mecanismo de BD** (Javam), avaliado
com **métodos de ML** (Mattos/Pordeus) em um **assistente de voz real** (Windson), com
**governança de dados** (Monteiro/Brayner).

Como parte da banca é o próprio grupo de LDP do LSBD, o texto posiciona a contribuição como
**adaptação/avaliação em domínio novo + eixo de latência**, e não como protocolo inédito —
reduz o risco de ser lido como incremental.

## 6. Por que usar o Sopro como artefato

- Já implementa o *pipeline* (captura → VAD → STT → matcher → pop-up → histórico).
- Já possui o modo híbrido (Groq *opt-in*), que é o objeto da medição de vazão.
- Já persiste o histórico longitudinal em SQLite, que é o objeto do mecanismo LDP.
- Permite avaliação realista de latência em desktop, sem depender de infraestrutura de nuvem.

O Sopro **não é a contribuição**; é o **instrumento** que dá realismo e reprodutibilidade à
pesquisa.

## 7. Riscos de não abordar o problema

- **Para o usuário:** perfilamento silencioso a partir de um histórico que ele acredita ser
  privado.
- **Para o produto:** alegações de privacidade frágeis (ex.: "o áudio nunca sai") que não se
  sustentam no modo híbrido.
- **Para a pesquisa:** perpetuação da lacuna entre garantias formais e arquiteturas
  local-first reais.

## 8. Por que o histórico de termos é um objeto de pesquisa legítimo

Poderia parecer que o problema "de verdade" é o áudio. O projeto escolhe o **histórico de
termos** por seis razões:

1. **O risco sobrevive ao áudio.** O Sopro não grava áudio por padrão, mas persiste a sequência
   de termos detectados. Se o áudio é efêmero, o histórico é **persistente, estruturado e
   consultável** — um dado pessoal que continua exposto depois que a fala acabou.
2. **É um grafo temporal de interesses, não uma lista.** A ordem, a frequência e a
   coocorrência dos termos revelam área de atuação, hábitos, projetos e mudanças de interesse.
   É exatamente o tipo de estrutura que ataques de inferência de atributo exploram.
3. **É o substrato da personalização.** Para priorizar glossário, desambiguar acepções ou
   sugerir trilhas, o assistente precisa **liberar estatísticas** do histórico. Há, portanto,
   uma tensão real entre utilidade e privacidade — não um problema inventado.
4. **É tratável formalmente.** O domínio é discreto (termos), as consultas são de frequência,
   top-k, perfil e série temporal, e a LDP se aplica diretamente. Não é preciso proteger o
   treinamento do ASR (caro e fora de escopo) para ter uma contribuição rigorosa.
5. **É mensurável e reproduzível.** Com dados sintéticos calibrados (Zipf + deriva temporal) e
   transcrições públicas, há **verdade conhecida** para medir erro, treinar o ataque e comparar
   baselines com sementes fixas.
6. **É uma lacuna real.** A literatura mede vazamento em assistentes centralizados e ataca
   ASR; a linha do LSBD domina LDP longitudinal, mas ainda não a aplicou a este domínio. A
   interseção é nova e aderente ao projeto temático.

**O que o projeto não é.** Não é um estudo de ASR, de diarização ou de biometria de voz; não
propõe um protocolo LDP inédito; não faz vigilância. É um estudo de **gestão de dados
privados**: como liberar estatísticas úteis de um histórico sensível com garantia formal,
pagando um custo mensurável de utilidade e latência.

**Formulação para a banca.** "O áudio é o começo da exposição, não o fim: o que fica no
dispositivo é um histórico de termos que descreve a pessoa. Meu objeto é esse resíduo
persistente — o dado que continua lá depois que o áudio foi descartado."
