"""Gera a edição estática das conversas com a biblioteca padrão do Python."""
from pathlib import Path
from html import escape
import json
import math
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
BOOK = 'Histórias do Niltão'
SITE = 'https://florencioq.github.io/historias-niltao/'
DESCRIPTION = 'Entre os bondes do Benfica e os telégrafos dos Correios, Niltão conta como cresceu em Fortaleza e conheceu Olímpia.'

ICONS = {
    'play': '<path fill="currentColor" d="M6 4v16l13-8z"/>',
    'external': '<path d="M6 18 18 6M7 6h11v11"/>',
    'search': '<circle cx="10.5" cy="10.5" r="7.25"/><path d="m16 16 5 5"/>',
    'bookmark': '<path d="M5 4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17l-7-4.5L5 21z"/>',
    'right': '<path d="M4 12h16m-7-7 7 7-7 7"/>',
    'left': '<path d="M20 12H4m7-7-7 7 7 7"/>',
    'up': '<path d="M12 20V4m-7 7 7-7 7 7"/>',
    'grid': ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx=".8"/>' for x in (3,14) for y in (3,14)),
    'list': '<path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13"/>',
    'book': '<path d="M12 6C9 4 5 4 2 4v15q6-1 10 1 4-2 10-1V4c-3 0-7 0-10 2v14"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'close': '<path d="m5 5 14 14M19 5 5 19"/>',
}

def icon(key):
    return f'<svg class="ico {key}" aria-hidden="true" viewBox="0 0 24 24">{ICONS[key]}</svg>'

def slug(s):
    ascii_text = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode()
    return re.sub('[^a-z0-9]+', '-', ascii_text.lower()).strip('-')

def clock(seconds):
    return f'{seconds//60:02}:{seconds%60:02}'


def read_narratives():
    source = (ROOT / 'Historias-do-Niltao.md').read_text('utf-8-sig')
    parts = re.split(r'(?m)^##(?: (\d{2})\. |# )(.+)$', source)[1:]
    chapters = {}
    sections = {}
    for number, title, body in zip(*[iter(parts)]*3):
        assert title not in sections, f'Título repetido: {title}'
        if number:
            assert number == f'{len(chapters)+1:02}', f'Número fora de sequência: {number}'
            current = chapters[title] = []
        assert chapters, 'Seção sem capítulo'
        current.append(title)
        pieces = re.split(r'(?m)^\[(\d{2}):([0-5]\d)\] ', body.strip())
        assert not pieces[0], f'Marca inicial ausente em {title}'
        passages = [(int(m)*60 + int(s), text.strip())
                    for m, s, text in zip(*[iter(pieces[1:])]*3)]
        assert all(p and not re.search(r'(?m)^(?:—|\[)', p) for _, p in passages)
        sections[title] = passages
    return chapters, sections


def read_memory(path, image):
    heading, body = path.read_text('utf-8-sig').strip().split('\n\n', 1)
    assert heading.startswith('# ') and body.strip(), path
    title = heading[2:].strip()
    sid = slug(title)
    # A busca aponta para o parágrafo nas histórias sem gravação.
    passages = list(enumerate(body.split('\n\n'), 1))
    return dict(id=sid, title=title, text=body, parts=[dict(title=title, passages=passages)],
                image=image, thumb=image, url=f'{sid}.html', minutes=math.ceil(len(body.split())/200))


