'use strict';
const $=s=>document.querySelector(s);
let run=null,selected=null,busy=false,formChanged=false,voicePending=false,goalRevision=0;
const mode=$('#mode'),err=$('#error');
function text(n,v){n.textContent=v}
function show(n,v=true){n.hidden=!v}
const reducedMotion=()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const navigate=n=>n.scrollIntoView({behavior:reducedMotion()?'auto':'smooth',block:'start'});
function stage(n){document.querySelectorAll('[data-step]').forEach(el=>{const i=Number(el.dataset.step);if(i===n)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');if(i<n)el.setAttribute('data-done','');else el.removeAttribute('data-done')})}
function error(msg){text(err,msg);show(err,!!msg)}
async function post(path,data){
 const res=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 let body;
 try{body=await res.json()}catch(e){throw new Error("The service returned an unexpected response. Check your connection and try again; live attempts may count.")}
 if(limitedLive)refreshLiveQuota();
 if(!res.ok){
  const d=body.diagnostics||{},details=[];
  if(Number.isInteger(d.http_status))details.push('HTTP '+d.http_status);
  if(typeof d.finish_reason==='string')details.push('finish: '+d.finish_reason);
  if(Number.isInteger(d.completion_tokens))details.push('output tokens: '+d.completion_tokens);
  if(Number.isInteger(d.reasoning_tokens))details.push('reasoning tokens: '+d.reasoning_tokens);
  if(typeof d.completion_id==='string')details.push('completion: '+d.completion_id);
  if(typeof d.request_id==='string')details.push('request: '+d.request_id);
  if(Array.isArray(d.shape_issues))details.push(...d.shape_issues.slice(0,3).map(v=>v.path+': '+v.code));
  if(d.item_issue&&typeof d.item_issue.path==='string'&&typeof d.item_issue.reason==='string')details.push(d.item_issue.path+': '+d.item_issue.reason);
  throw new Error((body.error||'Operation failed')+(details.length?' ('+details.join(' · ')+')':''));
 }
 return body;
}
const node=(tag,cls,content)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(content!==undefined)text(n,content);return n};
$('#sample').onclick=()=>{clearWorkshop();clearVoiceReview();goalRevision++;$('#goal').value='I have postponed writing a proposal for my college project. I need a concise first draft that identifies the problem, who benefits, and the next action. My project is an app for students to organize study sessions.';$('#goal').focus()};
// The badge identifies the displayed result, not the next selected engine.
function renderModeBadge(){
 const label=!run?'NO RESULT':run.mode==='demo'?'LOCAL DEMO':run.mode==='prism'?(run.critique?'105B + PRISM':'105B · NO PRISM'):'SARVAM 105B';
 const badge=$('#modeBadge');text(badge,label);badge.setAttribute('aria-label','Displayed result: '+label);
}
mode.onchange=()=>{formChanged=true};
$('#goal').oninput=()=>{resetWorkshopConfirmation();formChanged=true;goalRevision++;if(voicePending){resetCriticalReview();updateVoiceNumbers()}};
$('#sampleTe').onclick=()=>{clearWorkshop();clearVoiceReview();goalRevision++;formChanged=true;$('#goal').value="Create a 45-minute free workshop agenda for my college coding club on Saturday for 15 beginners. The venue is not confirmed.";$('#goal').focus()};
$('#sample').addEventListener('click',()=>{formChanged=true});
renderModeBadge();
const voiceLang=$('#voiceLang'), voiceStatus=$('#voiceStatus'), recordVoice=$('#recordVoice'), transcribeVoice=$('#transcribeVoice'), speakReply=$('#speakReply'), autoSpeak=$('#autoSpeak'), voiceAudio=$('#voiceAudio');
let recordingCapped=false;
let limitedLive=false, voiceAvailable=false, recorder=null, mediaStream=null, recorded=null, recordingTimer=null, recordingLanguage='unknown', speechBusy=false, replyLanguage='en-IN', audioUrl=null, cachedReply=null;
function voiceControls(){
 const active=!!recorder;
 recordVoice.disabled=!voiceAvailable||speechBusy||busy||!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder;
 transcribeVoice.disabled=!voiceAvailable||speechBusy||busy||active||!recorded;
 autoSpeak.disabled=!voiceAvailable;
 speakReply.disabled=!voiceAvailable||speechBusy||active||!run;
}
function voiceNote(msg){text(voiceStatus,msg)}
const reviewFields=[...document.querySelectorAll('[data-review]')];
const reviewStates=()=>Object.fromEntries(reviewFields.map(el=>[el.dataset.review,el.value]));
const resolvedReview=()=>reviewFields.every(el=>['verified','not_applicable'].includes(el.value));
const voiceReviewReady=()=>!voicePending||(resolvedReview()&&$('#voiceConfirmed').checked);
function refreshReview(){
 const count=reviewFields.filter(el=>['verified','not_applicable'].includes(el.value)).length;
 text($('#criticalProgress'),count+' of '+reviewFields.length+' categories reviewed. '+(count===reviewFields.length?'Confirm the goal below.':'Correct or review unresolved details before planning.'));
 $('#voiceConfirmed').disabled=!resolvedReview();
 if(!resolvedReview())$('#voiceConfirmed').checked=false;
}
function resetCriticalReview(){reviewFields.forEach(el=>{el.value=''});$('#voiceConfirmed').checked=false;refreshReview()}
reviewFields.forEach(el=>el.addEventListener('change',()=>{$('#voiceConfirmed').checked=false;refreshReview()}));
function clearVoiceReview(){voicePending=false;resetCriticalReview();show($('#voiceReview'),false);show($('#voiceTiming'),false);text($('#voiceWords'),'')}
const workshopUse=$('#workshopUse'), workshopFields=$('#workshopFields');
const workshopInputs=['#workshopDay','#workshopCount','#workshopMinutes','#workshopLang','#workshopFree','#workshopUnknown'];
function resetWorkshopConfirmation(){ $('#workshopConfirmed').checked=false; }
function clearWorkshop(){workshopUse.checked=false;show(workshopFields,false);resetWorkshopConfirmation();}
function workshopRecord(){
 if(!workshopUse.checked)return undefined;
 return {day:$('#workshopDay').value,headcount:$('#workshopCount').valueAsNumber,duration:$('#workshopMinutes').valueAsNumber,free_budget:$('#workshopFree').checked,unknown_venue:$('#workshopUnknown').checked,confirmed:$('#workshopConfirmed').checked,language:$('#workshopLang').value};
}
function workshopReady(){
 const v=workshopRecord();return !v||(v.confirmed&&v.free_budget&&v.unknown_venue&&v.day&&Number.isInteger(v.headcount)&&v.headcount>=1&&v.headcount<=500&&Number.isInteger(v.duration)&&v.duration>=15&&v.duration<=180);
}
function workshopMatchesPlan(){
 const a=workshopRecord(),b=run?.events?.[0]?.meta?.workshop_review;
 return (!a&&!b)||!!(a&&b&&workshopReady()&&Object.keys(a).every(k=>a[k]===b[k]));
}
workshopUse.addEventListener('change',()=>{formChanged=true;show(workshopFields,workshopUse.checked);resetWorkshopConfirmation()});
workshopInputs.forEach(s=>$(s).addEventListener('input',()=>{formChanged=true;resetWorkshopConfirmation()}));
$('#workshopConfirmed').addEventListener('change',()=>{formChanged=true});
function restoreWorkshop(v){
 if(!v)return;
 workshopUse.checked=true;show(workshopFields);
 $('#workshopDay').value=v.day;$('#workshopCount').value=v.headcount;$('#workshopMinutes').value=v.duration;$('#workshopLang').value=v.language;$('#workshopFree').checked=v.free_budget;$('#workshopUnknown').checked=v.unknown_venue;$('#workshopConfirmed').checked=v.confirmed;
}
function reviewMatchesPlan(){
 if(!workshopMatchesPlan())return false;
 if(!voicePending)return true;
 const planned=run?.events?.[0]?.meta?.critical_review;
 return voiceReviewReady()&&!!planned&&reviewFields.every(el=>planned[el.dataset.review]===el.value);
}

function updateVoiceNumbers(){
 const numbers=[...new Set($('#goal').value.match(/\p{Nd}+(?:[.,:/-]\p{Nd}+)*/gu)||[])].slice(0,20);
 text($('#voiceNumbers'),numbers.length?'Recognized numbers: '+numbers.join(' · ')+' — check for omissions.':'No digit values found. Check whether you spoke any amounts, dates or quantities.');
}
function displayVoiceReview(d){
 voicePending=true;resetCriticalReview();show($('#voiceReview'));updateVoiceNumbers();
 const probability=d.language_probability;
 const label=d.language?'Detected language: '+d.language+'. ':'Detected language unavailable. ';
 text($('#voiceReviewInfo'),label+(typeof probability==='number'?'Language detection score: '+Math.round(probability*100)+'% (not transcription accuracy). ':'')+'Review this transcript before planning.');
 const words=Array.isArray(d.words)?d.words:[];
 text($('#voiceWords'),words.map(w=>w.text+' ['+w.start.toFixed(2)+'–'+w.end.toFixed(2)+']').join(' · '));show($('#voiceTiming'),words.length>0);
}
function selectedReplyLanguage(){return voiceLang.value==='unknown'?replyLanguage:voiceLang.value}
function clearAudio(){voiceAudio.pause();voiceAudio.removeAttribute('src');if(audioUrl)URL.revokeObjectURL(audioUrl);audioUrl=null;show(voiceAudio,false)}
voiceLang.onchange=()=>{cachedReply=null;clearAudio();voiceControls()};
function stopStream(){if(mediaStream)mediaStream.getTracks().forEach(t=>t.stop());mediaStream=null;clearTimeout(recordingTimer)}
recordVoice.onclick=async()=>{
 if(!voiceAvailable||speechBusy||busy)return;
 if(recorder){if(recorder.state==='recording')recorder.stop();return}
 clearAudio();recorded=null;recordingCapped=false;recordingLanguage=voiceLang.value;voiceControls();recordVoice.disabled=true;
 try{
  mediaStream=await navigator.mediaDevices.getUserMedia({audio:true});
  const formats=['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/mp4','audio/webm'];
  const mime=formats.find(x=>MediaRecorder.isTypeSupported(x));
  if(!mime)throw new Error('Unsupported microphone recording format');
  recorder=new MediaRecorder(mediaStream,{mimeType:mime,audioBitsPerSecond:48000});
  const chunks=[];
  recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
  recorder.onerror=()=>{stopStream();recorder=null;recorded=null;text(recordVoice,'Record voice');voiceNote('Recording failed. You can type instead.');voiceControls()};
  recorder.onstop=()=>{
   const actualType=recorder?.mimeType||mime;
   stopStream();recorder=null;
   const blob=new Blob(chunks,{type:actualType});
   recorded=blob.size>0&&blob.size<=400000?blob:null;
   text(recordVoice,'Record voice');voiceNote(recorded?(recordingCapped?'Recording reached the time limit. The ending may be cut off; review carefully or record a shorter goal.':'Recording ready. Select Transcribe to send it to Sarvam (one call).'):'Recording empty or too large. Try a shorter clip.');voiceControls();
  };
  recorder.start();text(recordVoice,'Stop recording');voiceNote(limitedLive?'Recording… maximum 12 seconds.':'Recording… maximum 20 seconds.');voiceControls();
  recordingTimer=setTimeout(()=>{if(recorder?.state==='recording'){recordingCapped=true;recorder.stop()}},limitedLive?12000:20000);
 }catch(e){stopStream();recorder=null;text(recordVoice,'Record voice');voiceNote('Microphone unavailable. Allow microphone permission or type your goal.');voiceControls()}
};
function asBase64(buf){const bytes=new Uint8Array(buf);let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(raw)}
async function canonicalShortWav(blob){
 const Decoder=window.AudioContext||window.webkitAudioContext;
 const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
 if(!Decoder||!Offline)throw new Error('Short live audio is unsupported on this browser. Use text mode.');
 const ctx=new Decoder();let source;
 try{source=await ctx.decodeAudioData(await blob.arrayBuffer())}finally{await ctx.close()}
 const n=Math.max(1,Math.min(192000,Math.floor(source.duration*16000)));
 const offline=new Offline(1,n,16000), node=offline.createBufferSource();node.buffer=source;node.connect(offline.destination);node.start();
 const samples=(await offline.startRendering()).getChannelData(0), out=new ArrayBuffer(44+2*n), view=new DataView(out);
 const tag=(i,t)=>{for(let j=0;j<t.length;j++)view.setUint8(i+j,t.charCodeAt(j))};
 tag(0,'RIFF');view.setUint32(4,36+2*n,true);tag(8,'WAVE');tag(12,'fmt ');view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);view.setUint32(24,16000,true);view.setUint32(28,32000,true);view.setUint16(32,2,true);view.setUint16(34,16,true);tag(36,'data');view.setUint32(40,2*n,true);
 for(let i=0;i<n;i++){const x=Math.max(-1,Math.min(1,samples[i]));view.setInt16(44+2*i,x<0?x*32768:x*32767,true)}
 return new Blob([out],{type:'audio/wav'});
}
transcribeVoice.onclick=async()=>{
 if(!recorded||speechBusy||!voiceAvailable||busy)return;
 if($('#goal').value.trim()&&!window.confirm('Replace the current goal with the transcription? The existing goal will be overwritten only if transcription succeeds.'))return;
 const hints=$('#voiceTerms').value.split(',').map(x=>x.trim()).filter(Boolean);
 if(hints.length>12||hints.some(x=>x.length>64)){voiceNote('Use up to 12 vocabulary hints, each at most 64 characters.');return}
 const revision=goalRevision;
 speechBusy=true;voiceControls();voiceNote('Transcribing with Saaras…');
 try{
  const blob=limitedLive?await canonicalShortWav(recorded):recorded;
  const d=await post('/api/voice/transcribe',{audio:asBase64(await blob.arrayBuffer()),mime:blob.type,language:recordingLanguage,keyterms:hints,consent:true});
  replyLanguage=d.reply_language;recorded=null;
  if(revision!==goalRevision){voiceNote('Your goal changed during transcription. Choose whether to use the new transcript.');const accepted=window.confirm('Replace your edited goal with this transcript?\n\n'+d.transcript);if(!accepted)return}
  $('#goal').value=d.transcript;resetWorkshopConfirmation();goalRevision++;formChanged=true;displayVoiceReview(d);
  voiceNote(recordingCapped?'Transcript ready. Recording reached its limit; check the ending for missing details.':'Transcript ready. Review or edit it before exploring strategies.');
  $('#goal').focus();
 }catch(e){voiceNote(e.message+' You can still type or edit your goal.')}
 finally{speechBusy=false;voiceControls()}
};
async function speakCurrent(){
 if(!run||!voiceAvailable||speechBusy||recorder)return;
 const target=run,lang=selectedReplyLanguage(),key=target.id+'|'+target.head+'|'+lang;
 if(cachedReply===key&&audioUrl){voiceAudio.play().catch(()=>voiceNote('Tap the audio player to listen.'));return}
 speechBusy=true;voiceControls();voiceNote('Preparing spoken reply…');
 try{
  const d=await post('/api/voice/speak',{run:target.id,language:lang,consent:true});
  if(run?.id!==target.id||run?.head!==target.head||selectedReplyLanguage()!==lang){voiceNote('A newer result is displayed; old spoken reply discarded.');return}
  clearAudio();const raw=atob(d.audio);const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));audioUrl=URL.createObjectURL(new Blob([bytes],{type:'audio/mpeg'}));
  voiceAudio.src=audioUrl;show(voiceAudio);cachedReply=key;voiceNote('Spoken reply ready. You can replay it without another API call.');
  voiceAudio.play().catch(()=>voiceNote('Spoken reply ready. Tap play if your browser blocks autoplay.'));
 }catch(e){voiceNote(e.message+' The text result remains available.')}
 finally{speechBusy=false;voiceControls()}
}
speakReply.onclick=speakCurrent;
window.addEventListener('pagehide',()=>{if(recorder?.state==='recording')recorder.stop();stopStream();clearAudio()});
function voiceResultChanged(){cachedReply=null;clearAudio();voiceControls();if(autoSpeak.checked&&voiceAvailable)speakCurrent()}
voiceControls();
$('#plan').onclick=async()=>{
 if(busy||speechBusy||recorder)return;error('');if(!voiceReviewReady()){error('Confirm every critical-detail category and the voice goal before planning.');(reviewFields.find(el=>!['verified','not_applicable'].includes(el.value))||$('#voiceConfirmed')).focus();return}const goal=$('#goal').value.trim(); if(!goal){error('Describe your goal first.');return}if(!workshopReady()){error('Complete and confirm the reviewed workshop details first.');$('#workshopConfirmed').focus();return}
 const btn=$('#plan');formChanged=true;busy=true;voiceControls();btn.disabled=true;$('#execute').disabled=true;text(btn,'Exploring alternatives…');
 try{run=await post('/api/plan',{goal,mode:mode.value,intent_source:voicePending?'voice':'text',transcript_reviewed:voicePending&&voiceReviewReady(),critical_review:voicePending?reviewStates():undefined,workshop_review:workshopRecord()});selected=null;coachState=null;coachRun=null;coachStarted=false;coachBlocker='';show($('#actionCoach'),false);KaryaAction.save(sessionStorage,null);renderModeBadge();localStorage.setItem("karya-last-run",run.id);show($('#strategy'));show($('#approval'),false);show($('#outcome'),false);stage(2);renderOptions();navigate($('#strategy'));voiceResultChanged();}
 catch(e){error(e.message+(run?' Previous result remains displayed; no new plan was accepted.':''))}finally{busy=false;voiceControls();btn.disabled=false;$('#execute').disabled=false;text(btn,'Explore strategies →')}
};
function recommendation(){
 if(run.receipt)return null;
 const available=run.options.filter(o=>!run.attempted.includes(o.id));
 const latest=run.events.at(-1);
 return available.find(o=>latest?.kind==='replanned'&&o.id===latest.meta.recommended)||available[0]||null;
}
function renderOptions(){
 const root=$('#cards');root.replaceChildren();text($('#reviewWarning'),run.warning||'');show($('#reviewWarning'),!!run.warning);
 const recommended=recommendation();
 text($('#strategyReason'),run.receipt?'Run finished. Start a new plan for additional work.':recommended?(run.attempted.length?'The execution ledger recommends a remaining route. Review it as a separate deliverable; it may only partly address your goal.':'The recommended route has the highest ranked two-step utility, which weighs estimated benefit, time, risk and possible recovery. Review the actual deliverable before approving.'):'No routes remain. Start a new plan.');
 run.options.forEach((o,i)=>{
  const attempted=run.attempted.includes(o.id),verified=!!run.receipt&&run.events.some(e=>e.kind==='verified'&&e.meta.action===o.id);
  const current=recommended?.id===o.id;
  const card=node('button','option'+(current?' is-recommended':''));card.type='button';card.setAttribute('aria-pressed',selected===o.id?'true':'false');card.disabled=attempted||!!run.receipt;
  const label=verified?'VERIFIED ROUTE':attempted?'ATTEMPTED ROUTE':run.receipt?'RUN COMPLETE':current?(run.attempted.length?'RECOMMENDED RECOVERY':'RECOMMENDED ROUTE'):'ALTERNATE ROUTE';
  const route=node('div','route-label',String(i+1).padStart(2,'0')+' / '+label);card.append(route);const top=node('div','option-top');top.append(node('span','',o.title),node('span','score',o.lookahead_utility.toFixed(2)));card.append(top);
  const metrics=node('div','metrics');[['Estimated usefulness',Math.round(o.probability*100)+'%'],['Review/prep',o.minutes+' min'],['Risk score',Math.round(o.risk*100)+'/100']].forEach(([k,v])=>{const m=node('div');m.append(node('strong','',v),node('span','',k));metrics.append(m)});card.append(metrics);
  const bar=node('div','bar');const fill=node('span');fill.style.width=Math.round(o.probability*100)+'%';bar.append(fill);card.append(bar);
  const fallback=!card.disabled&&run.options.find(x=>x.id===o.fallback_id&&!run.attempted.includes(x.id));
  if(o.local_write_history&&(o.local_write_history.verified_writes+o.local_write_history.failed_writes)>0){const h=o.local_write_history;card.append(node('div','subline','Local file history: '+h.verified_writes+' verified writes / '+(h.verified_writes+h.failed_writes)+' attempts · Not a usefulness measurement'));}
  if(o.prism){card.append(node('div','subline','Prism goal fit '+Math.round(o.prism.goal_fit*100)+'% · Missing-context opinion '+Math.round(o.prism.needs_context*100)+'%'));}
  if(o.stress_scenarios){card.append(node('div','subline','Sensitivity: '+o.stress_wins+'/'+o.stress_scenarios+' top-ranked scenarios · Worst-case tested utility '+o.worst_stress_utility.toFixed(2)));}
  card.append(node('div','subline',(current?'Recommended · ':'')+(verified?'Verified · ':attempted?'Attempted · ':'')+'Immediate '+o.immediate_utility.toFixed(2)+(fallback?' · Fallback: '+fallback.title:'')));
  card.onclick=()=>choose(o);root.append(card);
 });
}
function choose(o){if(run?.receipt||run?.attempted.includes(o.id))return;if(busy||speechBusy||!reviewMatchesPlan()||$('#goal').value.trim()!==run?.goal){error('Review the current goal and explore strategies before approving a route.');return}selected=o.id;renderOptions();text($('#actionTitle'),o.title);text($('#caveat'),o.caveat+' This creates a local file only.'+(o.prism&&o.prism.needs_context>=.6?' Prism suggests important context may be missing. Review carefully.':''));text($('#preview'),o.content);show($('#failWrap'),run.mode==='demo');$('#fail').checked=false;show($('#approval'));stage(3);navigate($('#approval'))}
$('#execute').onclick=async()=>{
 if(busy||speechBusy||recorder||selected===null||!run)return;if(!reviewMatchesPlan()||$('#goal').value.trim()!==run.goal){error('The current goal changed. Review it and explore strategies again.');return}const b=$('#execute');busy=true;voiceControls();$('#plan').disabled=true;error('');b.disabled=true;text(b,'Executing…');
 try{run=await post('/api/execute',{run:run.id,action:selected,approve:true,fail_demo:$('#fail').checked});selected=null;show($('#approval'),false);renderOptions();renderTrace();stage(run.receipt?4:2);navigate($('#outcome'));voiceResultChanged()}
 catch(e){error(e.message);navigate($('#error'))}
 finally{busy=false;voiceControls();$('#plan').disabled=false;b.disabled=false;text(b,'Approve & create local artifact →')}
};
function eventDescription(e){const m=e.meta||{};const option=id=>run.options.find(x=>x.id===id)?.title||"Selected route";switch(e.kind){case "planned":return m.candidates+" candidate strategies · "+(m.critical_review?"Five critical categories reviewed · ":m.transcript_reviewed?"Voice transcript reviewed · ":"")+(m.workshop_review?"Reviewed workshop details · ":"")+(m.mode==="demo"?"local demo":m.mode==="prism"?(m.prism_reviewed?"Sarvam planning + Prism review":"Sarvam planning · Prism unavailable"):"Sarvam planning");case "approved": return option(m.action)+" · approval recorded";case "failed":return (m.simulated?"Simulated tool failure":"Tool failed")+" · no verified outcome";case "replanned":return "Alternative: "+option(m.recommended)+" · approval required";case "verified":return m.size+" bytes · artifact hash matched";default:return e.kind}}
// The coach is local-only. Never add its self-reports to the execution ledger.
let coachRun=null,coachState=null,coachStarted=false,coachBlocker='',coachStorage=true;
function coachSave(){
 coachStorage=KaryaAction.save(sessionStorage,coachState);
 if(!coachStorage)text($('#coachStatus'),'Tracking is in memory only because tab storage is unavailable.');
}
function coachRender(){
 const valid=!!run?.receipt&&run.valid_chain;
 show($('#actionCoach'),valid);
 if(!valid)return;
 if(coachRun!==run.id){
  coachRun=run.id;coachState=KaryaAction.read(sessionStorage,run.id);
  coachStarted=coachState?.startedAt!==null&&!!coachState;
  coachBlocker=coachState?.blocker||'';coachStorage=true;
 }
 const verified=run.events.find(e=>e.kind==='verified');
 const option=run.options.find(o=>o.id===verified?.meta.action);
 text($('#coachRoute'),'Approved route: '+(option?.title||'Verified local artifact'));
 text($('#coachStep'),KaryaAction.nextStep(option));
 const excerpt=KaryaAction.firstItem(option);show($('#coachExcerpt'),!!excerpt);text($('#coachExcerpt'),excerpt?'From your approved file: '+excerpt:'');
 text($('#coachStart'),coachStarted?'First step marked started':'I have started my first step');
 $('#coachStart').disabled=coachStarted;
 text($('#coachStatus'),coachStarted?'You marked your first action started. This is your report, not independent proof.':'Mark started only when you actually begin.');
 if(!coachStorage)text($('#coachStatus'),'Tab storage unavailable. Measurements are only in memory until reload.');
 $('#coachBlocker').value=coachBlocker;
 show($('#coachRecovery'),!!coachBlocker);
 text($('#coachRecovery'),KaryaAction.reasons[coachBlocker]||'');
 show($('#coachMetrics'),!!coachState);
 show($('#coachEnable'),!coachState&&!coachStarted);
 if(coachState){
  $('#coachOutcome').value=coachState.outcome||'';
  for(const o of $('#coachOutcome').options)if(['partial','complete'].includes(o.value))o.disabled=!coachStarted;
  const report=KaryaAction.report(coachState);
  text($('#coachElapsed'),report.time_to_start_seconds===null?'Not started':report.time_to_start_seconds+' s from opt-in');
  text($('#coachProgress'),({not_yet:'Not yet complete',partial:'Partly complete',complete:'Complete'})[report.goal_completion_self_report]||'Not reported');
  text($('#coachReport'),JSON.stringify(report,null,2));
 }else text($('#coachReport'),'');
}
function coachEvent(fn){
 if(!run?.receipt||!run.valid_chain||coachRun!==run.id||busy||speechBusy)return;
 try{fn();coachRender()}catch(e){text($('#coachStatus'),e.message)}
}
$('#coachEnable').onclick=()=>coachEvent(()=>{
 if(coachState||coachStarted)return;
 coachState=KaryaAction.initial(run,Date.now());
 if(coachState&&coachBlocker)coachState=KaryaAction.transition(coachState,'blocker',coachBlocker,Date.now());
 if(coachState)coachSave();
});
$('#coachStart').onclick=()=>coachEvent(()=>{
 if(coachStarted)return;
 if(coachState){coachState=KaryaAction.transition(coachState,'start',null,Date.now());coachSave()}
 coachStarted=true;
});
$('#coachBlocker').onchange=()=>coachEvent(()=>{
 coachBlocker=$('#coachBlocker').value;
 if(coachState){coachState=KaryaAction.transition(coachState,'blocker',coachBlocker||null,Date.now());coachSave()}
});
$('#coachOutcome').onchange=()=>coachEvent(()=>{
 if(!coachState)return;
 if(!$('#coachOutcome').value){coachRender();return}
 coachState=KaryaAction.transition(coachState,'outcome',$('#coachOutcome').value,Date.now());coachSave()
});
$('#coachClear').onclick=()=>coachEvent(()=>{
 coachState=null;coachSave();coachBlocker='';
 // Do not allow retrospective timing of an action already marked started.
});
function renderTrace(){
 show($('#outcome'));text($('#integrity'),run.valid_chain?'CHAIN VERIFIED':'CHECK FAILED');text($('#head'),run.head);$('#auditDownload').href='/api/audit/'+run.id;
 const receipt=$('#receipt');receipt.replaceChildren();
 if(run.receipt){const d=node('div','success');d.append(node('strong','','Verified local artifact'),node('p','',run.receipt.verification+' · '+run.receipt.bytes+' bytes'));const a=node('a','','Download artifact ↓');a.href=run.receipt.download;d.append(a,node('p','tiny','SHA-256: '+run.receipt.sha256));if(run.events.some(e=>e.kind==='failed'))d.append(node('p','muted','Recovery artifact only. The failed route produced no verified result; check whether this file meets the original goal.'));receipt.append(d)}
 else {const last=run.events.at(-1),rec=last.kind==='replanned'?run.options.find(o=>o.id===last.meta.recommended):null;receipt.append(node('p','warning',rec?'Action failed. Recommended recovery: '+rec.title+'. Review and approve a remaining route.':'No verified artifact produced.'))}
 coachRender();
 const trace=$('#trace');trace.replaceChildren();
 run.events.forEach(e=>{const li=node('li','event');li.append(node('b','',String(e.seq).padStart(2,'0')+' · '+e.kind.toUpperCase()),node('span','',eventDescription(e)));trace.append(li)});
}
function renderLiveQuota(s){const q=$('#limitedQuota');if(!q||!s.remaining)return;const r=s.remaining;text(q,`Remaining in this session: Saaras ${r.saaras} · 105B ${r['105b']} · Prism ${r.prism} · Bulbul ${r.bulbul}. Shared budget also applies.`)}
function refreshLiveQuota(){fetch('/api/status').then(r=>r.json()).then(renderLiveQuota).catch(()=>{})}
fetch('/api/status').then(r=>r.json()).then(s=>{renderLiveQuota(s);limitedLive=!!s.limited_live;voiceAvailable=!!s.voice_available;text($('#voiceBadge'),voiceAvailable?'OPTIONAL / LIVE':s.public_demo?'PUBLIC DEMO · OFF':'KEY REQUIRED');voiceControls();if(!s.live_available){mode.options[1].textContent=s.public_demo?'Sarvam 105B — disabled in public demo':'Sarvam 105B — key required';mode.options[1].disabled=true;mode.options[2].disabled=true;}}).catch(()=>error('Local service unavailable'));

const savedRun=localStorage.getItem("karya-last-run");if(savedRun){fetch("/api/run/"+encodeURIComponent(savedRun)).then(r=>r.ok?r.json():null).then(d=>{if(!d){if(!run&&!formChanged){KaryaAction.save(sessionStorage,null);localStorage.removeItem("karya-last-run")}return}if(formChanged||run)return;run=d;$("#goal").value=d.goal;mode.value=d.mode;const meta=d.events?.[0]?.meta;restoreWorkshop(meta?.workshop_review);if(meta?.intent_source==='voice'){displayVoiceReview({language:null});text($('#voiceReviewInfo'),'Restored reviewed voice goal. Original audio and word timings are not stored.');if(meta.critical_review){reviewFields.forEach(el=>{el.value=meta.critical_review[el.dataset.review]||''});refreshReview();$('#voiceConfirmed').checked=resolvedReview()}}renderModeBadge();show($("#strategy"));renderOptions();stage(d.receipt?4:2);if(d.events.length>1)renderTrace();voiceControls()}).catch(()=>{});}
