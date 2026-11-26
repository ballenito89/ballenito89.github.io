"""Regenerate static HTML and Markdown from the two public JSON files (Python 3.9+)."""
import argparse
import html
import json
import posixpath
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))
def write(path, value):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8', newline='\n')
def esc(value):
    return html.escape(str(value), quote=True)
def link(url, label, attrs=''):
    return f'<a href="{esc(url)}" {attrs}>{esc(label)}</a>'
def relative(start, target):
    return posixpath.relpath(target, posixpath.dirname(start) or '.')
def local_name(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', value):
        raise ValueError(f'Invalid public file name: {value}')
    return value
def site_path(lang, page):
    return ('en/' if lang == 'en' else '') + page
def project_path(p):
    return 'proyectos/' + p['slug'] + '.html'
def image_path(name):
    return 'assets/img/proyectos/' + local_name(name)
def plan_image_path(name):
    return 'assets/img/planos/' + local_name(name)
def clean_url(value):
    return re.sub(r'^https?://(www\.)?', '', value).rstrip('/')
def localized(d, key, lang):
    value = d[key]
    return value[lang] if isinstance(value, dict) else value
def alternate(lang):
    return 'en' if lang == 'es' else 'es'

def render(lang, page, profile, projects, base):
    es = lang == 'es'
    def t(a,b): return a if es else b
    def val(d,k): return localized(d,k,lang)
    path = site_path(lang,page)
    def shared(target): return relative(path,target)
    def href(target): return shared(site_path(lang,target))
    def page_link(target,label,attrs=''): return link(href(target),label,attrs)
    def img(name,alt,cls='',eager=False):
        load='fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<img class="{esc(cls)}" src="{esc(shared(image_path(name)))}" alt="{esc(alt)}" decoding="async" {load}>'
    photo = profile['portrait']
    photo_url = shared('assets/img/' + local_name(photo['file']))
    portrait = f'<img class="portrait" src="{esc(photo_url)}" alt="{esc(val(photo,"alt"))}" width="540" height="720" decoding="async">'
    def heading(text): return '<h2>'+esc(text)+'</h2>'
    def para(text): return '<p>'+esc(text)+'</p>'
    def tags(p): return '<ul class="tags">'+''.join('<li>'+esc(tag[lang])+'</li>' for tag in p['tags'])+'</ul>'
    def card(p):
        filters=esc(json.dumps([x[lang] for x in p['tags']],ensure_ascii=False))
        return f'''<article class="card" data-tags="{filters}"><a class="card-main" href="{esc(href(project_path(p)))}">
        <div class="card-image">{img(p['image'],val(p,'alt'))}</div><div class="card-copy"><p class="status">{esc(val(p,'status'))}</p>
        <h3>{esc(val(p,'title'))}</h3></div></a><div class="card-rest"><p>{esc(val(p,'summary'))}</p>{tags(p)}</div></article>'''
    def skill_grid(with_links):
        items=[]
        lookup={p['slug']:p for p in projects}
        for s in profile['skills']:
            evidence=''
            if with_links:
                evidence=' '.join(page_link(project_path(lookup[k]),val(lookup[k],'title')) for k in s['projects'])
                evidence='<div class="skill-links">'+evidence+'</div>'
            items.append('<div><h3>'+esc(val(s,'group'))+'</h3>'+para(val(s,'items'))+evidence+'</div>')
        return '<div class="skills">'+''.join(items)+'</div>'
    def cv_download(ext,label,cls=''):
        filename=('cv-en' if not es else 'cv')+'.'+ext
        return link(shared('downloads/'+filename),label,'class="'+cls+'"')
    index_label=t('Inicio','Home')
    projects_label=t('Proyectos','Projects')
    portfolio_label=t('Portafolio de proyectos','Project portfolio')
    cv_label=t('Currículum','Résumé')
    detail=next((p for p in projects if page==project_path(p)),None)
    nav_items=[('index.html',index_label),('proyectos/index.html',projects_label),('cv.html','CV')]
    name=esc(profile['name']); location=esc(profile['location']); title=val(profile,'focus')
    nav=''.join(page_link(k,v,'aria-current="page"' if page==k else '') for k,v in nav_items)
    other=alternate(lang)
    switch=link(shared(site_path(other,page)),other.upper(),f'lang="{other}" hreflang="{other}" aria-label="'+t('View this page in English','Ver esta página en español')+'"')
    header=f'''<header class="site-head"><div class="shell head-inner">{page_link('index.html',profile['name'],'class="brand"')}<nav aria-label="{t('Navegación principal','Main navigation')}">{nav}{switch}</nav></div></header>'''
    contact=link('mailto:'+profile['email'],profile['email'])
    github=link(profile['github'],'GitHub')
    linkedin_url=profile.get('linkedin','')
    linkedin=link(linkedin_url,'LinkedIn') if linkedin_url else ''
    foot_links=' · '.join(x for x in [contact,github,linkedin] if x)
    school=val(profile,'school')
    date=profile['updated']
    updated=t('Actualizado','Updated')
    foot=f'''<footer class="site-foot"><div class="shell"><div><strong>{name}</strong><p>{location}</p></div><div>{foot_links}<p>{updated} <time datetime="{esc(date)}">{esc(date)}</time></p></div></div></footer>'''
    description=val(profile,'intro')
    social_image=profile['hero']['image']
    if page=='index.html':
        featured=[p for p in projects if p['featured']][:6]
        h=profile['hero'];hp=next(p for p in projects if p['slug']==h['project'])
        content=f'''<section class="hero"><div class="hero-text"><div class="hero-identity">{portrait}<div><p class="kicker">{esc(val(profile,'title'))}</p>
        <h1>{name}</h1></div></div><p class="focus">{esc(title)}</p><p class="hero-loc">{location} · UABC · {esc(val(profile,'study').split(' · ')[0])}</p>
        {para(description)}<div class="actions">{page_link('cv.html',t('Ver currículum','View résumé'),'class="button"')}{github}{linkedin}{link('mailto:'+profile['email'],t('Correo','Email'))}</div></div>
        <figure class="hero-media"><a href="{esc(href(project_path(hp)))}" aria-label="{esc(val(hp,'title'))}"><div>{img(h['image'],val(h,'alt'),eager=True)}</div>
        </a><figcaption>{esc(val(h,'caption'))}</figcaption></figure></section>
        <section class="section"><div class="section-head">{heading(t('Proyectos destacados','Featured projects'))}{page_link('proyectos/index.html',t('Ver portafolio','View portfolio'))}</div>
        <div class="grid">{''.join(card(p) for p in featured)}</div></section><section class="section split">{heading(t('Formación','Education'))}
        <div><h3>{esc(val(profile,'degree'))}</h3>{para(school)}{para(val(profile,'study'))}</div></section>
        <section class="section">{heading(t('Habilidades técnicas','Technical skills'))}{skill_grid(True)}</section>'''
    elif page=='cv.html':
        title=cv_label
        project_items=''.join('<li><strong>'+page_link(project_path(p),val(p,'title'))+'</strong> <span class="team-inline">('+esc(cv_context(p,lang))+')</span> · '+esc(val(p,'cv'))+'</li>' for p in projects if p.get('cv'))
        skill_items=''.join('<li><strong>'+esc(val(s,'group'))+'.</strong> '+esc(val(s,'items'))+'</li>' for s in profile['skills'])
        cv_links=' · '.join([location,contact,link(profile['github'],clean_url(profile['github']))]+([link(linkedin_url,clean_url(linkedin_url))] if linkedin_url else []))
        content=f'''<div class="cv-tools actions">{cv_download('pdf',t('CV para postulación (PDF)','ATS résumé (PDF)'),'button')}{link(shared('downloads/'+('cv-foto.pdf' if es else 'cv-en-foto.pdf')),t('CV con fotografía (PDF)','Résumé with photo (PDF)'))}{cv_download('md','Markdown')}
        <button class="js-print" type="button" hidden>{t('Imprimir','Print')}</button></div><article class="cv"><header class="cv-identity">{portrait}<div><h1>{name}</h1><p class="cv-title">{esc(val(profile,'title'))} · {esc(val(profile,'focus'))}</p>
        <p class="cv-contact">{cv_links}</p></div></header>
        <section>{heading(t('Perfil','Profile'))}{para(description)}</section>
        <section>{heading(t('Formación','Education'))}<p><strong>{esc(val(profile,'degree'))}</strong> · {esc(school)}<br>{esc(val(profile,'study'))}</p></section>
        <section>{heading(t('Proyectos','Projects'))}<ul>{project_items}</ul></section>
        <section>{heading(t('Habilidades técnicas','Technical skills'))}<ul>{skill_items}</ul></section><section>{heading(t('Idiomas','Languages'))}{para(val(profile,'language'))}</section></article>'''
    elif detail is None:
        title=portfolio_label;description=t('Diseños, prototipos y pruebas de sistemas electrónicos.','Electronic system designs, prototypes and tests.')
        filter_html=''
        if len(projects)>6:
            options=sorted({tag[lang] for p in projects for tag in p['tags']})
            filter_html=f'''<div class="filters" hidden><label for="tag">{t('Área o tecnología','Area or technology')}</label>
            <select id="tag"><option value="">{t('Todas','All')}</option>{''.join('<option>'+esc(v)+'</option>' for v in options)}</select>
            <button type="button" id="reset">{t('Restablecer','Reset')}</button><p role="status" id="matches" data-unit="{t('proyectos','projects')}"></p></div>'''
        content=f'''<section class="page-intro"><h1>{esc(title)}</h1>{para(description)}</section>{filter_html}<div class="grid portfolio">{''.join(card(p) for p in projects)}</div>'''
    else:
        p=detail; title=val(p,'title');description=val(p,'summary');social_image=p['image']
        specs=[(t('Contexto','Context'),val(p,'context'))]
        if p.get('period'): specs.append((t('Periodo documentado','Documented period'),val(p,'period')))
        if p.get('team'): specs.append((t('Equipo','Team'),team_label(p,es)))
        keyvals=''.join('<div><dt>'+esc(a)+'</dt><dd>'+esc(b)+'</dd></div>' for a,b in specs)
        fields=[('problem',t('Problema','Problem')),('solution',t('Arquitectura','Architecture')),('hardware','Hardware'),('software',t('Firmware y software','Firmware and software')),('result',t('Resultados','Results')),('improve',t('Aprendizajes y mejoras','Lessons and next steps'))]
        sections=''.join('<section>'+heading(label)+para(val(p,key))+'</section>' for key,label in fields if key in p)
        diagram=''
        if p.get('blocks'):
            diagram_title=t('Cadena de audio','Audio signal chain') if p['slug']=='master-control-2' else t('Diagrama de bloques','Block diagram')
            blocks=''.join('<li><strong>'+esc(val(b,'label'))+'</strong><span>'+esc(val(b,'detail'))+'</span></li>' for b in p['blocks'])
            diagram='<figure class="block-flow"><figcaption>'+esc(diagram_title)+'</figcaption><ol>'+blocks+'</ol></figure>'
        gallery=''.join('<figure>'+img(g['image'],val(g,'caption'))+'<figcaption>'+esc(val(g,'caption'))+'</figcaption></figure>' for g in p.get('gallery',[]))
        doc=p.get('document')
        if doc:gallery+=link(shared('downloads/evidencia/'+local_name(doc['file'])),val(doc,'label')+' (PDF)','class="evidence-link"')
        evidence_sec=f'<section class="evidence">{heading(t("Evidencia de diseño y montaje","Design and build evidence"))}{gallery}</section>' if gallery else ''
        designs_sec=''
        if p.get('designs'):
            has_pcb=any(d.get('kind')=='pcb' for d in p['designs'])
            sec_title=t('Esquemático y diseño de PCB','Schematic and PCB layout') if has_pcb else t('Planos esquemáticos','Design schematics')
            cards=[]
            for idx,d in enumerate(p['designs']):
                kind=d.get('kind','schematic')
                pdf_href=shared('downloads/evidencia/'+local_name(d['file']))
                d_title=val(d,'title')
                d_sub=f'<p class="plan-sub">{esc(val(d,"subtitle"))}</p>' if d.get('subtitle') else ''
                sheets=d['sheets']
                pdf_btn=link(pdf_href,t('Abrir PDF vectorial','Open vector PDF'),'class="button js-pdf-link" target="_blank" rel="noopener"')
                zoom_btn=f'<button type="button" class="js-zoom" hidden>{t("Ampliar","Zoom")}</button>'
                if len(sheets)==1:
                    s0=sheets[0]
                    s0_src=shared(plan_image_path(s0['image']))
                    s0_cap=val(s0,'caption')
                    cards.append(f'''<div class="plan-card" data-kind="{esc(kind)}" data-pdf="{esc(pdf_href)}"><div class="plan-head"><div><h3>{esc(d_title)}</h3>{d_sub}</div>
                    <div class="plan-actions">{zoom_btn}{pdf_btn}</div></div>
                    <figure class="plan-stage js-single-stage" data-page="{int(s0.get('page',1))}"><img src="{esc(s0_src)}" alt="{esc(s0_cap)}" decoding="async"><figcaption>{esc(s0_cap)}</figcaption></figure></div>''')
                else:
                    n=len(sheets)
                    more_lbl=t(f'Expandir todas ({n})',f'Expand all ({n})')
                    less_lbl=t('Vista interactiva','Interactive view')
                    exp_btn=f'<button type="button" class="js-expand" data-more="{esc(more_lbl)}" data-less="{esc(less_lbl)}" hidden>{esc(more_lbl)}</button>'
                    sel_id=f'plan-sel-{p["slug"]}-{idx}'
                    opts=''.join(f'<option value="{i}">{esc(val(s,"caption"))}</option>' for i,s in enumerate(sheets))
                    s0=sheets[0]
                    s0_src=shared(plan_image_path(s0['image']))
                    s0_cap=val(s0,'caption')
                    items=[]
                    for i,s in enumerate(sheets):
                        s_src=shared(plan_image_path(s['image']))
                        t_src=shared(plan_image_path(s.get('thumb',s['image'])))
                        s_cap=val(s,'caption')
                        short=s.get('short_en') if (not es and s.get('short_en')) else s.get('short',str(i+1))
                        cur=' aria-current="true"' if i==0 else ''
                        items.append(f'''<figure class="plan-item" data-index="{i}" data-page="{int(s.get('page',i+1))}" data-src="{esc(s_src)}" data-caption="{esc(s_cap)}"{cur}>
                        <button type="button" class="plan-thumb" aria-label="{esc(s_cap)}"><img src="{esc(t_src)}" alt="{esc(s_cap)}" decoding="async" loading="lazy"></button>
                        <figcaption><strong>{esc(short)}</strong><span>{esc(s_cap)}</span></figcaption></figure>''')
                    cards.append(f'''<div class="plan-card is-multi" data-kind="{esc(kind)}" data-pdf="{esc(pdf_href)}"><div class="plan-head"><div><h3>{esc(d_title)}</h3>{d_sub}</div>
                    <div class="plan-actions">{exp_btn}{zoom_btn}{pdf_btn}</div></div>
                    <div class="plan-controls" hidden><button type="button" class="js-prev" aria-label="{t('Vista anterior','Previous view')}">◀</button>
                    <label class="sr-only" for="{esc(sel_id)}">{t('Seleccionar hoja o capa','Select sheet or layer')}</label><select id="{esc(sel_id)}" class="js-select">{opts}</select>
                    <button type="button" class="js-next" aria-label="{t('Vista siguiente','Next view')}">▶</button><span class="plan-counter js-counter">1 / {n}</span></div>
                    <figure class="plan-stage js-stage" hidden><img src="{esc(s0_src)}" alt="{esc(s0_cap)}" decoding="async"><figcaption>{esc(s0_cap)}</figcaption></figure>
                    <div class="plan-grid js-grid">{''.join(items)}</div></div>''')
            dialog=f'''<dialog class="plan-dialog" id="plan-dialog" aria-label="{t('Visor ampliado','Zoomed viewer')}"><div class="dialog-bar"><p class="dialog-caption" id="dialog-caption"></p>
            <div class="dialog-actions"><button type="button" id="dialog-prev" aria-label="{t('Anterior','Previous')}">◀</button><button type="button" id="dialog-next" aria-label="{t('Siguiente','Next')}">▶</button>
            <button type="button" id="dialog-scale" data-fit="{t('Ajustar','Fit')}" data-zoom="200%">200%</button>
            <a id="dialog-pdf" href="#" target="_blank" rel="noopener" class="button">{t('PDF vectorial','Vector PDF')}</a>
            <button type="button" id="dialog-close">{t('Cerrar','Close')}</button></div></div><div class="dialog-canvas" id="dialog-canvas"><img id="dialog-img" src="" alt=""></div></dialog>'''
            designs_sec=f'<section class="section designs">{heading(sec_title)}{"".join(cards)}</section>{dialog}'
        content=f'''<div class="crumb">{page_link('proyectos/index.html',portfolio_label)}</div><article><header class="detail-head">
        <div><p class="kicker">{esc(val(p,'status'))}</p><h1>{esc(title)}</h1><p class="lead">{esc(description)}</p>{tags(p)}</div>
        <figure>{img(p['image'],val(p,'alt'),eager=True)}</figure></header><div class="detail-body"><aside>
        <dl>{keyvals}</dl></aside><div class="article-text"><section class="role">{heading(t('Mi aportación','My contribution'))}{para(val(p,'role'))}</section>{diagram}{sections}
        {evidence_sec}</div></div>{designs_sec}</article>'''
    full_title=title+' | '+profile['name']
    same_as=[u for u in [profile['github'],linkedin_url] if u]
    person={'@context':'https://schema.org','@type':'Person','name':profile['name'],'description':val(profile,'title'),'email':'mailto:'+profile['email'],'sameAs':same_as,'affiliation':{'@type':'EducationalOrganization','name':school},'homeLocation':{'@type':'Place','name':profile['location']}}
    meta_url=(base+path if base else '')
    canonical=f'<link rel="canonical" href="{esc(meta_url)}"><meta property="og:url" content="{esc(meta_url)}">' if base else ''
    imageurl=base+image_path(social_image) if base else shared(image_path(social_image))
    structured=json.dumps(person,ensure_ascii=False).replace('<','\\u003c')
    document=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(full_title)}</title><meta name="description" content="{esc(description)}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(full_title)}"><meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{esc(imageurl)}"><meta property="og:locale" content="{t('es_MX','en_US')}"><meta name="twitter:card" content="summary_large_image">
{canonical}<link rel="alternate" hreflang="{other}" href="{esc(shared(site_path(other,page)))}"><link rel="stylesheet" href="{esc(shared('assets/css/styles.css'))}">
<script type="application/ld+json">{structured}</script><script defer src="{esc(shared('assets/js/main.js'))}"></script></head>
<body><a class="skip" href="#main">{t('Saltar al contenido','Skip to content')}</a>{header}<main class="shell" id="main" tabindex="-1">{content}</main>{foot}</body></html>'''
    write(path,document)

def team_label(p,es):
    if not p.get('team'): return 'Proyecto' if es else 'Project'
    if p['team']==1: return 'Proyecto individual' if es else 'Individual project'
    return (f"Equipo de {p['team']}" if es else f"Team of {p['team']}")

def cv_context(p,lang):
    return ' · '.join(x for x in [p.get('period',{}).get(lang),team_label(p,lang=='es')] if x)

def markdown(lang,profile,projects):
    es=lang=='es'
    def val(d,k): return localized(d,k,lang)
    contact_md=' · '.join(x for x in [profile['location'],profile['email'],profile['github'],profile.get('linkedin','')] if x)
    text=[f"# {profile['name']}",val(profile,'title')+' · '+val(profile,'focus'),contact_md,'## '+('Perfil' if es else 'Profile'),val(profile,'intro'),'## '+('Formación' if es else 'Education'),val(profile,'degree')+' · '+val(profile,'school')+' · '+val(profile,'study'),'## '+('Proyectos' if es else 'Projects')]
    text.extend('- **'+val(p,'title')+'** ('+cv_context(p,lang)+'). '+val(p,'cv') for p in projects if p.get('cv'))
    text.append('## '+('Habilidades técnicas' if es else 'Technical skills'))
    text.extend('- **'+val(s,'group')+'**. '+val(s,'items') for s in profile['skills'])
    text.extend(['## '+('Idiomas' if es else 'Languages'),val(profile,'language')])
    write('downloads/'+('cv' if es else 'cv-en')+'.md','\n\n'.join(text)+'\n')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',default='',help='Confirmed HTTPS public site root including any project prefix')
    base=parser.parse_args().base_url.rstrip('/')
    if base:
        u=urlsplit(base)
        if u.scheme!='https' or not u.netloc or u.query or u.fragment or u.username or u.password:
            parser.error('Use an HTTPS site root without credentials, query or fragment.')
        base+='/'
    profile=read('perfil.public.json');projects=read('proyectos.json')
    slugs=[p['slug'] for p in projects]
    if len(slugs)!=len(set(slugs)) or any(not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',s) or s=='index' for s in slugs):
        raise ValueError('Each project needs a unique lowercase slug other than index.')
    pages=['index.html','cv.html','proyectos/index.html']+[project_path(p) for p in projects]
    for lang in ['es','en']:
        for page in pages: render(lang,page,profile,projects,base)
        markdown(lang,profile,projects)
    if base:
        urls=[base+site_path(lang,page) for lang in ['es','en'] for page in pages]
        write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(u)+'</loc></url>' for u in urls)+'</urlset>')
    else:
        (ROOT/'sitemap.xml').unlink(missing_ok=True)

if __name__=='__main__': main()
