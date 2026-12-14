# Contexto do YouTube para o agente de cortes

VoxCOM, Produção e Tecnologia. Versão 1, de 09/11/2026. Preparado para o agente de cortes do
David Paiva (pacote "Agente 8 Formatos") a partir das bases que a VoxCOM usa para publicar no
YouTube.

## 0. Como usar este arquivo

- **Este arquivo acrescenta uma camada de YouTube ao processo. Ele não muda as identidades
  aprovadas do Instagram** (formatos 1 a 9 e 11, capas, legendas, fontes, logos). Nada aqui
  autoriza redesenhar o que já foi aprovado.
- Ordem de decisão, igual à do pacote: pedido explícito atual do usuário; este arquivo para
  tudo que é YouTube; o `AGENTS.md`, o `FORMATOS_VIGENTES.txt` e a fórmula editorial para tudo
  que é Instagram e edição.
- **Cada programa tem base editorial própria. Nunca misturar padrões entre programas.** As
  regras de título, thumb e corte das seções 3 a 6 são do **Café com Ferri**. O Chora no
  Banho tem as dele (seção 8). Longevidade e Nexus Talk ainda não têm regra de YouTube: não
  aplicar as do Café, perguntar.
- Itens marcados **A DECIDIR** são decisões do Fabio. O agente não decide por ele: aponta o
  item e pergunta.
- Todo número deste arquivo tem data e origem. Número sem as duas não vale como argumento.
- Português do Brasil, sem travessão (em-dash) em texto público.

---

## 1. O que muda no processo

### 1.1 Novos destinos

| Destino | De onde sai | Situação |
|---|---|---|
| Reels (Instagram) | o processo atual, sem mudança | vigente |
| **Shorts (YouTube)** | os Reels prontos, reaproveitados, na versão YouTube (1.2) | entra agora |
| **Corte longo (YouTube)** | trecho de 8 a 20 minutos, horizontal 16:9 | A DECIDIR quem produz |

**A DECIDIR, antes de produzir para o YouTube:**

1. **Formatos com patrocinador (3 Minimal, 4 Express, 5 Allu) vão para o YouTube?** Logo de
   marca no vídeo obriga a marcar "promoção paga" no Studio, e o contrato precisa cobrir o
   YouTube. Até a decisão, esses formatos **não** ganham versão YouTube.
2. **Corte longo horizontal:** o pacote hoje é todo vertical (1080x1920). Ou ganha um formato
   16:9 novo, ou o corte longo continua sendo montado no Quickcut e só a seleção se junta.
   Até a decisão, o agente **não** inventa formato horizontal.
3. **Duração do Short:** a régua do canal é de 30 a 59 segundos (seção 5); os Reels vão até
   cerca de 90. Até a decisão, o Reel acima de 59 segundos é sinalizado, não cortado.
4. **Política nos cortes do YouTube do Café com Ferri.** O pacote tem "política fora por
   padrão". No YouTube do Café, o conflito político e de mídia é o eixo orgânico mais forte
   do canal (seções 2.4 e 3). Se política entra nas peças do YouTube, e com que limites além
   da seção 7, é decisão do Fabio. Até lá, vale a regra do pacote.

### 1.2 Rodada nova: versão YouTube (troca de trilha)

**Por quê:** a pasta `Musicas/Músicas de fundo` é quase toda de música comercial (Adele,
Beyoncé, Bad Bunny, Billie Eilish, Ace of Base, trilha de filme). No YouTube, isso gera
reivindicação de direitos (Content ID) e a monetização do vídeo vai para o dono da música ou
o vídeo é bloqueado. Ter o arquivo no computador não é licença.

**Onde entra:** depois da revisão do corte aprovado, só nas peças que vão para o YouTube.

**Regras da rodada:**

- A trilha da versão YouTube vem **só** de `Musicas_YouTube/`, montada a partir da
  **Biblioteca de áudio do YouTube Studio** (Studio > Biblioteca de áudio). Preferir faixas
  com "atribuição não obrigatória".
- Cada faixa tem uma linha em `Musicas_YouTube/catalogo.csv`, com estas colunas:
  `arquivo, nome, artista, clima, ritmo, licenca, exige_atribuicao, texto_atribuicao, baixada_em`.
  Faixa sem linha no catálogo não entra.
