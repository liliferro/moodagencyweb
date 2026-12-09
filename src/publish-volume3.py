"""Incrementally publish Volumen III: three new guides and one canonical update.

Uses the current article shell without rebuilding the homepage or translations.
Run from any directory: python src/publish-volume3.py
Requires lxml. Images are versioned web assets alongside the existing blog images.
"""
from copy import deepcopy
from pathlib import Path
from html import escape
import json
from lxml import html, etree

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://mood-agency.com'
DATA = json.loads((ROOT / 'src/industrial-volume3-20261208.json').read_text())
DATE = '2026-12-08'
STAMP = DATE + 'T23:00:00-06:00'
AUTHOR = BASE + '/autora/liliana-ferro/'
TEMPLATE = html.document_fromstring((ROOT / 'blog/crm-para-empresa-industrial/index.html').read_text())
ALL = json.loads((ROOT / 'src/articles.json').read_text())
TITLES = {a['slug']: a['title'] for a in ALL + DATA}

def write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html.tostring(doc, encoding='unicode', method='html', doctype='<!DOCTYPE html>') + '\n')

def meta(doc, key, value, prop=False):
    attr = 'property' if prop else 'name'
    matches = doc.xpath('//head/meta[@%s="%s"]' % (attr, key))
    node = matches[0] if matches else etree.SubElement(doc.find('head'), 'meta', {attr:key})
    node.set('content', str(value))

def image_markup(a, hero=False):
    path = a['image']; small = path.replace('.webp', '-768.webp')
    sizes = '(max-width: 800px) 92vw, 860px' if hero else '(max-width: 700px) 92vw, (max-width: 1000px) 45vw, 380px'
    return (f'<img src="{path}" srcset="{small} 768w, {path} 1536w" sizes="{sizes}" '
            f'alt="{escape(a["image_alt"], quote=True)}" width="1536" height="1024" decoding="async" '
            f'loading="{"eager" if hero else "lazy"}" ' + ('fetchpriority="high" ' if hero else '') +
            'style="display:block;width:100%;height:auto;border-radius:20px' + ('' if hero else ';margin-bottom:18px') + '">')

def related_markup(slugs):
    return ''.join(f'<li><a href="/blog/{s}/">{escape(TITLES[s])}</a></li>' for s in slugs)

