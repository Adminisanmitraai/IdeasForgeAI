(function () {
  'use strict';
  const fragments = document.createElement('template');
  const destination = document.getElementById('ix-home-details');
  if (!destination || typeof window.heroSlider !== 'function') return;
  fragments.innerHTML = window.heroSlider();
  fragments.content.querySelector('#iconex-mission-hero')?.remove();
  const markets = fragments.content.querySelector('#global-markets');
  if (markets) destination.append(markets);
  else destination.replaceChildren(fragments.content);
  if (['#methodology', '#global-markets'].includes(location.hash)) {
    requestAnimationFrame(() => document.getElementById(location.hash.slice(1))?.scrollIntoView());
  }
  const legacyPaths = new Set(['/about','/events/iconex-create','/events/iconex-execute','/events/iconex-digital','/events/iconex-films','/events/all-events','/events/upcoming-events','/gallery','/career','/contact','/global-presence']);
  function loadLegacyLink() {
    const hash = location.hash.slice(1);
    if (hash === '/quote') location.replace('/contact' + location.search);
    else if (legacyPaths.has(hash)) location.replace(hash + location.search);
  }
  window.addEventListener('hashchange', loadLegacyLink);
  loadLegacyLink();
})();
