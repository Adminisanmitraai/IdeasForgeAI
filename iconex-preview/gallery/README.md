# iCONEX event gallery

The gallery uses the existing branded page templates and shared header and footer. Each album retains its original gallery route. The website serves optimised WebP images from `/images/gallery/` within the `iconex-preview` static site root. There are no remote image dependencies.

## Maintain the archive

- Add album and photograph records to `gallery-albums.js`. Each album specifies its slug, display name, source date and year, source URL, cover, and photographs. Location is optional and has a separate source when available.
- Store images beneath `iconex-preview/images/gallery/<album-slug>/`. Use upright WebP images and set the real width and height. An existing asset can be reused by a second album without storing a duplicate file.
- Copy an existing album page template to `gallery/<album-slug>/index.html` for a new album. Edit its title and metadata to match. Year filters and album and photograph counts are generated from the records. Category buttons appear when at least two photos share the category.
- Keep `sourceUrl`, original `sourceIndex`, and photographer or copyright credits if recorded in the source. Write captions that describe the scene without inferring names or roles from appearance. The archive mix in the official SpillTech 2023 album is noted on its page.
- Exact oriented-pixel duplicates are stored once. Repeats within one album are displayed once. The same photo can be referenced by multiple official albums to preserve their original grouping. The full-screen viewer uses the same high-quality WebP asset, up to 1600 pixels on its longest edge, as the lazily loaded grid.