- A escolha segue a lógica que o pacote já usa: assunto, ritmo e emoção, faixa diferente por
  corte do lote, voz em primeiro plano, mesmas referências de volume do formato.
- **Nunca** usar a pasta de músicas do Instagram na versão YouTube, nem misturar as duas.
- Se a faixa exige atribuição, o `texto_atribuicao` vai para o manifesto (1.4); a descrição do
  YouTube recebe o crédito.
- O arquivo final se chama `corte_youtube.mp4`, na mesma pasta do corte.
- **Mesmo com a trilha certa, não prometer zero reivindicação.** Trecho de TV, vídeo ou música
  dentro do próprio episódio também gera reivindicação.

### 1.3 O que cada corte passa a guardar

Para a troca de trilha ser um render de minutos, e não uma edição nova, cada corte guarda:

| Arquivo | O que é |
|---|---|
| `projeto/edl.json` | a receita do corte, no modelo de `Modelos_de_trabalho/edl.json`, **com o campo `musica` preenchido** |
| `projeto/voz.wav` | a voz tratada, já sem respiração inicial e com os cortes finais, **sem trilha** |
| `projeto/legendas.ass` | a legenda queimada da versão final |

Corte antigo sem esses arquivos não tem troca rápida de trilha: precisa ser refeito.

### 1.4 Manifesto do lote

Um `delivery_manifest.json` por lote, com uma entrada por corte:

```json
{
  "programa": "Café com Ferri",
  "episodio": "Nome do convidado, data de gravação",
  "link_episodio_youtube": "https://www.youtube.com/watch?v=...",
  "cortes": [
    {
      "codigo": "S1",
      "titulo_de_trabalho": "S1 O fio condutor deste corte",
      "pasta": "entregas/01_Tema",
      "formato": "2",
      "destinos": ["reels", "short"],
      "trechos_do_bruto": [{ "inicio": "00:12:23.4", "fim": "00:13:05.1" }],
      "duracao_final_seg": 41.7,
      "trilha_instagram": "arquivo.mp3",
      "trilha_youtube": "arquivo.mp3",
      "texto_atribuicao": "",
      "convidado": "Nome",
      "falantes": ["Nome", "Rafael Ferri"],
      "primeira_frase": "texto literal",
      "ultima_frase": "texto literal",
      "estado": "para revisão"
    }
  ]
}
```

**O título de trabalho é a chave de tudo.** Ele vira o nome do arquivo e o nome do upload no
YouTube, e é por ele que cada vídeo é achado no Studio para ser preenchido. Regras:

- Começa com o código: `C1`, `C2` para corte longo; `S1`, `S2` para Short.
- Sem caractere que quebra nome de arquivo no Windows: nada de dois pontos, barra vertical,
  barra, interrogação ou aspas.
- Não é o título final do YouTube. O título final é escrito na embalagem (seção 1.5).

### 1.5 Quem faz o quê depois da entrega

| Etapa | Quem |
|---|---|
| Seleção, montagem, legenda, mixagem, capa do Reel, versão YouTube, manifesto | agente de cortes |
| SEO completo do YouTube: título final, thumb title, descrição, capítulos, tags, playlist | lado da VoxCOM (Claude), a partir do manifesto e da transcrição |
| Documento para o time de design montar as thumbs dos cortes longos | lado da VoxCOM |
| Upload no YouTube, com o título de trabalho idêntico como nome | operador (por enquanto manual) |
| Preenchimento de cada vídeo no Studio depois do upload | lado da VoxCOM |
| Agendamento | **sempre do operador.** Nenhum vídeo é programado pelo processo |

O agente de cortes não publica, não agenda e não sobe vídeo.

### 1.6 Dados antes de selecionar

O ChatGPT tem o conector **Banco do canal** (só leitura). Ele traz o catálogo de YouTube do
Café com Ferri, do Flow Podcast e do Market Makers, com views e likes por dia de coleta, a
carga de CTR do Studio de 27/07/2026 e a tabela `cortes`. Usos no processo:

- **Não repetir corte:** antes de fechar a seleção, procurar o convidado e o assunto em
  `yt_videos` (títulos e datas) e na tabela `cortes`.
