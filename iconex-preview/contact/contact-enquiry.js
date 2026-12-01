(() => {
  'use strict';
  const primary = document.querySelector('[data-primary-enquiry]');
  primary?.addEventListener('click', () => {
    document.dispatchEvent(new CustomEvent('iconex:enquiry-intent', {
      detail: {role: 'general', placement: 'contact'}
    }));
  });
  const form = document.getElementById('quoteDemo');
  if (!form) return;
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    const labels = [
      ['Name','name'], ['Organisation','organization'], ['Work email','email'],
      ['Event / exhibition','event'], ['Stand size (m²)','area'], ['Event month','date'],
      ['Project requirements','message']
    ];
    const body = labels.map(([label,key]) => label + ': ' + (fields.get(key) || 'Not provided')).join('\n\n');
    const status = form.querySelector('#quoteEmailStatus');
    if (status) status.textContent = 'Send the draft from your email app to complete the enquiry.';
    window.location.href = 'mailto:connect@iconex.in?subject=' + encodeURIComponent('iCONEX Exhibition Enquiry') +
      '&body=' + encodeURIComponent(body);
  });
  form.hidden = false;
})();
