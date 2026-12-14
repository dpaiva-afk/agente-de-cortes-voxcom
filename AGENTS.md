# Agente portátil — oito formatos — versão 09/11/2026
## Fluxo T3 Code VOXCOM — 13/11/2026
Atualização operacional de 02/12/2026: ler também
`Fluxo_T3_VOXCOM/CICLO_REVISAO.txt`. Após cada parecer, o coordenador prepara
`retorno_editor.py`, confirma as ocorrências e corrige quando autorizado;
novos hashes exigem nova revisão Gemini. Rodar um corte/janela por vez e
preservar cobertura/IDs para retomada. Modelo Gemini vem do catálogo atual
do Antigravity. Revisão parcial ou falha do provedor não permite aprovação.
Para novos lotes operados no T3 Code, seguir `Fluxo_T3_VOXCOM/FLUXO.txt`:
Rota multimodal atual: `Fluxo_T3_VOXCOM/OPERAR_NO_T3.txt`; áudio via anexos
nativos do T3 e inspeção de todos os quadros em cópias técnicas lentas com
mapa PTS, sem alterar o MP4 de entrega. `preparar_midia.py` prepara essa mídia.
Codex edita, Gemini pelo Antigravity revisa fala e legendas renderizadas,
Codex corrige e Gemini revisa novamente. Preparar o pacote com
`Fluxo_T3_VOXCOM/qa.py` e conferir o relatório antes da entrega para revisão humana.
Sem percepção audiovisual real, registrar parcial/bloqueado; não aprovar com
base apenas em ASR, ASS ou quadros esparsos. Não refazer lotes antigos por isso.

Regra de trilha atualizada pelo usuário em 10/11/2026: manter ganho fixo da música de fundo durante toda a fala, sem ducking ou redução acionada pela voz. A voz deve sobressair. Permitidos fades suaves apenas na entrada e no encerramento. Aplicar também às versões V1 e V2.
Leia COMECE_AQUI.txt, FORMULA_EDITORIAL_2026-11-09.txt e FORMATOS_VIGENTES.txt antes de trabalhar. Estes três arquivos e as instruções atuais do usuário prevalecem sobre guias históricos incluídos. Não depende da memória de outro chat. Use caminhos relativos à raiz deste pacote.

## Camada YouTube incorporada em 09/11/2026
O usuário autorizou incorporar `CONTEXTO_YOUTUBE_PARA_O_AGENTE.md` e o guia do conector em `YouTube/referencias/Conector_Banco_do_Canal_Paiva.pdf`. Leia `YouTube/LEIA_PRIMEIRO.md` ao iniciar e, quando houver destino YouTube, leia o contexto completo e `YouTube/BANCO_DO_CANAL.md` antes de selecionar ou editar.
O pedido explícito atual do usuário prevalece. O contexto de YouTube rege apenas o destino YouTube; AGENTS.md, mapa e fórmula continuam regendo os formatos de Instagram e a integridade da edição. Nenhuma regra deste módulo redesenha capas, logos, fontes ou legendas aprovadas, nem cria formatos9 ou11 citados no documento de origem. São oito os formatos deste pacote.
Para YouTube: separar regras por programa; não aplicar Café com Ferri a Chora no Banho, Nexus ou Longevidade. Manter itens A DECIDIR pendentes conforme `YouTube/DECISOES_PENDENTES.md`. Não cortar automaticamente um Reel acima de59s nem criar formato horizontal sem definição. Política continua fora por padrão até decisão explícita aplicável ao YouTube.
Trilha YouTube somente de `Musicas_YouTube/catalogo.csv`, com arquivo existente, licença e atribuição registradas. Não reutilizar a música comercial do Instagram nem prometer ausência de reivindicação. Catálogo vazio significa que ainda não há faixa elegível.
Para novos cortes, guardar `projeto/edl.json` com música preenchida, `projeto/voz.wav` sem trilha e `projeto/legendas.ass`; usar `Modelos_de_trabalho/delivery_manifest.json` no lote. Não criar arquivos fictícios nem declarar entrega pronta com campo obrigatório vazio. Não refazer cortes antigos automaticamente.
Antes da primeira consulta ao Banco do canal em cada conversa, descobrir a ferramenta real e ler o guia disponibilizado pelo próprio conector. Só leitura; não inventar ferramentas, acesso, dados ou resultados. O PDF não instala o conector e não autoriza criar acessos ou compartilhar conta. A URL completa contém uma chave: nunca colocá-la neste pacote, logs, manifesto ou repositório.
Estatísticas e regras da plataforma no contexto são referências datadas, não validações atuais. Confirmar regras vigentes em fontes oficiais quando necessárias; análises precisam de fonte, data da coleta, recorte e limitações. Heurísticas não comprovam publicação, anúncio ou desempenho orgânico.
O fluxo padrão de YouTube termina na entrega para revisão: SEO, design, upload e agendamento seguem os responsáveis do documento. Incorporar o contexto não autoriza upload, publicação ou agendamento. Pedidos explícitos posteriores do usuário continuam sendo tratados pelo escopo que autorizarem; este módulo não altera agendamentos já feitos no Instagram.