- **Régua do canal:** que cortes recentes engajaram mais (likes, comentários), e com que
  duração. Seguir os avisos do guia do banco, principalmente a seção 2 deste arquivo.
- **vidIQ:** bom para concorrente, busca e transcrição. Os dados privados (views engajadas,
  origem do tráfego) só existem para o Café com Ferri, que é o canal autorizado.

Ainda não estão no conector: Instagram, Chora no Banho, Longevidade e Nexus Talk.

---

## 2. Como ler os números do YouTube

### 2.1 Existem dois números, e os dois estão certos

| | **Número de fora** | **Número de dentro** |
|---|---|---|
| Para quem | patrocinador, mídia kit, proposta comercial | decisão editorial |
| Qual é | **view pública**, como o YouTube mostra | **view orgânica**, sem Google Ads |
| Outubro de 2026, canal inteiro | **9.277.363** | **1.261.784** (13,6%) |

Origem: vidIQ Analytics, origem de tráfego, outubro de 2026, medido em 01/11/2026.
Número de dentro (anúncio, orgânico, CTR) **nunca** entra em material para patrocinador.

### 2.2 A contagem de view mudou em 24/08/2026

O YouTube passou a contar a view pública **a partir do primeiro frame**, inclusive autoplay
no feed. A contagem antiga virou **views engajadas**. CTR, retenção e monetização não mudaram.

- Vídeo publicado **até 23/08/2026**: a view pública é comparável à antiga.
- Vídeo publicado **de 28/08/2026 em diante**: para decisão editorial, usar views engajadas
  (vidIQ Analytics). Nunca a view pública.
- **24 a 27/08/2026**: zona sem veredito, não usar para calibrar nada.
- Medido no canal (01/11/2026, n=22): no corte, a view pública é **7,2 vezes** a engajada.
- Para o Short, a mudança não afetou: a view pública segue comparável ao histórico.

### 2.3 Anúncio: o canal é muito impulsionado

- Em outubro de 2026, **86,4%** das views públicas do canal vieram de anúncio (Google Ads).
- Anúncio infla view, mas não infla like nem comentário. **"Os mais vistos" do canal são, na
  maioria, anúncio.** Copiar o que eles têm é copiar mídia paga.
- O veredito de anúncio se dá pela **origem do tráfego** (`ADVERTISING`), não por proxy. Likes
  por mil views só levanta suspeita.
- Dez vídeos levaram 99,5% do anúncio de outubro, todos de autoajuda, mentalidade, disciplina
  ou fitness. Os maiores orgânicos do mês, com zero anúncio, são Bolsonaro (duas vezes), Lula,
  Daniella Marques, Cela Lopes, bets e drogas de emagrecimento.

### 2.4 De onde vem o orgânico (outubro de 2026)

| Entrada | Fatia do orgânico |
|---|---|
| Feed de inscritos | **70,6%** |
| Link externo | 8,4% |
| Busca | 7,9% |
| Sugeridos | 7,7% |
| Outros | 5,4% |

Busca é **1,1% do total** do canal: tag é campo obrigatório, não alavanca. O esforço vai para
thumb, título e sugeridos, nessa ordem.

### 2.5 O que o banco não sabe

- **CTR e impressões:** só existem na carga do Studio de 27/07/2026 (497 vídeos). Nada mais novo.
- **Corte e episódio estão juntos** no campo `formato` (`full`). Separação por duração: corte
  de 200 a 904 segundos, episódio de 4.846 a 7.327 segundos; cortar em 1.800 segundos separa os
  dois. É heurística, e a resposta precisa dizer isso.
- **Perfil de público** está contaminado pela mídia paga e não vale para decisão.
- A tabela `cortes` tem 14 apostas (episódio da Daniella Marques, 23/07/2026) que nunca foram
  ligadas ao vídeo publicado.

---

## 3. Café com Ferri no YouTube: o que o canal é

- **Canal:** Podcast Café com Ferri, `@podcastcafecomferri`, channel ID
  `UCjt5Mt-yVu_R8LfuiLcd5KA`. **7.870.000 inscritos** (banco do canal, coleta de 09/11/2026).
- **Apresentadores:** Rafael Ferri (fundador) e Felipe Corleta.
- **Tese:** conversa longa com quem decide ou influencia decisão, cobrando substância e
  contraditório em vez de dar palco.
