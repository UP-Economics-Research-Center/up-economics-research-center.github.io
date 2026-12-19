"""Generate Spanish static routes and bilingual navigation without runtime dependencies."""
from __future__ import annotations
import html
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

class LocaleError(Exception):
    pass


ROOT = Path(__file__).resolve().parents[1]


def spanish(record):
    if isinstance(record, list):
        return [spanish(item) for item in record]
    if not isinstance(record, dict):
        return record
    return {key: spanish(record.get(key + '_es', value)) for key, value in record.items() if not key.endswith('_es')}


def collect_pairs(record, pairs):
    if isinstance(record, list):
        for item in record:
            collect_pairs(item, pairs)
    elif isinstance(record, dict):
        for key, value in record.items():
            if key.endswith('_es') and key != 'title_es' and isinstance(value, str) and isinstance(record.get(key[:-3]), str):
                pairs[record[key[:-3]]] = value
            else:
                collect_pairs(value, pairs)


def translate_text(text, pairs):
    decoded = html.unescape(text)
    core = decoded.strip()
    if core in pairs:
        return decoded[:len(decoded)-len(decoded.lstrip())] + html.escape(pairs[core], quote=False) + decoded[len(decoded.rstrip()):]
    for kind in ('Journal article', 'Working paper', 'Book', 'Book chapter', 'Policy brief', 'Other'):
        if core.startswith(kind + ' · '):
            return html.escape(pairs.get(kind, kind) + core[len(kind):])
    # Titles, year labels and breadcrumbs combine short interface strings.
    if ' | UP Economics Research Center' in core:
        title = core.removesuffix(' | UP Economics Research Center')
        return html.escape(pairs.get(title, title) + ' | ' + pairs.get('UP Economics Research Center', 'UP Economics Research Center'))
    if core.startswith('/') and core[1:].strip() in pairs:
        return '/ ' + html.escape(pairs[core[1:].strip()])
    if core.startswith('Showing ') and core.endswith(' verified publications'):
        return 'Mostrando ' + core.split()[1] + ' publicaciones verificadas'
    return text


def localize_markup(source, pairs):
    # Translate text/accessible labels while leaving inline scripts and styles intact.
    blocks = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', source, flags=re.S | re.I)
    for index in range(0, len(blocks), 2):
        # Original publication titles and their image-link names retain their language.
        # Restore before normalizing links so their destinations still use Spanish routes.
        original_titles = []
        def preserve_title(match):
            original_titles.append(match[0])
            return f'__ORIGINAL_PUBLICATION_TITLE_{len(original_titles) - 1}__'
        value = re.sub(r'<(a|h1|h3|p|span)\b(?=[^>]*\blang="(?:en|es)")(?=[^>]*\btranslate="no")[^>]*>.*?</\1>', preserve_title, blocks[index], flags=re.S)
        value = re.sub(r'(?<=>)([^<>]+)(?=<)', lambda m: translate_text(m[1], pairs), value)
        value = re.sub(r'\b(alt|aria-label|placeholder|title)="([^"]*)"', lambda m: m[1] + '="' + html.escape(pairs.get(html.unescape(m[2]), html.unescape(m[2])), quote=True) + '"', value)
        value = re.sub(r'(<meta name="description" content=")([^"]*)(">)', lambda m: m[1] + html.escape(pairs.get(html.unescape(m[2]), html.unescape(m[2])), quote=True) + m[3], value)
        for number, title_markup in enumerate(original_titles):
            value = value.replace(f'__ORIGINAL_PUBLICATION_TITLE_{number}__', title_markup)
        value = re.sub(r'\bhref="([^"]*)"', lambda m: 'href="' + spanish_url(m[1]) + '"', value)
        blocks[index] = value
    return ''.join(blocks).replace('<html lang="en">', '<html lang="es">')


def spanish_url(url):
    if url.startswith('/es/') or url.startswith('#'):
        return url
    if url.startswith('/') and not url.startswith('//') and not url.startswith(('/design/', '/admin/')):
        if url == '/' or url.startswith('/#') or url.startswith('/?') or '.html' in url or url.startswith('/publications/'):
            return '/es' + url
    if re.match(r'^[a-z-]+\.html(?:[?#]|$)', url):
        return '/es/' + url
    return url