for a in DATA:
    published = a['datePublished']
    pub_date = published[:10]
    months = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
    pub_label = f'{int(pub_date[8:])} de {months[int(pub_date[5:7])-1]} de {pub_date[:4]}'
    revision = f' · Actualizado el <time datetime="{DATE}">8 de diciembre de 2026</time>' if a.get('updated') else ''
    doc = deepcopy(TEMPLATE)
    url = BASE + '/blog/' + a['slug'] + '/'
    title = a['seo_title'] + ' | Mood Agency'
    doc.find('head/title').text = title
    doc.xpath('//link[@rel="canonical"]')[0].set('href', url)
    for key,val in {'description':a['summary'],'author':'Liliana Ferro','twitter:title':title,'twitter:description':a['summary'],'twitter:image':BASE+a['image'],'twitter:image:alt':a['image_alt']}.items():meta(doc,key,val)
    for key,val in {'og:title':title,'og:description':a['summary'],'og:url':url,'og:image':BASE+a['image'],'og:image:alt':a['image_alt'],'og:image:type':'image/webp','article:published_time':published,'article:modified_time':STAMP,'article:author':AUTHOR}.items():meta(doc,key,val,True)
    # These manuscripts are in Spanish only. Do not claim a missing English equivalent.
    for node in doc.xpath('//head/link[@hreflang]'):node.getparent().remove(node)
    for node in doc.xpath('//nav[contains(@class,"language-switch")]/a'):
        if node.get('data-language')=='es':node.set('href', '/blog/'+a['slug']+'/')
        else:
            node.set('href','/en/blog/');node.set('aria-label','Explore the blog in English');node.set('title','Blog in English')
    script = doc.xpath('//script[@type="application/ld+json"]')[0]
    graph = json.loads(script.text)['@graph']
    graph = [x for x in graph if x['@type'] in ('Organization','WebSite')]
    graph.extend([
        {'@type':'WebPage','@id':url+'#page','url':url,'name':a['title'],'description':a['summary'],'inLanguage':'es-MX','isPartOf':{'@id':BASE+'/#website'},'primaryImageOfPage':{'@id':url+'#primaryimage'}},
        {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':name,'item':href} for i,(name,href) in enumerate([('Inicio',BASE+'/'),('Blog',BASE+'/blog/'),(a['title'],url)])]},
        {'@type':'ImageObject','@id':url+'#primaryimage','url':BASE+a['image'],'contentUrl':BASE+a['image'],'width':1536,'height':1024,'caption':a['image_alt']},
        {'@type':'Person','@id':AUTHOR+'#person','name':'Liliana Ferro','url':AUTHOR,'jobTitle':'Directora de Mood Agency','worksFor':{'@id':BASE+'/#organization'}},
        {'@type':'Article','@id':url+'#article','headline':a['title'],'description':a['summary'],'inLanguage':'es-MX','datePublished':published,'dateModified':STAMP,'mainEntityOfPage':{'@id':url+'#page'},'author':{'@type':'Person','@id':AUTHOR+'#person','name':'Liliana Ferro','url':AUTHOR},'publisher':{'@id':BASE+'/#organization'},'image':{'@id':url+'#primaryimage'},'citation':[BASE+s[1] if s[1].startswith('/') else s[1] for s in a['sources']]}
    ])
    script.text = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':'))
    body = html.fragment_fromstring(a['body'], create_parent='div')
    toc = []
    for i,node in enumerate(body.xpath('./h2'),1):
        node.set('id',f'seccion-{i}');toc.append(f'<li><a href="#seccion-{i}">{escape(node.text_content())}</a></li>')
    body_html = ''.join(html.tostring(x,encoding='unicode') for x in body)
    sources = '<h2>Fuentes y referencias</h2><ul>'+''.join(f'<li><a href="{escape(url,quote=True)}">{escape(label)}</a></li>' for label,url in a['sources'])+'</ul>'
    main = html.fromstring(f'''<main id="contenido"><section class="section"><div class="wrap">
      <nav aria-label="Ruta de navegación" class="breadcrumb"><a href="/">Inicio</a> / <a href="/blog/">Blog</a></nav>
      <p class="eyebrow">{escape(a['category'])}</p><h1 style="font-size:clamp(32px,5.5vw,76px);overflow-wrap:anywhere">{escape(a['title'])}</h1>
      <p class="lede">{escape(a['summary'])}</p></div></section>
      <section class="section"><div class="wrap"><article class="narrow prose">
      <p class="muted">Por <a href="/autora/liliana-ferro/">Liliana Ferro</a> · Publicado el <time datetime="{pub_date}">{pub_label}</time>{revision}</p>
      <figure style="margin:24px 0">{image_markup(a,True)}<figcaption class="small">Ilustración editorial generada con IA para Mood Agency.</figcaption></figure>
      <details class="service-card"><summary>En esta guía</summary><ul>{''.join(toc)}</ul></details>
      {body_html}{sources}
      <p class="note">Los ejemplos hipotéticos, tiempos y plantillas son orientativos. Adapta los criterios a tu operación. Las métricas de los casos citados describen sus periodos y alcances; no garantizan resultados para otra empresa.</p>
      <aside><h2>Continúa con estas guías</h2><ul>{related_markup(a['related'])}</ul></aside>
      <div class="service-card"><h2>De la idea a tu operación</h2><p>Cuéntanos qué vende tu empresa, a quién atiende y qué quieres mejorar.</p><a class="btn" data-cta="article-industrial" href="https://wa.me/525573513896" target="_blank" rel="noopener noreferrer">Hablemos de tu proyecto</a></div>
      <p class="note"><a href="/politica-editorial/">Política editorial</a></p>
      </article></div></section></main>''')
    old = doc.xpath('//main')[0];old.getparent().replace(old,main)
    write(ROOT/'blog'/a['slug']/'index.html',doc)

# Keep the canonical article data aligned for future builds.
new_slugs = {a['slug'] for a in DATA}
ALL = [a for a in ALL if a['slug'] not in new_slugs] + DATA

