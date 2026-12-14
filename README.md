# Agente de cortes VOXCOM

Versão de trabalho de 14 de dezembro de 2026. O agente prepara cortes de podcasts em oito formatos. O fluxo cobre seleção de trechos, transcrição, enquadramento de quem fala, legendas, mixagem, capas, conferência audiovisual e revisão individual antes do agendamento.

## Por onde começar

Leia [as regras atuais](AGENTS.md), a [fórmula editorial](FORMULA_EDITORIAL_2026-11-09.txt) e o [mapa de formatos](FORMATOS_VIGENTES.txt). Em Windows, crie um ambiente Python e instale as dependências com `python -m pip install -r requirements.txt`. Forneça o FFmpeg na pasta Ferramentas e no PATH, os modelos locais de transcrição e de detecção facial e os recursos visuais e sonoros indicados pelos formatos.

## Produção

A pasta producao reúne implementações dos lotes de referência. Os scripts de lote usam planos de edição e referências de câmera específicos do episódio. Para outro episódio, ajuste os caminhos do bruto, as referências de câmera, a seleção e as entradas de cada lote. Modelos_de_trabalho contém os esquemas de candidatos, EDL e manifesto. A pasta Fluxo_T3_VOXCOM reúne a preparação de mídia e a conferência dos pareceres audiovisuais.

## Painel e agendamento

Execute `python Painel_revisao/painel.py entregas/NOME_DO_LOTE --port 8876` e abra http://127.0.0.1:8876/. Consulte [o guia do painel](Painel_revisao/USO.txt). Para agendar, configure os perfis no arquivo programas.json e conecte sua própria conta mLabs no Codex. Os IDs de produção foram retirados da distribuição pública.

Brutos, músicas comerciais, fontes, artes licenciadas, bancos de revisão, recibos e credenciais são recursos locais. As referências a entregas históricas nos guias identificam os materiais usados no estúdio. O clone público precisa desses recursos para reproduzir o acabamento original.
