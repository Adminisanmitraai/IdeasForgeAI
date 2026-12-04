"""Regenerate the featured event card on the two event directory pages."""
from html import escape
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
event = json.loads((root / "content/featured-event.json").read_text())


def section(event):
    name = escape(event["name"])
    actions = []
    for action in event["actions"]:
        role = escape(action.get("role", ""), quote=True)
        label = action["label"]
        href = escape(action["url"], quote=True)
        accessible_label = escape(f'{label} at {event["name"]}', quote=True)
        actions.append(
            f'    <a class="ix-feature-action" data-feature-role="{role}" '
            f'href="{href}" aria-label="{accessible_label}">{escape(label)}</a>'
        )
    links = "\n".join(actions)
    when = f'{escape(event["date"])} · {escape(event["venue"])}'
    return f'''<!-- featured-event:start -->
<aside class="ix-feature" aria-labelledby="featured-event" data-event-card>
  <p class="ix-feature-kicker">Featured upcoming event</p>
  <h2 id="featured-event">{name}</h2>
  <p>{escape(event["description"])}</p>
  <p class="ix-feature-date">{when}</p>
  <div class="ix-feature-actions" aria-label="Participate in {name}">
{links}
  </div>
  <a class="ix-feature-details" href="{escape(event["source"], quote=True)}">Visit the official event website ↗</a>
</aside>
<!-- featured-event:end -->'''


for path in ("events/all-events/index.html", "events/upcoming-events/index.html"):
    file = root / path
    rendered, count = re.subn(
        r"<!-- featured-event:start -->.*?<!-- featured-event:end -->",
        lambda _: section(event),
        file.read_text(),
        flags=re.S,
    )
    if count != 1:
        raise ValueError(f"{path} does not have exactly one featured event block")
    file.write_text(rendered)