- **Tom:** direto e cobrador sem ser hostil. As melhores falas costumam nascer fora da pauta.
- **Nicho:** entrevista longa de política e economia, com faixa recorrente de desenvolvimento
  pessoal, mentalidade e fé.
- **Princípio:** o episódio completo é o destino; corte e Short são peças de descoberta.

| Etapa do funil | Quem é | Formato | O que a peça pode assumir |
|---|---|---|---|
| Topo | nunca ouviu falar do canal | Short | nada: funciona isolado |
| Meio | interessado no tema | corte longo | interesse no tema, não no canal |
| Fundo | inscrito fiel | episódio, ao vivo | conhece o canal |

**Mitos do público** (alvo legítimo de título; o alvo é a crença, nunca a pessoa):

1. Programa social faz vagabundo: quem recebe benefício acomoda e não quer mais trabalhar
2. Quem aposta em bet é porque não tem juízo, e é falha de caráter da pessoa
3. O problema do Brasil é imposto alto

Regra que nasceu de erro real: "programa social faz vagabundo" foi aceito; "quem recusa
emprego é vagabundo" foi recusado. A crítica desse público é à política pública, não à pessoa.

---

## 4. Corte longo do YouTube (Café com Ferri)

### 4.1 Por que ele precisa mudar

- O corte foi **81% da produção de outubro de 2026** (22 de 27 vídeos) e é o formato de
  **menor alcance** do canal: mediana de 1.155 views engajadas (28/09 a 31/10/2026, n=22).
- Engajamento do corte caiu cerca de um terço depois de 24/08 (18,1 contra 26,3 likes por mil).
- O que salvou cortes em 2026: **confissão em primeira pessoa com adversário nomeado** (Sikêra
  Júnior, 07/08/2026: 145.111 e 142.208 views). Mesmo convidado, assunto diferente, resultado
  vinte vezes diferente (Renato Cariani, agosto de 2026: de 861 a 20.732 views).
- **Abstração moral mata:** cortes de autoajuda e filosofia abstrata rendem **6,5 vezes menos**
  que os vizinhos da mesma semana (Cortes do Inteligência, 20 a 27/08/2026, n=15 contra 35).

### 4.2 Duração

- **Piso de 8 minutos (480 segundos):** abaixo disso o YouTube não põe anúncio no meio
  (mid-roll). Regra da plataforma, verificada em 27/07/2026.
- **Alvo de 10 a 16 minutos, teto de 20.** Nos 173 cortes orgânicos campeões dos canais de
  política, debate e fé, a mediana é 16min15 e só 6,9% ficam abaixo de 8 minutos (27/08/2026).
- CTR por duração no canal (carga de 27/07/2026): 5 a 10 minutos **2,87%** (n=67), 10 a 15
  minutos 2,33% (n=74); as faixas extremas têm amostra pequena demais (n=8 e n=2).
- Se o argumento fecha curto, **abrir a janela** (a pergunta que provocou, a réplica, o segundo
  exemplo). Nunca esticar artificialmente nem entregar curto com ressalva.
- Corte de dois temas só com fio condutor comum, momento mais forte primeiro; o título lidera
  um tema só.

### 4.3 Bordas e abertura

- **A janela fecha em fronteira de frase, nunca de segmento da transcrição.** Usar o fim de
  frase da transcrição (`eos`) e o intervalo real até a palavra vizinha. Silêncio sozinho não
  serve: gente respira no meio da frase.
- Tempos em **décimo de segundo** (`hh:mm:ss.d`). Com segundo inteiro, 16 de 38 bordas do lote
  do Glauber Mota comeram palavra ou puxaram fala vizinha.
- **A abertura é a decisão, não a duração.** Se a primeira frase começa com "então", "mas",
  "por um lado", "só que", ou é pergunta administrativa ("vou fazer uma pergunta rápida"), a
  janela está no lugar errado.
- **Primeira frase entendida por quem não viu nada:** sujeito, assunto nomeado, sem depender de
  fala cortada. Frase de conclusão vai no fecho, não na abertura.
- **Merchan e abertura de presentes no meio do episódio não entram em corte.** Conferir o que há
  antes e depois da janela.