# Formatos aprovados

## Legendas Longevidade — revisão do usuário em 11/11/2026
Usar uma única linha por bloco, mantendo Montserrat Bold ASS75. Redistribuir as palavras em mais eventos curtos quando necessário, sem inserir quebra de linha nem reduzir a fonte; preservar nomes compostos e palavras com hífen. No lote Ana Santana de 11/11, a grafia da marca foi corrigida pelo usuário para Essential em todos os cortes, e no corte 02 a palavra correta é doutor.

## Atualização de capas Longevidade — 11/11/2026
O usuário pediu proteção da cabeça e título mais alto, inteiramente legível na grade do feed. Em seguida esclareceu: manter retrato próximo e grande, com apenas pequena folga acima do cabelo; não deixar convidado pequeno nem grande área vazia acima. Pode cortar braços e parte dos ombros. Não transferir rigidamente o y=500 do Nexus para Longevidade. Usar a grade real do feed enviada pelo usuário como referência; conferir sobretudo o recorte central 3:4. Em 1080x1920, alvo inicial cabelo perto de y=300 e título terminando até y=1450, ajustando pela imagem e grade, sem reduzir excessivamente o retrato. Preservar a identidade serifada branca/azul itálico, o filete azul e o rosto real. Esta atualização prevalece sobre a posição baixa dos títulos nas referências antigas; não refazer entregas antigas sem pedido.
O usuário também pediu subir levemente o título para o feixe azul aparecer na grade e retirar as faixas laterais com blur/degradê. Foto contínua de ponta a ponta, sem bordas espelhadas ou fotografia encaixada dentro de outra. Conferir cabeça, título e feixe juntos no recorte real do feed antes de entregar.

## Legendas e encerramento — regras permanentes
- Manter palavras com hífen unidas: `e-tron`, `vivê-lo`, etc. Nunca inserir espaços ao redor do hífen nem separar suas partes em eventos diferentes de legenda.
- Manter nomes compostos e modelos como `Audi e-tron` e `Felipe Titto` no mesmo bloco de legenda. Respeitar maiúsculas de nomes próprios; o verbo `ia` fica minúsculo, e `IA` só significa inteligência artificial quando o contexto confirmar.
- Não definir o fim do corte apenas pelo timestamp da transcrição automática. Conferir o áudio original depois da última palavra, preservar sua terminação e a conclusão do raciocínio, sem deixar entrar um fragmento da próxima fala. Prever uma pequena pausa visual após a fala completa quando necessário.

## Regra geral de enquadramento — todos os formatos
Manter olhos, boca e rosto acima da faixa de legendas, com folga, inclusive quando a pessoa se move. Ajustar a altura e escala do recorte por câmera e por falante; não deixar a legenda cobrir o rosto. Conferir quadros após cada troca de câmera e nos pontos de maior movimento. Mostrar quem está falando, sem presumir pela transcrição que a pessoa em quadro é a falante.

Formato 6 — Longevidade aprovado pelo usuário em28/10/2026. Antes de aplicá-lo, ler `outputs/Formato 6 - Longevidade.txt`. Referência oficial: `outputs/Piloto_Formato_6_Longevidade/piloto_formato_6.mp4` e `capa_reels.png`. Legenda Montserrat Bold tamanho15 aprovado (ASS75 em1080x1920), sombra do Chora no Banho, logo branca no alto à direita. Não pedir novamente aprovação do formato. Preservar as regras de enquadramento, ausência de respiração inicial, conclusão completa e entrega de vídeo, capa e transcrição.


