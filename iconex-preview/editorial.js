(() => {
  'use strict';
  const media = document.querySelector('[data-hero-film]');
  const toggle = document.querySelector('[data-hero-toggle]');
  if (media && toggle) {
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    const wide = matchMedia('(min-width: 768px)');
    let pausedByVisitor = false;
    let inView = true;
    const update = () => {
      if (motion.matches || !wide.matches || navigator.connection?.saveData || !inView || document.hidden || pausedByVisitor) {
        media.pause();
        if (motion.matches || !wide.matches) media.classList.remove('is-playing');
        return;
      }
      if (!media.getAttribute('src')) media.src = media.dataset.heroFilm;
      media.muted = true;
      media.play().catch(() => {});
    };
    media.addEventListener('playing', () => {
      media.classList.add('is-playing');
      toggle.hidden = false;
      toggle.textContent = 'Pause background video';
    });
    media.addEventListener('error', () => { media.classList.remove('is-playing'); toggle.hidden = true; });
    toggle.addEventListener('click', () => {
      pausedByVisitor = !pausedByVisitor;
      toggle.textContent = pausedByVisitor ? 'Play background video' : 'Pause background video';
      update();
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; update(); }).observe(media);
    }
    for (const query of [motion, wide]) query.addEventListener('change', () => {
      toggle.hidden = motion.matches || !wide.matches || !media.classList.contains('is-playing');
      update();
    });
    document.addEventListener('visibilitychange', update);
    window.addEventListener('load', update, {once:true});
  }
  const roleSwitch = document.querySelector('[data-role-switch]');
  if (roleSwitch) roleSwitch.hidden = false;
  const router = document.querySelector('[data-enquiry-route]');
  if (router) {
    router.hidden = false;
    const sync = () => {
      for (const panel of document.querySelectorAll('[data-enquiry-panel]')) panel.hidden = panel.dataset.enquiryPanel !== router.value;
    };
    router.addEventListener('change', sync);
    sync();
  }
})();