def read_book():
    chapters, sections = read_narratives()
    records = json.loads((ROOT / 'capitulos.json').read_text('utf-8-sig'))
    clips = {}
    for record in records:
        filename = record['name']
        source = (OUT / 'textos' / filename).read_text('utf-8-sig')
        date = source.splitlines()[2].split()[0]
        marks = re.findall(r'(?m)^\[(\d+):(\d+)\]$', source)
        cues = [int(m)*60 + int(s) for m,s in marks]
        end = cues[-1]
        starts = [t for t,_ in record['stories']]
        assert starts[0] == 0 and starts == sorted(set(starts)) and starts[-1] < end
        assert all(x in cues for x in starts[1:])
        record.update(date=date, duration=clock(end), first=record['stories'][0][1])
        for (t,title), stop in zip(record['stories'], starts[1:]+[end]):
            sid = f'{len(clips)+1:02}'
            assert title not in clips, f'Gravação repetida: {title}'
            passages = sections[title]
            times = [pos for pos,_ in passages]
            assert times == sorted(set(times)) and t <= times[0] <= t+2 and times[-1] < stop, title
            # Links para os horários da edição anterior continuam válidos.
            aliases = {pos: [] for pos in times}
            for cue in cues:
                if (t <= cue < stop or cue == stop == end) and cue not in aliases:
                    prev = max((pos for pos in times if pos <= cue), default=times[0])
                    aliases[prev].append(cue)
            clips[title] = dict(id=sid, title=title, passages=passages, start=t, aliases=aliases,
                                date=date, duration=clock(stop-t))
    assert clips.keys() == sections.keys()
    stories = []
    urls = {}
    for title, names in chapters.items():
        # O primeiro vídeo mantém o endereço, a ilustração e os favoritos do capítulo.
        parts = [clips[name] for name in names]
        sid = parts[0]['id']
        url = f'{sid}-{slug(title)}.html'
        anchors = [t for part in parts for pos, extra in part['aliases'].items() for t in [pos, *extra]]
        assert len(set(anchors)) == len(anchors), f'Horários repetidos em {title}'
        for name in names:
            urls[name] = url
        text = '\n'.join(p for part in parts for _, p in part['passages'])
        stories.append(dict(id=sid, title=title, text=text,
                            parts=parts, image=f'assets/{sid}.webp', thumb=f'assets/{sid}.webp',
                            url=url, minutes=math.ceil(len(text.split())/200)))
    for record in records:
        record['url'] = urls[record['first']]
    after = list(chapters).index('O burrinho do leiteiro') + 1
    stories.insert(after, read_memory(ROOT / 'Mamae-Dorme-So.md', 'assets/capa.webp'))
    for number, story in enumerate(stories, 1):
        story['number'] = f'{number:02}'
    return stories, records


def save_button(story):
    return f'<button class="save" data-id="{story["id"]}" aria-label="Salvar {escape(story["title"])}" aria-pressed="false">{icon("bookmark")}</button>'

def frame(page, title, description, body, image='assets/capa.webp'):
    tab = {'home':'inicio','story':'historias','about':'sobre'}[page]
    def nav(key, label, url):
        current = ' aria-current="page"' if tab == key else ''
        return f'<a id="nav-{key}" href="{url}"{current}>{label}</a>'
    index = '' if page == 'home' else 'index.html'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{SITE}{image}">
<meta name="theme-color" content="#faf2dc">
<link rel="icon" href="assets/simbolo.svg">
<link rel="preload" href="fontes/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="estilo.css?v=2">
<script defer src="leitura.js?v=5"></script>
</head>
<body class="{page}" id="topo">
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header><div class="wrap mast">
<a class="brand" href="index.html"><img src="assets/simbolo.svg" width="51" height="45" alt="">Niltão</a>
<nav aria-label="Navegação principal">
{nav("inicio","Início",index+"#topo")}
{nav("historias","Histórias",index+"#historias")}
{nav("sobre","Sobre","sobre.html")}
</nav>
<div class="tools">
<button aria-label="Buscar histórias" data-open="search">{icon("search")}<span>Buscar</span></button>
<button aria-label="Histórias salvas" data-open="saved">{icon("bookmark")}<span>Salvas</span></button>
</div></div></header>
<main id="conteudo" class="wrap">{body}</main>
<footer class="wrap"><a class="brand" href="index.html"><img src="assets/simbolo.svg" alt="" width="40" height="34">Niltão</a>
<a href="#topo">Voltar ao topo {icon('up')}</a></footer>
<dialog aria-labelledby="panel-title">
<div class="bar"><h2 id="panel-title">Buscar histórias</h2><button class="close-panel" aria-label="Fechar">{icon('close')}</button></div>
<label class="field">{icon('search')}<input type="search" aria-label="Buscar por título ou trecho" placeholder="Buscar por título ou trecho…" autocomplete="off"></label>
<p class="status" role="status"></p>
<div class="results"></div>
</dialog>
<noscript><style>.tools,.views,.save,.size,.cue{{display:none}}</style></noscript>
</body></html>'''

def cover():
    return '<img class="cover" width="1610" height="977" src="assets/capa.webp" fetchpriority="high" alt="Niltão sorri ao lado de um bonde nas ruas de Fortaleza, em ilustração de época.">'


def card(s):
    lazy = 'loading="lazy"' if int(s['number']) > 3 else ''
    return f'''<article class="card">