def language_switch(english_url, language):
    def link(code, label, url):
        current = ' aria-current="true"' if language == code else ''
        return f'<a href="{url}" lang="{code}" hreflang="{code}" data-language="{code}"{current}>{label}</a>'
    return '<div class="language-switch" role="navigation" aria-label="' + ('Idioma' if language == 'es' else 'Language') + '">' + link('en', 'EN', english_url) + '<span aria-hidden="true">/</span>' + link('es', 'ES', '/es' + english_url) + '</div>'


def emphasize_center_name(source):
    # Apply the visual name treatment only to rendered text, never metadata or attributes.
    blocks = re.split(r'(<head\b.*?</head>|<script\b.*?</script>|<style\b.*?</style>)', source, flags=re.S | re.I)
    for index in range(0, len(blocks), 2):
        blocks[index] = re.sub(
            r'(?<=>)([^<>]+)(?=<)',
            lambda match: match[1].replace('UP Economics Research Center', '<strong class="center-name-emphasis">UP Economics Research Center</strong>').replace('Centro de Investigación Económica UP', '<strong class="center-name-emphasis">Centro de Investigación Económica UP</strong>'),
            blocks[index],
        )
    return ''.join(blocks)


def decorate(source, english_url, language):
    # Legacy design URLs share the public page's canonical identity.
    canonical_path = english_url.removeprefix('/design') if english_url.startswith('/design/') else english_url
    if canonical_path == '/homepage-concept.html':
        canonical_path = '/'
    canonical_url = 'https://up-economics-research-center.github.io' + ('/es' if language == 'es' else '') + canonical_path
    source = re.sub(r'<link rel="canonical"[^>]*>', '', source)
    # Area identity lives in ?area=; do not collapse distinct areas to one
    # generic canonical URL before their directory content has loaded.
    if canonical_path != '/research-area.html':
        source = source.replace('</head>', '<link rel="canonical" href="' + canonical_url + '"></head>')
    switch = language_switch(english_url, language)
    # Keep language, search and menu in one predictable utility group.
    source = source.replace('<div class="mobile-controls">', '<div class="nav-utilities">' + switch + '<div class="mobile-controls">', 1)
    source = re.sub(r'(<div class="nav-tools">.*?</button>\s*</div>)', r'\1</div>', source, count=1, flags=re.S)
    scripts = '<script>document.documentElement.dataset.presentation = "gallery";</script><script src="/design/site-motion.js" defer></script><script src="/design/publication-recency.js" defer></script><script src="/design/language-strings.js"></script><script src="/design/language.js"></script>'
    source = source.replace('</head>', f'<link rel="alternate" hreflang="en" href="https://up-economics-research-center.github.io{english_url}"><link rel="alternate" hreflang="es" href="https://up-economics-research-center.github.io/es{english_url}">{scripts}</head>')
    return emphasize_center_name(source)