Formato 7 — Tela Dividida aprovado em 29/10/2026. Antes de aplicar, ler `outputs/Formato 7 - Tela Dividida.txt`. Referência oficial em `outputs/Piloto_Formato_7_Tela_Dividida/`. Herda capa e legenda do Formato 2, com foto ocupando os 960 pixels superiores e vídeo do falante os 960 inferiores. Foto sem bordas, sem blur e sem distorção. Legenda central em (540,960), @ abaixo em (540,1032). Exceção explícita ao posicionamento geral: os rostos do vídeo inferior ficam abaixo da faixa central, sempre sem sobreposição. Não pedir nova aprovação.

## Seleção editorial — todos os formatos, inclusive Nexus Talk
Analisar o episódio inteiro e comparar candidatos por gancho compreensível na primeira fala, contexto, interesse para o público, motivo concreto de compartilhamento e conclusão. Priorizar perguntas com resposta e histórias com desfecho. Aplicar a regra de enquadramento também às prévias. No piloto Nexus Talk a legenda fica centralizada em (540,960). Ajustar o recorte de cada falante para manter o queixo acima do texto com folga.

Formato 8 — Nexus Talk. Visual do vídeo aprovado em 03/11/2026. Referência em outputs/Nexus_Talk_Formato_8_Piloto/02_Vibe_coding/Nexus_Logo_Sombra.mp4. Em 1080×1920, legenda Inter 18pt SemiBold tamanho ASS 67, amarelo #F4C70F, centralizada em (540,960), sombra preta a 100% com deslocamento (+3,+4) e blur 3. Logo Nexus com largura visível de 231 px, centralizada a 348 px da base, sombra preta a 65%, deslocamento (+2,+3) e blur 3.

Capa oficial do Formato 8 — Nexus Talk aprovada em 03/11/2026. Referência: outputs/Nexus_Talk_Formato_8_Piloto/01_IA_nas_empresas/capa_editorial.png. Exportar capa_reels.png em 1080×1920 na pasta de cada corte. Selecionar um frame distinto do próprio trecho. Retrato próximo com rosto e expressão legíveis, espaço na direção do olhar, pele natural, microfone e estúdio reconhecíveis. Fundo desfocado com luz turquesa e degradê escuro na base. Headline curta e fiel, centralizada abaixo do rosto, preferencialmente em duas linhas, Surgena Bold branca com expressão principal em turquesa da paleta. Conferir a leitura em miniatura.

Exclusivo do Formato 8 — Nexus Talk: incorporar a capa oficial de cada corte no primeiro quadro do MP4 (1 quadro a 60 fps, cerca de 16,7 ms). Substituir apenas a imagem inicial, mantendo a voz e a duração. Conferir a capa no quadro 1 e a retomada do vídeo no quadro 2. Entregar o vídeo com capa incorporada.

Formato 8 — Nexus Talk aprovado por completo em 03/11/2026. Para novos cortes, escolher uma faixa da pasta de músicas fornecida pelo usuário de acordo com o assunto e o ritmo da fala. Manter a trilha durante todo o corte, com a voz em primeiro plano. Usar como referência inicial a música em média 16 dB abaixo da voz e ajustar pela escuta. Referências de mixagem em outputs/Nexus_Talk_Formato_8_Piloto/: 01_IA_nas_empresas/Nexus_com_trilha.mp4 e 02_Vibe_coding/Nexus_com_trilha.mp4.
Entrega do Formato 8 — Nexus Talk: salvar cada corte em uma pasta própria, numerada e identificada pelo tema. Incluir na mesma pasta o MP4 final com a capa no primeiro quadro, capa_reels.png e transcricao.txt em português, revisada e correspondente à fala da edição final.

## Capas obrigatórias dos formatos 2, 3, 4 e 5
Café com Ferri, Minimal Club, Express e Allu usam a MESMA capa oficial. Usar Formatos_1_a_5/referencias/capa_cafe_com_ferri_aprovada_2026-11-30.png como matriz visual permanente do Café com Ferri, dos patrocinadores e das capas de tela dividida que herdam o formato 2. Aplicar a cada frame e título a tipografia alta, pesada e muito condensada da matriz, a entrelinha, a escala e a posição do bloco, as primeiras linhas brancas, o destaque azul e o sublinhado de pincel. Preservar a composição e o acabamento fotográfico. A pose pode variar. Conferir lado a lado com a matriz antes da entrega. Alterar o padrão somente por ordem explícita do usuário. A marca do patrocinador pertence ao vídeo. Usar um frame real e diferente do próprio trecho, rosto expressivo grande de um lado, microfone e estúdio reconhecíveis, fundo escuro e pele natural. Do lado oposto, headline fiel, curta, em caixa alta, pesada e muito condensada, branca, com a expressão principal em azul vivo e sublinhado azul de pincel. Reproduzir da referência a escala, a posição, a altura do bloco e o respiro do rosto. Exportar capa_reels.png em 1080 × 1920. Conferir lado a lado com a referência e na escala da grade antes de entregar. Trocas de convidado, lote ou patrocinador não autorizam redesenhar a capa.