<a href="{s['url']}"><div class="print"><img {lazy} src="{s['thumb']}" alt=""></div>
<div class="card-info"><div class="meta"><span>História {s['number']}</span>{icon('clock')}{s['minutes']} min</div>
<h3>{escape(s['title'])}</h3></div></a>{save_button(s)}</article>'''

def homepage(stories):
    items = '\n'.join(map(card, stories))
    body = f'''
<section class="hero"><div class="intro">
<p class="eyebrow">Fortaleza &nbsp;·&nbsp; Ceará</p>
<h1>Histórias do<br><span>Niltão</span></h1>
<p class="summary">{DESCRIPTION}</p>
<a class="cta" href="{stories[0]["url"]}">{icon("book")}Começar a ler{icon("right")}</a></div>
<div class="poster">{cover()}</div></section>
<section id="historias" aria-labelledby="collection">
<div class="bar library"><h2 id="collection">Todas as histórias</h2><div class="rule"></div>
<div class="views" role="group" aria-label="Visualização">
<button aria-pressed="true" aria-label="Em grade" title="Em grade" data-view="grid">{icon("grid")}</button>
<button aria-pressed="false" aria-label="Em lista" title="Em lista" data-view="list">{icon("list")}</button>
</div></div><div class="cards">{items}</div></section>'''
    return frame('home', BOOK, DESCRIPTION, body)

def recording(s, image):
    src = f'videos/{s["id"]}.mp4'
    return f'''<figure class="recording">
<div class="player">
<img class="scene" src="{image}" alt="">
<button class="watch" hidden>{icon('play')} Assistir ao vídeo <span>{s['duration']}</span></button>
<video hidden preload="none" controls playsinline aria-label="{escape(s['title'])}" src="{src}"></video>
</div>
<figcaption>
<span>Gravado em {s['date']}</span>
<button class="restore" hidden>{icon("left")} Ver ilustração</button>
<a href="{src}" target="_blank" rel="noopener">Abrir vídeo {icon('external')}</a>
</figcaption>
</figure>'''


def passage(time, block, start, aliases):
    anchors = ''.join(f'<span class="alias" id="t{pos}"></span>' for pos in aliases)
    lines = ''.join(f'<p>{escape(line)}</p>' for line in block.splitlines() if line.strip())
    label = clock(time)
    return f'''<section class="passage" id="t{time}">{anchors}
<button class="cue" data-pos="{time-start}" title="Assistir a este trecho" aria-label="Ouvir este trecho, {label} na gravação original">{icon("play")}{label}</button>
<div>{lines}</div></section>'''


def chapter_part(s, image, first):
    if 'start' not in s:
        paragraphs = '\n'.join(f'<p class="passage" id="p{pos}">{escape(block)}</p>'
                               for pos, block in s['passages'])
        return f'''<img class="cover" src="{image}" alt="Ilustração de Niltão ao lado de um bonde em Fortaleza.">
<div class="guide">Lembrança de Niltão contada em família</div>
<div class="prose narrative">{paragraphs}</div>'''
    paragraphs = '\n'.join(passage(t, b, s['start'], s['aliases'][t]) for t,b in s['passages'])
    heading = '' if first else f'''<p class="eyebrow">Outro relato · {s['date']}</p>
<h2>{escape(s['title'])}</h2>'''
    return f'''<section class="account">{heading}
{recording(s, image)}
<div class="guide"><span>Relato adaptado em primeira pessoa</span>
<button hidden class="timestamps" aria-pressed="false">{icon("clock")}<span>Mostrar horários</span></button></div>\n<div class="prose narrative">{paragraphs}</div></section>'''


def chapter(stories, idx):
    s = stories[idx]
    accounts = '\n'.join(chapter_part(part, s['image'], i == 0) for i, part in enumerate(s['parts']))
    def link(step, label, arrow):
        if 0 <= idx + step < len(stories):
            other = stories[idx+step]
            return f'<a href="{other["url"]}"><span>{icon(arrow)}{label}</span>{escape(other["title"])}</a>'
        return '<a href="index.html#historias"><span>Todas as histórias</span></a>'
    body = f'''
