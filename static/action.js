/* Optional, browser-only initiation tracking. No goal text, run ID export, or API calls. */
(function(root){
'use strict';
const KEY='karya-action-v1';
const reasons=Object.freeze({
 time:'Set a two-minute window now. Read only the first item in your approved file; stop after that if needed.',
 information:'Identify one missing fact in the approved file. Leave it marked unknown; do not guess. Review the goal again when you learn it.',
 overwhelm:'Shrink the task: open the file and work on just the first item. You do not need to finish the entire goal now.',
 resources:'Identify one resource you already have, or one free alternative. If none is available, revise the goal and seek a new approval.',
 other:'Name the obstacle to yourself, then choose the smallest reversible thing you can do with the approved file.'
});
function initial(run,now){
 if(!run || !run.receipt || !run.valid_chain || !/^[a-f0-9]{32}$/.test(run.id) || !Number.isFinite(now))return null;
 return {run:run.id,consentedAt:now,startedAt:null,outcome:null,blocker:null};
}
function valid(state,id){
 const num=x=>typeof x==='number'&&Number.isFinite(x)&&x>=0;
 return !!state&&state.run===id&&num(state.consentedAt)
 &&(state.startedAt===null||(num(state.startedAt)&&state.startedAt>=state.consentedAt))
 &&[null,'not_yet','partial','complete'].includes(state.outcome)
 &&(state.outcome===null||state.outcome==='not_yet'||state.startedAt!==null)
 &&(state.blocker===null||Object.hasOwn(reasons,state.blocker));
}
function transition(state,event,value,now){
 if(!state||!valid(state,state.run))throw Error('Tracking is not enabled');
 const next={...state};
 if(event==='start'){
  if(!Number.isFinite(now)||now<state.consentedAt)throw Error('Device time changed; clear tracking and try again');
  if(next.startedAt===null)next.startedAt=now;
 }else if(event==='blocker'){
  if(value!==null&&!Object.hasOwn(reasons,value))throw Error('Unknown blocker');
  next.blocker=value;
 }else if(event==='outcome'){
  if(!['not_yet','partial','complete'].includes(value))throw Error('Unknown status');
  if(next.startedAt===null&&value!=='not_yet')throw Error('Mark your first step started before reporting progress');
  next.outcome=value;
 }else throw Error('Unknown event');
 return next;
}
function report(state){
 if(!state||!valid(state,state.run))return null;
 return {schema:1,measurement:'Time from tracking opt-in to self-reported first action (not independently observed)',
   time_to_start_seconds:state.startedAt===null?null:Math.round((state.startedAt-state.consentedAt)/1000),
   started_self_report:state.startedAt!==null,goal_completion_self_report:state.outcome,
   blocker_category:state.blocker,artifact_verification_receipt_exists:true};
}
function nextStep(option){
 if(!option)return 'Open the verified artifact and review its first item for two minutes.';
 switch(option.tool){
  case 'checklist':return 'Open the verified checklist and act on its first applicable item for two minutes.';
  case 'draft_email':return 'Open the verified draft and review or edit its first paragraph for two minutes.';
  default:return 'Open the verified file and review its first actionable item for two minutes.';
 }
}
function firstItem(option){
 if(!option||typeof option.content!=='string')return '';
 // Display a bounded excerpt, not a new AI instruction. The approved file remains authoritative.
 const pattern=option.tool==='checklist'?/^[-*]\s+\[ \]\s+(.+)$/m:/^Next step:\s*(.+)$/mi;
 const match=option.content.match(pattern);
 return match?Array.from(match[1].trim()).slice(0,150).join(''):'';
}
function read(storage,run){
 try{const state=JSON.parse(storage.getItem(KEY));return valid(state,run)?state:null}catch(_){return null}
}
function save(storage,state){try{if(state)storage.setItem(KEY,JSON.stringify(state));else storage.removeItem(KEY);return true}catch(_){return false}}
const api={KEY,reasons,initial,valid,transition,report,nextStep,firstItem,read,save};
if(typeof module==='object'&&module.exports)module.exports=api;else root.KaryaAction=api;
})(typeof globalThis==='object'?globalThis:this);