Em 25/11/2026, o usuário aprovou as cinco capas de Piraci como referência de qualidade para os próximos lotes do Café com Ferri e seus patrocinadores. Comparar cada nova capa com os arquivos `capa_reels.png` das pastas 01 a 05 em `entregas/Piraci_Reforma_5_2026-11-25/`. Em tamanho inteiro, conferir nitidez dos olhos, textura natural da pele e fidelidade do rosto e das mãos ao frame original. Na grade, conferir a leitura do título e a separação entre rosto, texto e fundo, usando `grade.jpg` do mesmo lote como referência.

## Profundidade editorial e trilha — Café com Ferri e patrocinadores
Escolher momentos em que alguém reconheça uma decisão, um conflito ou uma pergunta já na abertura. Na triagem do bruto, ouvir o que vem antes e depois da frase forte. Guardar a explicação, a história ou o exemplo que sustenta a fala e a consequência que fecha o raciocínio. Deixar que esse arco determine a duração de cada corte. Ao aproximar trechos distantes, preservar a pergunta original, a ordem causal e as ressalvas que mudam o sentido. Avaliar cada candidato também pelo motivo concreto que alguém teria para enviá-lo a outra pessoa.
Escolher trilha diferente para cada corte do lote, associada ao clima da história. Conferir a inteligibilidade das palavras no início, no trecho mais cheio da música e no desfecho. Ao avaliar o resultado após a publicação, comparar retenção na abertura, tempo médio assistido, conclusão e compartilhamentos por alcance entre cortes de duração e público semelhantes.

## Atualização Nexus — 06/11/2026
Formato 8: remover a marca BLOXtrade dos novos cortes. Manter apenas a logo Nexus aprovada. Nas capas, reservar margem ampla acima da cabeça: manter topo do cabelo abaixo de y=300 em 1080x1920 e rosto/headline na área central segura; conferir recorte central 3:4 e 1:1 para não cortar a cabeça no feed. Preservar a identidade visual aprovada e o rosto real.

## Fórmula editorial V2 — 09/11/2026 — todos os formatos
Antes de selecionar, montar ou revisar qualquer corte, ler `FORMULA_EDITORIAL_2026-11-09.txt`. Aplicar ficha de candidatos, arco completo, integridade da montagem, revisão audiovisual e aprendizado por métricas. Preservar todas as identidades aprovadas. A pesquisa é exploratória, não prova de causalidade nem validação musical.

## Margem de cabeça Nexus — ajuste do usuário em 09/11/2026
Ampliar levemente a margem superior das capas, seguindo a grade enviada pelo usuário. Em 1080x1920, usar como alvo topo do cabelo em y=500 (mínimo y=480), para deixar respiro mesmo no recorte central quadrado que começa em y=420. Manter cabeça inteira e headline dentro da área segura; usar y=1450 como alvo para o fim do texto, nunca ultrapassando y=1480. Conferir a capa inteira e os recortes centrais 3:4 e 1:1 antes de entregar. Preservar rosto real e identidade Nexus aprovada. Este ajuste prevalece sobre o antigo mínimo y=300. Referência da grade do usuário: `Nexus_assets/referencia_grade_margem_2026-11-09.png`.


## Atualização do usuário — 16/11/2026
Minimal temporariamente suspenso: não criar novos cortes no formato3 até nova instrução. No lote Ferri_9_2026-11-16, converter os Minimal para Café com Ferri formato2. Nos demais lotes antigos não alterar sem pedido.
Legendas: porcentagem sempre unida ao número e no mesmo bloco, por exemplo100%,8%,60%, sem espaço ou quebra.
Lote Ferri_9: grafias confirmadas Emilly e Quézide.
Capas: preservar proporções reais de rosto e corpo; nunca redimensionar com escalas horizontais e verticais diferentes para preencher1080x1920. Conferir contra frame original.

