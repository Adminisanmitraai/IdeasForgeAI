'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { matches,filterURL,ROLE } = require('../iconex-preview/interactive-platform.js');
const event={industry:'Environment',country:'Bahrain',year:2027,category:'Conference & exhibition',status:'Upcoming'};
test('all explorer filters combine, ignore blanks, accept numbers and match case-insensitively',()=>{
  assert.equal(matches(event,{}),true);
  assert.equal(matches(event,{industry:'environment',country:'bahrain',year:'2027',category:event.category,status:'Upcoming'}),true);
  assert.equal(matches(event,{country:'Oman',status:'Upcoming'}),false);
  assert.equal(matches(event,{country:'',year:2026}),false);
  assert.equal(matches(event,{status:'Past'}),false);
  assert.equal(matches({...event,country:''},{country:'India'}),false);
});
test('all five participation roles route to their official event forms',()=>{
  assert.deepEqual(Object.keys(ROLE),['exhibitor','sponsor','delegate','partner','visitor']);
  const paths = ['book-a-stand.php','sponsorship-registration.php','delegate-registration.php','sponsorship-registration.php'];
  Object.values(ROLE).slice(0,4).forEach((item,i)=>assert.equal(item.href,'https://aihsse.com/'+paths[i]));
  assert.equal(ROLE.visitor.href,'https://www.aihsse.com/visitor-registration.php');
  assert.equal(ROLE.visitor.label,'Register as a Visitor');
});

test('shareable explorer filters preserve unrelated campaign params and fragments',()=>{
  const result=filterURL('https://example.test/events/explore/?country=India&year=2023&utm_source=mail#results',{country:'Bahrain',category:'Conference & exhibition'});
  assert.equal(result.searchParams.get('country'),'Bahrain');
  assert.equal(result.searchParams.get('category'),'Conference & exhibition');
  assert.equal(result.searchParams.has('year'),false);
  assert.equal(result.searchParams.get('utm_source'),'mail');
  assert.equal(result.hash,'#results');
  assert.equal(filterURL(result.href,{}).search,'?utm_source=mail');
});

test('event keyword search narrows results and synchronises the shareable URL',()=>{
  assert.equal(matches({...event,search:'Global HSE in Bahrain'},{status:'Upcoming',q:'bahrain hse'}),true);
  assert.equal(matches({...event,search:'Global HSE in Bahrain'},{country:'Oman',q:'hse'}),false);
  assert.equal(matches({...event,search:'Global HSE in Bahrain'},{q:'GEDC'}),false);
  assert.equal(filterURL('https://example.test/events/explore/?utm_campaign=one',{q:'  global HSE '}).searchParams.get('q'),'global HSE');
});
