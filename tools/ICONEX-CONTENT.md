# iCONEX Content Studio

The local editor is `tools/iconex-content-studio.html`. Open it in a browser, then select the appropriate file from a copy of the project. No account, network requests or visitor information is used by the editor. Publishing uses the existing GitHub review and Render preview deployment workflow.

| Task | File to open in the studio |
| --- | --- |
| Update AI-HSSE dates, venue, description or participation links | `iconex-preview/content/featured-event.json` |
| Change verified event details, event resources, leadership profiles or sponsorship tiers | `iconex-preview/content/platform.json` |
| Add or update photos in an existing album | `iconex-preview/gallery/gallery-albums.js` |

For a new photograph, add an authorised WebP under `iconex-preview/images/gallery/<album-slug>/`. Use meaningful names, keep dimensions accurate and record the official source and factual alt text. Select the album in the editor, choose **Add to selected album**, then complete the fields and save. For a completely new album, follow the album route and manifest steps in `iconex-preview/gallery/README.md`.

After exporting, replace the matching file in the repository and run:

```sh
python iconex-preview/content/render-featured-event.py
python tools/build-iconex-events.py
python tools/build-iconex-editorial.py
node --test tools/iconex-platform.test.cjs
python tools/test-iconex-platform.py
```

Review generated pages and verify links on mobile and desktop before merging to the Render preview branch. Sponsorship prices, unverified locations or talks, and brochure links should not be extrapolated. An approved floor-plan document can be listed in an event's `resources.floorplan` field. Live booth inventory would require a separate approved feed and matching booth geometry. The preview forwards visitors to real official event or corporate forms and does not collect visitor data itself.


## Editorial media and source notes

- The homepage background video used on motion-enabled desktop browsers is the official AI-HSSE promotional film. The alternative is a photograph from the iCONEX Global HSE archive. The background film is muted and pausable.
- The Global HSE, GEDC and GDEC story sources are linked beside each story. The services and delivery stages describe capabilities rather than claiming that every example project used every service.
- The world map follows the official iCONEX Global Presence page. Markers represent listed markets, not offices. The public addresses and contact channels come from the official corporate contact page.
- Enquiry choices send visitors to the existing corporate form or the appropriate official event form. No additional form backend or mailbox is inferred.
