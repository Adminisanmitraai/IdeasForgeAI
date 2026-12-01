(() => {
  'use strict';
  const opener = document.querySelector('[data-event-teaser]');
  const dialog = document.getElementById('ix-feature-video');
  if (!opener || !dialog || typeof dialog.showModal !== 'function') return;
  const video = dialog.querySelector('video');
  if (!video) return;
  const errorMessage = dialog.querySelector('[data-video-error]');
  video.addEventListener('error', () => {
    if (dialog.open && errorMessage) errorMessage.hidden = false;
  });

  opener.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (dialog.open) return;
    if (errorMessage) errorMessage.hidden = true;
    dialog.showModal();
    video.src = opener.href;
    video.muted = true;
    void video.play().catch(() => {
      // Keep native Play controls and the direct official link available.
    });
  });

  dialog.addEventListener('close', () => {
    video.pause();
    video.removeAttribute('src');
    video.load();
    opener.focus({preventScroll: true});
  });
})();

(() => {
  'use strict';
  const data = document.querySelector('[data-upcoming-events]');
  const nav = document.querySelector('[data-upcoming-controls]');
  const card = document.querySelector('.ix-home-event-grid [data-event-card]');
  if (!data || !nav || !card) return;
  const title = card.querySelector('h2');
  const description = card.querySelector('.ix-feature-description');
  const date = card.querySelector('.ix-feature-date strong');
  const venue = card.querySelector('.ix-feature-date span');
  const image = card.querySelector('.ix-feature-home-image');
  const details = card.querySelector('.ix-feature-internal-details');
  const official = card.querySelector('.ix-feature-details:not(.ix-feature-internal-details)');
  const teaser = card.querySelector('[data-event-teaser]');
  const previous = nav.querySelector('[data-upcoming-prev]');
  const next = nav.querySelector('[data-upcoming-next]');
  const status = nav.querySelector('[data-upcoming-status]');
  const featured = {
    title: title.textContent, description: description.textContent,
    date: date.textContent, venue: venue.textContent,
    image: image.getAttribute('src'), image_alt: image.alt, width: Number(image.getAttribute('width')),
    height: Number(image.getAttribute('height')), source: official.getAttribute('href'),
    details: details.getAttribute('href')
  };
  const entries = [featured, ...JSON.parse(data.textContent)];
  let index = 0;
  function show(offset, trigger) {
    const target = index + offset;
    if (target < 0 || target >= entries.length) return;
    index = target;
    const item = entries[index];
    title.textContent = item.title;
    description.textContent = item.description;
    date.textContent = item.date;
    venue.textContent = item.venue;
    image.alt = item.image_alt;
    image.width = item.width;
    image.height = item.height;
    image.src = item.image;
    details.href = item.details || '/events/details/' + encodeURIComponent(item.slug) + '/';
    details.setAttribute('aria-label', 'View ' + item.title + ' event details');
    official.href = item.source;
    teaser.hidden = index !== 0;
    previous.disabled = index === 0;
    next.disabled = index === entries.length - 1;
    status.textContent = item.title + ' · ' + item.date + (item.venue ? ' · ' + item.venue : '');
    if (trigger.disabled) (trigger === next ? previous : next).focus({preventScroll: true});
  }
  previous.disabled = true;
  previous.addEventListener('click', () => show(-1, previous));
  next.addEventListener('click', () => show(1, next));
  nav.hidden = false;
})();
