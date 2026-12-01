(() => {
  'use strict';
  const main = document.getElementById('main');
  if (!main) return;
  const albums = window.iCONEXGalleryAlbums || [];
  const slug = location.pathname.replace(/(?:\/index\.html)?\/?$/, '').split('/')[2];
  const album = albums.find(a => a.slug === slug);
  const pageSize = 24;
  const escape = value => String(value ?? '').replace(/[&<>"']/g, ch =>
    ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' })[ch]);
  const datePill = value => '<span class="ixga-pill">' + escape(value) + '</span>';
  const countText = (n, noun) => n + ' ' + noun + (n === 1 ? '' : 's');
  const image = (photo, cover) => {
    const alt = cover ? '' : photo.alt || photo.caption;
    return '<img src="' + escape(photo.thumb || photo.src) + '" alt="' + escape(alt) +
      '" loading="lazy" decoding="async" width="' + Number(photo.width) + '" height="' + Number(photo.height) + '">';
  };
  const groupButtons = (values, key) => values.map(([value, label]) => '<button type="button" class="ixga-filter" data-' +
    key + '="' + escape(value) + '" aria-pressed="' + (value === 'all') + '">' + escape(label) + '</button>').join('');
  function renderIndex() {
    const years = [...new Set(albums.map(a => a.year))].sort((a,b) => b-a);
    main.innerHTML = '<section class="ixga-hero"><div class="ixga-wrap ixga-front">' +
      '<p class="ixga-eyebrow">EVENT ARCHIVE · MOMENTS &amp; MILESTONES</p><h1>iCONEX Event Gallery</h1>' +
      '<p>Explore visual highlights from our international conferences, ministerial summits, and flagship exhibitions across India and the Middle East.</p>' +
      '</div></section><section class="ixga-wrap ixga-main" aria-label="Event albums">' +
      '<div class="ixga-filters" role="group" aria-label="Filter albums by year">' + groupButtons([
        ['all', 'All Events (' + albums.length + ')'], ...years.map(y => [y,y])
      ],'year') + '</div><div class="ixga-grid">' + albums.map(a =>
        '<a class="ixga-card" data-album-year="' + a.year + '" href="/gallery/' + escape(a.slug) +
        '/"><div class="ixga-cover">' + image(a.cover,true) +
        '</div><div class="ixga-card-copy">' + datePill(a.date.toUpperCase()) + '<h2>' + escape(a.name) + '</h2>' +
        (a.location ? '<p>' + escape(a.location) + '</p>' : '') +
        '<span class="ixga-album-action">Explore Gallery <span aria-hidden="true">↗</span></span></div></a>').join('') +
      '</div></section><section class="ixga-wrap ixga-main ixga-video" aria-labelledby="ixga-video-title">' +
      '<p class="ixga-eyebrow">OFFICIAL EVENT PREVIEW</p><h2 id="ixga-video-title">AI-HSSE 2027 launch teaser</h2>' +
      '<p>This preview is from the official event website. The photographs above are from past iCONEX events.</p>' +
      '<div class="ixga-filters"><a class="ixga-filter" href="https://aihsse.com/images/video/AI-HSSE-LAUNCH-TEASER.mp4">Watch the official teaser ↗</a><a class="ixga-filter" href="/events/explore/">Explore the events</a></div></section>';
    const buttons = main.querySelectorAll('[data-year]');
    buttons.forEach(button => button.addEventListener('click', () => {
      const year = button.dataset.year;
      buttons.forEach(x => x.setAttribute('aria-pressed',String(x === button)));
      main.querySelectorAll('[data-album-year]').forEach(card => {
        card.hidden = year !== 'all' && card.dataset.albumYear !== year;
      });
    }));
  }
  function renderDetail(a) {
    const groups = new Map();
    a.photos.forEach(p => { if(p.category) groups.set(p.category,(groups.get(p.category) || 0) + 1); });
    const categories = [...groups].filter(([,n]) => n >= 2).map(([label]) => [label,label]);
    main.innerHTML = '<section class="ixga-album-head"><div class="ixga-wrap">' +
      '<a class="ixga-back" href="/gallery/">← Back to All Galleries</a><div class="ixga-meta">' +
      datePill(a.date.toUpperCase()) + (a.location ? datePill(a.location) : '') +
      '<span class="ixga-photo-count">' + countText(a.photos.length,'photo') + '</span></div>' +
      '<h1>' + escape(a.name) + ' — ' + escape(a.date) + '</h1></div></section>' +
      '<section class="ixga-wrap ixga-main" aria-label="Album photographs">' +
      (categories.length ? '<div class="ixga-filters" role="group" aria-label="Filter photographs by category">' +
        groupButtons([['all','All Photos'],...categories],'category') + '</div>' : '') +
      '<div class="ixga-grid ixga-images" id="ixga-images"></div><div class="ixga-more">' +
      '<p class="ixga-page-status" role="status"></p><button type="button" class="ixga-filter ixga-load" aria-controls="ixga-images">Load More</button></div>' +
      '<p class="ixga-source">Source <a href="' + escape(a.sourceUrl) + '">Official iCONEX event gallery</a></p>' +
      (a.archiveNote ? '<p class="ixga-source">' + escape(a.archiveNote) + '</p>' : '') + '</section>' +
      '<dialog class="ixga-lightbox" aria-label="' + escape(a.name) + ' full-screen photo viewer">' +
      '<div class="ixga-top"><span class="ixga-count" aria-live="polite"></span><div class="ixga-actions">' +
      '<a class="ixga-download" download>↓ Download Full Image</a><button class="ixga-close" aria-label="Close image viewer" type="button">✕</button></div></div>' +
      '<div class="ixga-stage"><button type="button" class="ixga-prev" aria-label="Previous photo">‹</button>' +
      '<img class="ixga-full" alt=""><button type="button" class="ixga-next" aria-label="Next photo">›</button></div>' +
      '<p class="ixga-view-caption"></p></dialog>';

    const grid = main.querySelector('#ixga-images'), more = main.querySelector('.ixga-load');
    const count = main.querySelector('.ixga-page-status'), controls = main.querySelectorAll('[data-category]');
    const dialog = main.querySelector('dialog'), picture = dialog.querySelector('.ixga-full');
    const download = dialog.querySelector('.ixga-download'), counter = dialog.querySelector('.ixga-count');
    const caption = dialog.querySelector('.ixga-view-caption'), previous = dialog.querySelector('.ixga-prev');
    const next = dialog.querySelector('.ixga-next'), close = dialog.querySelector('.ixga-close');
    let photos = a.photos, shown = 0, current = 0, opener;

    function appendBatch(moveFocus) {
      const first = shown, end = Math.min(shown + pageSize, photos.length);
      grid.insertAdjacentHTML('beforeend',photos.slice(first,end).map((p,i) =>
        '<figure class="ixga-figure"><button type="button" class="ixga-photo-tile" data-photo="' + (first + i) +
        '" aria-label="Open ' + escape(p.caption) + '">' + image(p,false) +
        '<span class="ixga-expand" aria-hidden="true">⤢</span></button><figcaption>' + escape(p.caption) +
        (p.credit ? ' · ' + escape(p.credit) : '') + '</figcaption></figure>').join(''));
      shown = end;
      count.textContent = 'Showing ' + shown + ' of ' + photos.length + ' photos';
      more.hidden = shown >= photos.length;
      if (moveFocus) grid.querySelector('[data-photo="' + first + '"]')?.focus();
    }
    function showPhoto(index) {
      current = (index + photos.length) % photos.length;
      const photo = photos[current];
      picture.src = photo.src;
      picture.alt = photo.alt || photo.caption;
      download.href = photo.src;
      counter.textContent = 'Photo ' + (current + 1) + ' of ' + photos.length;
      caption.textContent = photo.credit ? photo.caption + ' · ' + photo.credit : photo.caption;
      previous.disabled = next.disabled = photos.length <= 1;
    }
    controls.forEach(control => control.addEventListener('click', () => {
      const category = control.dataset.category;
      controls.forEach(x => x.setAttribute('aria-pressed',String(x === control)));
      photos = category === 'all' ? a.photos : a.photos.filter(p => p.category === category);
      shown = 0;
      grid.replaceChildren();
      appendBatch(false);
    }));
    grid.addEventListener('click', e => {
      const tile = e.target.closest('[data-photo]');
      if (!tile) return;
      opener = tile;
      showPhoto(Number(tile.dataset.photo));
      dialog.showModal();
      close.focus();
    });
    more.addEventListener('click', () => appendBatch(true));
    close.addEventListener('click', () => dialog.close());
    previous.addEventListener('click', () => showPhoto(current-1));
    next.addEventListener('click', () => showPhoto(current+1));
    dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener('close', () => opener?.focus());
    dialog.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        e.preventDefault();
        showPhoto(current + (e.key === 'ArrowLeft' ? -1 : 1));
      }
    });
    appendBatch(false);
  }

  if (album) renderDetail(album);
  else renderIndex();
  document.title = (album ? album.name + ' — ' + album.date : 'Event Gallery') + ' | iCONEX';
})();
