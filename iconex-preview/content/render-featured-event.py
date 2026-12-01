"""Regenerate the shared featured event markup in the preview's static pages."""
from html import escape
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
event = json.loads((root / "content/featured-event.json").read_text())
links = "\n".join(
    f'    <a class="ix-feature-action" data-feature-role="{escape(a.get("role", ""), quote=True)}" href="{escape(a["url"], quote=True)}" aria-label="{escape(a["label"] + " at " + event["name"], quote=True)}">{escape(a["label"])}</a>'
    for a in event["actions"]
)
section = f'''<!-- featured-event:start -->
<aside class="ix-feature" aria-labelledby="featured-event" data-event-card>
  <p class="ix-feature-kicker">Featured upcoming event</p>
  <h2 id="featured-event">{escape(event["name"])}</h2>
  <p>{escape(event["description"])}</p>
  <p class="ix-feature-date">{escape(event["date"])} · {escape(event["venue"])}</p>
  <div class="ix-feature-actions" aria-label="Participate in {escape(event["name"], quote=True)}">
{links}
  </div>
  <a class="ix-feature-details" href="{escape(event["source"], quote=True)}">Visit the official event website ↗</a>
</aside>
<!-- featured-event:end -->'''
for path in ('index.html','events/all-events/index.html','events/upcoming-events/index.html'):
    f = root / path
    original = f.read_text()
    rendered, n = re.subn(r'<!-- featured-event:start -->.*?<!-- featured-event:end -->', lambda _: section, original, flags=re.S)
    if n != 1:
        raise ValueError(f'{path} does not have exactly one featured event block')
    if path == 'index.html':
        action_urls = {a.get('role'):a['url'] for a in event['actions']}
        role_links = {'exhibitor': 'data-role-link', 'sponsor': 'data-role-fallback-sponsor', 'delegate': 'data-role-fallback-delegate'}
        for role, attr in role_links.items():
            if role in action_urls:
                rendered = re.sub(rf'({attr} href=")[^"]*', lambda m: m[1]+escape(action_urls[role], quote=True), rendered)
    f.write_text(rendered)
