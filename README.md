# Histórias do Niltão

[Visite a coleção no GitHub Pages](https://florencioq.github.io/historias-niltao/)

Uma edição ilustrada de três conversas de família, gravadas em 20 e 21 de julho de 2013 e 31 de outubro de 2015. O site reúne 19 histórias com vídeo e transcrição. As ilustrações originais foram geradas com IA a partir das cenas narradas, com inspiração nos cartazes urbanos dos anos 1950 e 1960.

## Ler e assistir

Abra `docs/index.html` ou execute `python -m http.server 8000 --bind 127.0.0.1 --directory docs` na raiz e acesse [o site local](http://127.0.0.1:8000/). Use o servidor para compartilhar favoritos e preferências entre páginas no mesmo navegador.

Os horários no texto se referem às gravações completas. Ao clicar neles, o reprodutor abre a posição correspondente no vídeo do capítulo. A página Sobre oferece os três textos para download.

## Manter a edição

- Os textos em `docs/textos` usam a marcação `[MM:SS]`. Em cada arquivo, a última marca indica o fim da gravação.
- `capitulos.json` define os títulos e os inícios em segundos na ordem das conversas. Cada início deve corresponder a uma marca, exceto o zero inicial.
- Execute `python gerar.py` com Python 3.9 ou posterior após alterar os textos. O gerador atualiza o índice, as páginas e a busca. Confira os endereços antigos ao renomear histórias.
- Para refazer os vídeos após alterar os cortes, instale o FFmpeg e execute `python videos.py "parte1.mp4" "parte2.mp4" "2015.mp4"` com os caminhos dos três originais. O script substitui os clipes numerados em `docs/videos`. Mantenha a numeração das imagens WebP em `docs/assets` de acordo com a ordem do índice.
- A pasta `docs` é o site completo. Ela inclui vídeos e relatos familiares. Publicá-la também disponibiliza os arquivos de mídia e texto. A URL de compartilhamento está em `SITE`, em `gerar.py`.
- As fontes Barlow Condensed, Fraunces, DM Sans e Source Serif 4 e suas licenças ficam em `docs/fontes`. Não há dependências externas em tempo de leitura.
