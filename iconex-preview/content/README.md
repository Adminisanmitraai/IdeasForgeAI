# iCONEX preview update

The date, location, and participation links for the featured event are based on the
official event website. Update `featured-event.json`, then run
`python iconex-preview/content/render-featured-event.py` from the repo root.
Check the corresponding card in `events-pages.js` if changing an event date or venue.

The general contact link uses the existing official contact form. The preview
form and Careers page prepare email drafts. They do not submit or store personal
data on the static preview. Do not label either as sent until an approved receiving
endpoint and successful submission response exist.

Keep `noindex,nofollow` on the Render preview. When the production domain is
confirmed, publish a sitemap with production URLs, check canonical URLs and
redirects, and review indexing directives on that domain only. Confirm the event
dates with the owner of the official event directory before updating that separate site.