def render_homepage_research_network(language: str) -> str:
    """Show the editorial selection of current coauthor institutions, not formal partners."""
    groups = (
        ("United States", "Estados Unidos", ("Harvard University", "Johns Hopkins University", "University of California, Berkeley", "University of Chicago", "University of Michigan", "New York University", "University of Illinois Urbana-Champaign", "University of Notre Dame", "University of Arizona", "San Diego State University", "Sam Houston State University",)),
        ("Mexico", "México", ("IPADE Business School", "Instituto Tecnológico Autónomo de México (ITAM)",)),
        ("Spain", "España", ("Universidad de Navarra", "Universidad de Alcalá", "Universidade de Vigo",)),
        ("Brazil", "Brasil", ("Universidade Estadual do Oeste do Paraná (Unioeste)",)),
        ("Peru", "Perú", ("Universidad de Piura",)),
        ("International organizations", "Organismos internacionales", (("World Bank", "Banco Mundial"), ("UNICEF Innocenti, Office of Strategy and Evidence", "UNICEF Innocenti, Oficina de Estrategia y Evidencia"),)),
    )
    is_es = language == 'es'
    heading = 'Colaboraciones en investigación' if is_es else 'Research collaborations'
    intro = ('Nuestro equipo de investigación trabaja con colegas de las siguientes instituciones.'
             if is_es else 'Our researchers work with colleagues at the institutions below.')
    location_by_pin = {
        19: ('Washington, D.C. (headquarters)', 'Washington, D. C. (sede central)'),
        20: ('Florence, Italy', 'Florencia, Italia'),
    }
    items = []
    pin = 0
    for country_en, country_es, institutions in groups:
        country = country_es if is_es else country_en
        rows = []
        start = pin + 1
        for org in institutions:
            pin += 1
            name = html.escape(org[int(is_es)] if isinstance(org, tuple) else org)
            location = location_by_pin.get(pin)
            location_html = f'<small>{html.escape(location[int(is_es)])}</small>' if location else ''
            rows.append(f'<li><span class="erc-map-pin">{pin}</span><span>{name}{location_html}</span></li>')
        klass = 'erc-map-us' if start == 1 else 'erc-map-spain' if country_en == 'Spain' else ''
        items.append(
            f'<section><h3>{html.escape(country)}</h3><ol start="{start}" class="{klass}">{"".join(rows)}</ol></section>'
        )
    if pin != 20:
        raise LocaleError('The coauthor map must match its 20 numbered key entries')
    map_alt = ('Mapa de América y Europa con marcadores numerados que corresponden a las instituciones de la lista.'
               if is_es else 'Map of the Americas and Europe with numbered pins matching the institutions in the key.')
    return ('<section class="home-section home-contact" id="research-collaborations" aria-labelledby="research-collaborations-heading">'
            '<div class="wrap"><div class="section-intro">'
            f'<h2 id="research-collaborations-heading">{heading}</h2><p>{intro}</p></div>'
            '<div class="erc-map-layout">'
            f'<div class="erc-map-frame"><img class="erc-map-image" src="/design/assets/research-collaborations-map.svg" width="910" height="687" loading="lazy" decoding="async" alt="{map_alt}"></div>'
            f'<div class="erc-map-key">{"".join(items)}</div></div></div></section>')


ERC_RESEARCH_MAP_STYLE = """<style>
#research-collaborations .erc-map-layout{display:grid;grid-template-columns:minmax(0,1.62fr) minmax(0,1fr);gap:clamp(20px,3vw,42px);align-items:stretch}
#research-collaborations .erc-map-frame{position:relative;min-width:0;background:#f6f2ed}
#research-collaborations .erc-map-image{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;display:block}
#research-collaborations .erc-map-key section+section{border-top:1px solid var(--line);margin-top:10px;padding-top:9px}
#research-collaborations .erc-map-key h3{color:var(--wine);font-family:var(--serif);font-weight:var(--type-regular);font-size:clamp(20px,1.55vw,26px);line-height:1.15;margin:0 0 8px}
#research-collaborations .erc-map-key ol{list-style:none;padding:0;margin:0;display:grid;gap:5px 12px}
#research-collaborations .erc-map-key .erc-map-us{grid-auto-flow:column;grid-template-rows:repeat(6,auto);grid-template-columns:repeat(2,minmax(0,1fr))}
#research-collaborations .erc-map-key .erc-map-spain{grid-auto-flow:column;grid-template-rows:repeat(2,auto);grid-template-columns:repeat(2,minmax(0,1fr))}
#research-collaborations .erc-map-key li{display:grid;grid-template-columns:20px minmax(0,1fr);gap:8px;align-items:start;font-size:clamp(14px,1.12vw,16px);line-height:1.32;overflow-wrap:anywhere}
#research-collaborations .erc-map-pin{display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--wine);color:#fff;font-size:11px;font-weight:700;line-height:1}
#research-collaborations .erc-map-key small{display:block;color:var(--muted);font-size:0.87em;margin-top:1px}
@media(max-width:880px){#research-collaborations .erc-map-layout{grid-template-columns:minmax(0,1fr)}#research-collaborations .erc-map-image{position:static;height:auto}}
@media(max-width:480px){#research-collaborations .erc-map-key :is(.erc-map-us,.erc-map-spain){grid-auto-flow:row;grid-template-columns:minmax(0,1fr);grid-template-rows:none}}
</style>"""


