# Histórias do Niltão

[Visite a coleção no GitHub Pages](https://florencioq.github.io/historias-niltao/)

Uma coleção ilustrada de 20 histórias em primeira pessoa. Dezenove vêm de três conversas de família, gravadas em 20 e 21 de julho de 2013 e 31 de outubro de 2015. [Mamãe Dorme Só](https://florencioq.github.io/historias-niltao/mamae-dorme-so.html) é uma lembrança contada em família, publicada em texto. As ilustrações originais foram geradas com IA a partir das cenas narradas, com inspiração nos cartazes urbanos dos anos 1950 e 1960.

## Ler e assistir

Abra `docs/index.html` ou execute `python -m http.server 8000 --bind 127.0.0.1 --directory docs` na raiz e acesse [o site local](http://127.0.0.1:8000/). Use o servidor para compartilhar favoritos e preferências entre páginas no mesmo navegador.

Nos capítulos com vídeo, use **Mostrar horários** para ver os tempos das gravações completas. Ao clicar neles, o reprodutor abre a posição correspondente no vídeo do capítulo. A página Sobre oferece as 20 narrativas em um único arquivo e as três transcrições originais para download.

## Manter a edição

- Edite “Mamãe Dorme Só” em `Mamae-Dorme-So.md`, com título e parágrafos separados por linhas em branco. O gerador insere a história depois de “O burrinho do leiteiro” e usa números de parágrafo para os links da busca. A numeração dos vídeos permanece independente da ordem de leitura.

- Edite a prosa em `Historias-do-Niltao.md`. A ordem dos capítulos nesse arquivo define a sequência de leitura, da infância à vida adulta. Para alterá-la, mova os capítulos inteiros e renumere os títulos. Os títulos correspondem a `capitulos.json` e cada marca indica o início aproximado de uma passagem na gravação inteira. O gerador exporta a edição para `docs/textos/Historias-do-Niltao.txt`.
- Um subtítulo `###` reúne outro relato no mesmo capítulo, com vídeo e horários próprios. Por exemplo, “O conselho de mamãe” é a versão de 2015 em “O fim do noivado”. O primeiro vídeo define o endereço, o favorito e a ilustração do capítulo. Os horários dos relatos de um mesmo capítulo devem ser distintos para preservar os links.
- As três transcrições em `docs/textos/Niltao_*.txt` usam a marcação `[MM:SS]`. Em cada arquivo, a última marca indica o fim da gravação.
- `capitulos.json` define os títulos e os inícios em segundos na ordem das conversas. Essa ordem mantém os identificadores dos vídeos, ilustrações, endereços e favoritos. Conserve-a ao reorganizar a leitura. Cada início deve corresponder a uma marca, exceto o zero inicial.
- Execute `python gerar.py` com Python 3.9 ou posterior após alterar os textos. O gerador atualiza o índice, as páginas e a busca. Confira os endereços antigos ao renomear histórias.
- Para refazer os vídeos após alterar os cortes, instale o FFmpeg e execute `python videos.py "parte1.mp4" "parte2.mp4" "2015.mp4"` com os caminhos dos três originais. O script substitui os clipes numerados em `docs/videos`. Mantenha a numeração das imagens WebP em `docs/assets` de acordo com a ordem de `capitulos.json`.
- A pasta `docs` é o site completo. Ela inclui vídeos e relatos familiares. Publicá-la também disponibiliza os arquivos de mídia e texto. A URL de compartilhamento está em `SITE`, em `gerar.py`.
- As fontes Barlow Condensed, Fraunces, DM Sans e Source Serif 4 e suas licenças ficam em `docs/fontes`. Não há dependências externas em tempo de leitura.
