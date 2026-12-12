from html import escape
import json
from pathlib import Path
import re
import sys

source = Path(__file__).parent / 'web-content'
app = Path(sys.argv[1])
site = Path(sys.argv[2])
lang = {
    'de-DE': ('', 'de', 'Deutsch', 'funktionen', 'umzug'),
    'en-US': ('en/', 'en', 'English', 'features', 'move'),
    'es': ('es/', 'es', 'Español', 'features', 'move'),
    'fr-FR': ('fr/', 'fr', 'Français', 'features', 'move'),
    'it-IT': ('it/', 'it', 'Italiano', 'features', 'move'),
    'ja-JP': ('ja/', 'ja', '日本語', 'features', 'move'),
    'pt-BR': ('pt-br/', 'pt-BR', 'Português (Brasil)', 'features', 'move'),
    'zh-Hant': ('zh-hant/', 'zh-Hant', '繁體中文', 'features', 'move'),
}
privacy_rights = {
    'en-US': 'Contact the studio for access, correction or deletion requests. You may also file a complaint with a data protection supervisory authority.',
    'es': 'Para solicitar acceso, rectificación o supresión, contacta con el estudio. También puedes presentar una reclamación ante una autoridad de protección de datos.',
    'fr-FR': 'Pour exercer vos droits d’accès, de rectification ou d’effacement, contactez le studio. Vous pouvez aussi déposer une réclamation auprès d’une autorité de protection des données.',
    'it-IT': 'Per richieste di accesso, rettifica o cancellazione, contatta lo studio. Puoi anche presentare un reclamo a un’autorità per la protezione dei dati.',
    'ja-JP': '開示、訂正、削除のご請求はスタジオにお問い合わせください。データ保護監督機関に苦情を申し立てることもできます。',
    'pt-BR': 'Para solicitar acesso, correção ou exclusão de dados, entre em contato com o estúdio. Você também pode apresentar uma reclamação à autoridade de proteção de dados.',
    'zh-Hant': '如需查閱、更正或刪除資料，請聯絡工作室。您也可以向資料保護主管機關提出申訴。',
}
labels = dict(v.split('=', 1) for v in (
    'MYDAY=My Day|IMPORTANT=Important|PLANNED=Planned|NEW_LIST=New list|LIST_NAME=List name|SAVE=Save|'
    'QUICK=Add a task|ADD=Add|ADD_STEP=Add step|SAVE_DETAILS=Save details|IMPORT_FILE=Import a file|'
    'IMPORT_FOLDER=Import a folder|PREVIEW=Preview|IMPORT_PREVIEW=Import preview|IMPORT_SELECTED=Import selected|'
    'EXPORT=Export tasks|BACKUP=Back up now|SAVE_DB=Save database copy as…|SETTINGS=Settings|'
    'CHOOSE_BACKUP=Choose backup folder…|RESTORE=Restore backup|REPLACE=Replace from backup|LANGUAGE=Language|'
    'APPEARANCE=Appearance|ABOUT=About Tasknook').split('|'))