def generate_languages(site: Path, data, settings, about, sheet_feed=None, seminar_spanish=None):
    map_asset = 'research-collaborations-map.svg'
    (site / 'design' / 'assets' / map_asset).write_bytes((ROOT / 'tools' / map_asset).read_bytes())
    style_version = hashlib.sha256((site / 'design/site-concept.css').read_bytes()).hexdigest()[:12]
    ui = json.loads((ROOT / 'content/settings/interface-es.json').read_text())
    legal = json.loads((ROOT / 'content/settings/legal.json').read_text())
    def expand_legal(value):
        if isinstance(value, str):
            for field in ('contact_name', 'contact_email', 'official_privacy_url'):
                value = value.replace('{{' + field + '}}', legal[field])
            return value
        if isinstance(value, list):
            return [expand_legal(item) for item in value]
        if isinstance(value, dict):
            return {key: expand_legal(item) for key, item in value.items()}
        return value
    legal['pages'] = expand_legal(legal['pages'])
    for page in legal['pages']:
        if page['slug'] not in {'privacy', 'terms', 'cookies', 'rights'}:
            raise LocaleError('Legal pages must use an existing legal route.')
        for section in page['sections']:
            for item in section.get('links', []):
                for url in (item['url'], item.get('url_en') or item['url']):
                    parsed = urlsplit(url)
                    valid = (url.startswith('/') and not url.startswith('//')) or (parsed.scheme == 'https' and bool(parsed.netloc)) or (parsed.scheme == 'mailto' and bool(parsed.path) and '@' in parsed.path)
                    if not valid or any(ord(char) < 32 for char in url):
                        raise LocaleError('Legal links must use HTTPS, a local route, or an email address.')

    if legal['review_status'] == 'approved' and not (legal.get('reviewed_by') and legal.get('reviewed_on')):
        raise LocaleError('Legal approval needs a reviewer and review date.')
    pairs = dict(ui)
    pairs['Conference'] = 'Conferencia'
    pairs['Annual economics research conference, August 2027 (proposed).'] = (
        'Conferencia anual de investigación económica, agosto de 2027 (fecha tentativa).'
    )
    # The title is editorial content, so translate the action rather than matching
    # a single hard-coded title in the interface dictionary.
    if settings.get('campus_video_title'):
        pairs['Play ' + settings['campus_video_title']] = 'Reproducir ' + settings['campus_video_title']
    months_es = ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre')
    for item in data['media']:
        if item.get('date'):
            day = date.fromisoformat(item['date'][:10])
            pairs[day.strftime('%B %d, %Y')] = f'{day.day} de {months_es[day.month - 1]} de {day.year}'
    for item in sheet_feed['sessions'] if sheet_feed else []:
        day = date.fromisoformat(item['date'])
        pairs[day.strftime('%B %d, %Y')] = f'{day.day} de {months_es[day.month - 1]} de {day.year}'
    collect_pairs(legal, pairs)
    for page in legal["pages"]:
        pairs[page["title"]] = page["title_es"]
    for records in [*data.values(), settings, about]:
        collect_pairs(records, pairs)
    for row in data['media']:
        pairs[row['title']] = row['title_es']
    # Essential public fields must have actual translations before shipping a Spanish route.
    requirements = {'people': ('bio',), 'research_areas': ('name', 'summary', 'overview'), 'publications': ('abstract',), 'news': ('title', 'summary', 'body'), 'seminars': ('title', 'description'), 'media': ('title', 'summary')}
    for collection, fields in requirements.items():
        for row in data[collection]:
            for field in fields:
                if row.get(field) and not row.get(field + '_es'):
                    raise LocaleError(f'{collection}/{row["slug"]}: missing {field}_es')
            for project in row.get('projects', []):
                if not project.get('title_es') or not project.get('summary_es'):
                    raise LocaleError(f'{row["slug"]}: project needs Spanish title and summary')
    for label, record, fields in [('site settings', settings, ('center_name', 'hero_heading', 'hero_summary', 'campus_video_caption', 'footer_note')), ('home scope/contact', about, ('scope', 'research_scope', 'collaboration', 'contact_intro', 'affiliation', 'editorial_note'))]:
        if label == 'home scope/contact' and not record.get('published'):
            continue
        for field in fields:
            if record.get(field) and not record.get(field + '_es'):
                raise LocaleError(f'{label}: missing {field}_es')
    visible_sections = {name: bool(settings.get('show_' + name, False)) for name in ('news', 'seminars')}
    # The directory feeds must change URLs with their content, just like CSS and JS.
    # Otherwise a newly deployed area page can display cached publication images/names.
    directory_version = hashlib.sha256(b''.join(
        (site / (name + '.json')).read_bytes()
        for name in ('people', 'research-areas', 'publications')
    )).hexdigest()[:12]
    (site / 'design/language-strings.js').write_text('window.UP_DIRECTORY_VERSION = ' + json.dumps(directory_version) + ';\nwindow.UP_PUBLIC_SECTIONS = ' + json.dumps(visible_sections) + ';\nwindow.UP_TRANSLATIONS = ' + json.dumps(ui, ensure_ascii=False).replace('<', '\\u003c') + ';\n')
    for name in ('people', 'research-areas', 'publications', 'news', 'seminars', 'media'):
        file = site / (name + '.json')
        if not file.exists():
            continue
        target = site / 'es' / file.name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(spanish(json.loads(file.read_text())), ensure_ascii=False) + '\n')
    search_path = site / 'search-index.json'
    search = json.loads(search_path.read_text())
    search.append({
        'name': 'Conference',
        'description': 'Annual economics research conference, August 2027 (proposed).',
        'keywords': 'UP IPADE agenda conferencia anual agosto 2027 encuentros congresos call for presentations',
        'url': '/annual-conference.html',
        'group': 'Section',
    })
    es_data = {key: spanish(value) for key, value in data.items()}
    def compact_search_results(rows):
        # Keep the full text searchable, but avoid showing entire bios and abstracts.
        for row in rows:
            description = ' '.join(row['description'].split())
            if len(description) > 180:
                row['keywords'] += ' ' + description
                description = description[:180].rsplit(' ', 1)[0].rstrip(' ,.;:') + '…'
            row['description'] = description

    spanish_search = [row.copy() for row in search]
    for row in spanish_search:
        row.update(name=pairs.get(row['name'], row['name']), description=pairs.get(row['description'], row['description']), url=spanish_url(row['url']), group=pairs.get(row['group'], row['group']))
        for person in es_data['people']:
            if row['url'].endswith('/people.html#' + person['slug']):
                row['description'] = person['bio']
        for area in es_data['research_areas']:
            if row['url'].endswith('?area=' + area['slug']):
                row['description'] = area['summary'] + ' ' + area['overview'] + ' ' + ' '.join(p['title'] + ' ' + p['summary'] for p in area['projects'])
        for pub in es_data['publications']:
            if row['url'].endswith('/publications/' + pub['slug'] + '/'):
                row['name'], row['description'] = pub['title'], pub['abstract']
    for row in search:
        for session in sheet_feed['sessions'] if sheet_feed else []:
            for talk in session['presentations']:
                if row['url'].endswith('/seminars.html#' + talk['id']):
                    row['name'] = talk.get('title_es') or talk.get('title_en') or talk.get('speaker', '')
                    row['description'] = talk.get('description_es') or talk.get('description_en') or talk.get('details_es') or talk.get('details_en') or talk.get('institution', '')
    for target, rows in ((search_path, search), (site / 'es/search-index.json', spanish_search)):
        compact_search_results(rows)
        target.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    # Credit only media used in this build, and describe its actual display treatment.
    catalog = {row['path']: row for row in json.loads((ROOT / 'design/assets/research/photo-sources.json').read_text())}
    credits = {}
    def credit(record, title, kind, treatment, title_es=None):
        path = record.get('image')
        if not path or path in credits:
            return
        source = catalog.get(path, {})
        credits[path] = {
            'title': title,
            'title_es': title_es or title,
            'creator': record.get('image_credit') or source.get('creator', ''),
            'source': record.get('image_source_url') or source.get('source_url') or path,
            'license': record.get('image_license') or source.get('license', ''),
            'license_url': record.get('image_license_url') or source.get('license_url', ''),
            'kind': kind,
            'treatment': treatment,
        }
    video_settings = json.loads((ROOT / 'content/settings/site.json').read_text())
    video_poster = video_settings.get('campus_video_poster', '')
    if video_poster:
        credit({'image': '/' + video_poster.lstrip('/')}, 'Home video thumbnail', 'Video thumbnail',
               'Illustrative image, cropped to the video frame; the video itself is unchanged.', 'Miniatura del video de inicio')
    publications = {row['slug']: row for row in data['publications']}
    for pub in data['publications']:
        kind = 'Center-created bibliographic card' if pub.get('image_is_bibliographic') else 'Illustrative topic photograph' if pub.get('image_is_thematic') else 'Book cover' if pub['type'] == 'Book' else 'Article first page' if pub.get('image', '').endswith('-first-page.png') else 'Publication image'
        credit(pub, pub['title'], kind, 'Illustrative photograph, not study participants or location. Cropped to a consistent 3:2 landscape frame; no color filters.' if pub.get('image_is_thematic') else 'Displayed complete, without cropping or color filters.')
    for area in data['research_areas']:
        credit(area, area['name'], 'Research area image', 'Resized and cropped to fill the display frame; original source linked. No color filters.', area['name_es'])
        if area.get('banner'):
            credit(area['banner'], area['name'], 'Cover image', 'Resized and cropped to fill the display frame; original source linked. No color filters.', area['name_es'])
        for project in area.get('projects', []):
            credit(project, project['title'], 'Project image', 'Displayed complete, without cropping or color filters.' if project.get('image_fit') == 'contain' else 'Resized and cropped to match adjacent text; no color filters.', project['title_es'])
        for feature in area.get('publication_features', []):
            if feature['publication'] in publications:
                credit(feature, publications[feature['publication']]['title'], 'Journal-page capture', 'Displayed complete, without cropping or color filters.')
    items = ''
    for row in credits.values():
        license_link = ''
        if row['license_url']:
            license_link = '<p><a href="' + html.escape(row['license_url'], quote=True) + '">' + html.escape(row['license'] or 'License') + '</a></p>'
        items += ('<article class="photo-source"><div class="eyebrow">' + html.escape(row['kind']) + '</div><h2>' + html.escape(row['title']) + '</h2><p>' + html.escape(row['creator']) + '</p><p><a href="' + html.escape(row['source'], quote=True) + '">Image source</a></p>' + license_link + '<p>' + html.escape(row['treatment']) + '</p></article>')
    # Auxiliary pages share the site shell, not a section's current-page state.
    template = (site / 'research.html').read_text().replace('class="active" aria-current="page"', 'class=""')
    credit_main = (ROOT / 'templates/image-credits.html').read_text().replace('{{items}}', items)
    credit_page = re.sub(r'<main.*?</main>', lambda _: credit_main, template, flags=re.S)
    credit_page = re.sub(r'<title>.*?</title>', '<title>Image credits | UP Economics Research Center</title>', credit_page)
    credit_page = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Sources and credits for images used on the Center’s website.">', credit_page)
    (site / 'photo-credits.html').write_text(credit_page)
    # Render legal bodies from their actual language record, including any paragraph count.
    def legal_main(page, language):
        suffix = '_es' if language == 'es' else ''
        home_label = 'Inicio' if language == 'es' else 'Home'
        version_label = 'Versión' if language == 'es' else 'Version'
        body = ''
        for section in page['sections']:
            paragraphs = ''.join('<p>' + html.escape(text) + '</p>' for text in re.split(r'\n\s*\n', section['body' + suffix]) if text)
            links = ''
            for item in section.get('links', []):
                url = spanish_url(item['url']) if language == 'es' else (item.get('url_en') or item['url'])
                links += '<p><a href="' + html.escape(url, quote=True) + '">' + html.escape(item['label' + suffix]) + '</a></p>'
            body += '<section><h2>' + html.escape(section['heading' + suffix]) + '</h2>' + paragraphs + links + '</section>'
        home_url = '/es/' if language == 'es' else '/'
        title = html.escape(page['title' + suffix])
        version = '' if page['slug'] in {'privacy', 'terms'} else '<p class="legal-version">' + version_label + ': ' + html.escape(legal['version']) + '</p>'
        return '<main id="main-content" class="legal-page" tabindex="-1"><section class="page-hero"><div class="wrap"><div class="crumb"><a href="' + home_url + '">' + home_label + '</a> / ' + title + '</div><h1>' + title + '</h1><p>' + html.escape(page['summary' + suffix]) + '</p></div></section><div class="wrap legal-content">' + body + version + '</div></main>'

    legal_routes = {page['slug'] + '.html': page for page in legal['pages']}
    for route, page in legal_routes.items():
        markup = re.sub(r'<main.*?</main>', lambda m: legal_main(page, 'en'), template, flags=re.S)
        markup = re.sub(r'<title>.*?</title>', '<title>' + html.escape(page['title']) + ' | UP Economics Research Center</title>', markup)
        markup = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="' + html.escape(page['summary'], quote=True) + '">', markup)
        markup = markup.replace('class="active" aria-current="page"', 'class=""')
        (site / route).write_text(markup)
    pairs['Draft for institutional review. Not yet approved by Universidad Panamericana.'] = 'Borrador para revisión institucional. Aún no aprobado por la Universidad Panamericana.'
    pairs['Version: ' + legal['version']] = 'Versión: ' + legal['version']
    for en, es in [('Privacy notice','Aviso de privacidad'),('Terms of use','Términos de uso'),('Storage and external services','Almacenamiento y servicios externos'),('Copyright and attribution','Derechos de autor y atribución'),('Legal information','Información legal')]:
        pairs[en] = es
    # The conference uses the standard public header, with the same
    # accessible search controls and mobile navigation as the homepage.
    public_header = re.search(r'<header\b[^>]*>.*?</header>', (site / 'index.html').read_text(), flags=re.S)
    if not public_header or 'id="site-search"' not in public_header[0]:
        raise LocaleError('Missing shared public search header.')
    paths = [site / 'index.html' , *site.glob('*.html'), *site.glob('publications/*/index.html'), *site.glob('design/*.html')]
    for path in dict.fromkeys(paths):
        rel = path.relative_to(site).as_posix()
        english_url = '/' if rel == 'index.html' else '/' + rel.removesuffix('index.html') if rel.startswith('publications/') else '/' + rel
        source = path.read_text().replace('<b>At the Center</b>', '<b>At the Center</b><a href="/media.html">Media</a>').replace('</footer>', '<nav class="wrap legal-footer" aria-label="Legal information"><a href="/privacy.html">Privacy notice</a><a href="/terms.html">Terms of use</a><a href="/cookies.html">Storage and external services</a><a href="/rights.html">Copyright and attribution</a><a href="/photo-credits.html">Image credits</a></nav></footer>')
        # Insert the same navigation links in the desktop and mobile headers.
        home_active = rel in {'index.html', 'design/homepage-concept.html'}
        home_state = ' class="active" aria-current="page"' if home_active else ''
        home_link = f'<a href="/"{home_state}>Home</a>'
        is_conference = rel in {'annual-conference.html', 'design/annual-conference.html', 'conference-call-for-papers.html', 'design/conference-call-for-papers.html'}
        conference_state = ' class="active" aria-current="page"' if is_conference else ''
        conference_link = f'<a href="/annual-conference.html"{conference_state}>Conference</a>'
        if is_conference:
            header = public_header[0].replace('class="active" aria-current="page"', 'class=""')
            source = re.sub(r'<header\b[^>]*>.*?</header>', lambda match: header, source, count=1, flags=re.S)
        def update_header(header):
            links = re.sub(
                r'<a\b[^>]*\bhref="(?:/|/design/|design/)?research\.html"[^>]*>Research</a>',
                lambda link: home_link + link[0],
                header[0],
            )
            return re.sub(
                r'<a\b[^>]*\bhref="(?:/|/design/|design/)?publications\.html"[^>]*>Publications</a>',
                lambda link: link[0] + conference_link,
                links,
            )
        source = re.sub(r'<header\b[^>]*>.*?</header>', update_header, source, count=1, flags=re.S)
        footer = ('<div class="footer-bottom"><span>' + html.escape(settings['university']) + ' · ' + html.escape(settings['center_name']) + '</span>')
        if settings.get('footer_note'):
            footer += '<span>' + html.escape(settings['footer_note']) + '</span>'
        if settings.get('faculty_portal_url'):
            footer += '<a href="' + html.escape(settings['faculty_portal_url'], quote=True) + '" target="_blank" rel="noopener noreferrer">UP ERC Faculty Portal (Log in)</a>'
        footer += '</div>'
        source = re.sub(r'<div class="footer-bottom">.*?</div>', lambda match: footer, source, flags=re.S)
        source = re.sub(r'<a class="nav-cta"[^>]*>Contact</a>', '', source)
        source = re.sub(r'(src|href)="(?:/|design/)?(assets/[^"]+)"', r'\1="/design/\2"', source)
        source = re.sub(r'(src|href)="(?:design/)?(site-concept\.css|campus-video\.js|language\.js|mobile-navigation\.js|research-people\.js|publications\.js|news\.js)"', r'\1="/design/\2"', source)
        # Normalize visitor links to canonical routes even in the design previews.
        source = re.sub(r'href="(?:/design/|design/)?([a-z-]+\.html)([?#][^"]*)?"', lambda m: 'href="' + ('/' if m[1] == 'homepage-concept.html' else '/' + m[1]) + (m[2] or '') + '"', source)
        if rel.endswith('about.html'):
            source = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/#contact"><title>Contact | UP Economics Research Center</title></head><body><a href="/#contact">Contact</a></body></html>'
        source = source.replace('href="/design/site-concept.css"', f'href="/design/site-concept.css?v={style_version}"')
        translated = source.replace('Generating empirical evidence to move society <span class="up-emphasis">UP</span>ward', html.escape(settings['hero_summary_es']))
        translated = translated.replace('<h2>Research<br><strong>seminars.</strong></h2>', '<h2>Seminarios<br><strong>de investigación.</strong></h2>')
        if rel == 'photo-credits.html':
            for row in credits.values():
                translated = translated.replace('<h2>' + html.escape(row['title']) + '</h2>', '<h2>' + html.escape(row['title_es']) + '</h2>')
        translated = localize_markup(translated, pairs)
        if rel in {'index.html', 'design/homepage-concept.html'}:
            source = source.replace('</head>', ERC_RESEARCH_MAP_STYLE + '</head>', 1)
            translated = translated.replace('</head>', ERC_RESEARCH_MAP_STYLE + '</head>', 1)
            contact_section = '<section class="home-section home-contact">'
            if contact_section not in source or contact_section not in translated:
                raise LocaleError('Missing homepage Collaboration section')
            source = source.replace(contact_section, render_homepage_research_network('en') + contact_section, 1)
            translated = translated.replace(contact_section, render_homepage_research_network('es') + contact_section, 1)
        if rel.endswith('seminars.html') and seminar_spanish:
            for slot, markup in seminar_spanish.items():
                start = '<!-- CMS_SLOT:' + slot + ':START -->'
                end = '<!-- CMS_SLOT:' + slot + ':END -->'
                if start not in translated or end not in translated:
                    raise LocaleError('Missing seminar slot: ' + slot)
                prefix, remainder = translated.split(start, 1)
                _, suffix = remainder.split(end, 1)
                translated = prefix + start + localize_markup(markup, pairs) + end + suffix
        if rel in legal_routes:
            translated = re.sub(r'<main.*?</main>', lambda m: legal_main(legal_routes[rel], 'es'), translated, flags=re.S)
        if rel.startswith('publications/'):
            pub = next(row for row in data['publications'] if row['slug'] == path.parent.name)
            translated = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + html.escape(pub['abstract_es'][:250], quote=True) + '">', translated)
        translated = translated.replace('content="0;url=/#contact"', 'content="0;url=/es/#contact"')
        target = site / 'es' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        def version_scripts(markup):
            markup = re.sub(r'<!-- CMS_SLOT:[a-z_]+:(?:START|END) -->', '', markup)
            return re.sub(r'src="(/design/[^"?]+\.js)"', lambda m: 'src="' + m[1] + '?v=' + hashlib.sha256((site / m[1].lstrip('/')).read_bytes()).hexdigest()[:12] + '"', markup)
        target.write_text(version_scripts(decorate(translated, english_url, 'es')))
        path.write_text(version_scripts(decorate(source, english_url, 'en')))