- O título só promete o que a janela entrega.
- **Reservar os 20 segundos finais:** a tela final do YouTube ocupa os últimos 5 a 20 segundos.

### 4.4 Classificação de cada candidato (para o YouTube)

| Eixo do momento | O que é |
|---|---|
| conflito | acusa, contrapõe, expõe assimetria (o mais forte do canal) |
| revelação | dado ou história que o público não tinha |
| humano | bastidor, afeto, o que se manda no grupo da família |
| construção | explica a solução ou o mecanismo; bom para corte, ruim para Short |

E a quem serve: `núcleo` (tese, profundidade), `casual` (assunto reconhecível), `novo` (isca:
história, número absurdo, nada que dependa de contexto). Declarar a contagem do lote: lote
inteiro de núcleo não traz ninguém, lote inteiro de isca não segura ninguém.

**Quantidade:** sai da densidade do episódio. Episódio de uma hora e meia denso rende de 4 a 6
cortes longos e de 3 a 5 Shorts.

---

## 5. Short do YouTube (Café com Ferri)

- **É aposta, não método.** O canal não tem régua própria de Short. O único caso orgânico
  comprovado é "Você vive ou sobrevive no Brasil?" (10/08/2026): 581.288 views pelo feed de
  Shorts, zero anúncio. É n=1.
- **O Short está parado desde 14/09/2026** (0 em outubro de 2026).
- **Duração da régua: 30 a 59 segundos.** Ver o item A DECIDIR 3.
- **O que decide o Short é o texto dos dois primeiros segundos**, não thumb, descrição ou tag:
  no máximo 5 palavras, duas linhas, no terço superior (a interface do YouTube ocupa o rodapé),
  e não repete o título.
- Short começa pela resposta, sem rampa. Trecho que precisa de três minutos de contexto não
  vira Short.
- Short não tem tela final (exige vídeo de 25 segundos ou mais e não se aplica ao formato). A
  ligação com o episódio é o recurso "vídeo relacionado" do Studio.
- **Medir a origem desde o primeiro dia:** três Shorts do canal são impulsionados por anúncio;
  Short sem origem conferida não vale como caso orgânico.

---

## 6. Título, thumb e embalagem (Café com Ferri)

### 6.1 O teste do desconhecido, antes de qualquer regra

**Por que alguém que nunca ouviu falar do convidado nem do programa clicaria nisso?** Se a
resposta depende de já ter visto o vídeo, está vago. O texto traz um fato inteiro, com sujeito,
coisa concreta e tensão, dito dentro do próprio vídeo.

- Reprova: "JANELA ABERTA", "O ROSTO É FALSO".
- Passa: "ADVOGADO ESCONDEU UMA ORDEM PARA A IA DO JUIZ".
- **Convidado pouco conhecido não é gancho.** O tema puxa o clique; o nome vai pequeno, junto
  com o que ele faz.
- **Tamanho não é o objetivo.** Curto e vago é pior que maior e concreto.

### 6.2 O que domina o nicho hoje (medido em 27/08/2026)

273 cortes orgânicos campeões de 7 canais de corte:

| Padrão do título | % |
|---|---|
| Descritivo (TEMA, CONVIDADO, sem gancho) | 24,2% |
| **Ruptura emocional** (perdeu a linha, clima esquentou) | 19,4% |
| **Confronto nomeado** (X contra Y, encurrala, refuta) | 15,8% |
| Pergunta polarizada | 11,7% |
| Revelação | 11,4% |
| Resto | 17,5% |

**Confronto nomeado mais ruptura emocional: 46,1%, contra 24,2% do descritivo.**

| Medida (cortes campeões, n=273) | Valor |
|---|---|
| Palavras, mediana | **9** (p25 7, p75 11) |
| Em caixa alta | 91% |
| Com nome próprio | 60% |
| Com interrogação | 18% |
| Com reticências | **4%** (e 16% entre os piores: reticência é sinal de título fraco) |

**Molde do corte:** `NOME + verbo de conflito + objeto concreto`, cerca de 9 palavras, nome na
primeira metade **só quando o nome vale alguma coisa**. No Flow, título com nome conhecido
rendeu mediana de 1.330.771 views (n=37); com cargo e empresa de desconhecido, 37.391 (n=22);
com tema puro, 582.037 (n=9).

