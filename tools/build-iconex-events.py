"""Regenerate the event explorer and detail pages from verified content records."""
from html import escape as e
from pathlib import Path
import json
import re
from urllib.parse import urlparse
root = Path(__file__).resolve().parents[1] / 'iconex-preview'
config = root / 'content/platform.json'
def read_js(path, prefix):
    return json.loads(path.read_text().split(prefix,1)[1].strip().rstrip(';'))
albums = read_js(root/'gallery/gallery-albums.js', 'window.iCONEXGalleryAlbums = ')
feature = json.loads((root/'content/featured-event.json').read_text())
meta = {
  'ghse-september-2019':('Global HSE 2019','Health, safety and environment','Conference & exhibition','Bahrain','A conference and exhibition on health, safety and environmental practice.'),
  'spilltech-september-2022':('Spilltech · September 2022','Environment and spill response','Event','','Explore photographs from the Spilltech event archive.'),
  'recso-october-2022':('RECSO · October 2022','Environment and spill response','Event','','The official RECSO event archive, including conference and exhibition photographs.'),
  'global-hse-may-2022':('Global HSE · May 2022','Health, safety and environment','Conference & exhibition','Oman','Conference sessions and exhibition stands from the Global HSE archive.'),
  'gatec-march-2023':('GATEC · March 2023','Assistive technology','Conference & exhibition','India','Global Assistive Technology Expo and Conference.'),
  'gedc-india-may-2023':('GEDC India · May 2023','Energy and digitalisation','Conference','India','Global Energy Digitalisation Conclave in New Delhi.'),
  'gdec-july-2023':('GDEC · July 2023','Tourism and destinations','Conference & exhibition','India','Global Destinations Expo and Conference, focused on wedding destinations and film locations.'),
  'spilltech-2023':('SpillTech · 2023','Environment and spill response','Event','','The official SpillTech archive includes photographs from earlier editions.'),
}
def hydrate(settings):
    rows=[dict(settings['upcoming'], title=feature['name'], date=feature['date'], venue=feature['venue'],
           description=settings['upcoming']['description'], actions=feature['actions'], source=feature['source'])]
    for a in albums:
        v=meta.get(a['slug'])
        if v: title,industry,category,country,description=v
        else: title,industry,category,country,description=a['name'],'Other','Event','',f"Explore the official {a['name']} event archive."
        if a['slug'] in settings.get('archive_overrides',{}):
            x=settings['archive_overrides'][a['slug']]
        else: x={}
        rows.append({**dict(slug=a['slug'], title=title, industry=industry, category=category, country=country, year=a['year'], status='Past',
            date=a['date'], venue=a.get('location',''), image=a['cover']['src'], width=a['cover']['width'], height=a['cover']['height'],
            gallery='/gallery/'+a['slug']+'/', source=a['sourceUrl'], description=description), **x})
    verified = {
        'ghse-september-2019': ('30 September–3 October 2019','Gulf Convention Centre, Kingdom of Bahrain'),
        'gedc-india-may-2023': ('25–26 May 2023','Pride Plaza Hotel, Aerocity, New Delhi, India'),
        'gdec-july-2023': ('21–23 July 2023','India Expo Centre & Mart, Greater Noida, India')
    }
    for row in rows:
        if row['slug'] in verified:
            row['date'],row['venue']=verified[row['slug']]
    rows.extend(settings.get('additional_events',[]))
    assert len({x['slug'] for x in rows})==len(rows), 'duplicate slugs'
    for item in rows:
        assert re.fullmatch('[a-z0-9-]+',item['slug'])
        assert item['status'] in ('Upcoming','Past')
        assert item['image'].startswith('/') and not item['image'].startswith('//')
        assert item['width']>0 and item['height']>0
    return rows
def url(s):
    x=urlparse(s)
    if x.scheme=='https' and x.netloc: return e(s,quote=True)
    if s.startswith('/') and not s.startswith('//'): return e(s,quote=True)
    raise ValueError(s)
