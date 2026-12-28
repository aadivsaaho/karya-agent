'use strict';
const assert=require('node:assert/strict');
const a=require('../static/action.js');
const id='a'.repeat(32),other='b'.repeat(32),now=1000;
const run={id,valid_chain:true,receipt:{},goal:'private goal',options:[{title:'private title'}]};
const cases=[];
function test(name,fn){fn();cases.push(name);console.log('PASS: '+name)}
test('no measurement before verified artifact and intact ledger',()=>{
 assert.equal(a.initial({...run,receipt:null},now),null);assert.equal(a.initial({...run,valid_chain:false},now),null);
 assert.equal(a.initial({...run,id:'../bad'},now),null);
});
test('explicit initiation and elapsed time, idempotent click, no automatic completion',()=>{
 let s=a.initial(run,now);assert.equal(a.report(s).time_to_start_seconds,null);
 assert.equal(a.report(s).goal_completion_self_report,null);
 s=a.transition(s,'start',null,3500);assert.equal(a.report(s).time_to_start_seconds,3);
 s=a.transition(s,'start',null,9000);assert.equal(s.startedAt,3500);
 assert.equal(a.report(s).goal_completion_self_report,null);
});
test('goal completion is separately self-reported; no inaccurate success before start',()=>{
 let s=a.initial(run,now);assert.throws(()=>a.transition(s,'outcome','complete',now),/first step/);
 s=a.transition(s,'outcome','not_yet',now);assert.equal(s.outcome,'not_yet');
 s=a.transition(s,'start',null,2000);s=a.transition(s,'outcome','partial',3000);
 assert.equal(a.report(s).goal_completion_self_report,'partial');
});
test('blocker enum only; rejects prototype and arbitrary personal text',()=>{
 let s=a.initial(run,now);assert.throws(()=>a.transition(s,'blocker','__proto__',now));
 assert.throws(()=>a.transition(s,'blocker','my private information',now));
 s=a.transition(s,'blocker','time',now);assert.equal(a.report(s).blocker_category,'time');
 assert.match(a.reasons.time,/two-minute/);
});
test('clock reversal and corrupted measurements fail closed',()=>{
 let s=a.initial(run,now);assert.throws(()=>a.transition(s,'start',null,999),/Device time changed/);
 assert.equal(a.report({...s,startedAt:1}),null);
 assert.equal(a.report({...s,outcome:'complete'}),null);
 assert.throws(()=>a.transition(null,'start',null,now));
});
test('run isolation, storage removal, no private text/exported identifier',()=>{
 const m=new Map(),storage={setItem:(k,v)=>m.set(k,v),getItem:k=>m.get(k)||null,removeItem:k=>m.delete(k)};
 assert.equal(a.read(storage,id),null);const s=a.initial(run,now);a.save(storage,s);
 assert.deepEqual(a.read(storage,id),s);assert.equal(a.read(storage,other),null);
 const output=JSON.stringify(a.report(s));
 assert.ok(!output.includes(id)&&!output.includes('private')&&!output.includes('consentedAt'));
 a.save(storage,null);assert.equal(a.read(storage,id),null);
});
test('storage refused is safe and route guidance is specific',()=>{
 const denied={getItem(){throw Error('Denied')},setItem(){throw Error('Denied')}};
 assert.equal(a.read(denied,id),null);assert.equal(a.save(denied,a.initial(run,now)),false);
 assert.match(a.nextStep({tool:'checklist'}),/first applicable item/);
 assert.match(a.nextStep({tool:'draft_email'}),/first paragraph/);
 assert.match(a.nextStep({tool:'markdown'}),/first actionable item/);
 assert.equal(a.firstItem({tool:'checklist',content:'# Plan\n- [ ] First item\n- [ ] Second item'}),'First item');
 assert.equal(a.firstItem({tool:'markdown',content:'Next step: Confirm the venue.'}),'Confirm the venue.');
});
test('localized, grounded first action and blocker-specific recovery',()=>{
 const te={tool:'markdown',content:'# ప్రణాళిక\n**మొదటి చర్య:** రేపటి అంశాల జాబితా రాయండి.'};
 const hi={tool:'markdown',content:'# योजना\nपहला कदम: विषयों की सूची लिखें।'};
 const en={tool:'checklist',content:'# Plan\n- [x] Already done\n- [ ] Confirm the venue.'};
 assert.equal(a.firstItem(te),'రేపటి అంశాల జాబితా రాయండి.');
 assert.equal(a.firstItem(hi),'विषयों की सूची लिखें।');
 assert.equal(a.firstItem({tool:'markdown',content:'Modati adugu: rendu quotes rayandi.'}),'rendu quotes rayandi.');
 assert.equal(a.firstItem({tool:'markdown',content:'Pehla kadam: supplier ko call karein.'}),'supplier ko call karein.');
 assert.equal(a.firstItem({tool:'markdown',content:'Taruvati adugu — dates check cheyandi.'}),'dates check cheyandi.');
 assert.equal(a.firstItem(en),'Confirm the venue.');
 const observed=require('./fixtures/roman_table_final_dec27.json').outputs;
 for(const row of observed){assert.equal(a.firstItem(row),'');assert.match(a.nextStep(row),/Find one real supplier contact first/)}
 assert.equal(a.firstItem({tool:'markdown',content:'First action: Call Supplier A.',caveat:'Supplier A already identified; quote unknown.'}),'Call Supplier A.');
 assert.match(a.nextStep(en),/one action from your approved file/);
 assert.match(a.recovery(te,'time'),/రేపటి అంశాల జాబితా/);
 assert.match(a.recovery(hi,'information'),/Leave it marked unknown/);
 assert.match(a.recovery(en,'overwhelm'),/Confirm the venue/);
 assert.equal(a.recovery(en,'__proto__'),'');
});
test('explicit first action supersedes an earlier broad next step in every supported script',()=>{
 const fixtures=[
  ['Next step: Finish all five slides before tomorrow.','First action: Type five rough slide headings.','Type five rough slide headings.'],
  ['తదుపరి అడుగు: ఐదు స్లైడ్లను పూర్తిచేయండి.','**మొదటి చర్య:** ఐదు శీర్షికలు రాయండి.','ఐదు శీర్షికలు రాయండి.'],
  ['अगला कदम: सभी पाँच स्लाइड पूरी करें।','पहला कदम: पाँच शीर्षक लिखें।','पाँच शीर्षक लिखें।'],
  ['Tadupari adugu: aidu slides purti cheyandi.','Modati adugu: aidu headings rayandi.','aidu headings rayandi.'],
  ['Taruvati adugu: dates anni check cheyandi.','Modati charya: oka date rayandi.','oka date rayandi.'],
  ['Agla kadam: sabhi paanch slides poori karein.','Pehla kadam: paanch headings likhein.','paanch headings likhein.'],
  ['Agla kadam: poora agenda banao.','Pahla kadam: ek heading likho.','ek heading likho.'],
 ];
 for(const [broad,first,expected] of fixtures){
  const option={tool:'markdown',content:'# Plan\n'+broad+'\n\n- [ ] Review another item.\n\n'+first};
  assert.equal(a.firstItem(option),expected);
  assert.ok(a.recovery(option,'time').includes(expected));
  assert.match(a.nextStep(option),/one action from your approved file/);
  // Without a usable explicit first action, retain the original generic fallback.
  const fallback={tool:'markdown',content:broad+'\nFirst action: '+'x'.repeat(181)};
  assert.equal(a.firstItem(fallback),broad.split(': ')[1]);
 }
 assert.equal(a.firstItem({tool:'markdown',content:'Next step: Complete the presentation.\nStart now: Open the saved file.'}),'Open the saved file.');
 assert.equal(a.firstItem({tool:'checklist',content:'Next step: Complete the presentation.\nFirst step: Draft one title.'}),'Draft one title.');
 const unsafe={tool:'markdown',content:'Next step: Review the quote table.\nFirst action: Call Supplier A.',caveat:'Supplier names unknown.'};
 assert.equal(a.firstItem(unsafe),'');
 assert.match(a.nextStep(unsafe),/Find one real supplier contact first/);
 assert.equal(a.firstItem({...unsafe,caveat:'Supplier A already identified; quote unknown.'}),'Call Supplier A.');
 assert.equal(a.firstItem({tool:'markdown',content:'Next step: Review the brief.\nFirst action: https://example.org'}),'Review the brief.');
 assert.equal(a.firstItem({tool:'draft_email',content:'Next step: Send the email.\nFirst action: Send now'}),'');
});
test('first action does not infer instructions from headings, long or malformed items',()=>{
 assert.equal(a.firstItem({tool:'markdown',content:'# First action'}),'');
 assert.equal(a.firstItem({tool:'markdown',content:'First action: '+'x'.repeat(181)}),'');
 assert.equal(a.firstItem({tool:'markdown',content:'First action: https://example.com'}),'');
 assert.equal(a.firstItem({tool:'draft_email',content:'First action: Send now'}),'');
 assert.match(a.recovery(null,'information'),/Leave it marked unknown/);
});
console.log(cases.length+' action-state tests passed');
