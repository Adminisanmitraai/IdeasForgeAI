'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { estimate,matches,filterURL,ROLE } = require('../iconex-preview/interactive-platform.js');
const event={industry:'Environment',country:'Bahrain',year:2027,category:'Conference & exhibition',status:'Upcoming'};
test('all explorer filters combine, ignore blanks, accept numbers and match case-insensitively',()=>{
  assert.equal(matches(event,{}),true);
  assert.equal(matches(event,{industry:'environment',country:'bahrain',year:'2027',category:event.category,status:'Upcoming'}),true);
  assert.equal(matches(event,{country:'Oman',status:'Upcoming'}),false);
  assert.equal(matches(event,{country:'',year:2026}),false);
  assert.equal(matches(event,{status:'Past'}),false);
  assert.equal(matches({...event,country:''},{country:'India'}),false);
});
test('exhibition budget estimates stand, extras and percentage reserve from user input',()=>{
  assert.deepEqual(estimate({area:'12',rate:'100',other:'300',contingency:'10'}),{space:1200,other:300,reserve:150,total:1650});
  assert.deepEqual(estimate({area:4,rate:500}),{space:2000,other:0,reserve:0,total:2000});
  assert.deepEqual(estimate({area:1.5,rate:75,other:'',contingency:''}),{space:112.5,other:0,reserve:0,total:112.5});
});
test('invalid amounts or area cannot produce an estimate',()=>{
  for(const data of [{area:0,rate:12},{area:-1,rate:0},{area:5,rate:-2},{area:1,rate:5,other:'invalid'},{area:1,rate:5,contingency:101},{area:10001,rate:5},{area:1,rate:Infinity}]) assert.throws(()=>estimate(data));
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