def a(href,label,cls='ixp-button',accessible_label=None):
    name=f' aria-label="{e(accessible_label,quote=True)}"' if accessible_label else ''
    return f'<a class="{cls}" href="{url(href)}"{name}>{e(label)}</a>'
def image(row, eager=False):
    return f'<img src="{url(row["image"])}" alt="{e(row.get("image_alt",""))}" width="{int(row["width"])}" height="{int(row["height"])}" {"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} decoding="async">'
def card(row):
    label=' · '.join(x for x in (row['date'],row.get('venue')) if x)
    details=a('/events/details/'+row['slug']+'/', 'View event details',
              cls='ixp-button ixe-event-link', accessible_label='View event details for '+row['title'])
    return f'''<article class="ixp-card ixp-event" data-status="{e(row['status'])}" data-country="{e(row.get('country',''))}" data-year="{e(str(row['year']))}" data-industry="{e(row['industry'])}" data-category="{e(row['category'])}">
  {image(row)}
  <div class="ixp-body ixe-event-body">
    <div class="ixe-event-classification"><span class="ixe-event-badge">{e(row['status'])}</span><span class="ixe-event-category">{e(row['industry'])}</span></div>
    <h2>{e(row['title'])}</h2>
    <p class="ixe-event-meta">{e(label)}</p>
    <p class="ixe-event-description">{e(row['description'])}</p>
    <div class="ixe-event-cta">{details}</div>
  </div>
</article>'''
def shell(title,description,body,script_version="20261201-interactive", extra_styles=""):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="description" content="{e(description)}"><meta name="theme-color" content="#374B8C">
<title>{e(title)} | iCONEX</title><link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="/shared-chrome.css?v=step2-20261124">
<link rel="stylesheet" href="/interactive-platform.css?v=20261201-interactive">
{extra_styles}<script defer src="/shared-chrome.js?v=20261204-editorial-nav"></script><script defer src="/interactive-platform.js?v={script_version}"></script>
</head><body class="ixp-page"><a class="ixp-skip" href="#main">Skip to content</a><div id="ix-shared-header"></div>
<main id="main" tabindex="-1">{body}</main><div id="ix-shared-footer"></div></body></html>\n'''
def filters(rows):
    parts=[]
    for name,key in [('Status','status'),('Industry','industry'),('Country','country'),('Year','year'),('Event category','category')]:
        options = sorted({str(x.get(key,'')) for x in rows if x.get(key)}, reverse=key=='year')
        parts.append(f'<label>{name}<select name="{key}"><option value="">All</option>'+''.join(f'<option>{e(v)}</option>' for v in options)+'</select></label>')
    parts.insert(0, '<label class="ixe-search-field">Search events<input type="search" name="q" placeholder="Event, place or industry" maxlength="100"></label>')
    return '<form class="ixp-filter-form ixe-filter-panel" data-event-filters aria-label="Filter events" aria-controls="ixe-results" hidden>'+''.join(parts)+'<button type="reset" class="ixp-button ixp-outline">Clear filters</button></form>'
STORIES = {
    'ghse-september-2019': (
        'Put HSE practices into conversation across industries.',
        'The programme focused on efficiency, resilience and sustainability, with technical sessions alongside an industry exhibition.',
        'The event programme lists iCONEX as organiser of the seventh edition. The gallery documents the conference and exhibition floor.',
        'The Global HSE 2022 conference programme, looking back at the 2019 event, reports that more than 2,000 meetings were arranged.',
        'https://www.globalhse.org/pdf/Conference%20Programme%20Global%20HSE%202022%20%282%29.pdf#page=9'
    ),
    'gedc-india-may-2023': (
        'Bring energy and technology decision-makers together to discuss digital transformation.',
        'The inaugural conclave covered the energy value chain, including oil and gas, renewables, thermal power, nuclear and hydrogen.',
        'iCONEX and SHESPro organised the event, bringing industry, technology and policy perspectives into the same programme.',
        'The official post-show report records more than 200 participants.',
        'https://www.gedcevent.com/assets/pdf/GEDC_Post_Show_Report_2023.pdf#page=2'
    ),
    'gdec-july-2023': (
        'Connect wedding planners and film-production teams with destinations and venues.',
        'The second edition brought the wedding-destination and film-location markets together through an expo and conference.',
        'iCONEX organised the second edition at India Expo Centre & Mart. The official archive documents the exhibition and conference.',
        '',
        'https://crm.iconexglobal.com/uploads/site/files/1-7-230606105616-9902.pdf#page=2'
    )
}
def detail(row,settings):
    intro=r'<p class="ixp-kicker">'+e(row['status']+' · '+row['category'])+'</p>'
    links=[a(x['url'],x['label']) for x in row.get('actions',[])]
    if row.get('gallery'): links.append(a(row['gallery'],'View official event photographs'))
    links.append(a(row['source'],'Official event source','ixp-button ixp-outline'))
    layout = ' ixp-featured-event-detail' if row['slug']==settings['upcoming']['slug'] else ''
    content=f'''<div class="ixp-wrap ixp-section{layout}"><nav aria-label="Event navigation">{a('/events/explore/','← Back to Event Explorer','ixp-text')}</nav>
