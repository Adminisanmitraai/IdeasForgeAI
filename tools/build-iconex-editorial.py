"""Build the homepage editorial modules from the verified event catalogue."""
from pathlib import Path
from html import escape as e
import runpy
import json
import re

generator=runpy.run_path(str(Path(__file__).with_name('build-iconex-events.py')))
root=generator['root']
settings=json.loads((root/'content/platform.json').read_text())
rows={r['slug']:r for r in generator['hydrate'](settings)}
hse='ghse-september-2019'
energy='gedc-india-may-2023'
travel='gdec-july-2023'
access='gatec-march-2023'
services=[
('International Exhibitions','Show products, technology and expertise on an exhibition floor built for business conversations.','From exhibitor planning and visitor flow to stand coordination, we shape the floor around what people need to see and discuss.',hse),
('Conferences','A programme built around conversations an industry needs to have.','We plan conference formats, speaker journeys and on-site delivery to make technical and strategic discussions worth attending.',energy),
('Summits & Forums','Bring public- and private-sector leaders into the same conversation.','We help shape the agenda, identify the communities to convene and coordinate the experience around clear discussion priorities.',travel),
('Workshops & Training','Give participants space to practise, ask questions and exchange knowledge.','Formats can include demonstrations, technical sessions and smaller working groups, depending on the audience and subject.',access),
('Event Planning & Management','Coordinate the moving parts of an event from concept to show day.','Programme, venue, exhibition and audience requirements are brought into one plan with clear responsibilities.',hse),
('Marketing & Promotion','Give the right audience a clear reason to attend.','iCONEX Digital supports the journey from campaign message and audience outreach to registration and follow-up.',travel),
('Speaker & Delegate Management','Make it straightforward for speakers and delegates to participate.','Support can cover invitations, schedules, registration communications and on-site coordination.',energy),
('Event Production & Logistics','Make the event work in the room and on the exhibition floor.','We coordinate production requirements, exhibitor logistics and show-day operations with the delivery team.',access),
('Industry Research & Partnerships','Build event ideas around the people and issues that matter to the sector.','We identify relevant industry themes and help develop opportunities with associations, commercial partners and other stakeholders.',hse),
]
stages=[
('Research & Concept Development','Identify the audience, the issues worth convening around and the format best suited to the discussion.',energy),
('Strategy & Planning','Translate the idea into an agenda, delivery plan and visitor experience.',travel),
('Partnerships & Sponsorship','Identify organisations whose contribution fits the audience and the event purpose.',hse),
('Marketing & Promotion','Build the campaign around a clear proposition and a practical route to registration.',access),
('Event Production','Coordinate the venue, technical production, exhibition layout and supplier requirements.',travel),
('On-site Event Management','Keep registration, speakers, the exhibition floor and the programme running together.',hse),
('Post-event Engagement','Make the record useful with photographs, highlights and follow-up conversations.',energy),
]
story=[
(hse,'HSE practice in the spotlight','A conference and exhibition framed around efficiency, resilience and sustainability. The archive documents the programme and exhibition floor.'),
(energy,'Digitalisation across the energy value chain','The inaugural conclave connected energy and technology stakeholders. The official post-show report records more than 200 participants.'),
(travel,'Destinations built for the business of travel','The second edition focused on wedding destinations and film locations. Explore the iCONEX archive from Greater Noida.'),
]
def pic(slug,cls=''):
    row=rows[slug]
    return f'<img class="{cls}" src="{e(row["image"],quote=True)}" alt="" width="{row["width"]}" height="{row["height"]}" loading="lazy" decoding="async">'
def link(path,label,cls='ed-link'):
    return f'<a class="{cls}" href="{e(path,quote=True)}">{e(label)}</a>'
def head(kicker,title,subtitle=''):
    return f'<header class="ed-heading"><p class="ed-kicker">{e(kicker)}</p><h2>{e(title)}</h2>{f"<p>{e(subtitle)}</p>" if subtitle else ""}</header>'
def render():
    parts=['<div class="ed-wrap ed-intro" id="our-story">',
        '<figure class="ed-intro-photo"><img src="/assets/iconex-global-hse-stage.avif" alt="Global HSE conference stage and delegates" width="960" height="640" loading="lazy"><figcaption>From the iCONEX Global HSE archive</figcaption></figure>',
        '<div>',head('About iCONEX','More Than Events. We Create Industry Connections.'),
        '<p>iCONEX brings governments, businesses and industry professionals together through exhibitions, conferences, summits, workshops and training programmes. Our work connects people across markets and gives them a place to discuss industry priorities, show technology and develop relationships.</p>',
        '<p class="ed-three">Inspire <span>·</span> Innovate <span>·</span> Implement</p>',
        '<p class="ed-proof"><strong>1,000+</strong> stakeholders <span><strong>55,000+</strong> m² exhibition area</span></p>',
        link('https://iconexglobal.com/','See the figures published by iCONEX'),'<br>',link('/about','Get to know iCONEX'),'</div></div>',
        '<section class="ed-section ed-tint" id="expertise"><div class="ed-wrap">',
        head('Expertise','What we do','From the first industry conversation to the last day on the exhibition floor.'),
        '<div class="ed-services">']
    for i,(title,brief,detail,slug) in enumerate(services):
        parts += [f'<details class="ed-service"><summary>{pic(slug)}<span><strong>{e(title)}</strong><span>{e(brief)}</span></span></summary><div class="ed-service-more"><p>{e(detail)}</p>{link("/contact#business-enquiry","Discuss "+title.lower())}</div></details>']
    parts += ['</div></div></section><section class="ed-section ed-wrap" id="methodology">',
        head('Our approach','From concept to execution','Select a stage to see how an iCONEX event comes together.'),
        '<div class="ed-journey" data-stage-group>']
    for i,(title,copy,slug) in enumerate(stages):
        parts += [f'<details name="iconex-journey" class="ed-stage" {"open" if i==0 else ""}><summary>{e(title)}</summary><div>{pic(slug)}<p>{e(copy)}</p></div></details>']
    parts += ['</div></section><section class="ed-section ed-work" id="our-work"><div class="ed-wrap">',
        head('Selected projects','Inside Our Events','Real photographs and published information from the iCONEX archive.'),
        '<div class="ed-stories">']
    for slug,title,copy in story:
        row=rows[slug]
        parts += [f'<article class="ed-story">{pic(slug)}<div class="ed-story-copy"><p class="ed-kicker">{e(row["title"])} · {e(row["country"])}</p><h3>{e(title)}</h3><p>{e(copy)}</p><div class="ed-links">{link("/events/details/"+slug+"/#event-story","Read full story")}{link("/gallery/"+slug+"/","Explore the photographs")}</div></div></article>']
    parts += ['</div>',link('/gallery/','View the complete event gallery','ed-button ed-button-outline'),'</div></section>']
    return '\n'.join(parts)
p=root/'index.html'
old=p.read_text()
new,n=re.subn(r'<!-- editorial:start -->.*?<!-- editorial:end -->',lambda m:'<!-- editorial:start -->\n'+render()+'\n<!-- editorial:end -->',old,flags=re.S)
assert n==1
p.write_text(new)