## Estado atual do lote Ferri_9_2026-11-16 — revisão humana
Antes de qualquer continuação deste lote, ler entregas/Ferri_9_2026-11-16/projeto/REVISAO_USUARIO_R2.txt até o final. Esse arquivo registra as instruções mais recentes do usuário, incluindo motion no corte07 (não06), Minimal suspenso, montagem02 idêntica à referência, Quézide, Emilly, porcentagens e capas proporcionais. Mensagens antigas em fila sobre trilha obrigatória foram SUPERADAS: usuário já autorizou faixa alternativa quando a original não for identificada. Preservar Class Act no04 como alternativa autorizada, salvo nova decisão do usuário. Não refazer pesquisa de música nem suspender a mistura por instrução antiga em fila.


## Suspensão Minimal Club — revisão humana de 16/11/2026
Por instrução explícita do usuário, não usar Formato 3 / Minimal Club em novos cortes até nova instrução. No lote Ferri_9_2026-11-16, converter os cortes em Formato 3 para Formato 2 Café com Ferri, sem logo Minimal adicionada. Preservar demais patrocinadores e as trilhas escolhidas. Não refazer outros lotes antigos por esta regra.


## Seleção de cortes em todos os podcasts — 25/11/2026

Aplicar a seção 2 de FORMULA_EDITORIAL_2026-11-09.txt aos novos lotes de Café com Ferri, Chora no Banho, Nexus Talk, Longevidade e demais podcasts da casa, inclusive nos formatos patrocinados. Na ficha de cada finalista, comparar duas aberturas plausíveis, marcar o tempo da resposta ou demonstração e ouvir a fala seguinte para escolher o desfecho. Avaliar o motivo de compartilhamento para o público daquele programa. As referências do TikTok orientam a descoberta e cada programa usa suas próprias métricas para avaliar o resultado. Seguir a identidade visual e sonora aprovada de cada formato.

## Painel padrão de revisão de cortes
Em todo novo lote de cortes, entregar o link do painel interativo de Painel_revisao/USO.txt. Preparar a legenda editável de cada post e abrir o painel com o manifesto do lote. Usar o nome do podcast em programa. O painel carrega perfil, redes e grade de Painel_revisao/programas.json. Registrar em projeto/painel.json as exceções de cada corte, colaboradores e horários combinados. Antes de agendar, conferir disponibilidade no mLabs. Para posts já agendados, importar os IDs e horários reais. A aprovação é individual por corte. Destinos especiais, inclusive YouTube e perfis pessoais, seguem o pedido específico.
Para capas Café com Ferri, usar também a arte aprovada do próprio convidado como referência visual de retrato, luz e acabamento quando disponível. Para Lásaro, referência em entregas/Lasaro_10_2026-11-23/projeto/arte_01.png. Conferir a arte integral no recorte central 3:4 e a fidelidade ao frame do episódio antes de atualizar o painel.
O usuário aprovou em 26/11 as cinco capas finais de entregas/Lasaro_5_2026-11-26 (capa_reels.png e projeto/grade_final_lasaro.jpg) como padrão permanente do Café com Ferri e patrocinadores. Usar esse acabamento fotográfico e composição nos próximos lotes. Só alterar o padrão por pedido explícito.
Legendas dos posts Café com Ferri: seguir entregas/Lasaro_10_2026-11-23/01/legenda_post.txt. Gancho próprio do corte, parágrafo com contexto concreto da fala e fechamento separado “Siga o perfil @cafecomferri.cast para mais cortes como este!”. Alimentar o painel e legenda_post.txt com o mesmo texto.

## Matriz vigente de capas do Café com Ferri — 30/11/2026
A arte “Só tem medo quem tem dívida” é a matriz visual vigente e prevalece sobre exemplos anteriores. Usar um frame do próprio corte, preservando roupa, rosto, expressão e cenário. Em 1080 × 1920, reproduzir a composição e a tipografia da matriz, com retrato de um lado, título curto no lado oposto, texto branco e palavra principal em azul intenso com pincel. Conferir cada capa com a matriz e com o frame antes de atualizar o painel. Somente o usuário autoriza mudar o padrão.

## Duração Nexus Talk — 03/12/2026
Todo corte Nexus Talk tem duração máxima de 1min20 (80 segundos), incluindo a terminação da fala. Conferir as durações reais de áudio e vídeo no MP4 antes de entregar.