**Antipadrões (recusar):**

- Abstração moral e autoajuda: legado, propósito, mentalidade, disciplina, ciclo vicioso.
- Pergunta genérica sem tensão real.
- Sujeito institucional no lugar de pessoa (programa, cargo, sigla, empresa).
- Rótulo de nicho ideológico em vez da palavra que o espectador usa para falar de si:
  "trabalhistas contra libertários" morre; "1 patrão contra 30 demitidos" faz 10 milhões.
- Nome de convidado desconhecido colado no fim, depois de travessão.
- Descrição de trajetória ("DE MINISTRO A CEO") e detalhe técnico que exige contexto.
- **O alvo é a crença, nunca o espectador:** "O FILHO NÃO VEM PRIMEIRO" morde; "SEU FILHO NÃO
  VEM PRIMEIRO" acusa quem assiste e não morde.

### 6.3 Thumb title (texto da capa do corte longo)

- É a decisão de maior impacto do pacote.
- Duas opções por corte: uma principal e uma alternativa para teste A/B.
- **Não repete o título.** Se o título leva o pico do corte, a thumb pega o segundo pico. O
  conflito nomeado é obrigatório em pelo menos um dos dois.
- Sem regra de 3 a 6 palavras (derrubada em 27/08/2026): a mediana do nicho é 9.
- Duas ou três palavras marcadas em cor, como o nicho monta.
- O que a capa promete precisa estar dentro do vídeo.
- A capa do corte longo do YouTube é **horizontal (16:9, 1280x720 ou maior)** e é montada pelo
  time de design.
  A capa vertical do Reel continua a do formato aprovado. O agente pode sugerir frames
  horizontais (rosto nítido e expressivo, do próprio trecho) para o documento do design.

### 6.4 Moldes no ar (lidos em 21/08/2026)

| | Corte longo | Short |
|---|---|---|
| Estrutura do título | `gancho: Nome do convidado \| Corte` | `gancho: benefício`, sem sufixo |
| Descrição | 2 a 3 linhas de resumo; "Este é um corte do episódio completo com <Convidado> no Café com Ferri."; "▶️ Episódio completo: <link>"; capítulos | gancho em 1 ou 2 linhas; "<Convidado> no Café com Ferri."; "▶️ Episódio completo: <link>" |
| Link do episódio | **obrigatório, trava a entrega** | **obrigatório** desde 21/08/2026 |
| Capítulos | sim: mínimo de 3 (regra da plataforma), régua do canal 5 | não |
| Tags | 11: `café com ferri`, `Podcast café com ferri`, `podcast café com ferri`, `cortes café com ferri`, convidado, 4 a 6 de assunto, 1 de cauda longa | 6: `café com ferri`, `Podcast café com ferri`, sobrenome do convidado, `podcast` + sobrenome, 2 de assunto |
| Playlist | `CORTES PODCAST`, só | `SHORTS`, só |
| Tela final | o episódio completo de origem, sempre | não se aplica |
| Card | no momento em que o assunto do episódio é citado | não se aplica |
| Patrocinadores na descrição | não | não |

Regras de escrita que valem em todo formato:

- Sem travessão. Vírgula, dois pontos ou parênteses.
- **Nenhum texto vai ao Studio com colchete de espaço reservado** (`[Nome do convidado]`,
  `[patrocinadores]`): é a origem de mais de cem descrições publicadas com marcador visível.
- Nunca `<` nem `>` na descrição: o YouTube recusa e o Studio trava sem avisar.
- Número destruído pela transcrição automática (remédio, valor, cargo, data) não entra em texto
  público sem confirmação.
- **Cargo do convidado se confere em fonte externa.** Briefing e título antigo não são fonte. Em
  ano eleitoral o cargo muda no meio da semana.
- Título específico o bastante para não servir a outro vídeo.

### 6.5 Regras da plataforma (gravadas no banco, verificadas em julho de 2026)

| Regra | Valor |
|---|---|
| Anúncio no meio (mid-roll) | vídeo de 8 minutos (480 s) ou mais |
| Capítulos | no mínimo 3, em ordem, o primeiro em 00:00; cada um com 10 s ou mais. **Se uma condição falhar, o YouTube ignora a lista inteira sem avisar** |
| Título | limite de 100 caracteres (ideal até 70; nome do convidado nos primeiros 60) |
| Descrição | limite de 5.000 caracteres |
| Tela final | ocupa os últimos 5 a 20 segundos; exige vídeo de 25 s ou mais |