<section class="ixp-detail"><div>{intro}<h1>{e(row['title'])}</h1><p class="ixp-intro">{e(row['description'])}</p><p><strong>{e(row['date'])}</strong> {e(row.get('venue',''))}</p>
<div class="ixp-actions">{''.join(links)}</div></div><figure>{image(row,True)}<figcaption>{e(row.get('image_caption',''))}</figcaption></figure></section>'''
    if row.get('resources'):
        resources = row['resources']
        resource_links = [
            a(resources[k],label, 'ixp-button' if k=='brochure' else 'ixp-button ixp-outline')
            for k,label in [('brochure','Official event brochure (PDF)'),('programme','Official conference overview'),('teaser','Watch official event teaser')]
            if resources.get(k)
        ]
        if row['slug']==settings['upcoming']['slug']:
            resource_links.append(a(settings['sponsor_source'],'Official sponsorship packages','ixp-button ixp-outline'))
        if resource_links:
            content+=f'''<section class="ixp-section" aria-labelledby="ixp-event-info"><p class="ixp-kicker">Plan your participation</p><h2 id="ixp-event-info">Event resources</h2><div class="ixp-actions">{''.join(resource_links)}</div></section>'''
        if resources.get('booth'):
            floorplan=a(resources['floorplan'],'View the official floor plan','ixp-button ixp-outline') if resources.get('floorplan') else ''
            content+=f'''<section class="ixp-note" aria-labelledby="floorplan"><h2 id="floorplan">Floor plan and booth enquiries</h2><p>Contact the official exhibition team for the current floor plan, stand sizes and availability. Live booth inventory is not published on this site.</p><div class="ixp-actions">{a(resources['booth'],'Request Booth Information')}{floorplan}</div></section>'''
        if resources.get('profiles'):
            content+='<section class="ixp-section" aria-labelledby="ixp-leaders"><p class="ixp-kicker">Official event information</p><h2 id="ixp-leaders">Event leadership</h2><div class="ixp-grid">'
            for profile in resources['profiles']:
                photo=f'<img src="{url(profile["image"])}" alt="" width="400" height="300" loading="lazy" decoding="async">' if profile.get('image') else ''
                session=f'<p><strong>Session</strong> {e(profile["session"])}</p>' if profile.get('session') else ''
                content+=f'''<article class="ixp-card ixp-profile">{photo}<div class="ixp-body"><p class="ixp-kicker">{e(profile['role'])}</p><h3>{e(profile['name'])}</h3><p>{e(profile['designation'])}</p><details><summary>View Profile<span class="ixp-sr"> — {e(profile['name'])}</span></summary><p>{e(profile['bio'])}</p>{session}{a(profile['source'],'Official event profile','ixp-text')}</details></div></article>'''
            content+='</div></section>'
    if row['slug'] in STORIES:
        objective, focus, role, result, source = STORIES[row['slug']]
        facts = [('Objective',objective),('Industry focus',focus),('iCONEX’s role',role)]
        if result:
            facts.append(('Reported outcome',result))
        items = ''.join(f'<dt>{e(label)}</dt><dd>{e(value)}</dd>' for label,value in facts)
        content+=f'''<section class="ixp-section ed-case" id="event-story" aria-labelledby="event-story-title"><p class="ixp-kicker">Inside Our Events</p><h2 id="event-story-title">The event story</h2><dl>{items}</dl><div class="ixp-actions">{a(row['gallery'],'Explore the photographs')}{a(source,'Read the official event publication','ixp-button ixp-outline')}</div></section>'''
    if row['slug']==settings['upcoming']['slug']:
        content+=f'''<section class="ixp-section ed-case" id="event-purpose" aria-labelledby="event-purpose-title"><p class="ixp-kicker">Event format</p><h2 id="event-purpose-title">Practical AI for high-risk operations</h2><p>The conference looks at how AI can improve operational safety, security and environmental performance. The official overview lists keynotes, policy panels, technical sessions, workshops and an exhibition of AI and HSSE technologies.</p><div class="ixp-actions">{a('https://aihsse.com/conference.php','Conference formats')}{a('https://aihsse.com/venue.php','Venue and location','ixp-button ixp-outline')}{a('https://www.aihsse.com/visitor-registration.php','Register to visit the exhibition','ixp-button ixp-outline')}</div></section>'''
    return content+'</div>'
def build():
    s=json.loads(config.read_text()); rows=hydrate(s)
    active = {row['slug'] for row in rows}
    for old in (root/'events/details').glob('*/index.html'):
        if old.parent.name not in active and '<script defer src="/interactive-platform.js' in old.read_text():
            old.unlink()
    for row in rows:
        path=root/'events/details'/row['slug']/'index.html'; path.parent.mkdir(parents=True,exist_ok=True)
        detail_styles='<link rel="stylesheet" href="/events/details/detail.css?v=20261201-explorer-alignment">\n'
        if row['slug'] in STORIES or row['slug']==s['upcoming']['slug']:
            detail_styles += '<link rel="stylesheet" href="/editorial.css?v=20261204">\n'
        if row['slug']==s['upcoming']['slug']:
            detail_styles += '<link rel="stylesheet" href="/events/details/featured-layout.css?v=20261201">\n'
        path.write_text(shell(row['title'],row['description'],detail(row,s),extra_styles=detail_styles))
    rows.sort(key=lambda x:(x['status']!='Upcoming',-int(x['year']),x['title']))
    explorer=f'''<div class="ixp-wrap ixp-section ixe-explorer">
  <header class="ixe-explorer-intro">
    <p class="ixp-kicker">Find your next event</p>
    <h1>Event Explorer</h1>
    <p class="ixp-intro">Explore a selection of confirmed upcoming events and the iCONEX event archive. Locations appear where verified.</p>
  </header>
  {filters(rows)}
  <p class="ixe-results-count" role="status" data-event-count></p>
  <section class="ixe-empty" data-event-empty aria-labelledby="ixe-empty-title" hidden>
    <h2 id="ixe-empty-title">No matching events</h2>
    <p>No events match these filters. Try clearing one or more selections.</p>
    <button type="button" class="ixp-button ixp-outline" data-event-clear>Clear filters</button>
  </section>
  <div class="ixp-grid ixe-results" id="ixe-results">{''.join(map(card,rows))}</div>
  <p class="ixp-more ixe-related">{a('/events/iconex-execute','View the full Execute catalogue','ixp-button ixp-outline')}</p>
</div>'''
    explorer_styles='<link rel="stylesheet" href="/events/explore/explorer.css?v=20261204-event-search">\n'
    (root/'events/explore/index.html').write_text(shell('Event Explorer','Explore upcoming and past iCONEX events by industry, country, year and category.',explorer,script_version='20261204-event-search',extra_styles=explorer_styles))
if __name__=='__main__': build()