<article class="reader"><div class="bar controls">
<a href="index.html#historias">{icon("left")}Todas as histórias</a>
<div class="size"><button aria-label="Diminuir letra" data-size="-1">A−</button><button aria-label="Aumentar letra" data-size="1">A+</button></div>
{save_button(s)}</div>
<p class="eyebrow">História {s['number']} de {len(stories)}</p>
<h1>{escape(s['title'])}</h1>
<div class="time">{icon('clock')} {s['minutes']} min de leitura</div>
{accounts}
<nav class="more" aria-label="Outras histórias">{link(-1,'Anterior','left')}{link(1,'Próxima','right')}</nav>
</article>'''
    return frame('story', s['title']+' · '+BOOK, s['text'][:155].rsplit(' ',1)[0]+'…', body, s['image'])

def about(stories, records):
    recorded = sum('start' in s['parts'][0] for s in stories)
    entries = ''.join(f"""<li><a href="{r['url']}">{r['date']} · {r['duration']}</a>
    <a download href="textos/{r['name']}">Baixar transcrição {icon('external')}</a></li>""" for r in records)
    body = f'''<article class="reader about-text">
<p class="eyebrow">Sobre a coleção</p><h1>{BOOK}</h1>{cover()}
<div class="prose">
<p>Na Fortaleza que Niltão conheceu, um bonde passava em frente à casa da família no Benfica. Foi de bonde que ele voltou para casa de madrugada, ainda menino, depois de seguir um bloco de carnaval até a Praça José de Alencar.</p>
<p>Em três conversas gravadas em família, Nilton lembra a cachorra Baleia, as costuras de dona Sinhá, o primeiro emprego nos Correios e o dia em que Olímpia reparou na aliança dele.</p>
<h2>As histórias em primeira pessoa</h2>
<p>Das {len(stories)} histórias, {recorded} foram adaptadas das três conversas gravadas. Em <a href="mamae-dorme-so.html">Mamãe Dorme Só</a>, uma lembrança contada em família, Niltão recorda as brincadeiras da meninada com um motorneiro de Fortaleza.</p>
<p>A leitura começa na infância no Benfica, passa pela adolescência e pelo trabalho nos Correios e chega à vida com Olímpia e às lembranças de parentes e amigos.</p>
<p>A ordem é aproximada. Quando Niltão mistura épocas, o episódio principal orienta a posição do capítulo. As datas junto aos vídeos indicam quando a família gravou cada conversa.</p>
<a class="cta" download href="textos/Historias-do-Niltao.txt">Baixar as {len(stories)} histórias {icon('book')}</a>
<h2>As gravações e transcrições</h2>
<ul class="sources">{entries}</ul>
<p>As histórias das conversas gravadas incluem os vídeos correspondentes. Para consultar as palavras da conversa, escolha a transcrição da data desejada.</p>
<p>Os títulos e as ilustrações são desta edição. O retrato foi inspirado nas imagens de Niltão em 2015. A arte criada com inteligência artificial evoca os cartazes urbanos brasileiros dos anos 1950 e 1960.</p>
<p>A transcrição foi feita com reconhecimento de voz e revisão do áudio. Os horários são aproximados. Os colchetes indicam sons, falas pouco audíveis e leituras incertas. A grafia dos nomes pode variar.</p>
<a class="cta" href="index.html#historias">Ver as histórias {icon("right")}</a></div></article>'''
    return frame('about', 'Sobre · '+BOOK, DESCRIPTION, body)


if __name__ == '__main__':
    stories, records = read_book()
    def write(file, html):
        (OUT / file).write_text(html+'\n', encoding='utf-8')
    edition = [BOOK, 'Narrativas em primeira pessoa a partir de lembranças contadas em família e das gravações de 2013 e 2015, em ordem cronológica aproximada.']
    for s in stories:
        edition.append(f"{s['number']}. {s['title']}")
        for i, part in enumerate(s['parts']):
            if i:
                edition.append(f"{part['title']} (outro relato, de {part['date']})")
            edition.extend(block for _, block in part['passages'])
    write('textos/Historias-do-Niltao.txt', '\n\n'.join(edition))
    write('index.html', homepage(stories))
    write('sobre.html', about(stories, records))
    for i, story in enumerate(stories):
        write(story['url'], chapter(stories, i))
    index = []
    for story in stories:
        item = {k:story[k] for k in ('id','number','title','url','thumb')}
        if 'start' not in story['parts'][0]:
            item['anchor'] = 'p'
        item['passages'] = []
        for i, part in enumerate(story['parts']):
            prefix = part['title'] + ' · ' if i else ''
            item['passages'].extend((t, prefix + p if j == 0 else p)
                                    for j, (t, p) in enumerate(part['passages']))
        index.append(item)
    write('acervo.js', 'window.acervo = '+json.dumps(index, ensure_ascii=False)+';')
    (OUT / '.nojekyll').touch()
