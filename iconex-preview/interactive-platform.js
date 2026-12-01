(function (root, factory) {
  'use strict';
  const model = factory();
  if (typeof module === 'object' && module.exports) module.exports = model;
  else model.mount(root.document, root.location, root.history, root);
})(typeof window !== 'undefined' ? window : globalThis, function () {
  'use strict';
  const FIELDS = ['status','industry','country','year','category'];
  const cmp = (value, requested) => !requested || String(value || '').toLowerCase() === String(requested).toLowerCase();
  const matches = (event, filters) => FIELDS.every(key => cmp(event[key],filters[key]));
  const filterURL = (href, filters) => {
    const url = new URL(href);
    for (const key of FIELDS) {
      if (filters[key]) url.searchParams.set(key, filters[key]);
      else url.searchParams.delete(key);
    }
    return url;
  };
  const estimate = ({area,rate,other=0,contingency=0}) => {
    const vals=[area,rate,other,contingency].map(Number);
    if (!vals.every(Number.isFinite)) throw new Error('Enter valid amounts.');
    const [a,r,o,c]=vals;
    if (a<=0||a>10000||r<0||r>100000000||o<0||o>100000000||c<0||c>100) throw new Error('Check the amount and area limits.');
    const space=a*r, base=space+o, reserve=base*c/100;
    return {space,other:o,reserve,total:base+reserve};
  };
  const ROLE = {
    exhibitor:{title:'Exhibitor',body:'Showcase your products or technology. Contact the exhibition team for current stands, sizes and the floor plan.', label:'Open the exhibitor enquiry form',href:'https://aihsse.com/book-a-stand.php'},
    sponsor:{title:'Corporate Sponsor',body:'Compare official branding and engagement options, then tell the team which package interests you.',label:'Open the sponsorship enquiry form',href:'https://aihsse.com/sponsorship-registration.php'},
    delegate:{title:'Senior Delegate',body:'Explore the official conference overview and complete the event’s delegate registration form.',label:'Open delegate registration',href:'https://aihsse.com/delegate-registration.php'},
    partner:{title:'Strategic Partner',body:'Discuss strategic partnership objectives with the event team. Choose the strategic tier or describe your needs on the official form.',label:'Open the partnership enquiry form',href:'https://aihsse.com/sponsorship-registration.php'},
    visitor:{title:'Visitor',body:'Explore the exhibition, discover HSSE technologies and meet participating companies. Visitor registration is for the exhibition hall only.',label:'Register as a Visitor',href:'https://www.aihsse.com/visitor-registration.php'}
  };
  function mount(doc,location,history,view) {
    const filters=doc.querySelector('[data-event-filters]');
    if (filters) {
      filters.hidden=false;
      const events=[...doc.querySelectorAll('.ixp-event')], counter=doc.querySelector('[data-event-count]'), empty=doc.querySelector('[data-event-empty]');
      const apply=()=>{
        const inputs=Object.fromEntries(new FormData(filters));
        let visible=0;
        events.forEach(ev=>{const yes=matches(ev.dataset,inputs);ev.hidden=!yes;visible+=Number(yes)});
        counter.textContent=visible+' of '+events.length+' events';
        empty.hidden=visible>0;
        return inputs;
      };
      const readURL=()=>{
        const params=new URLSearchParams(location.search);
        for (const key of FIELDS) {
          const requested=params.get(key);
          const field=filters.elements.namedItem(key);
          const option=[...field.options].find(x=>requested&&cmp(x.value,requested));
          field.value=option?.value || '';
        }
        apply();
      };
      const syncURL=()=>{
        const url=filterURL(location.href,apply());
        if (url.href!==location.href) history.pushState(history.state,'',url.href);
      };
      filters.addEventListener('change',syncURL);
      filters.addEventListener('reset',()=>view.requestAnimationFrame(syncURL));
      empty.querySelector('[data-event-clear]')?.addEventListener('click',()=>{
        filters.reset();
        filters.querySelector('button[type="reset"]')?.focus();
      });
      filters.addEventListener('submit',e=>{e.preventDefault();syncURL()});
      view.addEventListener('popstate',readURL);
      readURL();
    }
    const budget=doc.querySelector('[data-exhibition-budget]');
    if (budget) {
      budget.hidden=false;
      const output=doc.querySelector('[data-budget-result]');
      budget.addEventListener('submit',e=>{
        e.preventDefault();
        if(!budget.reportValidity())return;
        const input=Object.fromEntries(new FormData(budget));
        try {
          const values=estimate(input);
          const money=new Intl.NumberFormat('en',{style:'currency',currency:input.currency});
          output.textContent='Estimated total '+money.format(values.total)+' · Space '+money.format(values.space)+' · Other costs '+money.format(values.other)+' · Contingency '+money.format(values.reserve);
        } catch(error) { output.textContent=error.message; }
      });
    }
    const packages=doc.getElementById('ixp-tier-filter');
    if (packages) {
      packages.hidden=false;
      packages.addEventListener('submit',e=>e.preventDefault());
      packages.addEventListener('change',()=>{
        const name=packages.elements.namedItem('tier').value;
        doc.querySelectorAll('[data-package]').forEach(p=>p.hidden=!cmp(p.dataset.package,name));
      });
    }
    const participation=doc.querySelector('[data-participation]');
    if (participation) {
      const buttons=[...participation.querySelectorAll('[data-role-choice]')];
      const target=participation.querySelector('[data-role-link]');
      const rolePicker=participation.querySelector('[data-role-picker]');
      const roleSelect=participation.querySelector('[data-role-select]');
      const formLinks=new Map([...doc.querySelectorAll('[data-feature-role]')].map(a=>[a.dataset.featureRole,a.href]));
      function show(key) {
        if (!Object.hasOwn(ROLE,key)) return;
        const route=ROLE[key];
        if (roleSelect) roleSelect.value=key;
        buttons.forEach(a=>a.setAttribute('aria-pressed',String(a.dataset.roleChoice===key)));
        participation.querySelector('[data-role-title]').textContent=route.title;
        participation.querySelector('[data-role-body]').textContent=route.body;
        target.textContent=route.label;
        target.dataset.enquiryRole=key;
        target.href=formLinks.get(key==='partner'?'sponsor':key)||route.href;
      }
      buttons.forEach(button=>{button.hidden=false;button.addEventListener('click',()=>show(button.dataset.roleChoice));});
      if (rolePicker && roleSelect) {
        rolePicker.hidden=false;
        roleSelect.addEventListener('change',()=>show(roleSelect.value));
      }
      show(roleSelect?.value || 'exhibitor');
      doc.addEventListener('click',event=>{
        const link=event.target.closest('a[data-feature-role],a[data-role-link]');
        const role=link?.dataset.featureRole || link?.dataset.enquiryRole;
        if (!Object.hasOwn(ROLE,role)) return;
        doc.dispatchEvent(new view.CustomEvent('iconex:enquiry-intent',{
          detail:{role,placement:link.hasAttribute('data-feature-role')?'featured-event':'participation'}
        }));
      });
    }
  }
  return {mount,matches,filterURL,estimate,ROLE};
});