## Qualidade das capas do Café com Ferri — aprovação de 03/12/2026
Usar a capa do Brava “Vida de jogador pior que CLT?”, preservada em Formatos_1_a_5/referencias/capa_brava_qualidade_aprovada_2026-12-03.png, como referência permanente de qualidade ao lado da matriz oficial de 30/11. Vale para Café com Ferri, patrocinadores e tela dividida. Antes de atualizar o painel, comparar a nova capa lado a lado com as duas referências, em resolução integral e no recorte central 3:4. Conferir detalhe natural do rosto e das mãos, roupa e expressão fiéis ao frame do corte, contraste do estúdio, separação entre rosto e título e legibilidade da headline inteira. Reproduzir o peso e a escala das letras condensadas, o destaque azul e o pincel da matriz. A troca de convidado, tema ou lote preserva esse padrão. Só alterá-lo por instrução explícita do usuário.

Trilha retirada a pedido do usuário: nunca usar Fighter (Instrumental) em novos cortes.
## Ordem de revisão aprovada em 10/12/2026
1. Câmera e enquadramento. Seguir quem fala durante toda a intervenção. Mostrar o apresentador enquanto pergunta e voltar ao convidado já na primeira palavra da resposta. Se apenas o convidado fala, mantê-lo em quadro até o fim. Acompanhar seus movimentos e manter o rosto inteiro e legível. Conferir cada troca no vídeo exportado com áudio. Em uma revisão de lote, informar quais cortes receberam ajuste.
2. Capas do Café com Ferri, patrocinadores e tela dividida. Usar a matriz “Só tem medo quem tem dívida” em Formatos_1_a_5/referencias/capa_cafe_com_ferri_aprovada_2026-11-30.png. Comparar a primeira capa de cada convidado lado a lado com a matriz antes de produzir as demais. Conferir cada capa pronta em 1080 × 1920 e no recorte central 3:4: escala e posição do retrato e do título, espaço entre eles, tipografia condensada, entrelinha, branco, destaque azul e pincel. Usar frame real e distinto do próprio corte, com rosto, roupa e cenário fiéis e foto preenchendo as bordas. Corrigir divergências antes de atualizar o painel. Mudar a matriz somente por ordem explícita do usuário.

Critério de seleção confirmado em 10/12/2026: percorrer o episódio inteiro, comparar com os cortes anteriores e, quando houver material, levantar pelo menos dois candidatos por vaga. Para cada finalista, comparar a pergunta do apresentador com a primeira fala autônoma do convidado. Marcar no bruto o gancho, o exemplo ou história que o sustenta e a frase que entrega o desfecho. Ouvir a continuação para preservar consequências e ressalvas. Registrar quem compartilharia o trecho, com quem e por quê. A duração acompanha o arco da fala, respeitando os limites do formato.

## Edição — abertura, legenda e encerramento — 10/12/2026
- Abertura: começar diretamente na primeira palavra inteira de uma entrada limpa. Retirar silêncio, inspiração e gaguejada iniciais. Quando a fala recomeça, usar o reinício fluente se ele preservar o sentido. Se necessário, escolher outra abertura completa do mesmo trecho.
- Legenda: manter a faixa de legenda do formato fora do rosto de quem fala, inclusive durante movimentos e trocas de câmera. Ajustar o enquadramento por falante e conferir a distância entre o rosto e o texto já renderizado.
- Encerramento: ouvir o bruto além do ponto de saída. Manter a frase e o raciocínio completos, incluindo a última sílaba audível e sua terminação natural. Conferir a abertura e o encerramento com som, em velocidade normal, no MP4 exportado.

Os critérios de câmera e enquadramento, capas, seleção de trechos e edição confirmados em 10/12/2026 são obrigatórios. Aplicar cada um no escopo do respectivo formato antes de entregar o painel para revisão. Se algum critério falhar, corrigir o corte ou a capa e conferir a versão final que o painel exibe. Se faltar verificação, registrar a pendência e manter o corte em revisão.

## Conferência final Nexus — 10/12/2026
Quando houver resposta curta, interrupção ou dois hosts no mesmo plano, comparar o movimento da boca de cada participante com a fala no bruto e no MP4 vertical, inclusive dentro da mesma tomada. Anotar o instante da troca de voz e conferir o enquadramento antes e depois dela. Conferir grafia e contexto dos termos técnicos no texto renderizado (neste episódio, o jogo é GO). Antes de fechar um corte, revisar a continuação no bruto e incluir a consequência ou o exemplo quando completar o assunto, dentro de 80 segundos. Ao substituir o assunto, atualizar vídeo, capa, título e legenda do painel. Registrar como pendente qualquer verificação audiovisual que não tenha sido feita.