# Minimal related-reading links from existing, relevant guides; preserve their copy and author.
backlinks = {
    'web-que-convierte-sin-friccion':[DATA[0]['slug']],
    'por-que-tu-sitio-web-no-genera-cotizaciones':[DATA[0]['slug']],
    'ia-para-vendedores-industriales':[DATA[1]['slug']],
    'ia-marketing-supervision-humana':[DATA[1]['slug']],
    'medir-leads-sin-confundir-clics-con-clientes':[DATA[2]['slug']],
    'indicadores-ventas-industriales-tablero-direccion':[DATA[2]['slug']],
    'leads-b2b-con-poco-presupuesto':[DATA[3]['slug']],
    'seo-industrial-productos-aplicaciones':[DATA[3]['slug']],
}

for slug,targets in backlinks.items():
    path = ROOT/'blog'/slug/'index.html';doc = html.document_fromstring(path.read_text())
    asides = doc.xpath('//article/aside')
    if asides:
        lists = asides[-1].xpath('./ul')
        container = lists[0] if lists else etree.SubElement(asides[-1], 'ul')
    else:
        aside=html.fromstring('<aside><h2>Continúa con estas guías</h2><ul></ul></aside>');doc.xpath('//article')[0].append(aside);container=aside.xpath('./ul')[0]
    for target in targets:
        if not container.xpath('./li/a[@href="/blog/%s/"]'%target):container.append(html.fromstring(related_markup([target])))
    write(path,doc)
    for a in ALL:
        if a['slug']==slug:a['related']=list(dict.fromkeys(a.get('related',[])+targets))
(ROOT/'src/articles.json').write_text(json.dumps(ALL,ensure_ascii=False,indent=2)+'\n')

index=html.document_fromstring((ROOT/'blog/index.html').read_text())
grid=index.xpath('//main//div[@class="grid"]')[0]
for card in list(grid):
    if card.get('href','').strip('/').split('/')[-1] in new_slugs:grid.remove(card)
for a in reversed(DATA):
    card=html.fromstring(f'<a class="card service-card" href="/blog/{a["slug"]}/">{image_markup(a)}<p class="eyebrow">{escape(a["category"])}</p><h3>{escape(a["title"])}</h3><p>{escape(a["summary"])}</p><span>Leer guía →</span></a>')
    grid.insert(0,card)
write(ROOT/'blog/index.html',index)

manifest=json.loads((ROOT/'src/page-manifest.json').read_text())
new_paths={'/blog/'+s+'/' for s in new_slugs}
manifest=[x for x in manifest if x['path'] not in new_paths]+[{'path':'/blog/'+a['slug']+'/','title':a['title'],'description':a['summary']} for a in DATA]
(ROOT/'src/page-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

NS='http://www.sitemaps.org/schemas/sitemap/0.9';IMG='http://www.google.com/schemas/sitemap-image/1.1'
tree=etree.parse(str(ROOT/'sitemap.xml'));root=tree.getroot()
urls={node.findtext('{'+NS+'}loc'):node for node in root}
for a in DATA:
    url=BASE+'/blog/'+a['slug']+'/'
    if url in urls:root.remove(urls[url])
    node=etree.SubElement(root,'{'+NS+'}url');etree.SubElement(node,'{'+NS+'}loc').text=url
    etree.SubElement(node,'{'+NS+'}lastmod').text=DATE
    im=etree.SubElement(node,'{'+IMG+'}image');etree.SubElement(im,'{'+IMG+'}loc').text=BASE+a['image']
blog=urls.get(BASE+'/blog/')
if blog is not None:
    last=blog.find('{'+NS+'}lastmod')
    if last is None:last=etree.SubElement(blog,'{'+NS+'}lastmod')
    last.text=DATE
tree.write(str(ROOT/'sitemap.xml'),encoding='utf-8',xml_declaration=True)

marker='## Decisiones de marketing industrial · volumen III · diciembre de 2026'
block=marker+'\n\n'+'\n'.join(f'- [{a["title"]}]({BASE}/blog/{a["slug"]}/): {a["summary"]} Autora: Liliana Ferro. Publicado: {a["datePublished"][:10]}. Revisado: {DATE}.' for a in DATA)+'\n'
for name in ('llms.txt','llms-full.txt'):
    path=ROOT/name
    text=path.read_text().split(marker)[0].rstrip()
    # Remove outdated summaries for the preserved URL, including pre-existing duplicates.
    lines=[line for line in text.splitlines() if not any(BASE+'/blog/'+slug+'/' in line for slug in new_slugs)]
    path.write_text('\n'.join(lines).rstrip()+'\n\n'+block)
print(f'Published three new guides and updated one existing URL locally; index has {len(ALL)} articles.')
