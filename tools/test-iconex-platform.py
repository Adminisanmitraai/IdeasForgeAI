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
home_html = (root/'index.html').read_text()
home_hero = home_html.split('<section id="iconex-home-hero"', 1)[1].split('<!-- editorial:start -->', 1)[0]
assert home_hero.rstrip().endswith('</section>')
assert 'data-hero-film=' in home_hero and 'data-hero-toggle' in home_hero and 'data-photo-reel' not in home_hero
assert 'href="/events/iconex-create">Create</a>' in home_hero
assert 'href="/events/iconex-execute">Execute</a>' in home_hero
assert all(x not in home_hero for x in ['Explore Our Events', 'Discover What We Do', 'Partner With Us'])
assert 'href="#our-story"' in home_hero and 'id="our-story"' in home_html
for marker in ('ix-home-event-band', 'data-event-card', 'data-participation', 'data-role-choice',
               'data-event-teaser', '#upcoming-events', 'ix-feature-video', 'featured-event:start'):
    assert marker not in home_html, marker
for page in ('events/all-events/index.html', 'events/upcoming-events/index.html'):
    assert len([x for x in Page(root/page).find('a') if 'data-feature-role' in x]) == 3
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
assert len([x for x in home.find('details') if x.get('class')=='ed-service']) == 9
assert len([x for x in home.find('details') if x.get('class')=='ed-stage']) == 7
assert len([x for x in home.find('article') if x.get('class')=='ed-story']) == 3
assert any(x.get('name')=='q' for x in Page(explore).find('input'))
assert len([x for x in contact.find('div') if 'data-enquiry-panel' in x]) == 6
print(f'Checked {len(pages)} pages, {len(event_cards)} event cards and {sum(len(a["photos"]) for a in albums)} gallery photographs.')
