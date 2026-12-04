"""Generated pages and existing content regression checks before publication."""
from html.parser import HTMLParser
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlsplit
import json

repo = Path(__file__).resolve().parents[1]
root = repo / 'iconex-preview'
tracked = set(check_output(['git','ls-files'], cwd=repo, text=True).splitlines())

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    def find(self, tag):
        return [attrs for name,attrs in self.tags if name==tag]

def available(url):
    name=urlsplit(url).path.lstrip('/')
    if not name:
        return True
    for candidate in (name.rstrip('/'),name.rstrip('/')+'/index.html'):
        if (root/candidate).is_file() or 'iconex-preview/'+candidate in tracked:
            return True
    return False

explore = root/'events/explore/index.html'
pages = [explore,*sorted((root/'events/details').glob('*/index.html'))]
assert len(pages)>=10
for path in pages:
    page=Page(path)
    ids=[attrs['id'] for _,attrs in page.tags if 'id' in attrs]
    assert len(ids)==len(set(ids)),path
    assert len(page.find('h1'))==1,path
    assert any(x.get('name')=='robots' and x['content']=='noindex,nofollow' for x in page.find('meta')),path
    for tag,attr in [('a','href'),('link','href'),('img','src'),('script','src')]:
        for attrs in page.find(tag):
            value=attrs.get(attr,'')
            if value.startswith('/'):
                assert available(value),(path,value)
            else:
                assert not value or value.startswith(('https://','#')),(path,value)
retired_tools = root/'events/tools/index.html'
if retired_tools.exists():
    assert any(x.get('http-equiv') == 'refresh' and x.get('content') == '0; url=/events/explore/' for x in Page(retired_tools).find('meta'))
for path in root.rglob('*.html'):
    html = path.read_text()
    assert not any(marker in html for marker in ('/events/tools/', 'data-exhibition-budget', 'data-budget-result')), path
event_cards=[x for x in Page(explore).find('article') if x.get('data-status')]
assert len(event_cards)==len(pages)-1
assert any(x['data-status']=='Upcoming' for x in event_cards) and any(x['data-status']=='Past' for x in event_cards)
archive=(root/'gallery/gallery-albums.js').read_text()
albums=json.loads(archive.split('window.iCONEXGalleryAlbums = ',1)[1].strip().removesuffix(';'))
assert len(albums)>=8 and sum(len(a['photos']) for a in albums)>=283
for country in ['India','Bahrain','Oman']:
    assert any(x['data-country']==country for x in event_cards)
    assert f"'{country}'" in (root/'global-markets.js').read_text()
home=Page(root/'index.html')
assert len(home.find('h1'))==1
assert [x['data-role-choice'] for x in home.find('button') if 'data-role-choice' in x] == ['exhibitor','sponsor','delegate','partner','visitor']
assert [x['value'] for x in home.find('option')] == ['exhibitor','sponsor','delegate','partner','visitor']
assert any(x.get('for')=='ixp-role-select' for x in home.find('label'))
home_html = (root/'index.html').read_text()
hero_and_event = home_html.split('<section id="iconex-home-hero"', 1)[1].split('<div id="ix-home-details"', 1)[0]
home_hero, event_band = hero_and_event.split('<section id="upcoming-events"', 1)
assert 'Compare sponsorship and estimate your exhibition budget' not in event_band
assert 'Enquiry and registration information is submitted on the official event website.' not in event_band
assert home_hero.rstrip().endswith('</section>')
assert 'data-hero-film=' in home_hero and 'data-hero-toggle' in home_hero and 'data-photo-reel' not in home_hero
assert 'Register Your Interest' not in home_hero
assert all(x in home_hero for x in ['Explore Our Events', 'Discover What We Do', 'Partner With Us'])
assert 'id="participate"' not in home_hero and 'data-event-card' not in home_hero
assert event_band.index('class="ix-home-event-grid"') < event_band.index('data-event-card') < event_band.index('id="participate"')
assert len([x for x in home.find('aside') if 'data-event-card' in x])==1
assert all(x in event_band for x in ['Watch Event Teaser','20–22 April 2027','Gulf Convention Centre'])
assert 'Explore all event details' in event_band
assert ('data-upcoming-next' in event_band) == (sum(x['data-status']=='Upcoming' for x in event_cards) > 1)
assert not any('data-feature-role' in x for x in home.find('a'))
for page in ('events/all-events/index.html', 'events/upcoming-events/index.html'):
    assert len([x for x in Page(root/page).find('a') if 'data-feature-role' in x]) == 3
card = event_band.split('</aside>', 1)[0]
assert 'class="ix-feature-home-image"' in card and 'View event details' in card
internal, = [x for x in home.find('a') if 'ix-feature-internal-details' in x.get('class','')]
assert internal['href']=='/events/details/ai-hsse-2027/'

assert '>Explore Event</a>' not in card
upcoming = json.loads((root/'content/platform.json').read_text())['upcoming']
teaser, = [v for v in home.find('a') if 'data-event-teaser' in v]
assert teaser['href'] == upcoming['resources']['teaser']
assert teaser['aria-controls'] in [x.get('id') for x in home.find('dialog')]
player, = [x for x in home.find('video') if 'data-hero-film' not in x]
assert player['preload'] == 'none' and 'controls' in player and 'muted' in player and 'src' not in player
assert available(player['poster'])
assert all(available(x['href']) for x in home.find('a') if x.get('href','').startswith('/events/'))
assert all(available(x['src']) for x in home.find('img'))
explorer_links = [a for a in Page(explore).find('a') if a.get('href','').startswith('/events/details/')]
assert len(explorer_links)==len(event_cards)
detail = Page(root/'events/details/ai-hsse-2027/index.html')
assert any('ixp-featured-event-detail' in x.get('class','') for x in detail.find('div'))
assert any(x.get('href','').startswith('/events/details/featured-layout.css?') for x in detail.find('link'))
names = [a.get('aria-label') for a in explorer_links]
assert all(name and name.startswith('View event details for ') for name in names)
assert len(set(names))==len(names)
contact_path = root/'contact/index.html'
contact_raw = contact_path.read_text()
contact = Page(contact_path)
assert len(contact.find('h1'))==1
primary, = [a for a in contact.find('a') if 'data-primary-enquiry' in a]
assert primary['href']=='https://iconexglobal.com/contact#contact-form'
assert contact_raw.index('data-primary-enquiry')<contact_raw.index('id="quoteDemo"')
assert 'Read the teaser summary' in home_html
assert len([x for x in home.find('details') if x.get('class')=='ed-service']) == 9
assert len([x for x in home.find('details') if x.get('class')=='ed-stage']) == 7
assert len([x for x in home.find('article') if x.get('class')=='ed-story']) == 3
assert any(x.get('name')=='q' for x in Page(explore).find('input'))
assert len([x for x in contact.find('div') if 'data-enquiry-panel' in x]) == 6
print(f'Checked {len(pages)} pages, {len(event_cards)} event cards and {sum(len(a["photos"]) for a in albums)} gallery photographs.')