---

## 7. Regras de política: o que o YouTube permite e o que limita

Base: as políticas da central de ajuda do YouTube lidas em 10/09/2026, na auditoria do catálogo
inteiro do Café com Ferri (1.401 vídeos). Naquela auditoria, 28 vídeos (2% do catálogo) foram
corrigidos. Elas valem para **título, descrição, tags, capa e texto queimado no vídeo**.

### 7.1 O que pode derrubar o vídeo (remoção)

- **Desinformação eleitoral.** A política cita nominalmente as eleições presidenciais
  brasileiras de 2014, 2018 e 2022 e proíbe alegação falsa de que houve fraude ou de que o
  resultado certificado foi falso. Exemplos corrigidos: "TSE Tomou as Eleições e Tomará
  Novamente", "TEVE Fraude?", tag "fraude eleitoral 2022".
- **Discurso de ódio.** Religião, etnia, sexo e classe social são atributos protegidos. O
  contexto precisa estar **no vídeo**, na imagem ou no áudio; título e descrição não bastam.
  Exemplos corrigidos: generalização sobre judeus com "terrorismo"; "elas são fáceis porque são
  pobres" como afirmação no título, sem aspas nem atribuição.
- **Desinformação médica.** Proibido dizer que vacinas não previnem doença; vale para vídeo,
  descrição e comentário. Exemplo corrigido: "VACINAS, MÍDIA E MENTIRAS".
- **Link para site de aposta não certificado** (política de links externos).

### 7.2 O que limita anúncio ou é isca

- **Palavrão no título ou na capa limita a receita**, mesmo moderado. Exemplos corrigidos:
  "filhas da p*ta", "P#TO", "SEJA FOD#!".
- **Título que não corresponde ao vídeo** é metadado enganoso (spam): "FILME Adulto" num vídeo
  sobre vender celular a taxista; "Prostituição por Dinheiro" num vídeo sobre masculinidade.
- **Promessa de enriquecer rápido** ("Fórmula Secreta para Ficar Rico Rapidamente!").
- **Tag sexual explícita** fora de contexto.

### 7.3 Evasão de filtro

**Nunca escrever palavra mascarada:** "Lul4", "Bolson4ro", "C0vid", "B@ndido", "N@ZISM*". No
YouTube não é infração, mas é o padrão que derrubou a conta do TikTok do canal e não ajuda em
busca nenhuma.

### 7.4 O que é permitido (não censurar à toa)

- **Crítica política forte** ("Lula destruiu as contas", "STF corrompido"). Opinião política
  não é atributo protegido e criticar instituição é permitido. Pode limitar anúncio em alguns
  casos, mas não é infração.
- **Tema sensível com contexto e em forma de pergunta** (drogas, crime organizado, guerra), com
  convidado nomeado.
- Afirmação forte do convidado vai **atribuída**: "segundo ele", "na avaliação dela". Quem
  responde pelo título é o canal.

### 7.5 Quando o risco está no áudio

Se a fala problemática está no próprio corte (fraude em eleição certificada, vacina, ódio a
grupo protegido), **trocar o título não resolve**: só reduz a exposição. Duas regras:

- Não escolher o trecho como corte por causa dessa fala, e não usá-la no título nem na capa.
- Se o trecho for importante mesmo assim, sinalizar com o minuto exato e deixar a decisão para o
  Fabio.

### 7.6 Restrição eleitoral (2026 é ano de eleição)

Sempre que o convidado for pré-candidato ou candidato declarado, em qualquer formato:

- Nenhum impulsionamento pago do episódio, dos cortes ou dos Shorts.
- Peça enquadrada como jornalismo e entrevista, nunca como campanha.
- Sem pedido de voto em nenhuma peça, inclusive na legenda do post e na legenda sugerida ao
  convidado.
- Enquete só sobre negócio ou conteúdo, nunca intenção de voto.
- Base legal: Lei 9.504/97 e Resolução TSE 23.610/2019.
- **Na ficha do candidato a corte, registrar o risco eleitoral do convidado** (pré-candidato,
  candidato, ligado a campanha ou nenhum).