pattern = re.compile(r'\{\{([A-Z_]+)\}\}')
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
base = read(source / 'en-US.json')
root = 'https://minh.systems/Tasknook/'
legal = 'https://minh.systems/MinhNguyenStudios/impressum.html'
policy = 'https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement'
mail = '<a href="mailto:mip@gmx.biz">mip@gmx.biz</a>'
cs = (app / 'Loc.cs').read_text(encoding='utf-8')
duo = dict((k, (en, de)) for k, en, de in re.findall(r'\["([^"\\]+)"\]\s*=\s*\("([^"\\]+)",\s*"([^"\\]+)"\)', cs))
pages = ('index.html', 'support.html', 'privacy.html')
destinations = {}
for code, (path, tag, native, feature, move) in lang.items():
    text = read(source / (code + '.json'))
    assert set(text) == set(base), code
    for key in text:
        assert sorted(pattern.findall(text[key])) == sorted(pattern.findall(base[key])), (code, key)
    text.update(rightsBody=privacy_rights.get(code,text['rightsBody']))
    if code in ('en-US','de-DE'):
        ui = {label:duo[label][code == 'de-DE'] for label in labels.values()}
    else:
        ui = read(app / 'Localization' / (code + '.json'))
    def label(match):
        return '<strong>' + escape(ui[labels[match[1]]]) + '</strong>'
    def h(key):
        return pattern.sub(label, escape(text[key]))
    rel = '../' if path else './'
    def url(to, page):
        return rel + lang[to][0] + page
    def common(page, content):
        title = 'Tasknook · ' + text[{'index.html':'product','support.html':'supportTitle','privacy.html':'privacyTitle'}[page]]
        canon = root + path + page
        alts = '\n'.join(f'<link rel="alternate" hreflang="{v[1]}" href="{root+v[0]+page}">' for v in lang.values())
        picker = ''.join(f'<li><a href="{url(k,page)}" hreflang="{v[1]}" lang="{v[1]}"'+(' aria-current="page"' if k==code else '')+f'>{v[2]}</a></li>' for k,v in lang.items())
        return f"""<!doctype html>
<!-- Generated from reviewed locale copy and the app’s current labels. -->
<html lang="{tag}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{escape(title)}</title>
<meta name="description" content="{h('description')}">
<link rel="canonical" href="{canon}">
{alts}
<link rel="alternate" hreflang="x-default" href="{root}en/{page}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Tasknook">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{h('description')}">
<meta property="og:url" content="{canon}">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}style.css?v=3">
</head><body>
<a class="skip" href="#main">{h('skip')}</a>
<header class="top"><nav class="wrap"><a class="brand" href="./"><img alt="" src="{rel}img/logo.svg" width="40" height="40"><span>Tasknook</span></a>
<div class="links"><a href="./#{feature}">{h('features')}</a><a href="support.html">{h('support')}</a>
<details class="locale-picker"><summary title="{h('languages')}" aria-label="{h('languages')}: {native}"><span aria-hidden="true">◎</span> {tag.upper()}</summary><ul>{picker}</ul></details></div></nav></header>
<main id="main"{' class="wrap doc"' if page!='index.html' else ''}>
{content}
</main>
<footer><div class="wrap footer-grid">
<a class="brand" href="./"><img alt="" src="{rel}img/logo.svg" width="32" height="32"><span>Tasknook</span></a>
<div><a href="support.html">{h('support')}</a><a href="privacy.html">{h('privacy')}</a><a href="{legal}">{h('legal')}</a></div>
</div><div class="wrap footer-bottom"><span>© 2026–2027 Minh Nguyen Studios</span><p>{h('affiliate')}</p></div></footer>
</body></html>"""
    def doc(index, body):
        return f'<section class="doc-section" id="{index}"><h2>{h(body[0])}</h2>' + ''.join(f'<p>{h(x)}</p>' for x in body[1:]) + '</section>'
    def docs(title, intro):
        return f'<header class="doc-head"><h1>{h(title)}</h1><p>{h(intro)}</p></header>'
    cards = ''.join(f'<article class="feature-card"><div class="card-top"><span class="card-number">0{i}</span></div><h3>{h(f"feature{i}Title")}</h3><p>{h(f"feature{i}")}</p></article>' for i in range(1,4))
    home = f"""<section class="hero"><div class="wrap tasknook-hero-grid"><div class="hero-copy">
<p class="eyebrow"><span class="status-dot" aria-hidden="true"></span>{h('status')}</p>
<h1>{h('hero1')}<br><em>{h('hero2')}</em></h1><p class="lead">{h('intro')}</p>
<div class="actions"><a class="btn" href="#{feature}">{h('features')}</a><a class="text-link" href="support.html#import">{h('guide')}</a></div>
<p class="note">{h('coming')}</p></div>
<figure class="tasknook-preview"><a href="{rel}img/tasknook-windows-preview-light.png" aria-label="{h('shotFull')}"><picture>
<source media="(prefers-color-scheme: dark)" srcset="{rel}img/tasknook-windows-preview-dark.png">
<img src="{rel}img/tasknook-windows-preview-light.png" width="1938" height="1038" alt="{h('shotAlt')}" fetchpriority="high">
</picture></a><figcaption>{h('shotCaption')}</figcaption></figure></div></section>
<section id="{feature}"><div class="wrap"><div class="section-heading"><h2>{h('featuresTitle')}</h2></div><div class="feature-grid">{cards}</div></div></section>
<section id="{move}"><div class="wrap import-grid"><div><h2>{h('importTitle')}</h2>
<a class="text-link" href="support.html#import">{h('guide')} <span aria-hidden="true">↗</span></a></div>
<div class="bank-card"><p>{h('importBody1')}</p><p>{h('importCaveat')}</p></div></div></section>
<section class="privacy-section"><div class="wrap privacy-grid"><div><h2>{h('privacyCall')}</h2>
<p>{h('privacySummary')}</p><a class="text-link" href="privacy.html">{h('privacy')} <span aria-hidden="true">↗</span></a></div></div></section>
<section class="tasknook-languages"><div class="wrap"><div class="bank-card"><h2>{h('appLanguagesTitle')}</h2><p>{h('appLanguagesText')}</p></div></div></section>"""
    topics = [('tasks', ('tasksTitle','tasksBody')), ('edit', ('editTitle','editBody')),
              ('import', ('importTitle','importBody1','importBody2','importCaveat')),
              ('backup', ('backupTitle','backupBody1','backupBody2')), ('settings', ('settingsTitle','settingsBody'))]
    support = docs('supportTitle','supportIntro') + '<nav class="toc">' + ''.join(f'<a href="#{k}">{h(t[0])}</a>' for k,t in topics) + '</nav>\n'
    support += '\n'.join(doc(k,t) for k,t in topics)
    support += f'<section class="doc-section" id="contact"><h2>{h("helpTitle")}</h2><p>{h("helpBody")}</p><p>{mail}</p></section>'
    privacy = docs('privacyTitle','privacyIntro')
    privacy += f'<section class="doc-section" id="publisher"><h2>{h("controllerTitle")}</h2><p>{h("controllerBody")}</p><p><a href="{legal}">{h("legal")}</a> · {mail}</p></section>'
    privacy += '\n'.join(doc(k,(k+'Title',k+'Body')) for k in ('local','file','notification','store'))
    privacy += f'<section class="doc-section" id="website"><h2>{h("webTitle")}</h2><p>{h("webBody")}</p><p><a href="{policy}">{h("privacyLink")}</a></p></section>'
    privacy += f'<section class="doc-section" id="rights"><h2>{h("rightsTitle")}</h2><p>{h("rightsBody")}</p><p>{mail}</p></section>'
    for page, body in zip(pages,(home,support,privacy)):
        dest = site / path / page
        destinations[dest] = common(page,body)+'\n'
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += ''.join(f'  <url><loc>{root+path+page}</loc></url>\n' for path,*_ in lang.values() for page in pages)
destinations[site/'sitemap.xml'] = sitemap + '</urlset>\n'
for dest, body in destinations.items():
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(body,encoding='utf-8')
print(f'{len(destinations)-1} pages in {len(lang)} languages; app label and locale parity verified.')
