# Camada YouTube do agente

Incorporação autorizada pelo usuário em 09/11/2026. Leia o contexto integral na raiz: `CONTEXTO_YOUTUBE_PARA_O_AGENTE.md`. Guia do banco: `YouTube/BANCO_DO_CANAL.md`. Decisões ainda abertas: `YouTube/DECISOES_PENDENTES.md`.

## Escopo e precedência

1. Pedido explícito atual do usuário.
2. Contexto de YouTube para as peças destinadas ao YouTube.
3. AGENTS.md, FORMATOS_VIGENTES.txt e fórmula editorial para Instagram, identidades e integridade da edição.

O documento fornecido foi preservado como referência, incluindo suas estatísticas, atribuições de responsabilidade e observações históricas. Incorporá-lo não confirma suas alegações como fatos atuais. Não estender ao pacote referências a formatos9 ou11: o mapa vigente tem oito formatos.

## Fluxo para as próximas entregas

- Identificar programa e destinos. Instagram segue os formatos aprovados. Para YouTube, resolver só as pendências necessárias à peça solicitada, sem reapresentar aprovações de Instagram.
- Antes da primeira consulta ao Banco do canal na conversa, ler seu guia real. Comparar convidado, assunto e falas com títulos/datas e registros de cortes; não confundir registro editorial com vídeo efetivamente publicado.
- Comparar candidatos com arco completo, conferir origem e contexto. Registrar também eixo do momento, público e sinais de risco com minuto, conforme o contexto.
- Nos novos cortes, salvar `projeto/edl.json`, `projeto/voz.wav` tratado e sem música e `projeto/legendas.ass` final. O campo `musica` da EDL precisa apontar à faixa realmente usada; uma receita vazia é só um modelo.
- Se a peça for elegível para YouTube, selecionar trilha somente do catálogo separado, com arquivo existente e origem/licença registradas. Manter voz em primeiro plano. Exportar `corte_youtube.mp4` na pasta do corte e registrar atribuição na descrição a entregar à VoxCOM.
- Preencher `delivery_manifest.json` no lote usando o modelo. Usar códigos S1/S2 ou C1/C2 e títulos de trabalho válidos como nomes de arquivo Windows; título de trabalho não é título público final.
- Na cópia de upload entregue ao operador, usar o título de trabalho como nome. Não substituir `corte_youtube.mp4`, que continua sendo a saída canônica do corte.
- Conferir áudio e imagem e declarar limitações reais. Entregar para revisão com episódio de origem, transcrições e manifesto; não publicar automaticamente.

## Bases separadas

| Programa | Aplicação |
|---|---|
| Café com Ferri | Seções3 a7 do contexto, incluindo embalagem específica e pendências |
| Chora no Banho | Base própria da seção8; não herda títulos/thumbs do Café |
| Nexus Talk e Longevidade | Formatos8 e6 de edição seguem aprovados; critérios próprios de YouTube ainda precisam de definição |

## Responsabilidades e limites

Por padrão, o agente prepara seleção, edição, versão YouTube e manifesto. SEO/embalagem, design e preenchimento do Studio ficam com a VoxCOM; upload/agendamento com o operador, como no documento. Uma solicitação posterior explícita do usuário prevalece sobre o padrão dentro de seu escopo autorizado. Esta incorporação não solicita nem autoriza agora upload, publicação, agendamento, instalação de conector ou mudanças de acesso.

Músicas: `Musicas_YouTube/catalogo.csv` foi criado apenas com cabeçalho. Nenhuma faixa foi baixada ou licenciada por esta incorporação. Ausência de faixa elegível impede marcar a versão YouTube como concluída.

Não refazer lotes anteriores, não trocar a música de Reels já aprovados, não alterar publicações/agendamentos existentes.

## Dados e divergências documentais

As datas de mudança de contagem, proporções de anúncios, limites e políticas descritos são afirmações datadas dos documentos fornecidos. Antes de usá-las numa decisão atual, consultar o guia/dados vivos e, para regras da plataforma, fontes oficiais atuais. Não apresentar estatísticas fornecidas como nova auditoria.

O PDF e o contexto têm diferenças: o PDF sugere likes/comentários e heurística de corte por título/duração; o contexto detalha views engajadas, uma janela de transição e outra heurística. Preservar ambas como histórico. Ao analisar, declarar a definição realmente adotada, sua fonte, data e limites; não mesclar silenciosamente nem fabricar dados indisponíveis. Métrica engajada não identifica sozinha tráfego orgânico; verificar origem quando disponível. Likes/comentários são sinais de engajamento, não prova isolada de ausência de anúncios.

O contexto traz régua30-59s para Shorts do Café e deixa durações maiores pendentes; isso não redefine a duração máxima da plataforma nem a régua de outros programas. Não usar um piso comercial de8min como motivo para esticar fala artificialmente: se não houver arco completo elegível, registrar e selecionar outro candidato.
