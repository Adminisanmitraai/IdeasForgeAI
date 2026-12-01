"""Regenerate the shared featured event markup in the preview's static pages."""
from html import escape
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
event = json.loads((root / "content/featured-event.json").read_text())
catalogue = json.loads((root / "content/platform.json").read_text())
upcoming = catalogue["upcoming"]
def section(event, home=False):
    actions = []
    name = escape(event["name"])
    if not home:
        for action in event["actions"]:
            role = action.get("role", "")
            label = action["label"]
            actions.append(
                f'    <a class="ix-feature-action" data-feature-role="{escape(role, quote=True)}" '
                f'href="{escape(action["url"], quote=True)}" aria-label="{escape(label + " at " + event["name"], quote=True)}">{escape(label)}</a>'
            )
    video_dialog = ""
    if home:
        media = escape(upcoming["resources"]["teaser"], quote=True)
        poster = escape(upcoming["image"], quote=True)
        actions.append(f'''    <a class="ix-feature-teaser" href="{media}" aria-haspopup="dialog" aria-controls="ix-feature-video" data-event-teaser>
      <svg viewBox="0 0 16 16" width="16" height="16" focusable="false" aria-hidden="true"><path d="M5 2v12l9-6z" fill="currentColor"/></svg>
      <span>Watch Event Teaser</span>
    </a>''')
        video_dialog = f'''
<dialog id="ix-feature-video" class="ix-feature-video-dialog" aria-labelledby="ix-feature-video-title">
  <div class="ix-feature-video-header">
    <h2 id="ix-feature-video-title">{name} official teaser</h2>
    <form method="dialog"><button class="ixp-button ixp-outline" type="submit" autofocus>Close video</button></form>
  </div>
  <video aria-label="{name} official promotional video" controls playsinline muted preload="none" poster="{poster}"></video>
  <p class="ix-feature-video-error" data-video-error role="status" hidden>The teaser could not load. Check the official event website for the video.</p>
  <details class="ix-feature-video-summary">
    <summary>Read the teaser summary</summary>
    <p>The teaser shows artificial intelligence applied to health, safety, security and the environment. Scenes of industrial work, healthcare and environmental monitoring give way to conference footage and the Bahrain skyline.</p>
    <p>{name} is an international conference and exhibition on AI in health, safety, security and environment. The event takes place on {escape(event["date"])} at {escape(event["venue"])}.</p>
  </details>
  <p class="ix-feature-video-fallback"><a href="{media}">Open the official video directly</a></p>
</dialog>'''
    links = "\n".join(actions)
    description_attr = ' class="ix-feature-description"' if home else ""
    date = escape(event["date"])
    venue = escape(event["venue"])
    when = f"<strong>{date}</strong><span>{venue}</span>" if home else f"{date} · {venue}"
    main_open = '<div class="ix-home-card-content ix-home-feature-content">\n' if home else ''
    main_close = '</div>\n' if home else ''
    action_class = 'ix-feature-actions ix-home-card-ctas ix-feature-teaser-row' if home else 'ix-feature-actions'
    action_label = 'Event teaser' if home else f'Participate in {name}'
    footer_open = '<div class="ix-home-card-meta">\n' if home else ''
    footer_close = '\n</div>' if home else ''
    # Homepage artwork is the official event hero poster from https://aihsse.com/images/webp/ai_hsse_banner.webp.
    home_image = ('  <img class="ix-feature-home-image" src="/assets/ai-hsse-2027-official-banner.webp" '
                  'alt="AI-HSSE 2027 artwork showing digital healthcare, industrial safety, cybersecurity and environmental monitoring" width="960" height="407" '
                  'loading="lazy" decoding="async">\n') if home else ''
    detail_path = escape(f'/events/details/{upcoming["slug"]}/', quote=True)
    internal_details = (f'  <a class="ix-feature-details ix-feature-internal-details" href="{detail_path}" '
                        f'aria-label="View {name} event details">View event details <span aria-hidden="true">→</span></a>\n') if home else ''
    return f'''<!-- featured-event:start -->
<aside class="ix-feature" aria-labelledby="featured-event" data-event-card>
{main_open}  <p class="ix-feature-kicker">Featured upcoming event</p>
  <h2 id="featured-event">{name}</h2>
  <p{description_attr}>{escape(event["description"])}</p>
{home_image}  <p class="ix-feature-date">{when}</p>
{main_close}  <div class="{action_class}" aria-label="{action_label}">
{links}
  </div>
{footer_open}{internal_details}  <a class="ix-feature-details" href="{escape(event["source"], quote=True)}">Visit the official event website ↗</a>{footer_close}
</aside>{video_dialog}
<!-- featured-event:end -->'''

def upcoming_navigation(catalogue):
    fields = ("slug", "title", "date", "description", "image", "width", "height", "source")
    other_events = [
        {**{key: entry[key] for key in fields}, "venue": entry.get("venue", ""), "image_alt": entry.get("image_alt", "")}
        for entry in catalogue.get("additional_events", [])
        if entry["status"] == "Upcoming"
    ]
    fallback = '<a class="ixp-text ix-home-upcoming-all" href="/events/explore/">Explore all event details <span aria-hidden="true">→</span></a>'
    parts = ['<!-- upcoming-navigation:start -->', '<nav class="ix-home-upcoming-nav" aria-label="Upcoming event details">']
    if other_events:
        records = json.dumps(other_events, ensure_ascii=True).replace("<", r"\u003c")
        parts.extend([
            '<div class="ix-home-upcoming-controls" data-upcoming-controls hidden>',
            '  <button class="ixp-button ixp-outline" type="button" data-upcoming-prev><span aria-hidden="true">← </span>Previous event details</button>',
            '  <button class="ixp-button ixp-outline" type="button" data-upcoming-next>Next event details <span aria-hidden="true">→</span></button>',
            '  <span class="ixp-sr" data-upcoming-status role="status"></span>',
            '</div>',
            f'<script type="application/json" data-upcoming-events>{records}</script>',
        ])
    parts.extend([fallback, '</nav>', '<!-- upcoming-navigation:end -->'])
    return "\n".join(parts)

for path in ('index.html','events/all-events/index.html','events/upcoming-events/index.html'):
    f = root / path
    original = f.read_text()
    rendered, n = re.subn(r'<!-- featured-event:start -->.*?<!-- featured-event:end -->', lambda _: section(event, home=(path == "index.html")), original, flags=re.S)
    if n != 1:
        raise ValueError(f'{path} does not have exactly one featured event block')
    if path == 'index.html':
        rendered, n = re.subn(r'<!-- upcoming-navigation:start -->.*?<!-- upcoming-navigation:end -->',
                              lambda _: upcoming_navigation(catalogue), rendered, flags=re.S)
        if n != 1:
            raise ValueError('homepage does not have exactly one upcoming navigation block')
        action_urls = {a.get('role'):a['url'] for a in event['actions']}
        role_links = {'exhibitor': 'data-role-link', 'sponsor': 'data-role-fallback-sponsor', 'delegate': 'data-role-fallback-delegate'}
        for role, attr in role_links.items():
            if role in action_urls:
                rendered = re.sub(rf'({attr} href=")[^"]*', lambda m: m[1]+escape(action_urls[role], quote=True), rendered)
    f.write_text(rendered)