### 7.7 Classificação de conteúdo no Studio (preenchida pelo lado da VoxCOM)

Para o agente saber o que sinalizar na ficha de cada corte:

- O questionário tem dez categorias, cada uma com **três níveis**. O nível 1 de "discurso de
  ódio e depreciativo" (crítica não ofensiva a grupo ou opinião) **não limita anúncio** e é a
  resposta honesta para pauta de costumes. A resposta é **irreversível** depois de enviada.
- Palavrão ocasional é "linguagem imprópria", nível mais brando. Palavrão nunca vai no título
  ou na capa. Prática dos pacotes recentes (Lásaro do Carmo, 26/10/2026): **nenhum corte abre
  com palavrão nos primeiros segundos**; quando a abertura tinha, a janela mudou.
- Por isso a ficha de cada corte registra, com o minuto: palavrão, crítica a grupo, tema
  médico, eleição, violência, conteúdo sexual.

---

## 8. Outros programas

### Chora no Banho (Bella Falconi e Camila Leite)

Tem base própria. **O padrão do Café com Ferri não vale aqui** (perguntas, títulos, thumbs).

- Título: `Convidado: a tese ou a pergunta do episódio | Chora no Banho`, até 70 caracteres.
  Nome na frente quando o convidado tem busca própria; convidado pouco buscado, o tema lidera.
- Thumb: de 3 a 6 palavras, uma principal e uma alternativa A/B, sem repetir o título. Frase
  dita no episódio, entre aspas, funciona bem (é conversa íntima).
- Nome certo: Bella Falconi (nunca "Isabella", "Falcone", "Falconni") e Camila Leite. O ASR
  escreve "Hora no Banho" no lugar de Chora no Banho.
- Proibido de vez: casa de apostas como patrocinadora.
- A Fundação e a Base Editorial do programa estão em rascunho; o que está "A DECIDIR" espera as
  hosts.

### Longevidade e Nexus Talk

**Ainda não existe regra de YouTube para os dois.** Não aplicar as regras do Café com Ferri.
Para a seleção e a edição, valem os formatos 6 e 8 aprovados no pacote. Para o YouTube,
perguntar ao Fabio.

---

## 9. Checklist da peça que vai para o YouTube

- [ ] Programa identificado e regras do programa certo aplicadas
- [ ] Item A DECIDIR da seção 1.1 resolvido para esta peça, ou peça fora do YouTube
- [ ] Trilha da versão YouTube vinda do catálogo, faixa diferente por corte, atribuição registrada
- [ ] Receita (`edl.json`), voz (`voz.wav`) e legenda (`.ass`) salvas
- [ ] Título de trabalho com código e sem caractere proibido
- [ ] Corte longo: entre 8 e 20 minutos, aberto e fechado em fim de frase, sem merchan dentro
- [ ] Short: texto dos dois primeiros segundos definido, até 5 palavras, terço superior
- [ ] Primeira frase entendida por quem não viu o episódio
- [ ] Nada da seção 7.1 no título, na capa ou no texto queimado; nada de palavra mascarada
- [ ] Risco eleitoral do convidado registrado
- [ ] Ficha com palavrão, crítica a grupo, tema médico, eleição e violência, com o minuto
- [ ] Corte conferido contra os já publicados (conector Banco do canal)
- [ ] Manifesto do lote preenchido
- [ ] Nada publicado, agendado ou enviado: entrega para revisão

---

## Origem deste arquivo

Compilado em 09/11/2026 das bases que a VoxCOM mantém para o YouTube: base do canal Café com
Ferri (remedida em 27/08 e 01/11/2026), base estratégica (21/08/2026, seções revistas em
27/08/2026), moldes de publicação (21/08/2026), regras de corte (27 e 28/07/2026), decisão de
cortes (21/08/2026, correções de 03/09 e 08/10/2026), auditoria de políticas do YouTube
(10/09/2026), regras da plataforma no banco (27 e 28/07/2026), skill de publicação do Chora no
Banho e os aprendizados do cofre sobre gancho e título (30/10 e 05/11/2026). Quando uma regra
daqui mudar na base, a base vale e este arquivo precisa de nova versão.
