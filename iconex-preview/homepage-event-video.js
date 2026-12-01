(() => {
  'use strict';
  const opener = document.querySelector('[data-event-teaser]');
  const dialog = document.getElementById('ix-feature-video');
  if (!opener || !dialog || typeof dialog.showModal !== 'function') return;
  const video = dialog.querySelector('video');
  if (!video) return;

  opener.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (dialog.open) return;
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
