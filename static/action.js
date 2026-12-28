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
function rawFirstItem(option){
 if(!option||typeof option.content!=='string')return '';
 // Read a bounded, complete line from the approved artifact, never launch actions.
 // A broader next step may appear first in a full plan. Prefer the
 // explicitly named first action (the planner's intended two-minute step).
 const explicit=/^(?:first action|start now|first step|modati adugu|modati charyaa?|pehla kadam|pahla kadam|మొదటి అడుగు|మొదటి చర్య|पहला कदम|पहली कार्रवाई)\s*[:：–—-]\s*(.+)$/iu;
 const fallback=/^(?:next step|tadupari adugu|taruvati adugu|agla kadam|తదుపరి అడుగు|अगला कदम)\s*[:：–—-]\s*(.+)$/iu;
 const clean=v=>v.trim().replace(/^\*\*|\*\*$/g,'').trim();
 const usable=v=>v && Array.from(v).length<=180 && !/^https?:|^\[|^\.{3}|^<|^\{/.test(v);
 if(option.tool!=='draft_email'){
  const lines=option.content.split(/\r?\n/);
  for(const labels of [explicit,fallback]){
   for(const raw of lines){
    const line=raw.trim().replace(/^#{1,6}\s+|^[-*]\s+|^\*\*/g,'').replace(/\*\*/g,'');
    const match=line.match(labels);
    if(match){const item=clean(match[1]);if(usable(item))return item}
   }
  }
  for(const raw of lines){
   const match=raw.trim().match(/^[-*]\s+\[ \]\s+(.+)$/);
   if(match){const item=clean(match[1]);if(usable(item))return item}
  }
 }
 return '';
}
function requiresUnconfirmedContact(option,item){
 if(!option||!item)return false;
 const placeholder=/(?:\b(?:supplier|vendor)\s*[ab12]\b|(?:సప్లయర్|సరఫరాదార|విక్రేత|सप्लायर|आपूर्तिकर्ता|विक्रेता)\s*[ab12]\b)/iu;
 const contact=/(?:\b(?:call|phone|email|contact|message)\b|ఫోన్|కాల్|మెయిల్|సంప్రదించ|कॉल|फ़ोन|फोन|ईमेल|संपर्क)/iu;
 const evidence=(option.caveat||'')+'\n'+(option.content||'');
 const missingIdentity=/(?:\b(?:supplier|vendor)\s+(?:names?|contacts?)\b[^.\n]{0,80}\b(?:unknown|unconfirmed|not confirmed)\b|(?:సరఫరాదార|సప్లయర్|విక్రేత)[^.\n]{0,40}పేర[^.\n]{0,80}(?:తెలియ|నిర్ధార)|(?:सप्लायर|आपूर्तिकर्ता|विक्रेता)[^.\n]{0,40}(?:नाम|संपर्क)[^.\n]{0,80}(?:पता नहीं|अज्ञात|अपुष्ट))/iu;
 return placeholder.test(item)&&contact.test(item)&&missingIdentity.test(evidence);
}
function firstItem(option){const item=rawFirstItem(option);return requiresUnconfirmedContact(option,item)?'':item}
function nextStep(option){
 const raw=rawFirstItem(option);
 if(requiresUnconfirmedContact(option,raw))return 'Find one real supplier contact first. Then use the approved quote checklist; stop after two minutes if needed.';
 const item=firstItem(option);
 if(item)return 'Start with this one action from your approved file. Take two minutes; you can stop after that.';
 if(!option)return 'Open the verified artifact and review its first item for two minutes.';
 switch(option.tool){
  case 'checklist':return 'Open the verified checklist and act on its first applicable item for two minutes.';
  case 'draft_email':return 'Open the verified draft and review or edit its first paragraph for two minutes. Check the recipient before sending anything yourself.';
  default:return 'Open the verified file and review its first actionable item for two minutes.';
 }
}
function recovery(option,blocker){
 if(!Object.hasOwn(reasons,blocker))return '';
 const item=firstItem(option);
 if(!item)return reasons[blocker];
 const quoted='“'+item+'”';
 switch(blocker){
  case 'time':return 'Spend only two minutes on the first part of '+quoted+'. Stop there if needed.';
  case 'information':return 'For '+quoted+', write down the one fact you are missing. Leave it marked unknown; do not guess.';
  case 'overwhelm':return 'Break '+quoted+' into one tiny action you can do now. You do not have to finish the rest.';
  case 'resources':return 'For '+quoted+', check what you already have. If a required resource is missing, keep it unresolved and revise the plan before acting.';
  default:return 'What is stopping '+quoted+'? Name the obstacle and choose one small reversible step.';
 }
}
function read(storage,run){
 try{const state=JSON.parse(storage.getItem(KEY));return valid(state,run)?state:null}catch(_){return null}
}
function save(storage,state){try{if(state)storage.setItem(KEY,JSON.stringify(state));else storage.removeItem(KEY);return true}catch(_){return false}}
const api={KEY,reasons,initial,valid,transition,report,nextStep,firstItem,recovery,read,save};
if(typeof module==='object'&&module.exports)module.exports=api;else root.KaryaAction=api;
})(typeof globalThis==='object'?globalThis:this);
