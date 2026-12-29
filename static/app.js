'use strict';
const $=s=>document.querySelector(s);
let run=null,selected=null,busy=false,formChanged=false,voicePending=false,goalRevision=0,guidePlanToken=null;
const mode=$('#mode'),err=$('#error');let defaultPlanMode=mode.value;
let view=0,expert=false,translitAvailable=false,scriptLang=null,scriptDirty=false,romanEdited=false,scriptView='native',nativeAvailable=true;document.body.dataset.view='0';document.body.dataset.input='text';setInputSource('text');
const panels=['#intent','#strategy','#approval','#outcome'];
function scrollStageTop(){$('main').scrollTo({top:0,behavior:'auto'});window.scrollTo({top:0,behavior:'auto'})}
function syncStageViewport(){const vv=window.visualViewport;if(vv&&Math.abs(vv.scale-1)<.01)document.documentElement.style.setProperty('--stage-viewport-height',Math.round(vv.height)+'px');else document.documentElement.style.removeProperty('--stage-viewport-height')}
window.visualViewport?.addEventListener('resize',syncStageViewport);syncStageViewport();
function setView(v,scroll=true){const changed=view!==v;view=v;document.body.dataset.view=String(v);if(changed){cancelManualRecording();window.KaryaGuide?.stage(v);}if(changed&&!expert&&v>0){const panel=$(panels[v-1]);panel?.classList.remove('page-enter');requestAnimationFrame(()=>panel?.classList.add('page-enter'))}show($('#flowNav'),true);if(scroll&&!expert){scrollStageTop();if(v>0)window.setTimeout(()=>$(panels[v-1])?.querySelector('h2')?.focus({preventScroll:true}),0)}}
function setInputSource(source){document.body.dataset.inputSource=source;$('#typeTask').setAttribute('aria-pressed',String(source==='text'));$('#voiceTask').setAttribute('aria-pressed',String(source==='voice'))}
function openDetail(id){const el=$(id);if(el)el.open=true}
function expertMode(v){expert=v;document.body.classList.toggle('expert',v);$('#expertView').checked=v;if(v){['.advancedSettings','#reviewDetails','#voiceAdvanced','#failureDetails'].forEach(openDetail);document.querySelectorAll('#strategy details').forEach(el=>el.open=true)}if(run&&$('#cards').children.length)renderOptions()}
$('#expertView').onchange=()=>expertMode($('#expertView').checked);
function editTask(){if(busy||speechBusy||recorder||resultNavigationBusy())return;resetContextAcknowledgement();show($('#intent'));setView(1);stage(1)}
function backOne(){if(busy||speechBusy||recorder||resultNavigationBusy())return;if(view===4&&run?.receipt){showSavedReview();return}if(view<=1){setView(0);stage(0);$('.hero-cta').focus({preventScroll:true});return}const prev=view===3?1:view-1;resetContextAcknowledgement();show($(panels[prev-1]));setView(prev);stage(prev)}
function resultNavigationBusy(){return resultTranslationPending}
$('#backToWelcome').onclick=backOne;$('#editTask').onclick=editTask;$('#backToTask').onclick=editTask;$('#backToOptions').onclick=()=>{if(resultNavigationBusy())return;resetContextAcknowledgement();show($('#strategy'));if(view!==3){setView(2);stage(2)}navigate($('#strategy'))};$('.hero-cta').onclick=e=>{e.preventDefault();editTask()};
$('#typeTask').onclick=()=>{if(recorder||speechBusy)return;cancelManualRecording();setInputSource('text');document.body.dataset.input='text';$('#goal').focus();navigate($('#goal'))};
$('#voiceTask').onclick=()=>{if(recorder||speechBusy||busy||resultNavigationBusy())return;if(saarasExhausted){show($('#voiceQuotaNotice'));return}setInputSource('voice');document.body.dataset.input='voice';navigate($('.voice-console'));if(!expert){$('#voiceLang').value='unknown';if(!$('#recordVoice').disabled)$('#recordVoice').click()}};
document.querySelectorAll('[data-voice-retry]').forEach(b=>b.onclick=()=>{if(recorder||speechBusy||busy||resultNavigationBusy())return;setInputSource('voice');document.body.dataset.input='voice';$('#voiceLang').value=b.dataset.voiceRetry;$('#wrongLanguage').open=false;navigate($('.voice-console'));if(!$('#recordVoice').disabled)$('#recordVoice').click()});
const exampleCards={"en":{"heading":"Examples: What to tell KARYA","cards":[["College project","My first-year BSc maths group must present a Ramanujan project tomorrow at 10 AM. Four students, six slides. Give us an outline, team roles and a final checklist.","Get slide structure, roles and a submission checklist."],["Job interview preparation","I have a junior web designer interview on Friday at 11 AM. I know HTML and CSS, but have not prepared a portfolio walkthrough. Make a 60-minute practice plan, ten relevant questions and a checklist of examples to prepare.","Get a timed practice plan and interview checklist."],["Travel preparation","Plan a one-day temple trip from Hyderabad to Yadadri for four people. Leave at 7 AM next Sunday, budget ₹2,000 each. Give an itinerary, budget and packing checklist; mark live fares and timings unverified.","Get a practical itinerary, budget template and checklist."],["Small business purchasing","I need to compare buying 12 office chairs by 29 December. My maximum budget is ₹18,000. Warranty, delivery and actual prices are unknown. Make a comparison table and a supplier-call checklist without inventing quotes.","Get a decision table and questions to ask suppliers."],["Research preparation","I have to outline a two-page report about rainwater harvesting by Monday at 4 PM. It is for a college science club. Prepare research questions, a clear report outline and a checklist for verifying facts against reliable sources.","Get a research outline, questions and verification checklist."]],"controls":["Example","See more examples","Previous example","Next example","Use this example"]},"te":{"heading":"Examples: KARYA ki em cheppali?","cards":[["College project","Maa first-year BSc maths group Ramanujan project repu udayam 10 ki present cheyali. Naluguru students, aaru slides. Outline, team roles, final checklist ivvandi.","Slides outline, roles, submission checklist."],["Job interview preparation","Na junior web designer interview Shukravaaram udayam 11 ki undi. HTML, CSS telusu kani portfolio walkthrough ready kaaledu. 60 minutes practice plan, padi relevant questions, examples checklist ivvandi.","Timed practice plan, interview checklist."],["Travel preparation","Hyderabad nunchi Yadadri ki naluguri kosam one-day temple trip plan cheyandi. Vache Aadivaaram udayam 7 ki bayalderali; okkokariki budget ₹2,000. Itinerary, budget, packing checklist ivvandi; live fares, timings confirm kaaledani rayandi.","Travel plan, budget template, packing checklist."],["Small business purchasing","December 29 lopu 12 office chairs konadaniki compare cheyali. Maximum budget ₹18,000. Warranty, delivery, actual prices teliyavu. Rates oohinchakunda comparison table, supplier-call checklist ivvandi.","Decision table, suppliers ni adagalsina questions."],["Research preparation","Soomavaaram saayantram 4 lopu college science club kosam rainwater harvesting meeda two-page report outline kavali. Research questions, report structure, reliable sources tho facts verify chese checklist ivvandi.","Research outline, questions, verification checklist."]],"controls":["Example","Inka examples choodandi","Mundati example","Taruvati example","Ee example vaadandi"]},"teNative":{"heading":"ఉదాహరణలు: కార్యకు ఏం చెప్పాలి?","cards":[["కాలేజీ ప్రాజెక్ట్","మా మొదటి సంవత్సరం BSc గణిత బృందం రామానుజన్ ప్రాజెక్ట్ రేపు ఉదయం 10కి ప్రదర్శించాలి. నలుగురు విద్యార్థులు, ఆరు స్లైడ్లు. రూపురేఖలు, సభ్యుల బాధ్యతలు, చివరి చెక్‌లిస్ట్ ఇవ్వండి.","స్లైడ్ల రూపురేఖలు, బాధ్యతలు, సమర్పణ చెక్‌లిస్ట్."],["ఉద్యోగ ఇంటర్వ్యూ తయారీ","నా జూనియర్ వెబ్ డిజైనర్ ఇంటర్వ్యూ శుక్రవారం ఉదయం 11కి ఉంది. HTML, CSS తెలుసు కానీ పోర్ట్‌ఫోలియో వివరణకు సిద్ధం కాలేదు. 60 నిమిషాల సాధన ప్రణాళిక, పది సంబంధిత ప్రశ్నలు, ఉదాహరణల చెక్‌లిస్ట్ ఇవ్వండి.","సాధన ప్రణాళిక, ఇంటర్వ్యూ చెక్‌లిస్ట్."],["ప్రయాణ తయారీ","హైదరాబాద్ నుంచి యాదాద్రికి నలుగురి కోసం ఒకరోజు దేవాలయ యాత్ర ప్రణాళిక చేయండి. వచ్చే ఆదివారం ఉదయం 7కి బయల్దేరాలి, ఒక్కొక్కరికి ₹2,000 బడ్జెట్. ప్రయాణ ప్రణాళిక, బడ్జెట్, ప్యాకింగ్ చెక్‌లిస్ట్ ఇవ్వండి; తాజా ధరలు, వేళలు నిర్ధారణ కాలేదని పేర్కొనండి.","ప్రయాణ ప్రణాళిక, బడ్జెట్ నమూనా, చెక్‌లిస్ట్."],["చిన్న వ్యాపార కొనుగోలు","డిసెంబర్ 29లోపు 12 ఆఫీస్ కుర్చీలు కొనడానికి పోల్చాలి. గరిష్ఠ బడ్జెట్ ₹18,000. వారంటీ, డెలివరీ, ధరలు తెలియవు. ఊహించకుండా పోలిక పట్టిక, సరఫరాదారులను అడగాల్సిన ప్రశ్నల జాబితా ఇవ్వండి.","నిర్ణయ పట్టిక, సరఫరాదారుల ప్రశ్నలు."],["పరిశోధన తయారీ","సోమవారం సాయంత్రం 4లోపు కాలేజీ సైన్స్ క్లబ్ కోసం వర్షపు నీటి సంరక్షణపై రెండు పేజీల నివేదిక రూపురేఖలు కావాలి. పరిశోధన ప్రశ్నలు, నివేదిక నిర్మాణం, నమ్మదగిన మూలాలతో వాస్తవాల నిర్ధారణ చెక్‌లిస్ట్ ఇవ్వండి.","పరిశోధన రూపురేఖలు, ప్రశ్నలు, నిర్ధారణ చెక్‌లిస్ట్."]],"controls":["ఉదాహరణ","ఇంకా ఉదాహరణలు చూడండి","మునుపటి ఉదాహరణ","తదుపరి ఉదాహరణ","ఈ ఉదాహరణను వాడండి"]},"hi":{"heading":"Examples: KARYA ko kya batayein?","cards":[["College project","Hamare first-year BSc maths group ko Ramanujan project kal subah 10 baje present karna hai. Chaar students, chhe slides. Outline, team roles aur final checklist dein.","Slide outline, team roles aur submission checklist."],["Job interview ki taiyari","Mera junior web designer interview Shukravaar subah 11 baje hai. HTML aur CSS aata hai, lekin portfolio walkthrough taiyar nahi hai. 60 minute ka practice plan, das relevant questions aur examples ki checklist dein.","Practice plan aur interview checklist."],["Yatra ki taiyari","Hyderabad se Yadadri tak chaar logon ki ek din ki mandir yatra plan karein. Agle Ravivaar subah 7 baje niklein, har vyakti ka budget ₹2,000. Itinerary, budget aur packing checklist dein; live kiraya aur samay unverified rakhein.","Yatra plan, budget template aur packing checklist."],["Chhote business ki khareed","29 December tak 12 office chairs khareedne ke options compare karne hain. Budget ₹18,000 hai. Warranty, delivery aur asli daam pata nahi. Bina daam banaye comparison table aur supplier-call checklist dein.","Decision table aur suppliers ke sawal."],["Research ki taiyari","Somvaar shaam 4 baje tak college science club ke liye rainwater harvesting par do panne ki report ka outline chahiye. Research questions, report structure aur reliable sources se facts verify karne ki checklist dein.","Research outline, sawal aur verification checklist."]],"controls":["Udaharan","Aur examples dekhein","Pichhla udaharan","Agla udaharan","Yeh example use karein"]},"hiNative":{"heading":"उदाहरण: कार्य को क्या बताएं?","cards":[["कॉलेज प्रोजेक्ट","हमारे प्रथम वर्ष BSc गणित समूह को रामानुजन प्रोजेक्ट कल सुबह 10 बजे प्रस्तुत करना है। चार छात्र, छह स्लाइड। रूपरेखा, टीम की जिम्मेदारियाँ और अंतिम चेकलिस्ट दें।","स्लाइड की रूपरेखा, जिम्मेदारियाँ और जमा करने की चेकलिस्ट।"],["नौकरी के इंटरव्यू की तैयारी","मेरा जूनियर वेब डिजाइनर इंटरव्यू शुक्रवार सुबह 11 बजे है। HTML और CSS आता है, लेकिन पोर्टफोलियो की प्रस्तुति तैयार नहीं है। 60 मिनट का अभ्यास प्लान, दस संबंधित सवाल और उदाहरणों की चेकलिस्ट दें।","अभ्यास प्लान और इंटरव्यू चेकलिस्ट।"],["यात्रा की तैयारी","हैदराबाद से यादाद्री तक चार लोगों की एक दिन की मंदिर यात्रा की योजना बनाएं। अगले रविवार सुबह 7 बजे निकलें; प्रति व्यक्ति ₹2,000 बजट। यात्रा क्रम, बजट और पैकिंग चेकलिस्ट दें; मौजूदा किराया और समय अपुष्ट रखें।","यात्रा योजना, बजट का प्रारूप और चेकलिस्ट।"],["छोटे व्यवसाय की खरीद","29 दिसंबर तक 12 ऑफिस कुर्सियां खरीदने के विकल्पों की तुलना करनी है। बजट ₹18,000 है। वारंटी, डिलीवरी और असली कीमत पता नहीं है। बिना कीमत गढ़े तुलना तालिका और सप्लायर से पूछने की चेकलिस्ट दें।","निर्णय तालिका और सप्लायर के सवाल।"],["शोध की तैयारी","सोमवार शाम 4 बजे तक कॉलेज विज्ञान क्लब के लिए वर्षा जल संचयन पर दो पन्नों की रिपोर्ट की रूपरेखा चाहिए। शोध प्रश्न, रिपोर्ट संरचना और विश्वसनीय स्रोतों से तथ्यों की पुष्टि करने की चेकलिस्ट दें।","शोध रूपरेखा, सवाल और सत्यापन चेकलिस्ट।"]],"controls":["उदाहरण","और उदाहरण देखें","पिछला उदाहरण","अगला उदाहरण","यह उदाहरण इस्तेमाल करें"]}};
function currentExamples(){const lang=$('#introLang').value,key=lang!=='en'&&$('#introScript').value==='native'?lang+'Native':lang;return exampleCards[key]||exampleCards.en}
let exampleIndex=0,swipeStart=null,ignoreExampleClickUntil=0;
function exampleTask(){return currentExamples().cards[exampleIndex][1]}
function renderExamples(){const data=currentExamples(),c=data.cards[exampleIndex],labels=data.controls,b=$('#exampleCard');text($('#exampleHeading'),data.heading);text($('#exampleCounter'),labels[0]+' '+(exampleIndex+1)+' / '+data.cards.length);text($('#exampleMore'),labels[1]+' →');$('#examplePrev').setAttribute('aria-label',labels[2]);$('#exampleNext').setAttribute('aria-label',labels[3]);text(b.querySelector('strong'),c[0]);text(b.querySelector('span'),c[1]);text(b.querySelector('small'),c[2]);text($('#exampleUse'),labels[4]+' →');b.dataset.example='sample-'+exampleIndex;Array.from($('#exampleDots').children).forEach((d,i)=>{d.setAttribute('aria-pressed',String(i===exampleIndex));d.setAttribute('aria-label',labels[0]+' '+(i+1))})}
function moveExample(delta){const n=currentExamples().cards.length;exampleIndex=(exampleIndex+delta+n)%n;renderExamples();const b=$('#exampleCard');b.classList.remove('sample-enter-left','sample-enter-right');requestAnimationFrame(()=>b.classList.add(delta>0?'sample-enter-right':'sample-enter-left'))}
$('#examplePrev').onclick=()=>moveExample(-1);$('#exampleNext').onclick=$('#exampleMore').onclick=()=>moveExample(1);
Array.from($('#exampleDots').children).forEach((d,i)=>d.onclick=()=>{exampleIndex=i;renderExamples()});
$('#exampleCard').addEventListener('touchstart',e=>{const t=e.changedTouches[0];swipeStart=[t.clientX,t.clientY]},{passive:true});
$('#exampleCard').addEventListener('touchend',e=>{if(!swipeStart)return;const t=e.changedTouches[0],dx=t.clientX-swipeStart[0],dy=t.clientY-swipeStart[1];swipeStart=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.4){ignoreExampleClickUntil=Date.now()+400;moveExample(dx<0?1:-1)}},{passive:true});
document.querySelectorAll('[data-example]').forEach(b=>b.onclick=()=>{if(Date.now()<ignoreExampleClickUntil||busy||speechBusy||recorder)return;editTask();clearWorkshop();clearVoiceReview();$('#goal').value=exampleTask(b.dataset.example);refreshCharacterCounts();goalRevision++;formChanged=true;setInputSource('text');document.body.dataset.input='text';$('#goal').focus()});
$('#newTask').onclick=()=>{if(busy||speechBusy||resultNavigationBusy())return;resultTranslationCache={key:null,variants:new Map()};run=null;selected=null;$('#goal').value='';$('#researchQuery').value='';$('#researchConsent').checked=false;clearWorkshop();clearVoiceReview();clearAudio();localStorage.removeItem('karya-last-run');mode.value=defaultPlanMode;$('#outputLang').value='auto';mode.dispatchEvent(new Event('change'));setInputSource('text');document.body.dataset.input='text';renderModeBadge();panels.slice(1).forEach(x=>show($(x),false));editTask();};
if(new URLSearchParams(location.search).get('advanced')==='1')expertMode(true);
function text(n,v){n.textContent=v}
function refreshCharacterCounts(){refreshTypedReview();for(const [input,count] of [['#goal','#goalCount'],['#romanGoal','#romanCount']]){const el=$(input),out=$(count);if(el&&out)text(out,`${el.value.length} / ${el.maxLength}`)}renderSmartContext()}
function show(n,v=true){n.hidden=!v}
function refreshTypedReview(){show($('#typedReview'),!voicePending);if(!voicePending)$('#plan').disabled=busy||!$('#typedConfirmed').checked}
function resetTypedReview(){ $('#typedConfirmed').checked=false;refreshTypedReview()}
$('#typedConfirmed').onchange=refreshTypedReview;
function renderSmartContext(){const panel=$('#smartContext'),list=$('#smartContextQuestions');if(!panel||!list||!window.KaryaContext)return;const source=scriptView==='roman'?$('#romanGoal').value:$('#goal').value;const suggestions=KaryaContext.questions(source);const key=suggestions.map(q=>q.id).join(',');if(panel.dataset.questions===key)return;panel.dataset.questions=key;list.replaceChildren(...suggestions.map(q=>{const li=document.createElement('li');li.textContent=q.text;return li}));show(panel,suggestions.length>0)}
const reducedMotion=()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const navigate=n=>{if(!expert&&['intent','strategy','outcome'].includes(n?.id)){scrollStageTop();return}n.scrollIntoView({behavior:reducedMotion()?'auto':'smooth',block:'start'})};
function stage(n){setView(n,false);document.querySelectorAll('[data-step]').forEach(el=>{const i=Number(el.dataset.step),active=n===3?2:n;if(i===active)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');if(i<active)el.setAttribute('data-done','');else el.removeAttribute('data-done')})}
function error(msg){const target=expert?err:view===2?$('#chooseError'):view===3?$('#reviewError'):err;for(const el of [err,$('#chooseError'),$('#reviewError')]){text(el,el===target?msg:'');show(el,el===target&&!!msg)}if(!msg)show($('#fallbackDemo'),false);return target}
// Only allowlisted, user-facing result translation reasons are shown. Never
// display arbitrary provider text or diagnostics in the result view.
function resultTranslationError(body,status){
 const msg=typeof body?.error==='string'?body.error:'',category=body?.diagnostics?.category,providerStatus=body?.diagnostics?.http_status;
 const unchanged=' Your previous draft remains unchanged.';
 if(status===401)return 'Your session expired. Reload KARYA to continue.'+unchanged;
 if(status===429||[402,429].includes(providerStatus)||/budget reached|daily api call cap reached|insufficient credits|insufficient_quota|rate limit reached|rate_limit/i.test(msg+' '+(body?.diagnostics?.provider_code||'')))return 'Live translation quota reached.'+unchanged;
 if(status===403||[401,403].includes(providerStatus)||category==='missing_key')return 'Live translation is currently unavailable.'+unchanged;
 if(status===400&&msg.startsWith('The saved document is too long for a bounded translation'))return 'This saved document is too long for one bounded live translation.'+unchanged;
 if(category==='translation_validation'){
  const reasons=[
   ['Translation changed a number, link, currency or document structure','a number, link, currency or document layout changed'],
   ['Translation changed an unresolved fill-in field','an unresolved detail changed'],
   ['Translation did not preserve explicit uncertainty','an unconfirmed detail was not preserved'],
   ['Translation changed the deadline or appointment relation','a deadline or appointment date changed'],
   ['Translation echoed the source','the response repeated the original language'],
   ['Translation did not use the requested writing script','the requested language or script was not returned'],
   ['Translation empty or oversized','the translated text was empty or too long'],
   ['Translation contained unsupported characters','unsupported characters were returned'],
   ['Unexpected translation response','the translation response was incomplete'],
  ];
  const found=reasons.find(([prefix])=>msg.startsWith(prefix));
  return 'Translation unavailable or unverified: '+(found?found[1]:'the translated details did not pass verification')+'.'+unchanged;
 }
 if(category==='transport_error'||[502,503].includes(providerStatus))return 'Live translation is temporarily unavailable.'+unchanged;
 if(['invalid_schema','invalid_envelope','oversized_response'].includes(category))return 'Translation unavailable or unverified: Sarvam returned an incomplete or unreadable result.'+unchanged;
 return 'Translation unavailable or unverified.'+unchanged;
}
// Guided planning failures use fixed, localized messages only. Provider
// diagnostics classify the failure without revealing document text or IDs.
function plannerError(body,status){
 const d=body?.diagnostics||{},category=d.category,upstream=d.http_status;
 const msg=typeof body?.error==='string'?body.error:'';
 if(status===401)return 'Your session expired. Reload KARYA and try again.';
 if([402,429].includes(status)||[402,429].includes(upstream)||/budget reached|daily api call cap reached|insufficient credits|insufficient_quota|rate limit reached|rate_limit/i.test(msg+' '+(d.provider_code||'')))return 'The live AI limit has been reached. Your task is unchanged. You can try a free sample draft.';
 if(category==='token_cap'||d.finish_reason==='length')return 'Live AI reached its response limit before finishing the drafts. Your task is unchanged. Shorten the request before trying again.';
 if(category==='format_contract'){
  if(Array.isArray(d.presentation_issues)&&d.presentation_issues.some(row=>Array.isArray(row?.issues)&&row.issues.includes('first_action_language')))return 'A presentation first action was in a different language. Your task is unchanged; no incomplete result was saved. You can specify your preferred language before another attempt.';
  if(Array.isArray(d.presentation_issues)&&d.presentation_issues.length)return 'A presentation draft did not meet the requested details. Your task is unchanged; no incomplete result was saved.';
  return 'A draft did not meet the requested format or include all required parts. Your task is unchanged; no incomplete result was saved.';
 }
 if(['deadline_contract','feasibility_contract'].includes(category))return 'A draft did not preserve a deadline or unconfirmed detail. Your task is unchanged; no incomplete result was saved.';
 if(category==='invalid_drafts')return 'Live AI returned placeholder or duplicate drafts. Your task is unchanged; no incomplete result was saved.';
 if(['invalid_schema','invalid_envelope','oversized_response','invalid_content','invalid_json','unexpected_finish','refusal_or_tool_call','filtered'].includes(category))return 'I could not prepare a reliable result. Your task is still here; try a shorter request.';
 if(category==='transport_error'||[502,503,504].includes(upstream))return 'Live AI is temporarily unavailable or did not respond in time. Your task is unchanged. Try again later.';
 if(status===403||[401,403].includes(upstream)||category==='missing_key')return 'Live AI is currently unavailable. Your task is unchanged. You can try a free sample draft.';
 if(status>=500||category)return 'KARYA could not complete this step. Your task is unchanged. Try again later.';
 // Local input-validation responses (400) are not provider diagnostics.
 return null;
}
async function post(path,data){
 const res=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 let body;
 try{body=await res.json()}catch(e){throw new Error("The service returned an unexpected response. Check your connection and try again; live attempts may count.")}
 if(limitedLive)refreshLiveQuota();
 if(!res.ok){
  if(path==='/api/result/translate'){const e=new Error(resultTranslationError(body,res.status));e.resultTranslationSafe=true;throw e;}
  const d=body.diagnostics||{},details=[];
  if(path==='/api/guide/ask'&&d.category==='guide_contract'){const e=new Error('Guide reply refused by validation.');e.guideContract=true;throw e;}
  if(!expert){const planned=path==='/api/plan'?plannerError(body,res.status):null;if(planned)throw new Error(planned);const msg=String(body.error||'');let plain=msg;if(d.category==='invalid_schema'||d.category==='invalid_envelope'||d.category==='oversized_response')plain='I could not prepare a reliable result. Your task is still here; try a shorter request.';else if(/budget reached|two attempts|insufficient_quota|rate_limit/i.test(msg+' '+(d.provider_code||'')))plain='The live AI limit has been reached. You can still try a free sample draft.';else if(res.status===401)plain='Your session expired. Reload KARYA and try again.';else if(res.status===502||res.status>=500)plain='KARYA could not complete this step. Your task is unchanged. Try again later.';throw new Error(plain||'Something went wrong. Please try again.') }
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
$('#sample').onclick=()=>{clearWorkshop();clearVoiceReview();goalRevision++;$('#goal').value='I have postponed writing a proposal for my college project. I need a concise first draft that identifies the problem, who benefits, and the next action. My project is an app for students to organize study sessions.';refreshCharacterCounts();$('#goal').focus()};
// The badge identifies the displayed result, not the next selected engine.
function renderModeBadge(){
 const label=!run?'NO RESULT':run.mode==='demo'?'LOCAL DEMO':run.mode==='prism'?(run.critique?'105B + PRISM':'105B · NO PRISM'):'SARVAM 105B';
 const badge=$('#modeBadge');text(badge,label);badge.setAttribute('aria-label','Displayed result: '+label);
}
mode.onchange=()=>{formChanged=true};
$('#goal').oninput=()=>{resetContextAcknowledgement();resetTypedReview();refreshCharacterCounts();error('');text($('#clarifyHint'),'');resetWorkshopConfirmation();formChanged=true;goalRevision++;if(voicePending){resetCriticalReview();updateVoiceNumbers();if(scriptLang){scriptDirty=!!$('#romanGoal').value;romanEdited=false;refreshScriptView();text($('#syncNote'),scriptDirty?'Text edited. Update the other writing style before confirming.':'')}}};
function syncOutputChoices(){const el=$('#outputLang');document.querySelectorAll('[data-output-lang]').forEach(b=>{b.setAttribute('aria-pressed',String(b.dataset.outputLang===el.value));b.disabled=el.disabled})}
$('#outputLang').onchange=()=>{formChanged=true;syncOutputChoices()};document.querySelectorAll('[data-output-lang]').forEach(b=>b.onclick=()=>{if($('#outputLang').disabled)return;$('#outputLang').value=b.dataset.outputLang;$('#outputLang').dispatchEvent(new Event('change'))});new MutationObserver(syncOutputChoices).observe($('#outputLang'),{attributes:true,attributeFilter:['disabled']});mode.addEventListener('change',()=>{if(mode.value==='demo'){$('#outputLang').value='auto';$('#outputLang').disabled=true}else $('#outputLang').disabled=false;syncOutputChoices()});syncOutputChoices();
$('#sampleTe').onclick=()=>{clearWorkshop();clearVoiceReview();goalRevision++;formChanged=true;$('#goal').value="Create a 45-minute free workshop agenda for my college coding club on Saturday for 15 beginners. The venue is not confirmed.";refreshCharacterCounts();$('#goal').focus()};
$('#sample').addEventListener('click',()=>{formChanged=true});
renderModeBadge();
const voiceLang=$('#voiceLang'), voiceStatus=$('#voiceStatus'), recordVoice=$('#recordVoice'), transcribeVoice=$('#transcribeVoice'), speakReply=$('#speakReply'), autoSpeak=$('#autoSpeak'), voiceAudio=$('#voiceAudio');
let recordingCapped=false,recordTicker=null,recordStarted=0,sendOnStop=false,manualEpoch=0,manualStarting=false;
let limitedLive=false, saarasExhausted=false, bulbulExhausted=false, guideAiRemaining=null, resultSpeechLanguage=null, voiceAvailable=false, recorder=null, mediaStream=null, recorded=null, recordingTimer=null, recordingLanguage='unknown', speechBusy=false, replyLanguage='en-IN', audioUrl=null, cachedReply=null;
function voiceControls(){
 const active=!!recorder||manualStarting;
 recordVoice.disabled=manualStarting||!voiceAvailable||speechBusy||busy||!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder;
 transcribeVoice.disabled=!voiceAvailable||speechBusy||busy||active||!recorded; text(transcribeVoice,expert?'Transcribe':'Show text');
 autoSpeak.disabled=!voiceAvailable;$('#voiceTask').disabled=!voiceAvailable||(!expert&&(active||speechBusy||busy));$('#typeTask').disabled=!expert&&(active||speechBusy||busy);
 speakReply.disabled=!voiceAvailable||speechBusy||active||!run;
 const canResult=!!run?.receipt&&run.valid_chain&&run.mode!=='demo'&&voiceAvailable;show($('#resultSpeech'),canResult);const speechKey=run?run.id+'|'+run.head+'|'+(resultSpeechLanguage||selectedReplyLanguage()):'';$('#resultSpeak').disabled=!canResult||speechBusy||busy||active||(bulbulExhausted&&!(cachedReply===speechKey&&audioUrl));window.KaryaGuide?.refresh();
}
function voiceNote(msg){text(voiceStatus,msg)}
const reviewFields=[...document.querySelectorAll('[data-review]')];
const reviewStates=()=>Object.fromEntries(reviewFields.map(el=>[el.dataset.review,el.value]));
const resolvedReview=()=>reviewFields.every(el=>['verified','not_applicable'].includes(el.value));
const voiceReviewReady=()=>!voicePending||(!scriptDirty&&resolvedReview()&&$('#voiceConfirmed').checked);
$('#quickReview').onclick=()=>{if(speechBusy||busy)return;if(scriptDirty){text($('#syncNote'),romanEdited?'Use your edited English letters or update the other writing style before confirming.':'Sync the edited transcript first.');return}reviewFields.forEach(el=>{el.value='verified'});refreshReview();$('#voiceConfirmed').checked=true;refreshReview();if(expert)$('#voiceConfirmed').focus();text($('#criticalProgress'),'You confirmed all five relevant detail categories.');navigate($('#plan'))};
function refreshReview(){
 const count=reviewFields.filter(el=>['verified','not_applicable'].includes(el.value)).length;
 text($('#criticalProgress'),count+' of '+reviewFields.length+' categories reviewed. '+(count===reviewFields.length?'Confirm the goal below.':'Correct or review unresolved details before planning.'));
 $('#voiceConfirmed').disabled=!resolvedReview()||scriptDirty;
 if(!resolvedReview())$('#voiceConfirmed').checked=false;
 text($('#quickReview'),$('#voiceConfirmed').checked?'Confirmed ✓':'Confirm task');
}
function resetCriticalReview(){reviewFields.forEach(el=>{el.value=''});$('#voiceConfirmed').checked=false;refreshReview()}
reviewFields.forEach(el=>el.addEventListener('change',()=>{$('#voiceConfirmed').checked=false;refreshReview()}));
function clearVoiceReview(){show($('#saarasProof'),false);$('#originalHeardTranscript')?.remove();voicePending=false;resetTypedReview();scriptLang=null;scriptDirty=false;romanEdited=false;show($('#romanBox'),false);$('#romanGoal').value='';scriptView='native';nativeAvailable=true;refreshScriptView();resetCriticalReview();show($('#voiceReview'),false);show($('#voiceTiming'),false);text($('#voiceWords'),'')}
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
 if(!voicePending&&!$('#typedConfirmed').checked)return false;
 const rt=run?.events?.[0]?.meta?.research_topic;const rq=$("#researchQuery").value.trim();if(rq!==(rt?.query||"")||(rt&&(!$("#researchConsent").checked||$("#researchKind").value!==rt.kind)))return false;
 if(!workshopMatchesPlan()||($('#outputLang').value!==(run?.events?.[0]?.meta?.output_language||'auto')))return false;
 if(!voicePending)return true;
 const planned=run?.events?.[0]?.meta?.critical_review;
 return voiceReviewReady()&&!!planned&&reviewFields.every(el=>planned[el.dataset.review]===el.value);
}

function updateVoiceNumbers(){
 const numbers=[...new Set($('#goal').value.match(/\p{Nd}+(?:[.,:/-]\p{Nd}+)*/gu)||[])].slice(0,20);
 text($('#voiceNumbers'),numbers.length?'Recognized numbers: '+numbers.join(' · ')+' — check for omissions.':'No digit values found. Check whether you spoke any amounts, dates or quantities.');
}
// Narrow script-only substitutions for common Telugu loanwords. Never
// guess an unheard word, expand an acronym, or translate an unknown name.
function teluguNativeLoanwords(value){
 const words=Object.freeze({college:'కాలేజీ',December:'డిసెంబర్',december:'డిసెంబర్',presentation:'ప్రెజెంటేషన్',student:'స్టూడెంట్',students:'స్టూడెంట్స్',slide:'స్లైడ్',slides:'స్లైడ్స్',budget:'బడ్జెట్',outline:'అవుట్‌లైన్',online:'ఆన్‌లైన్',team:'టీమ్',role:'రోల్',roles:'రోల్స్',final:'ఫైనల్',checklist:'చెక్‌లిస్ట్'});
 const pattern=/(?:https?:\/\/|www\.)[^\s]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\x60[^\x60]*\x60|(?<![A-Za-z0-9_./\\])(?<![A-Za-z0-9_]-)(?:college|December|december|presentation|students?|slides?|budget|outline|online|team|roles?|final|checklist)(?![A-Za-z0-9_/\\]|\.[A-Za-z0-9_]|-[A-Za-z0-9_])/g;
 // Restrict to actual native Telugu code-mix. Entirely Roman speech still
 // uses the existing explicit script conversion/review flow.
 if(!/[\u0C00-\u0C7F]/.test(value))return value;
 const converted=value.replace(pattern,word=>Object.hasOwn(words,word)?words[word]:word);
 return converted.length<=2000?converted:value;
}
function retainOriginalHeard(raw,displayed){
 if(raw===displayed)return;
 const details=document.createElement('details');details.id='originalHeardTranscript';details.className='task-help';
 const label=document.createElement('summary');text(label,'Original speech transcript (unchanged)');
 const note=document.createElement('p');note.className='tiny';text(note,'Common English words were shown in Telugu letters. Check the meaning before confirming.');
 const original=document.createElement('p');original.className='tiny';original.style.whiteSpace='pre-wrap';original.dataset.originalSpeech='true';text(original,raw);
 details.append(label,note,original);$('#reviewDetails').append(details);
}
function displayVoiceReview(d){
 voicePending=true;show($('#saarasProof'),!d.restored);refreshTypedReview();$('#plan').disabled=busy;resetCriticalReview();show($('#voiceReview'));updateVoiceNumbers();
 const probability=d.language_probability;
 const simpleNames={'en-IN':'English','te-IN':'Telugu','hi-IN':'Hindi'};
 const label=simpleNames[d.language]?'Detected language: '+simpleNames[d.language]+'.':d.language?'Detected language: '+d.language+'.':'Detected language unavailable.';
 text($('#voiceReviewInfo'),label);
 text($('#voiceDetectionScore'),typeof probability==='number'?'Language detection score: '+Math.round(probability*100)+'% (not transcription accuracy).':'');show($('#voiceDetectionScore'),typeof probability==='number');
 const warning=d.restored?'':recordingCapped?'Text ready. Recording reached its limit; check the ending.':!simpleNames[d.language]?'Check the detected language in Review details, or record again.':'';
 text($('#voiceReviewWarning'),warning);show($('#voiceReviewWarning'),!!warning);$('#wrongLanguage').open=false;if(!expert)$('#reviewDetails').open=false;
 const words=Array.isArray(d.words)?d.words:[];
 text($('#voiceWords'),words.map(w=>w.text+' ['+w.start.toFixed(2)+'–'+w.end.toFixed(2)+']').join(' · '));show($('#voiceTiming'),words.length>0);
}
function selectedReplyLanguage(){return voiceLang.value==='unknown'?replyLanguage:voiceLang.value}
function clearAudio(){voiceAudio.pause();voiceAudio.removeAttribute('src');if(audioUrl)URL.revokeObjectURL(audioUrl);audioUrl=null;show(voiceAudio,false)}
voiceLang.onchange=()=>{cachedReply=null;clearAudio();voiceControls()};
function stopStream(){clearInterval(recordTicker);recordTicker=null;show($('#recordIndicator'),false);recordVoice.classList.remove('recording');if(mediaStream)mediaStream.getTracks().forEach(t=>t.stop());mediaStream=null;clearTimeout(recordingTimer)}
function cancelManualRecording(){
 if(!manualStarting&&!recorder)return;
 manualEpoch++;manualStarting=false;sendOnStop=false;
 const old=recorder;recorder=null;try{if(old?.state==='recording')old.stop()}catch(_){}stopStream();
 text(recordVoice,expert?'Record voice':'Record');voiceControls();
}
recordVoice.onclick=async()=>{
 if(manualStarting||!voiceAvailable||speechBusy||busy||resultNavigationBusy()||window.KaryaGuide?.busy()||document.visibilityState==='hidden')return;if(saarasExhausted&&!recorder){show($('#voiceQuotaNotice'));return}
 if(recorder){if(recorder.state==='recording'){sendOnStop=!expert;recorder.stop()}return}
 clearAudio();recorded=null;recordingCapped=false;sendOnStop=false;recordingLanguage=voiceLang.value;const generation=++manualEpoch;manualStarting=true;voiceControls();
 try{
  const acquired=await navigator.mediaDevices.getUserMedia({audio:true});
  if(generation!==manualEpoch||document.visibilityState==='hidden'||busy||speechBusy){acquired.getTracks().forEach(t=>t.stop());if(generation===manualEpoch)cancelManualRecording();return}
  manualStarting=false;mediaStream=acquired;
  const formats=['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/mp4','audio/webm'];
  const mime=formats.find(x=>MediaRecorder.isTypeSupported(x));
  if(!mime)throw new Error('Unsupported microphone recording format');
  recorder=new MediaRecorder(mediaStream,{mimeType:mime,audioBitsPerSecond:48000});
  const chunks=[],current=recorder;
  recorder.ondataavailable=e=>{if(generation===manualEpoch&&recorder===current&&e.data.size)chunks.push(e.data)};
  recorder.onerror=()=>{if(generation!==manualEpoch||recorder!==current){acquired.getTracks().forEach(t=>t.stop());return}stopStream();recorder=null;recorded=null;text(recordVoice,expert?'Record voice':'Record');voiceNote('Recording failed. You can type instead.');voiceControls()};
  recorder.onstop=()=>{
   if(generation!==manualEpoch||recorder!==current){acquired.getTracks().forEach(t=>t.stop());return}
   const actualType=current.mimeType||mime;
   stopStream();recorder=null;
   const blob=new Blob(chunks,{type:actualType});
   recorded=blob.size>0&&blob.size<=400000?blob:null;
   text(recordVoice,expert?'Record voice':'Record');voiceNote(recorded?(recordingCapped?'Recording reached the time limit. The ending may be cut off; review carefully or record a shorter goal.':'Recording ready. Tap Show text.'):'Recording empty or too large. Try a shorter clip.');voiceControls();if(sendOnStop&&recorded){sendOnStop=false;transcribeVoice.click()}
  };
  recorder.start();recordStarted=Date.now();recordVoice.classList.add('recording');show($('#recordIndicator'));const tick=()=>{const n=Math.floor((Date.now()-recordStarted)/1000);text($('#recordElapsed'),Math.floor(n/60)+':'+String(n%60).padStart(2,'0'));};tick();recordTicker=setInterval(tick,250);text(recordVoice,expert?'Stop recording':'Stop');voiceNote(limitedLive?'Recording… maximum 30 seconds.':'Recording… maximum 20 seconds.');voiceControls();
  recordingTimer=setTimeout(()=>{if(recorder?.state==='recording'){recordingCapped=true;recorder.stop()}},limitedLive?30000:20000);
 }catch(e){if(generation!==manualEpoch)return;manualStarting=false;stopStream();recorder=null;text(recordVoice,expert?'Record voice':'Record');voiceNote('Microphone unavailable. Allow microphone permission or type your goal.');voiceControls()}
};
function asBase64(buf){const bytes=new Uint8Array(buf);let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(raw)}
async function canonicalShortWav(blob){
 const Decoder=window.AudioContext||window.webkitAudioContext;
 const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
 if(!Decoder||!Offline)throw new Error('Short live audio is unsupported on this browser. Use text mode.');
 const ctx=new Decoder();let source;
 try{source=await ctx.decodeAudioData(await blob.arrayBuffer())}finally{await ctx.close()}
 const n=Math.max(1,Math.min(480000,Math.floor(source.duration*16000)));
 const offline=new Offline(1,n,16000), node=offline.createBufferSource();node.buffer=source;node.connect(offline.destination);node.start();
 const samples=(await offline.startRendering()).getChannelData(0), out=new ArrayBuffer(44+2*n), view=new DataView(out);
 const tag=(i,t)=>{for(let j=0;j<t.length;j++)view.setUint8(i+j,t.charCodeAt(j))};
 tag(0,'RIFF');view.setUint32(4,36+2*n,true);tag(8,'WAVE');tag(12,'fmt ');view.setUint32(16,16,true);view.setUint16(20,1,true);view.setUint16(22,1,true);view.setUint32(24,16000,true);view.setUint32(28,32000,true);view.setUint16(32,2,true);view.setUint16(34,16,true);tag(36,'data');view.setUint32(40,2*n,true);
 for(let i=0;i<n;i++){const x=Math.max(-1,Math.min(1,samples[i]));view.setInt16(44+2*i,x<0?x*32768:x*32767,true)}
 return new Blob([out],{type:'audio/wav'});
}
transcribeVoice.onclick=async()=>{
 if(!recorded||speechBusy||!voiceAvailable||busy||resultNavigationBusy()||window.KaryaGuide?.busy())return;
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
  acceptVoiceTranscript(d,recordingLanguage);
 }catch(e){voiceNote(e.message+' You can still type or edit your goal.')}
 finally{speechBusy=false;voiceControls();refreshScriptView()}
};
function acceptVoiceTranscript(d,fallbackLanguage='unknown'){
 clearVoiceReview();const heardLang=d.language||fallbackLanguage,raw=d.transcript,displayed=heardLang==='te-IN'?teluguNativeLoanwords(raw):raw;
  $('#goal').value=displayed;resetWorkshopConfirmation();goalRevision++;formChanged=true;displayVoiceReview(d);retainOriginalHeard(raw,displayed);
  voiceNote(recordingCapped?'Text ready. Recording reached its limit; check the ending.':'Text ready. Check or edit what you said.');
  document.body.dataset.input='text';$('#goal').focus();navigate($('#goalEditor'));
  if(['te-IN','hi-IN'].includes(heardLang)&&(translitAvailable||(heardLang==='te-IN'&&/[\u0C00-\u0C7F]/.test(raw)))){scriptLang=heardLang;const sourcePattern=scriptLang==='te-IN'?/[\u0C00-\u0C7F]/:/[\u0900-\u097F]/;nativeAvailable=sourcePattern.test(raw);scriptView=nativeAvailable?'native':'roman';if(!nativeAvailable)$('#romanGoal').value=raw;else if(displayed!==raw){const roman=romanizeNative(raw,scriptLang);if(roman.length<=1000)$('#romanGoal').value=roman}show($('#romanBox'));refreshScriptView();text($('#syncNote'),nativeAvailable?'':'The speech service returned English letters. Check the words or switch to the original script.');}
}
async function speakCurrent(result=false,guide=false){
 if(!run||!voiceAvailable||speechBusy||recorder||resultNavigationBusy()||window.KaryaGuide?.busy())return;
 const guideVersion=guide?window.KaryaGuide?.token():null;
 const target=run,lang=result?(resultSpeechLanguage||selectedReplyLanguage()):guide?({en:'en-IN',te:'te-IN',hi:'hi-IN'}[introLang.value]||'en-IN'):selectedReplyLanguage(),key=target.id+'|'+target.head+'|'+lang;
 const outputStatus=result?$('#resultSpeechStatus'):guide?$('#guideStatus'):voiceStatus;const replyNote=msg=>text(outputStatus,msg);const slot=result?$('#resultAudioSlot'):guide?$('#guideSpeechAudioSlot'):$('#voiceAdvanced');if(voiceAudio.parentNode!==slot)slot.append(voiceAudio);
 if(cachedReply===key&&audioUrl){show(voiceAudio);replyNote('Spoken reply ready. You can replay it without another API call.');voiceAudio.play().catch(()=>replyNote('Tap the audio player to listen.'));return}
 speechBusy=true;voiceControls();replyNote('Preparing spoken reply…');
 try{
  const d=await post('/api/voice/speak',{run:target.id,language:lang,consent:true});
  if((guide&&window.KaryaGuide?.token()!==guideVersion)||run?.id!==target.id||run?.head!==target.head||(result?(resultSpeechLanguage||selectedReplyLanguage()):guide?({en:'en-IN',te:'te-IN',hi:'hi-IN'}[introLang.value]||'en-IN'):selectedReplyLanguage())!==lang){replyNote('A newer result is displayed; old spoken reply discarded.');return}
  clearAudio();const raw=atob(d.audio);const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));audioUrl=URL.createObjectURL(new Blob([bytes],{type:'audio/mpeg'}));
  voiceAudio.src=audioUrl;show(voiceAudio);cachedReply=key;replyNote('Spoken reply ready. You can replay it without another API call.');
  voiceAudio.play().catch(()=>{if(!guide||window.KaryaGuide?.token()===guideVersion)replyNote('Spoken reply ready. Tap play if your browser blocks autoplay.')});
 }catch(e){if(!guide||window.KaryaGuide?.token()===guideVersion)replyNote(e.message+' The text result remains available.')}
 finally{speechBusy=false;voiceControls()}
}
speakReply.onclick=()=>speakCurrent(false);
$('#resultSpeak').onclick=()=>speakCurrent(true,!!window.KaryaGuide?.isOn());
window.addEventListener('pagehide',()=>{cancelManualRecording();stopStream();clearAudio()});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')cancelManualRecording()});
function voiceResultChanged(){cachedReply=null;clearAudio();text($('#resultSpeechStatus'),'');voiceControls();if(autoSpeak.checked&&voiceAvailable)speakCurrent()}
voiceControls();
$('#plan').onclick=async()=>{
 const guideToken=guidePlanToken;guidePlanToken=null;
 if(busy||speechBusy||recorder||resultNavigationBusy()||window.KaryaGuide?.busy())return;error('');if(!voicePending&&!$('#typedConfirmed').checked){error('Review and confirm your typed task before continuing.');return}if(!voiceReviewReady()){error('Confirm every critical-detail category and the voice goal before planning.');(reviewFields.find(el=>!['verified','not_applicable'].includes(el.value))||$('#voiceConfirmed')).focus();return}const goal=$('#goal').value.trim(); if(!goal){error('Describe your goal first.');return}if($('#researchQuery').value.trim()&&!$('#researchConsent').checked){$('#researchDetails').open=true;error('Confirm the public topic lookup before continuing.');$('#researchConsent').focus();return}if(!workshopReady()){error('Complete and confirm the reviewed workshop details first.');$('#workshopConfirmed').focus();return}
 if(/(?:under (?:the )?water.*help|cannot breathe|can.t breathe|drowning|medical emergency)/i.test(goal)){text($('#clarifyHint'),'KARYA is for digital drafts and planning, not emergency assistance. If someone is in danger, contact local emergency services now. To try KARYA, describe a digital task.');return}if(/^(?:నాకు\s+)?(?:ఒక\s+|నా\s+)?(?:ప్రాజెక్టు|ప్రాజెక్ట్|అసైన్‌మెంట్|ప్లాన్|ఈమెయిల్|ప్రెజెంటేషన్)\s*(?:చెయ్యి|చేయి|తయారు చేయి|సిద్ధం చెయ్యి|సిద్ధం చేయండి)?[.!?]*$/u.test(goal)){text($('#clarifyHint'),'ఏ విషయం గురించి? మీకు చివరికి ఏమి కావాలో ఇంకొంచెం వివరించండి.');$('#goal').focus();return}if(/^(?:मुझे\s+)?(?:एक\s+|मेरा\s+)?(?:प्रोजेक्ट|परियोजना|असाइनमेंट|योजना|रिपोर्ट|ईमेल|प्रेजेंटेशन)(?:\s+(?:बनाओ|बनाएं|तैयार करो|तैयार करें|चाहिए))?[.!?]*$/u.test(goal)){text($('#clarifyHint'),'किस विषय पर काम करना है? परिणाम में क्या चाहिए, थोड़ा और बताएं।');$('#goal').focus();return}if(goal.length<16||/^(?:please\s+)?(?:help me\s+)?(?:prepare|make|create|plan|do)\s+(?:a\s+|my\s+|the\s+)?(?:project|assignment|plan|report|email|presentation)(?:\s+(?:today|tomorrow|please|for me))?[.!?]*$/i.test(goal)){text($('#clarifyHint'),'One quick question: what is the topic or recipient, and what should the finished draft contain? Add that here and continue.');$('#goal').focus();return}text($('#clarifyHint'),'');if(!expert&&run&&run.goal===goal&&run.mode===mode.value&&reviewMatchesPlan()&&(run.events?.[0]?.meta?.intent_source||'text')===(voicePending?'voice':'text')){show($('#strategy'));renderOptions();stage(2);navigate($('#strategy'));return}const btn=$('#plan');formChanged=true;busy=true;voiceControls();btn.disabled=true;$('#execute').disabled=true;text(btn,'Exploring alternatives…');
 try{const planned=await post('/api/plan',{goal,mode:mode.value,intent_source:voicePending?'voice':'text',transcript_reviewed:voicePending&&voiceReviewReady(),critical_review:voicePending?reviewStates():undefined,workshop_review:workshopRecord(),output_language:$('#outputLang').value,research_query:$('#researchQuery').value.trim()||undefined,research_kind:$('#researchKind').value,research_consent:$('#researchConsent').checked});if(guideToken!==null&&window.KaryaGuide?.token()!==guideToken){text($('#clarifyHint'),'The guide was turned off. The planning response was not shown; your task is unchanged.');return}run=planned;selected=null;coachState=null;coachRun=null;coachStarted=false;coachBlocker='';show($('#actionCoach'),false);KaryaAction.save(sessionStorage,null);renderModeBadge();localStorage.setItem("karya-last-run",run.id);show($('#strategy'));show($('#approval'),false);show($('#outcome'),false);stage(2);renderOptions();navigate($('#strategy'));voiceResultChanged();}
 catch(e){error(e.message+(run?' Previous result remains displayed; no new plan was accepted.':''));if(limitedLive&&!expert&&mode.value!=='demo')show($('#fallbackDemo'))}finally{busy=false;voiceControls();btn.disabled=false;refreshTypedReview();$('#execute').disabled=false;text(btn,'Continue — create my result →')}
};
$('#fallbackDemo').onclick=()=>{if(busy||speechBusy||recorder)return;mode.value='demo';mode.dispatchEvent(new Event('change'));$('#researchQuery').value='';$('#researchConsent').checked=false;error('');$('#plan').click()};
function recommendation(){
 if(run.receipt)return null;
 const available=run.options.filter(o=>!run.attempted.includes(o.id));
 const latest=run.events.at(-1);
 return available.find(o=>latest?.kind==='replanned'&&o.id===latest.meta.recommended)||available[0]||null;
}
const presentationDate='(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\\s+\\d{1,2}(?:,?\\s+\\d{4})?';
function guidedRouteTitle(title){
 const suffix=String(title).match(new RegExp('^(?:College\\s+)?(Presentation\\s+(?:Plan|Draft))\\s*[-–—]\\s*('+presentationDate+')$','i'));
 if(suffix)return suffix[1]+' – '+suffix[2];
 const prefix=String(title).match(new RegExp('^('+presentationDate+')\\s+(?:College\\s+)?(Presentation\\s+(?:Plan|Draft))$','i'));
 if(prefix)return prefix[2]+' – '+prefix[1];
 const plain=String(title).match(/^College\s+(Presentation\s+(?:Plan|Draft))$/i);
 return plain?plain[1]:title;
}
function presentationPair(titles,i){
 if(titles.length!==2)return false;
 const a=titles[i].match(/^Presentation\s+(Plan|Draft)(?:\s+–\s+(.+))?$/i),b=titles[1-i].match(/^Presentation\s+(Plan|Draft)(?:\s+–\s+(.+))?$/i);
 return !!(a&&b&&a[1].toLowerCase()!==b[1].toLowerCase()&&(a[2]||'').toLowerCase()===(b[2]||'').toLowerCase());
}
function previewLineText(line){
 const source=line.trim(),approach=/^#{1,6}\s+approach\s*:/i.test(source)||/^\*{0,2}approach\s*:/i.test(source);
 if(!source||/^#{1,6}\s/.test(source)&&!approach||/^\|/.test(source)||/^\x60{3}/.test(source)||/^[-:_|\s]+$/.test(source))return null;
 const plain=source.replace(/^#{1,6}\s+/,'').replace(/^[-*+]\s+(?:\[[ xX]\]\s+)?/,'').replace(/^\d+[.)]\s+/,'').replace(/\*\*|__|\x60/g,'').trim();
 if(!plain||/^(?:context|goal|task|audience)\s*:/i.test(plain))return null;
 const excerpt=plain.length>180?plain.slice(0,177)+'…':plain;
 const genericTime=/^(?:\d{1,2}(?::\d{2})?\s*(?:AM|PM)|\d{1,2}:\d{2})(?:\s|[:–—-]|$)/i.test(plain)||/^(?:deadline|due(?: date)?|date|time|start time)\s*[:–—-]/i.test(plain);
 return {text:excerpt,key:excerpt.normalize('NFKC').toLowerCase().replace(/\s+/g,' ').trim(),priority:approach?0:1,genericTime};
}
const normalizedDraft=s=>String(s).normalize('NFKC').replace(/\s+/g,' ').trim();
function distinguishingPreview(options,i,guided=!expert){
 const same=options.some((o,j)=>j!==i&&normalizedDraft(o.content)===normalizedDraft(options[i].content));
 if(same)return {text:'Same draft text; compare route titles and review the full draft.',ui:true};
 const titles=options.map(o=>guidedRouteTitle(o.title));
 if(guided&&presentationPair(titles,i))return {text:'',ui:false};
 const all=options.map(o=>o.content.split('\n').map(previewLineText).filter(r=>r&&(!guided||!r.genericTime)));
 const other=new Set(all.flatMap((rows,j)=>j===i?[]:rows.map(r=>r.key)));
 const unique=all[i].filter(r=>!other.has(r.key)).sort((a,b)=>a.priority-b.priority)[0];
 if(unique)return {text:unique.text,ui:false};
 const matchingTitle=titles.some((title,j)=>j!==i&&normalizedDraft(title).toLowerCase()===normalizedDraft(titles[i]).toLowerCase());
 return !guided||matchingTitle?{text:'Draft details overlap; compare route titles and full previews.',ui:true}:{text:'',ui:false};
}
function renderOptions(){show($('#viewSaved'),!!run.receipt);show($('#planningProof'),run.mode!=='demo');show($('#prismProof'),run.mode!=='demo'&&!!run.critique&&run.options.some(o=>o.prism));
 const rs=run.research_sources||[];show($('#researchSources'),!!rs.length);$('#sourceList').replaceChildren();for(const item of rs){const li=node('li');const a=node('a','',item.title);a.href=item.url;a.target='_blank';a.rel='noopener noreferrer';li.append(a,node('p','tiny',item.source));$('#sourceList').append(li)}
 const root=$('#cards');root.replaceChildren();text($('#reviewWarning'),run.warning||'');show($('#reviewWarning'),!!run.warning);
 const recommended=recommendation();
 text($('#strategyReason'),run.receipt?'Your result is saved.':recommended?(run.attempted.length?'The first attempt did not finish. Check whether this other version meets your goal.':(run.mode==='demo'&&limitedLive?'Sample draft (not AI-generated).':'') ):'No drafts remain. Start another task.');
 run.options.forEach((o,i)=>{
  const attempted=run.attempted.includes(o.id),verified=!!run.receipt&&run.events.some(e=>e.kind==='verified'&&e.meta.action===o.id);
  const current=recommended?.id===o.id;
  const card=node('button','option'+(current?' is-recommended':''));card.type='button';card.dataset.routeId=o.id;card.dataset.originalTitle=o.title;card.setAttribute('aria-pressed',selected===o.id||verified?'true':'false');card.disabled=attempted||!!run.receipt;
  const label=expert?(verified?'VERIFIED ROUTE':attempted?'ATTEMPTED ROUTE':run.receipt?'RUN COMPLETE':current?(run.attempted.length?'RECOMMENDED RECOVERY':'RECOMMENDED ROUTE'):'ALTERNATE ROUTE'):(verified?'SAVED DRAFT':attempted?'TRIED DRAFT':run.receipt?'TASK COMPLETE':current?'RECOMMENDED DRAFT':'ANOTHER VERSION');
  const route=node('div','route-label',String(i+1).padStart(2,'0')+' / '+label);card.append(route);const top=node('div','option-top');top.append(node('span','',expert?o.title:guidedRouteTitle(o.title)),node('span','score',o.lookahead_utility.toFixed(2)));card.append(top);const teaser=distinguishingPreview(run.options,i);if(teaser.text)card.append(node('p','option-intro'+(teaser.ui?' preview-note':''),teaser.text));
  const metrics=node('div','metrics');[['Estimated usefulness',Math.round(o.probability*100)+'%'],['Review/prep',o.minutes+' min'],['Risk score',Math.round(o.risk*100)+'/100']].forEach(([k,v])=>{const m=node('div');m.append(node('strong','',v),node('span','',k));metrics.append(m)});card.append(metrics);
  const bar=node('div','bar');const fill=node('span');fill.style.width=Math.round(o.probability*100)+'%';bar.append(fill);card.append(bar);
  const fallback=!card.disabled&&run.options.find(x=>x.id===o.fallback_id&&!run.attempted.includes(x.id));
  if(o.local_write_history&&(o.local_write_history.verified_writes+o.local_write_history.failed_writes)>0){const h=o.local_write_history;card.append(node('div','subline','Local file history: '+h.verified_writes+' verified writes / '+(h.verified_writes+h.failed_writes)+' attempts · Not a usefulness measurement'));}
  if(run.mode!=='demo'&&run.critique&&o.prism){card.append(node('div','subline model-opinion','Prism goal fit '+Math.round(o.prism.goal_fit*100)+'% · Missing-context opinion '+Math.round(o.prism.needs_context*100)+'%'));}
  if(o.stress_scenarios){card.append(node('div','subline','Sensitivity: '+o.stress_wins+'/'+o.stress_scenarios+' top-ranked scenarios · Worst-case tested utility '+o.worst_stress_utility.toFixed(2)));}
  card.append(node('div','subline',(current?'Recommended · ':'')+(verified?'Verified · ':attempted?'Attempted · ':'')+'Immediate '+o.immediate_utility.toFixed(2)+(fallback?' · Fallback: '+fallback.title:'')));
  card.onclick=()=>choose(o);root.append(card);
 });
}
function showSavedReview(){if(!run?.receipt||resultNavigationBusy())return;const v=run.events.find(e=>e.kind==='verified');const o=run.options.find(o=>o.id===v?.meta.action);if(!o)return;renderReview(o,true)}
$('#viewSaved').onclick=showSavedReview;
function choose(o){if(run?.receipt||run?.attempted.includes(o.id))return;if(busy||speechBusy||!reviewMatchesPlan()||$('#goal').value.trim()!==run?.goal){error('Review the current goal and explore strategies before approving a route.');return}selected=o.id;error('');renderOptions();renderReview(o,false)}
function needsContext(o){return !!(o?.prism&&o.prism.needs_context>=.6)}
function resetContextAcknowledgement(){$('#contextAcknowledged').checked=false;refreshContextApproval()}
function refreshContextApproval(){const required=!$('#contextAcknowledgement').hidden&&!run?.receipt;$('#execute').disabled=busy||(required&&!$('#contextAcknowledged').checked)}
$('#contextAcknowledged').onchange=refreshContextApproval;
function renderReview(o,saved){text($('#execute'),saved?'View saved result':'Approve & save result →');text($('#actionTitle'),o.title);const caveat=node('span','provider-caveat',o.caveat);caveat.id='caveatModel';$('#caveat').replaceChildren(caveat,document.createTextNode(' This creates a local file only.'));if(needsContext(o))$('#caveat').append(document.createTextNode(' Prism suggests important context may be missing. Review carefully.'));show($('#contextAcknowledgement'),!saved&&needsContext(o));resetContextAcknowledgement();renderDocument($('#preview'),o.content);show($('#failWrap'),!saved&&run.mode==='demo');$('#fail').checked=false;show($('#strategy'));show($('#approval'));stage(3);navigate($('#approval'));if(!expert)$('#reviewHeading').focus({preventScroll:true})}
$('#execute').onclick=async()=>{
 if(busy||speechBusy||recorder||!run||resultNavigationBusy()||window.KaryaGuide?.busy())return;if(run.receipt){show($('#outcome'));stage(4);navigate($('#outcome'));return}if(selected===null)return;if(!reviewMatchesPlan()||$('#goal').value.trim()!==run.goal){error('The current goal changed. Review it and explore strategies again.');return}const option=run.options.find(o=>o.id===selected);if(needsContext(option)&&!$('#contextAcknowledged').checked){error('Important details may be missing. Acknowledge saving an incomplete draft or edit the task.');return}const b=$('#execute');busy=true;voiceControls();$('#plan').disabled=true;error('');b.disabled=true;text(b,'Executing…');
 try{run=await post('/api/execute',{run:run.id,action:selected,approve:true,...(needsContext(option)?{context_acknowledged:$('#contextAcknowledged').checked}:{}),fail_demo:$('#fail').checked});selected=null;show($('#approval'),false);renderOptions();renderTrace();stage(run.receipt?4:2);if(!run.receipt){text($('#strategyReason'),'The first attempt did not finish. Review another version.');navigate($('#strategy'))}else navigate($('#outcome'));voiceResultChanged()}
 catch(e){navigate(error(e.message))}
 finally{busy=false;voiceControls();$('#plan').disabled=false;refreshTypedReview();refreshContextApproval();text(b,'Approve & save result →')}
};
// Render a deliberately small Markdown subset using only DOM text nodes.
 // Never inject provider HTML or mutate the approved source artifact.
function renderDocument(root,content){
 root.replaceChildren();let list=null,listKind=null;
 const inline=(el,t)=>{const re=/\*\*([^*\n]+)\*\*|https:\/\/(?:doi\.org|en\.wikipedia\.org)\/[^\s*<>]+/g;let at=0;
  for(const m of t.matchAll(re)){el.append(document.createTextNode(t.slice(at,m.index)));
   if(m[1]!==undefined){el.append(node('strong','',m[1]))}
   else{const a=node('a','',m[0]);a.href=m[0];a.target='_blank';a.rel='noopener noreferrer';el.append(a)}at=m.index+m[0].length}
  el.append(document.createTextNode(t.slice(at)));return el};
 const make=(tag,t)=>inline(node(tag),t);
 const cells=line=>{let t=line.trim();if(!t.includes('|'))return null;if(t.startsWith('|'))t=t.slice(1);if(t.endsWith('|')&&!t.endsWith('\\|'))t=t.slice(0,-1);
  const split=[];let value='';for(let i=0;i<t.length;i++){const c=t[i];if(c==='\\'&&t[i+1]==='|'){value+='|';i++}else if(c==='|'){split.push(value.trim());value=''}else value+=c}split.push(value.trim());return split.length>=2?split:null};
 const lines=String(content).split('\n');for(let i=0;i<lines.length;i++){const t=lines[i].trim();
  if(!t){list=null;listKind=null;continue}
  const header=cells(t),divider=i+1<lines.length?cells(lines[i+1]):null;
  if(header&&divider&&header.length===divider.length&&divider.every(x=>/^:?-{3,}:?$/.test(x))){
   const rows=[];let j=i+2;while(j<lines.length){const row=cells(lines[j]);if(!row||row.length!==header.length)break;rows.push(row);j++}
   if(rows.length){list=null;listKind=null;const wrap=node('div','document-table-wrap'),table=node('table','document-table'),head=node('thead'),body=node('tbody'),tr=node('tr');
    header.forEach(x=>{const th=make('th',x);th.scope='col';tr.append(th)});head.append(tr);table.append(head);
    rows.forEach(r=>{const tr=node('tr');r.forEach(x=>tr.append(make('td',x)));body.append(tr)});table.append(body);wrap.append(table);root.append(wrap);i=j-1;continue}
  }
  if(/^#{1,6}\s/.test(t)){list=null;listKind=null;root.append(make('h3',t.replace(/^#{1,6}\s+/,'')));continue}
  const item=t.match(/^([-*]|(\d+)[.)])\s+(.+)$/);
  if(item){const kind=item[2]?'ol':'ul';if(!list||kind!==listKind){list=node(kind);listKind=kind;if(kind==='ol')list.start=Number(item[2]);root.append(list)}
   const li=make('li',item[3]);if(kind==='ol')li.value=Number(item[2]);list.append(li);continue}
  list=null;listKind=null;root.append(make('p',t));
 }
}
function eventDescription(e){const m=e.meta||{};const option=id=>run.options.find(x=>x.id===id)?.title||"Selected route";switch(e.kind){case "planned":return m.candidates+" candidate strategies · "+(m.critical_review?"Five critical categories reviewed · ":m.transcript_reviewed?"Voice transcript reviewed · ":"")+(m.workshop_review?"Reviewed workshop details · ":"")+(m.mode==="demo"?"local demo":m.mode==="prism"?(m.prism_reviewed?"Sarvam planning + Prism review":"Sarvam planning · Prism unavailable"):"Sarvam planning");case "approved": return option(m.action)+" · approval recorded";case "failed":return (m.simulated?"Simulated tool failure":"Tool failed")+" · no verified outcome";case "replanned":return "Alternative: "+option(m.recommended)+" · approval required";case "verified":return m.size+" bytes · artifact hash matched";default:return e.kind}}
// The coach is local-only. Never add its self-reports to the execution ledger.
let coachRun=null,coachState=null,coachStarted=false,coachBlocker='',coachStorage=true,coachDisplayedTranslation=null;
function coachLabelKind(content){const explicit=/^(?:first action|start now|first step|modati adugu|modati charyaa?|pehla kadam|pahla kadam|మొదటి అడుగు|మొదటి చర్య|पहला कदम|पहली कार्रवाई)\s*[:：–—-]/iu,fallback=/^(?:next step|tadupari adugu|taruvati adugu|agla kadam|తదుపరి అడుగు|अगला कदम)\s*[:：–—-]/iu;const lines=String(content||'').split(/\r?\n/).map(v=>v.trim().replace(/^#{1,6}\s+|^[-*]\s+/g,'').replace(/\*\*/g,''));const a=lines.filter(v=>explicit.test(v)),b=lines.filter(v=>fallback.test(v));return a.length===1?'first':a.length===0&&b.length===1?'next':null}
function coachTranslatedItem(option,variant){if(!option||!variant||!KaryaAction.firstItem(option))return '';const from=coachLabelKind(option.content),to=coachLabelKind(variant.content);return from&&from===to?KaryaAction.firstItem({...option,content:variant.content}):''}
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
 const originalExcerpt=KaryaAction.firstItem(option),translatedExcerpt=coachTranslatedItem(option,coachDisplayedTranslation?.reviewed?coachDisplayedTranslation.variant:null),excerpt=translatedExcerpt||originalExcerpt;show($('#coachExcerpt'),!!excerpt);text($('#coachExcerpt'),excerpt?(translatedExcerpt?'First action from reviewed translation: ':coachDisplayedTranslation?.variant?'First action from approved original: ':'First action: ')+excerpt:'');
 text($('#coachStart'),coachStarted?'First step marked started':'Mark when you start');
 $('#coachStart').disabled=coachStarted;
 text($('#coachStatus'),coachStarted?'You reported starting; not proof of completion.':'');
 if(!coachStorage)text($('#coachStatus'),'Tab storage unavailable. Measurements are only in memory until reload.');
 $('#coachBlocker').value=coachBlocker;
 show($('#coachRecovery'),!!coachBlocker);
 text($('#coachRecovery'),KaryaAction.recovery(option,coachBlocker));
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

let resultTranslationAvailable=false,resultTranslationRefresh=null,resultTranslationPending=false,resultTranslationMaxSource=3600;
let resultTranslationCache={key:null,variants:new Map()};
const resultLanguageLabels={'auto':'Same as your task','te-IN':'తెలుగు','hi-IN':'हिन्दी','en-IN':'English'};
const resultVariantLabels={'te-IN':['సమీక్షించిన అనువాద డ్రాఫ్ట్','AI అనువాదం. అసలు డ్రాఫ్ట్ విడిగా సేవ్ అయింది.'],'hi-IN':['समीक्षित अनुवादित मसौदा','AI अनुवाद। मूल मसौदा अलग से सहेजा गया है।'],'en-IN':['Reviewed translated draft','Machine-translated draft. Original saved separately.']};
function configureResultTranslation(s){
 resultTranslationAvailable=!!s.translation_available&&(!s.limited_live||s.remaining?.['105b']>0);
 if(Number.isInteger(s.translation_max_source_chars)&&s.translation_max_source_chars>0)resultTranslationMaxSource=s.translation_max_source_chars;
 if(resultTranslationRefresh)resultTranslationRefresh();
}
async function translationDigest(value){
 if(!globalThis.crypto?.subtle)throw new Error('Could not verify this translated draft. Your original is safe.');
 const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(value));
 return [...new Uint8Array(bytes)].map(b=>b.toString(16).padStart(2,'0')).join('');
}
function attachResultLanguage(receipt,article,source,original,exportButtons){
 const box=node('fieldset','result-language-inline'),legend=node('legend');legend.append(node('span','result-language-guided-title','Draft saved · Result language'),node('span','result-language-expert-title','Result language'));
 box.append(legend);const choices=node('div','result-language-dots'),inputs={};
 const status=node('p','tiny result-language-status');status.setAttribute('role','status');
 const reviewLine=node('label','result-language-review');const review=node('input');review.type='checkbox';
 reviewLine.append(review,document.createTextNode(' I compared dates, amounts and anything marked unknown with the original.'));reviewLine.hidden=true;const reference=node('details','original-translation-compare');reference.hidden=true;reference.append(node('summary','','Compare with original saved draft'));const referenceDoc=node('article','document-preview original-translation-reference');renderDocument(referenceDoc,original.content);reference.append(referenceDoc);
 const note=node('p','tiny result-language-note','New language sends saved draft to Sarvam and may use live credits. Original stays unchanged.');
 box.append(choices,note,status,reference,reviewLine);receipt.append(box);
 const runId=source.id,sourceSha=source.receipt.sha256,meta=source.events?.[0]?.meta||{};
 const known=['en-IN','te-IN','hi-IN'].includes(source.source_language)?source.source_language:null;resultSpeechLanguage=known;
 const tooLong=()=>Array.from(original.content).length>resultTranslationMaxSource;
 const lengthStatus=()=>`This saved draft is longer than the ${resultTranslationMaxSource.toLocaleString('en-US')}-character live translation limit. Your original remains available.`;
 const cacheKey=runId+':'+sourceSha;
 if(resultTranslationCache.key!==cacheKey)resultTranslationCache={key:cacheKey,variants:new Map()};
 const variants=resultTranslationCache.variants;let selected='auto',current=null,pending=false,reviewed=false,statusIsDefault=true;
 const stillHere=()=>run?.id===runId&&article.isConnected;
 const defaultStatus=()=>tooLong()?lengthStatus():resultTranslationAvailable?'Original saved draft.':'Live translation unavailable. Your original saved draft remains available.';
 const state=()=>({content:current?.content??original.content,title:current?resultVariantLabels[selected][0]:original.title,filename:current?'karya-translated-'+selected:'karya-draft',translation:current});
 function refresh(){
  for(const [lang,input] of Object.entries(inputs)){input.checked=lang===selected;input.disabled=pending||(lang!=='auto'&&lang!==known&&!variants.has(lang)&&(!resultTranslationAvailable||tooLong()));}
  note.hidden=!resultTranslationAvailable||tooLong();reviewLine.hidden=!current;reference.hidden=!current;if(!current)reference.open=false;review.checked=reviewed;review.disabled=pending;
  exportButtons.forEach(b=>b.disabled=pending||!!current&&!reviewed||b.dataset.exportBusy==='true');
 }
 function display(lang,variant){
  selected=lang;current=variant?.kind==='translation_preview'?variant:null;const previousSpeechLanguage=resultSpeechLanguage;resultSpeechLanguage=current?lang:known;if(previousSpeechLanguage!==resultSpeechLanguage&&voiceAudio.closest('#resultAudioSlot')){cachedReply=null;clearAudio();text($('#resultSpeechStatus'),'')}voiceControls();reviewed=false;coachDisplayedTranslation=current?{variant:current,reviewed:false}:null;coachRender();statusIsDefault=!current;delete status.dataset.error;
  renderDocument(article,current?.content??original.content);
  if(current){const p=node('p','translated-provenance',resultVariantLabels[selected][1]);article.prepend(p);article.dataset.translationLanguage=selected;text(status,'Review the translated details before using or downloading this draft.');}
  else{delete article.dataset.translationLanguage;text(status,defaultStatus());}
  refresh();
 }
 for(const [lang,label] of Object.entries(resultLanguageLabels)){
  const wrap=node('label','result-language-dot'),input=node('input');input.type='radio';input.name='result-language-variant';input.value=lang;input.dataset.resultLanguage=lang;inputs[lang]=input;const labelText=node('span','',lang==='auto'&&known&&known!=='auto'?'Original saved draft':label);if(lang==='te-IN'||lang==='hi-IN')labelText.setAttribute('lang',lang==='te-IN'?'te':'hi');
  wrap.append(input,labelText);choices.append(wrap);
  input.onchange=async()=>{
   if(!input.checked||pending||!stillHere())return;if(busy||speechBusy||recorder||window.KaryaGuide?.busy()){statusIsDefault=false;text(status,'Another step is in progress. Your draft is unchanged.');refresh();return}
   if(lang==='auto'||lang===known){display(lang,null);return;}
   if(variants.has(lang)){display(lang,variants.get(lang));return;}
   if(tooLong()){text(status,lengthStatus());refresh();return;}
   if(!resultTranslationAvailable){text(status,'Live translation unavailable. Your original saved draft remains available.');refresh();return;}
   pending=true;resultTranslationPending=true;statusIsDefault=false;delete status.dataset.error;text(status,'Preparing a separate translated draft…');refresh();
   try{
    const d=await post('/api/result/translate',{run:runId,language:lang,consent:true});
    if(!d||d.language!==lang||d.source_sha256!==sourceSha||!['translation_preview','original'].includes(d.kind)||typeof d.content!=='string'||!d.content.trim()||!(/^[a-f0-9]{64}$/).test(d.sha256)||await translationDigest(d.content)!==d.sha256||(d.kind==='original'&&d.sha256!==sourceSha))throw new Error('Could not verify this translated draft. Your original is safe.');
    variants.set(lang,d);if(stillHere())display(lang,d);
   }catch(e){if(stillHere()){status.dataset.error='true';text(status,e.resultTranslationSafe===true?e.message:'Translation unavailable or unverified. Your previous draft remains unchanged.');}}
   finally{pending=false;resultTranslationPending=false;if(stillHere())refresh();}
  };
 }
 review.onchange=()=>{reviewed=review.checked;coachDisplayedTranslation=current?{variant:current,reviewed}:null;coachRender();refresh();};
 resultTranslationRefresh=()=>{if(stillHere()){refresh();if(statusIsDefault&&!pending)text(status,defaultStatus());}};
 text(status,defaultStatus());refresh();return {state,refresh};
}

function renderTrace(){
 coachDisplayedTranslation=null;show($('#outcome'));text($('#integrity'),run.valid_chain?(expert?'CHAIN VERIFIED':''):'Result check failed');show($('#integrity'),!run.valid_chain||expert);text($('#head'),run.head);$('#auditDownload').href='/api/audit/'+run.id;
 const receipt=$('#receipt');receipt.replaceChildren();
 if(run.receipt){const d=node('div','success');d.append(node('strong','result-receipt-heading',expert?'Verified local artifact':'Your draft is saved'),node('p','technical-receipt',run.receipt.verification+' · '+run.receipt.bytes+' bytes'));const a=node('a','download-text-secondary',expert?'Download artifact ↓':'Download text ↓');a.href=run.receipt.download;if(expert)d.append(a);d.append(node('p','tiny','SHA-256: '+run.receipt.sha256));if(run.events.some(e=>e.kind==='approved'&&e.meta.context_acknowledged===true))d.append(node('p','warning','Saved as a draft with possible missing information. Verify the remaining details before relying on it.'));if(run.events.some(e=>e.kind==='failed'))d.append(node('p','muted','Recovery artifact only. The failed route produced no verified result; check whether this file meets the original goal.'));const v=run.events.find(x=>x.kind==='verified');const o=run.options.find(x=>x.id===v?.meta.action);if(o){const article=node('article','document-preview final-document');renderDocument(article,o.content);receipt.append(article);const copy=node('button','text-button','Copy text'),print=node('button','text-button','Save as Print PDF'),download=node('button','primary formatted-primary','Download formatted document'),pdf=node('button','text-button','Save as PDF');pdf.id='savePdf';download.id='saveFormatted';copy.id='copyResult';print.id='printResult';const controls=[download,pdf,print,copy];controls.forEach(b=>b.type='button');const variant=attachResultLanguage(d,article,run,o,controls);copy.onclick=async()=>{const display=variant.state();try{await navigator.clipboard.writeText(display.content);text(copy,'Copied')}catch(e){text(copy,'Copy unavailable — use download')}};print.onclick=()=>window.print();download.onclick=()=>{const display=variant.state();downloadStyled(display.content,display.title,display.filename+'.html',display.translation)};pdf.onclick=async()=>{const display=variant.state(),snapshot=article.cloneNode(true);pdf.dataset.exportBusy='true';variant.refresh();try{await KaryaPdf.download(snapshot,display.title,display.filename+'.pdf')}catch(e){text(pdf,'PDF could not be saved — try Print PDF')}finally{delete pdf.dataset.exportBusy;variant.refresh()}};d.append(download,pdf,print,copy)}receipt.prepend(d)}
 else {const last=run.events.at(-1),rec=last.kind==='replanned'?run.options.find(o=>o.id===last.meta.recommended):null;receipt.append(node('p','warning',rec?'Action failed. Recommended recovery: '+rec.title+'. Review and approve a remaining route.':'No verified artifact produced.'))}
 coachRender();
 const trace=$('#trace');trace.replaceChildren();
 run.events.forEach(e=>{const li=node('li','event');li.append(node('b','',String(e.seq).padStart(2,'0')+' · '+e.kind.toUpperCase()),node('span','',eventDescription(e)));trace.append(li)});
}
function renderLiveQuota(s){configureResultTranslation(s);text($('#voiceQuotaPolicy'),!s.voice_available?'Live voice is unavailable here. You can still type your task.':s.limited_live?'Public voice calls and paid script conversion use the shared credit budget, not individual allowances.':'Voice transcription and replies count toward both local daily API and speech limits. Script conversion uses the daily API limit.');if(s.limited_live&&s.remaining){saarasExhausted=s.remaining.saaras===0;bulbulExhausted=s.remaining.bulbul===0;guideAiRemaining=Number.isInteger(s.remaining.guide_ai)?s.remaining.guide_ai:null;voiceControls();show($('#voiceQuotaNotice'),saarasExhausted);show($('#budgetEmptyNotice'),Object.entries(s.remaining).filter(([k])=>k!=='research').every(([,n])=>n===0));}const q=$('#limitedQuota');if(!q||!s.remaining)return;const r=s.remaining;text(q,`Shared budget estimates: Saaras ${r.saaras} · 105B ${r['105b']} · Prism ${r.prism} · Bulbul ${r.bulbul}${r.translit!==undefined?' · Script sync '+r.translit:''}. Estimates are not individual allowances.`)}
$('#freeWorkshop').onclick=()=>{if(busy||speechBusy||recorder)return;if($('#goal').value.trim()&&!window.confirm('Use the free workshop example instead of your current task?'))return;mode.value='demo';mode.dispatchEvent(new Event('change'));$('#sampleTe').click();setInputSource('text');document.body.dataset.input='text';error('');};
function refreshLiveQuota(){fetch('/api/status').then(r=>r.json()).then(renderLiveQuota).catch(()=>{})}
fetch('/api/status').then(r=>r.json()).then(s=>{renderLiveQuota(s);limitedLive=!!s.limited_live;text($('#recordHelpLimit'),`Record up to ${limitedLive?30:20} seconds. Allow microphone access to start.`);text($('#voiceMax'),`Max ${limitedLive?30:20} sec`);voiceAvailable=!!s.voice_available;translitAvailable=!!s.transliteration_available;text($('#voiceBadge'),voiceAvailable?'OPTIONAL / LIVE':s.public_demo?'PUBLIC DEMO · OFF':'KEY REQUIRED');voiceControls();if(mode.value==='demo')$('#outputLang').disabled=true;if(!s.live_available){defaultPlanMode='demo';text($('#providerBrand'),'Sarvam AI integration · offline preview');show($('#researchDetails'),false);$('#outputLang').value='auto';$('#outputLang').disabled=true;mode.value='demo';mode.options[1].textContent=s.public_demo?'Sarvam 105B — disabled in public demo':'Sarvam 105B — key required';mode.options[1].disabled=true;mode.options[2].disabled=true;}syncOutputChoices()}).catch(()=>error('Local service unavailable'));

const savedRun=localStorage.getItem("karya-last-run");if(savedRun){fetch("/api/run/"+encodeURIComponent(savedRun)).then(r=>r.ok?r.json():null).then(d=>{if(!d){if(!run&&!formChanged){KaryaAction.save(sessionStorage,null);localStorage.removeItem("karya-last-run")}return}if(formChanged||run)return;run=d;$("#goal").value=d.goal;$('#typedConfirmed').checked=true;refreshCharacterCounts();setInputSource(d.events?.[0]?.meta?.intent_source==="voice"?"voice":"text");mode.value=d.mode;$('#outputLang').value=d.events?.[0]?.meta?.output_language||'auto';syncOutputChoices();const meta=d.events?.[0]?.meta;if(meta?.research_topic){$('#researchQuery').value=meta.research_topic.query;$('#researchKind').value=meta.research_topic.kind;$('#researchConsent').checked=true}restoreWorkshop(meta?.workshop_review);if(meta?.intent_source==='voice'){displayVoiceReview({language:null,restored:true});text($('#voiceReviewInfo'),'Restored reviewed voice goal. Original audio and word timings are not stored.');if(meta.critical_review){reviewFields.forEach(el=>{el.value=meta.critical_review[el.dataset.review]||''});refreshReview();$('#voiceConfirmed').checked=resolvedReview()}}renderModeBadge();show($("#strategy"));renderOptions();stage(d.receipt?4:2);if(d.events.length>1)renderTrace();voiceControls();refreshTypedReview()}).catch(()=>{});}

/* Literal, offline native-to-Latin script conversion. It never translates or invents words. */
function romanizeNative(value,lang){
 const te=lang==='te-IN';const vowels=te?{'అ':'a','ఆ':'aa','ఇ':'i','ఈ':'ee','ఉ':'u','ఊ':'oo','ఋ':'ru','ౠ':'roo','ఎ':'e','ఏ':'ee','ఐ':'ai','ఒ':'o','ఓ':'oo','ఔ':'au'}:{'अ':'a','आ':'aa','इ':'i','ई':'ee','उ':'u','ऊ':'oo','ऋ':'ri','ॠ':'rii','ऍ':'e','ऎ':'e','ए':'e','ऐ':'ai','ऑ':'o','ऒ':'o','ओ':'o','औ':'au'};
 const marks=te?{'ా':'aa','ి':'i','ీ':'ee','ు':'u','ూ':'oo','ృ':'ru','ౄ':'roo','ె':'e','ే':'ee','ై':'ai','ొ':'o','ో':'oo','ౌ':'au'}:{'ा':'aa','ि':'i','ी':'ee','ु':'u','ू':'oo','ृ':'ri','ॄ':'rii','ॅ':'e','ॆ':'e','े':'e','ै':'ai','ॉ':'o','ॊ':'o','ो':'o','ौ':'au'};
 const consonants=te?{'క':'k','ఖ':'kh','గ':'g','ఘ':'gh','ఙ':'ng','చ':'ch','ఛ':'chh','జ':'j','ఝ':'jh','ఞ':'ny','ట':'t','ఠ':'th','డ':'d','ఢ':'dh','ణ':'n','త':'t','థ':'th','ద':'d','ధ':'dh','న':'n','ప':'p','ఫ':'ph','బ':'b','భ':'bh','మ':'m','య':'y','ర':'r','ఱ':'r','ల':'l','ళ':'l','వ':'v','శ':'sh','ష':'sh','స':'s','హ':'h'}:{'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'ng','च':'ch','छ':'chh','ज':'j','झ':'jh','ञ':'ny','ट':'t','ठ':'th','ड':'d','ढ':'dh','ण':'n','त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','ळ':'l','व':'v','श':'sh','ष':'sh','स':'s','ह':'h','क़':'q','ख़':'kh','ग़':'gh','ज़':'z','ड़':'r','ढ़':'rh','फ़':'f','य़':'y'};
 const nukta={'क':'q','ख':'kh','ग':'gh','ज':'z','ड':'r','ढ':'rh','फ':'f','य':'y'};const chars=[...value.normalize('NFC')];let out='',pending=false,lastConsonant='',lastLatin='';
 function finish(boundary=false){if(pending&&(te||!boundary))out+='a';pending=false}
 for(let i=0;i<chars.length;i++){const c=chars[i],next=chars[i+1]||'';
  if(Object.hasOwn(consonants,c)){finish();lastConsonant=c;lastLatin=consonants[c];out+=lastLatin;pending=true;continue}
  if(Object.hasOwn(marks,c)){pending=false;out+=marks[c];continue}
  if(Object.hasOwn(vowels,c)){finish();out+=vowels[c];continue}
  if(c===(te?'్':'्')){pending=false;continue}
  if(!te&&c==='़'&&pending&&nukta[lastConsonant]){out=out.slice(0,-lastLatin.length)+nukta[lastConsonant];lastLatin=nukta[lastConsonant];continue}
  if(c===(te?'ం':'ं')||c===(te?'ఁ':'ँ')||c===(te?'ఀ':'ँ')){finish();out+=te?(Object.hasOwn(consonants,next)&&!'పఫబభమ'.includes(next)?'n':'m'):'n';continue}
  if(c===(te?'ః':'ः')){finish();out+='h';continue}
  if(c==='\u200c'||c==='\u200d')continue;
  const n=c.codePointAt(0)-(te?0x0c66:0x0966);if(n>=0&&n<=9){finish(true);out+=String(n);continue}
  finish(true);out+=c;
 }
 finish(true);return out
}
function refreshScriptView(){refreshCharacterCounts();const visible=!!scriptLang;show($('#scriptControl'),visible&&!expert);$('#goalEditor').dataset.script=scriptView;$('#goalEditor').dataset.scriptState=scriptDirty?'needs-sync':$('#romanGoal').value?'ready':'unconverted';show($('#useEditedRoman'),visible&&scriptDirty&&romanEdited&&!!$('#romanGoal').value.trim());$('#useEditedRoman').disabled=speechBusy||busy;text($('#discardRoman'),scriptDirty&&romanEdited?'Discard English-letter edits':'Use original script only');if(!visible)return;const target=scriptView==='native'?'English letters':scriptLang==='te-IN'?'Telugu script':'Hindi script';const needsConversion=scriptDirty||(scriptView==='native'&&!$('#romanGoal').value)||(scriptView==='roman'&&!nativeAvailable);text($('#scriptSwitch'),needsConversion?(scriptDirty?'Update & switch: ':'Show: ')+target+(scriptView==='roman'?' (Sarvam)':''):'⇄ '+target);$('#scriptSwitch').disabled=speechBusy||busy}
$('#scriptSwitch').onclick=async()=>{if(!scriptLang||busy||speechBusy)return;const toNative=scriptView==='roman';if(scriptDirty||(!toNative&&!$('#romanGoal').value)||(toNative&&!nativeAvailable)){await syncScript(toNative);if(scriptDirty||(!toNative&&!$('#romanGoal').value)||(toNative&&!nativeAvailable))return}scriptView=toNative?'native':'roman';refreshScriptView();(toNative?$('#goal'):$('#romanGoal')).focus()};
$('#romanGoal').oninput=()=>{refreshCharacterCounts();if(!nativeAvailable){$('#goal').value=$('#romanGoal').value;goalRevision++;formChanged=true;resetWorkshopConfirmation();updateVoiceNumbers();scriptDirty=false;romanEdited=false}else{scriptDirty=true;romanEdited=true}resetCriticalReview();refreshScriptView();text($('#syncNote'),scriptDirty?'Use your edited English letters or update the other writing style before confirming.':'Check your edited words before confirming.')};
async function syncScript(toNative){if(!scriptLang||(toNative&&!translitAvailable)||speechBusy||busy||resultNavigationBusy())return;const src=toNative?$('#romanGoal'):$('#goal'),dst=toNative?$('#goal'):$('#romanGoal');const value=src.value.trim(),oldDst=dst.value;if(!value||value.length>1000){text($('#syncNote'),'Use up to 1,000 characters for script sync.');return}speechBusy=true;voiceControls();refreshScriptView();text($('#syncNote'),'Updating writing style…');try{const d=toNative?await post('/api/voice/transliterate',{text:value,source:'en-IN',target:scriptLang,consent:true}):{text:romanizeNative(value,scriptLang)};if(!toNative&&/[\u0900-\u097f\u0c00-\u0c7f]/.test(d.text)){text($('#syncNote'),'Some letters need review. Your original text is unchanged.');return}if(src.value.trim()!==value||dst.value!==oldDst){scriptDirty=true;text($('#syncNote'),'A transcript changed during sync; review and sync again.');return}dst.value=d.text;if(toNative){nativeAvailable=true;goalRevision++;formChanged=true;resetWorkshopConfirmation();updateVoiceNumbers()}scriptDirty=false;romanEdited=false;resetCriticalReview();text($('#syncNote'),'')}catch(e){text($('#syncNote'),e.message+' '+(romanEdited?'Your English-letter edits are kept. Use them directly or discard them and correct the original.':'Your task is unchanged. Review your current writing style before confirming.'));if(!toNative&&!$('#romanGoal').value)scriptDirty=false}finally{speechBusy=false;voiceControls();refreshScriptView()}}
$('#syncNative').onclick=()=>syncScript(true);$('#syncRoman').onclick=()=>syncScript(false);

// Explicitly adopt the visible edited Roman text instead of requiring a metered conversion.
$('#useEditedRoman').onclick=()=>{if(speechBusy||busy||!scriptDirty||!romanEdited||!$('#romanGoal').value.trim())return;
 $('#goal').value=$('#romanGoal').value;nativeAvailable=false;scriptView='roman';scriptDirty=false;romanEdited=false;
 goalRevision++;formChanged=true;error('');text($('#clarifyHint'),'');resetWorkshopConfirmation();resetCriticalReview();updateVoiceNumbers();refreshScriptView();
 text($('#syncNote'),'Using your edited English letters. Review and confirm the corrected task.');$('#romanGoal').focus()
};
$("#discardRoman").onclick=()=>{if(speechBusy||busy)return;scriptDirty=false;romanEdited=false;scriptLang=null;$("#romanGoal").value="";show($("#romanBox"),false);scriptView="native";nativeAvailable=true;refreshScriptView();resetCriticalReview();updateVoiceNumbers();$("#goal").focus()};

// Hand-written Roman-script introductions are local: no provider calls.
const introTranslations={"en":{"copy":"Putting off a digital task, project or important decision? Tell KARYA what you need, your deadline and the details that matter. It prepares useful drafts, plans and checklists in your language. Review, save and take your first step.","start":"Let’s get started"},"te":{"copy":"Digital pani vaida vestunnara? Mee pani, deadline, mukhyamaina details KARYA ki cheppandi. Mee bhaashalo draft, plan leda checklist pondandi. Review chesi save chesukoni modati adugu veyandi.","start":"Modaledadam"},"hi":{"copy":"Koi zaroori digital kaam taal rahe hain? KARYA ko apna kaam, deadline aur zaroori details batayein. Apni bhasha mein draft, plan ya checklist paayein. Review karein, save karein aur pehla kadam badhayein.","start":"Chaliye shuru karein"}};
const nativeIntro={"te":{"copy":"ముఖ్యమైన డిజిటల్ పనిని వాయిదా వేస్తున్నారా? మీ పని, గడువు, ముఖ్యమైన వివరాలను కార్యకు చెప్పండి. మీ భాషలో ఉపయోగపడే డ్రాఫ్ట్, ప్రణాళిక లేదా చెక్‌లిస్ట్ పొందండి. సమీక్షించి సేవ్ చేసుకుని మొదటి అడుగు వేయండి.","start":"మొదలెడదాం"},"hi":{"copy":"क्या आप ज़रूरी डिजिटल काम टाल रहे हैं? कार्य को अपना काम, समय सीमा और ज़रूरी विवरण बताएं। अपनी भाषा में उपयोगी मसौदा, योजना या चेकलिस्ट पाएं। समीक्षा करें, सहेजें और पहला कदम उठाएं।","start":"चलिए शुरू करें"}};
const aboutTranslations={"en":["Know more about KARYA","KARYA is for the digital task you keep delaying because it feels unclear or too big. Speak or type the goal, deadline, audience and requirements. KARYA prepares two usable approaches so you can review a draft, plan or checklist, choose what fits, save it, and begin one small next action. You stay in charge; it does not submit or send anything for you.","More ways to use KARYA",["Job preparation: Interview preparation plans and application letters.","Studies: Project outlines, study plans and assignment checklists.","Work: Email drafts, meeting agendas and project steps.","Research: Research questions, background information and public paper links.","Everyday planning: Trip itinerary outlines, estimated budget templates and packing lists."],"Review, edit and download your result. KARYA prepares digital work; it does not send emails, book tickets or perform physical tasks."],"te":["KARYA gurinchi inka telusukondi","Chaalaa peddadiga leda aspashtanga anipinchi meeru vaida vestunna digital paniki KARYA sahaayam chestundi. Pani, deadline, evari kosam, mukhyamaina details cheppandi. KARYA rendu upayogapade options istundi; draft, plan leda checklist review chesi, enchukoni save chesukondi, oka chinna adugu veyandi. Mee anumati lekunda emi pampadu leda submit cheyadu.","KARYA ni inka ela vaadavachu?",["Job preparation: Interview plan, application letter.","Chaduvu: Project outline, study plan, assignment checklist.","Office pani: Emails, meeting agenda, project steps.","Research: Research questions, background information, papers links.","Daily planning: Trip plan, anchana budget, packing checklist."],"Result ni chusi, edit chesi download chesukondi. KARYA digital pani siddham chestundi; emails pampadu, tickets book cheyadu, physical panulu cheyadu."],"hi":["KARYA ke baare mein aur jaanein","Jo digital kaam bada ya aspasht lagne ke kaaran taal rahe hain, KARYA usmein madad karta hai. Kaam, deadline, kiske liye aur zaroori details batayein. KARYA do upyogi vikalp banata hai; draft, plan ya checklist dekhein, chun kar save karein, aur ek chhota kadam lein. Aapke bina kuchh bhejta ya submit nahi karta.","KARYA ke aur istemaal",["Job preparation: Interview plan aur application letter.","Padhai: Project outline, study plan aur assignment checklist.","Office kaam: Email drafts, meeting agenda aur project steps.","Research: Research questions, background information aur paper links.","Rozmarra planning: Trip plan, andazee budget aur packing list."],"Result dekhein, edit karein aur download karein. KARYA digital kaam taiyar karta hai; email bhejta nahi, ticket book nahi karta, physical kaam nahi karta."],"teNative":["కార్య గురించి ఇంకా తెలుసుకోండి","పెద్దదిగా లేదా అస్పష్టంగా అనిపించి వాయిదా వేస్తున్న డిజిటల్ పనికి కార్య సహాయం చేస్తుంది. పని, గడువు, ఎవరి కోసం, ముఖ్యమైన వివరాలు చెప్పండి. కార్య రెండు ఉపయోగపడే మార్గాలను సిద్ధం చేస్తుంది; డ్రాఫ్ట్, ప్రణాళిక లేదా చెక్‌లిస్ట్‌ను సమీక్షించి ఎంచుకుని సేవ్ చేసుకోండి, ఒక చిన్న అడుగు వేయండి. మీకు తెలియకుండా ఏదీ పంపదు లేదా సమర్పించదు.","కార్యను ఇంకా ఎలా వాడవచ్చు?",["ఉద్యోగ సన్నద్ధత: ఇంటర్వ్యూ ప్రణాళిక, దరఖాస్తు లేఖ.","చదువు: ప్రాజెక్ట్ రూపురేఖలు, చదువు ప్రణాళిక, అసైన్‌మెంట్ జాబితా.","ఆఫీస్ పని: ఈమెయిల్ డ్రాఫ్ట్‌లు, సమావేశ అజెండా, ప్రాజెక్ట్ దశలు.","పరిశోధన: ప్రశ్నలు, నేపథ్య సమాచారం, పరిశోధనా పత్రాల లింకులు.","రోజువారీ ప్రణాళిక: ప్రయాణం, అంచనా బడ్జెట్, ప్యాకింగ్ జాబితా."],"ఫలితాన్ని చూసి, సవరించి డౌన్‌లోడ్ చేసుకోండి. కార్య డిజిటల్ పనిని సిద్ధం చేస్తుంది; ఈమెయిల్స్ పంపదు, టికెట్లు బుక్ చేయదు, భౌతిక పనులు చేయదు."],"hiNative":["कार्य के बारे में और जानें","जो डिजिटल काम बड़ा या अस्पष्ट लगने के कारण टल रहा है, कार्य उसमें मदद करता है। काम, समय सीमा, किसके लिए और ज़रूरी विवरण बताएं। कार्य दो उपयोगी विकल्प तैयार करता है; मसौदा, योजना या चेकलिस्ट देखकर चुनें, सहेजें और एक छोटा कदम लें। यह आपकी ओर से कुछ भेजता या जमा नहीं करता।","कार्य का और कैसे उपयोग करें?",["नौकरी की तैयारी: इंटरव्यू योजना और आवेदन पत्र।","पढ़ाई: प्रोजेक्ट रूपरेखा, अध्ययन योजना और असाइनमेंट सूची।","ऑफिस का काम: ईमेल ड्राफ्ट, मीटिंग एजेंडा और प्रोजेक्ट के चरण।","शोध: शोध प्रश्न, पृष्ठभूमि की जानकारी और शोधपत्रों के लिंक।","रोज़मर्रा की योजना: यात्रा, अनुमानित बजट और पैकिंग सूची।"],"परिणाम देखें, संपादित करें और डाउनलोड करें। कार्य डिजिटल काम तैयार करता है; ईमेल नहीं भेजता, टिकट बुक नहीं करता और भौतिक काम नहीं करता।"]};
function renderAbout(lang){const key=$('#introScript').value==='native'&&lang!=='en'?lang+'Native':lang;const d=aboutTranslations[key]||aboutTranslations.en;text($('#aboutKaryaTitle'),d[0]);text($('#aboutKaryaIntro'),d[1]);text($('#aboutKaryaExamplesTitle'),d[2]);$('#aboutKaryaExamples').replaceChildren(...d[3].map(v=>{const li=document.createElement('li');li.textContent=v;return li}));text($('#aboutKaryaScope'),d[4])}
const introScriptPrefs={te:'native',hi:'native'};
const introLang=$('#introLang'),introScript=$('#introScript'),introScriptButtons=[...document.querySelectorAll('[data-intro-script]')];
const validIntroScript=s=>s==='roman'||s==='native';
try{
 const lang=sessionStorage.getItem('karya-ui-language'),legacy=sessionStorage.getItem('karya-ui-script');
 if(['en','te','hi'].includes(lang))introLang.value=lang;
 const saved=sessionStorage.getItem('karya-ui-script-preferences');
 if(saved){const prefs=JSON.parse(saved);for(const l of ['te','hi'])if(validIntroScript(prefs?.[l]))introScriptPrefs[l]=prefs[l];}
 else if((lang==='te'||lang==='hi')&&validIntroScript(legacy))introScriptPrefs[lang]=legacy;
}catch(_){}
function renderIntro(){
 const lang=introLang.value;introScript.disabled=lang==='en';introScript.value=lang==='en'?'roman':introScriptPrefs[lang];
 introScriptButtons.forEach(button=>{button.disabled=lang==='en';button.setAttribute('aria-pressed',String(button.dataset.introScript===introScript.value))});
 const d=introScript.value==='native'&&nativeIntro[lang]?nativeIntro[lang]:introTranslations[lang]||introTranslations.en;text($('#introCopy'),d.copy);renderAbout(lang);const a=$('.hero-cta');a.firstChild.textContent=d.start+' ';renderExamples();window.KaryaLocale?.setLocale(lang,introScript.value,romanizeNative);window.KaryaGuide?.refresh();
 try{sessionStorage.setItem('karya-ui-language',lang);sessionStorage.setItem('karya-ui-script',introScript.value);sessionStorage.setItem('karya-ui-script-preferences',JSON.stringify(introScriptPrefs))}catch(_){}
}
function chooseIntroScript(script){const lang=introLang.value;if((lang==='te'||lang==='hi')&&validIntroScript(script)){introScriptPrefs[lang]=script;renderIntro()}}
introLang.onchange=renderIntro;introScript.onchange=()=>chooseIntroScript(introScript.value);
introScriptButtons.forEach(button=>button.onclick=()=>chooseIntroScript(button.dataset.introScript));
renderIntro();
function downloadStyled(content,title,filename='karya-draft.html',translation=null){const root=document.createElement('article');renderDocument(root,content);const doc=document.implementation.createHTMLDocument(title);const m=doc.createElement('meta');m.charset='utf-8';doc.head.append(m);const style=doc.createElement('style');style.textContent='html{color-scheme:light;}body{max-width:760px;padding:34px;margin:auto;background:#eae3d5;color:#28241c;font:16px/1.7 system-ui,sans-serif}header{color:#5e4c2b;border-bottom:2px solid #ae955f;margin-bottom:24px;padding-bottom:15px}h1{font-size:26px}h3{color:#6d552d;border-bottom:1px solid #bdaa81;padding-bottom:6px;break-after:avoid}li,p{margin:9px 0}.document-table-wrap{overflow-x:auto;margin:18px 0}.document-table{width:100%;border-collapse:collapse;table-layout:auto;font-size:14px}.document-table th,.document-table td{border:1px solid #cbbda1;text-align:start;vertical-align:top;padding:9px;overflow-wrap:anywhere}.document-table th{background:#dfd1b8;color:#392f20}.document-table tbody tr:nth-child(even){background:#f3ede2} @media print{body{background:white;padding:0;margin:0}header{color:#28241c}.document-table-wrap{overflow:visible}.document-table tr{break-inside:avoid}}';doc.head.append(style);const header=doc.createElement('header');const brand=doc.createElement('strong');brand.textContent='KARYA';const heading=doc.createElement('h1');heading.textContent=title;header.append(brand,heading);if(translation){const p=doc.createElement('p');p.textContent=resultVariantLabels[translation.language][1]+' Source SHA-256: '+translation.source_sha256+' · Translation SHA-256: '+translation.sha256;header.append(p)}doc.body.append(header,doc.importNode(root,true));const blob=new Blob(['<!doctype html>',doc.documentElement.outerHTML],{type:'text/html;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)}

refreshTypedReview();

/* Bounded opt-in voice guide. No microphone or provider call until a deliberate user action. */
(function(){
 const answers={"work_detail_topic":"What is the topic of your presentation or project? If you don't know, say skip detail.","work_detail_date":"When is it due? If you don't know, say skip detail.","work_detail_format":"What should the final result include? If you don't know, say skip detail.","work_detail_group":"Which course, year or group is it for? If you don't know, say skip detail.","work_detail_place":"Which place, and where are you starting from? If you don't know, say skip detail.","work_detail_budget":"What budget or limit should I keep in mind? If you don't know, say skip detail.","work_detail_purpose":"What is the purpose or main requirement? If you don't know, say skip detail.","work_detail_recipient":"Who should receive the draft? If you don't know, say skip detail.","work_detail_output":"What result would help you: a draft, plan or checklist? If you don't know, say skip detail.","work_language_offer":"Hi, welcome to KARYA. I can speak Telugu, Hindi or English. Which language would you like?","work_recover_duration":"Recording reached the time limit. Nothing was sent. Try a shorter phrase.","work_recover_language":"Please say Telugu, Hindi or English to choose. No task was changed.","work_confirm_language_switch":"Do you want to change the conversation language? Repeat the language you requested to confirm, or say keep current language.","work_recover_intake":"I didn't recognize your reply. Nothing was changed. Please tell me your task again.","work_recover_confirm":"Nothing has been applied. Repeat the confirmation shown on screen, or say stop if it is not correct.","work_recover_action":"I didn't recognize the action. Nothing was applied. Please repeat the action for this step.","more_details":"KARYA prepares digital drafts, plans and checklists in Telugu, Hindi or English. Tell us your task and details. Compare two drafts, review one, and approve it before saving. You can download a document or PDF. Nothing is sent or booked automatically.","examples":"For college, ask for a project outline and checklist; for a job, interview prep or an application draft; for work, a meeting agenda; for travel, an itinerary and packing list. KARYA does not book or send anything.","output":"You get useful digital drafts, plans or checklists to compare and review. Approve one before saving a local file; then download PDF, formatted document, print PDF or copy text.","work_welcome":"Hi, welcome to KARYA. I help you start digital work you've been putting off, from presentations and interview prep to plans and checklists. Tell me your task, deadline and important details. We review and save only after your approval. What would you like to do today?","work_confirm":"Review all five task details on screen. Only say the two exact confirmation phrases if they are correct.","welcome":"KARYA helps you start postponed digital work. Tell us your task, deadline and requirements. Review two drafts, approve one, and save your file.","details":"Tell us what you need, the date and time, who it is for, your limits and the finished output you want. Say when a detail is unknown.","languages":"Speak or type in Telugu, Hindi or English. Check your transcript before planning. Choose a result language separately if needed.","approve":"You choose and review a draft. Only your explicit approval saves a local file. You can download the document or PDF; nothing is sent or scheduled automatically.","credits":"Live speech and AI use the shared credit budget only when requested. Replaying a prepared voice guide answer uses no new call. The fixed workshop sample is free, not AI-generated.","tell":"Tell me the digital task you keep postponing. What is it about, when is it due, and what finished result do you need? Speak or type, then review the details.","choose":"Drafts are ready to compare. Listen to the route summary, read the choices, or say choose first or choose second. Review the selected draft before approval.","review":"Read the selected draft and check the dates, names and details. If ready, tap Approve and save result. Saying yes does not save anything.","result":"Your approved local file is ready. Choose PDF, formatted document, print PDF or copy text. Review any translated draft before exporting. Take the first action from your approved file.","simple":"In simple terms: tell KARYA one postponed digital task. Check the two draft choices, approve the one you want, save it and take one small step."};
 // Kept byte-for-byte equivalent to voice.GUIDE_ANSWERS by regression test.
 const localizedGuideAnswers={"voice_limit":{"en-IN":"Keep each voice turn under 12 seconds. A pause ends the turn. Type longer tasks to keep all the details.","te-IN":"ఒక్కసారి 12 సెకన్ల లోపు మాట్లాడండి. కాసేపు ఆగితే రికార్డింగ్ ఆగుతుంది. పెద్ద పని అయితే వివరాలు టైప్ చేయండి.","hi-IN":"हर बार 12 सेकंड से कम बोलें। थोड़ा रुकने पर रिकॉर्डिंग बंद होती है। लंबे काम के लिए विवरण टाइप करें।"},"work_detail_topic":{"en-IN":"What is the topic of your presentation or project? If you don't know, say skip detail.","te-IN":"మీ ప్రెజెంటేషన్ లేదా ప్రాజెక్ట్ ఏ విషయం గురించి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"आपकी प्रस्तुति या प्रोजेक्ट का विषय क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_date":{"en-IN":"When is it due? If you don't know, say skip detail.","te-IN":"మీ పని ఎప్పటిలోపు పూర్తి కావాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह काम कब तक पूरा होना चाहिए? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_format":{"en-IN":"What should the final result include? If you don't know, say skip detail.","te-IN":"చివరికి మీకు ఏ రూపంలో ఫలితం కావాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"अंतिम नतीजे में क्या चाहिए? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_group":{"en-IN":"Which course, year or group is it for? If you don't know, say skip detail.","te-IN":"ఇది ఏ కోర్సు, సంవత్సరం లేదా బృందం కోసం? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह किस कोर्स, वर्ष या समूह के लिए है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_place":{"en-IN":"Which place, and where are you starting from? If you don't know, say skip detail.","te-IN":"ఏ ప్రదేశానికి వెళ్తున్నారు? ఎక్కడి నుంచి బయలుదేరుతారు? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"किस जगह जाना है, और कहाँ से निकलेंगे? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_budget":{"en-IN":"What budget or limit should I keep in mind? If you don't know, say skip detail.","te-IN":"మీ బడ్జెట్ లేదా పరిమితి ఎంత? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"आपका बजट या सीमा क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_purpose":{"en-IN":"What is the purpose or main requirement? If you don't know, say skip detail.","te-IN":"ఇది ఎందుకు కావాలి? ముఖ్యమైన అవసరం ఏంటి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"इसका उद्देश्य या मुख्य ज़रूरत क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_recipient":{"en-IN":"Who should receive the draft? If you don't know, say skip detail.","te-IN":"ఈ డ్రాఫ్ట్ ఎవరికి పంపాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह मसौदा किसके लिए है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_detail_output":{"en-IN":"What result would help you: a draft, plan or checklist? If you don't know, say skip detail.","te-IN":"మీకు ఏది ఉపయోగపడుతుంది? డ్రాఫ్ట్, ప్లాన్ లేదా చెక్‌లిస్ట్? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"कौन-सा नतीजा मदद करेगा: मसौदा, योजना या चेकलिस्ट? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},"work_language_offer":{"en-IN":"Hi, welcome to KARYA. I can speak Telugu, Hindi or English. Which language would you like?","te-IN":"నమస్తే! కార్యకు స్వాగతం. నేను తెలుగు, హిందీ, ఇంగ్లీషులో మాట్లాడగలను. మీకు ఏ భాష కావాలి?","hi-IN":"नमस्ते! कार्य में स्वागत है। मैं तेलुगु, हिंदी या अंग्रेज़ी में बात कर सकता हूँ। आप कौन-सी भाषा चाहेंगे?"},"work_confirm_language_switch":{"en-IN":"Do you want to change the conversation language? Repeat the language you requested to confirm, or say keep current language.","te-IN":"మీరు మాట్లాడే భాష మార్చాలనుకుంటున్నారా? నిర్ధారించడానికి మళ్లీ ఆ భాష పేరు చెప్పండి. లేదంటే ఇదే భాష అని చెప్పండి.","hi-IN":"क्या आप बातचीत की भाषा बदलना चाहते हैं? पुष्टि करने के लिए वही भाषा फिर बोलें, या कहें यही भाषा रखें।"},"work_recover_duration":{"en-IN":"Recording reached the time limit. Nothing was sent. Try a shorter phrase.","te-IN":"రికార్డింగ్ సమయం ముగిసింది. ఏదీ పంపలేదు. చిన్న వాక్యంతో మళ్లీ ప్రయత్నించండి.","hi-IN":"रिकॉर्डिंग की समय सीमा पूरी हुई। कुछ नहीं भेजा गया। छोटा वाक्य बोलकर फिर कोशिश करें।"},"work_scope_retry":{"en-IN":"I can help only with KARYA or your digital task. Nothing was changed. Ask another KARYA question or tell me your task.","te-IN":"నేను కార్య గురించి లేదా మీ డిజిటల్ పని గురించి మాత్రమే సహాయం చేయగలను. ఏదీ మార్చలేదు. కార్య గురించి మరో ప్రశ్న అడగండి లేదా మీ పని చెప్పండి.","hi-IN":"मैं केवल कार्य या आपके डिजिटल काम के बारे में मदद कर सकता हूँ। कुछ नहीं बदला है। कार्य के बारे में दूसरा सवाल पूछें या अपना काम बताएं।"},"work_recover_language":{"en-IN":"Please say Telugu, Hindi or English to choose. No task was changed.","te-IN":"తెలుగు, హిందీ లేదా ఇంగ్లీషు అని చెప్పండి. మీ పనిలో ఏ మార్పూ చేయలేదు.","hi-IN":"तेलुगु, हिंदी या अंग्रेज़ी बोलकर चुनें। आपके काम में कोई बदलाव नहीं हुआ।"},"work_recover_intake":{"en-IN":"I didn't recognize your reply. Nothing was changed. Please tell me your task again.","te-IN":"మీ మాట నాకు సరిగ్గా అర్థం కాలేదు. ఏదీ మార్చలేదు. దయచేసి మీ పని మళ్లీ చెప్పండి.","hi-IN":"आपकी बात ठीक से समझ नहीं आई। कुछ बदला नहीं गया। कृपया अपना काम फिर बताएं।"},"work_recover_confirm":{"en-IN":"Nothing has been applied. Repeat the confirmation shown on screen, or say stop if it is not correct.","te-IN":"ఇంకా ఏదీ అమలు చేయలేదు. స్క్రీన్‌పై ఉన్న నిర్ధారణ మాటలను మళ్లీ చెప్పండి. వివరాలు తప్పయితే ఆపండి.","hi-IN":"अभी कुछ लागू नहीं हुआ है। स्क्रीन पर दिखी पुष्टि दोहराएँ। जानकारी ठीक नहीं है तो रुकें।"},"work_recover_action":{"en-IN":"I didn't recognize the action. Nothing was applied. Please repeat the action for this step.","te-IN":"మీరు చెప్పిన చర్య అర్థం కాలేదు. ఏదీ అమలు చేయలేదు. ఈ దశలో చేయాల్సిన చర్యను మళ్లీ చెప్పండి.","hi-IN":"बताई गई कार्रवाई समझ नहीं आई। कुछ लागू नहीं हुआ। इस चरण की कार्रवाई फिर बताएं।"},"more_details":{"en-IN":"KARYA prepares digital drafts, plans and checklists in Telugu, Hindi or English. Tell us your task and details. Compare two drafts, review one, and approve it before saving. You can download a document or PDF. Nothing is sent or booked automatically.","te-IN":"కార్య డిజిటల్ పనికి డ్రాఫ్ట్‌లు, ప్లాన్‌లు, చెక్‌లిస్ట్‌లు సిద్ధం చేస్తుంది. మీ పని, వివరాలు చెప్పండి. రెండు డ్రాఫ్ట్‌లను పోల్చి చూడండి. ఒకటి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా పిడిఎఫ్ డౌన్‌లోడ్ చేసుకోవచ్చు. ఏదీ ఆటోమేటిక్‌గా పంపదు, బుక్ చేయదు.","hi-IN":"कार्य डिजिटल काम के लिए मसौदे, योजनाएँ और चेकलिस्ट बनाता है। अपना काम और विवरण बताएं। दो मसौदे देखें, एक की मंज़ूरी दें, तभी फ़ाइल सहेजी जाएगी। दस्तावेज़ या पीडीएफ डाउनलोड कर सकते हैं। कुछ अपने आप भेजा या बुक नहीं होता।"},"welcome":{"en-IN":"KARYA helps you start postponed digital work. Tell us your task, deadline and requirements. Review two drafts, approve one, and save your file.","te-IN":"కార్య వాయిదా పడిన డిజిటల్ పనిని మొదలుపెట్టడంలో సహాయపడుతుంది. పని, గడువు, అవసరాలు చెప్పండి. డ్రాఫ్టులను చూసి ఒకటి ఆమోదించి ఫైల్ సేవ్ చేయండి.","hi-IN":"कार्य टाले हुए डिजिटल काम को शुरू करने में मदद करता है। काम, समयसीमा और ज़रूरतें बताएं। मसौदे जाँचकर एक मंज़ूर करें और फ़ाइल सहेजें।"},"details":{"en-IN":"Tell us what you need, the date and time, who it is for, your limits and the finished output you want. Say when a detail is unknown.","te-IN":"ఏం కావాలి, తేదీ, సమయం, ఎవరి కోసం, పరిమితులు, చివరి ఫలితం చెప్పండి. తెలియని వివరాన్ని తెలియదని చెప్పండి.","hi-IN":"क्या चाहिए, तारीख और समय, किसके लिए, सीमाएँ और अंतिम परिणाम बताएं। कोई जानकारी अज्ञात हो तो बताएं।"},"languages":{"en-IN":"Speak or type in Telugu, Hindi or English. Check your transcript before planning. Choose a result language separately if needed.","te-IN":"తెలుగు, హిందీ లేదా ఇంగ్లీషులో చెప్పండి లేదా టైప్ చేయండి. ప్లాన్ ముందు మాటలను చూసుకోండి. అవసరమైతే ఫలిత భాషను విడిగా ఎంచుకోండి.","hi-IN":"तेलुगु, हिंदी या अंग्रेज़ी में बोलें या लिखें। योजना से पहले लिखे शब्द जाँचें। ज़रूरत हो तो परिणाम की भाषा अलग चुनें।"},"approve":{"en-IN":"You choose and review a draft. Only your explicit approval saves a local file. You can download the document or PDF; nothing is sent or scheduled automatically.","te-IN":"డ్రాఫ్ట్ ఎంచుకుని చూసుకోండి. మీ స్పష్టమైన ఆమోదంతోనే స్థానిక ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా PDF డౌన్‌లోడ్ చేసుకోవచ్చు; ఏదీ ఆటోమేటిక్‌గా పంపదు లేదా షెడ్యూల్ చేయదు.","hi-IN":"मसौदा चुनकर जाँचें। केवल आपकी स्पष्ट मंज़ूरी से स्थानीय फ़ाइल सहेजी जाती है। दस्तावेज़ या PDF डाउनलोड करें; कुछ अपने आप भेजा या तय नहीं होता।"},"credits":{"en-IN":"Live speech and AI use the shared credit budget only when requested. Replaying a prepared voice guide answer uses no new call. The fixed workshop sample is free, not AI-generated.","te-IN":"లైవ్ మాటలు, AI మీరు కోరినప్పుడే షేర్డ్ క్రెడిట్లు వాడతాయి. సిద్ధమైన గైడ్ జవాబు మళ్లీ వినడానికి కొత్త కాల్ లేదు. స్థిర వర్క్‌షాప్ ఉదాహరణ ఉచితం, AI తయారు చేసింది కాదు.","hi-IN":"लाइव आवाज़ और AI अनुरोध पर साझा क्रेडिट इस्तेमाल करते हैं। तैयार गाइड जवाब दोबारा सुनने पर नई कॉल नहीं होती। तय वर्कशॉप उदाहरण मुफ़्त है, AI ने नहीं बनाया।"},"examples":{"en-IN":"For college, ask for a project outline and checklist; for a job, interview prep or an application draft; for work, a meeting agenda; for travel, an itinerary and packing list. KARYA does not book or send anything.","te-IN":"కాలేజీకి ప్రాజెక్ట్ రూపురేఖలు, చెక్‌లిస్ట్; ఉద్యోగానికి ఇంటర్వ్యూ సిద్ధత లేదా దరఖాస్తు డ్రాఫ్ట్; ఆఫీసుకు మీటింగ్ అజెండా; ప్రయాణానికి ప్రణాళిక, ప్యాకింగ్ జాబితా అడగండి. కార్య బుక్ చేయదు, ఏదీ పంపదు.","hi-IN":"कॉलेज के लिए प्रोजेक्ट रूपरेखा और चेकलिस्ट; नौकरी के लिए इंटरव्यू तैयारी या आवेदन मसौदा; काम के लिए मीटिंग एजेंडा; यात्रा के लिए योजना और पैकिंग सूची पूछें। कार्य बुक या भेजता नहीं है।"},"output":{"en-IN":"You get useful digital drafts, plans or checklists to compare and review. Approve one before saving a local file; then download PDF, formatted document, print PDF or copy text.","te-IN":"పోల్చి చూసుకోవడానికి డిజిటల్ డ్రాఫ్టులు, ప్రణాళికలు లేదా చెక్‌లిస్టులు వస్తాయి. ఒకటి ఆమోదించిన తర్వాత స్థానిక ఫైల్ సేవ్ అవుతుంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి.","hi-IN":"तुलना और समीक्षा के लिए डिजिटल मसौदे, योजनाएँ या चेकलिस्ट मिलती हैं। एक मंज़ूर करने के बाद स्थानीय फ़ाइल सहेजें। PDF, फ़ॉर्मेटेड दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें।"},"work_welcome":{"en-IN":"Hi, welcome to KARYA. I help you start digital work you've been putting off, from presentations and interview prep to plans and checklists. Tell me your task, deadline and important details. We review and save only after your approval. What would you like to do today?","te-IN":"నమస్తే! నేను కార్య. మీరు వాయిదా వేసిన పనిని మొదలుపెట్టడానికి సహాయం చేస్తాను. ప్రెజెంటేషన్, ఇంటర్వ్యూ సిద్ధత, ప్లాన్ లేదా చెక్‌లిస్ట్ తయారు చేయవచ్చు. మీ పని ఏంటి? గడువు, ముఖ్య వివరాలు చెప్పండి. మీరు చూసి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది.","hi-IN":"नमस्ते, कार्य में स्वागत है। मैं टाले हुए डिजिटल काम, प्रेजेंटेशन, इंटरव्यू तैयारी, योजनाएँ और चेकलिस्ट शुरू करने में मदद करता हूँ। अपना काम, समयसीमा और ज़रूरी जानकारी बताएं। आपकी मंज़ूरी के बाद ही सहेजेंगे। आज आप क्या करना चाहेंगे?"},"work_confirm":{"en-IN":"Check all five task details on screen. If correct, say confirm task and create my result. Then say confirm reviewed details and create results.","te-IN":"స్క్రీన్‌పై ఐదు వివరాలు చూసుకోండి. సరైనప్పుడు, ఫలితం తయారు చేయండి అని చెప్పండి. తర్వాత, వివరాలు చూశాను ఫలితం తయారు చేయండి అని నిర్ధారించండి.","hi-IN":"स्क्रीन पर पाँचों जानकारी जाँचें। सही हो तो काम की पुष्टि करके नतीजा बनाएं बोलें। फिर पाँच जानकारी जाँचकर नतीजा बनाने की पुष्टि करता हूँ बोलें।"},"tell":{"en-IN":"Tell me the digital task you keep postponing. What is it about, when is it due, and what finished result do you need? Speak or type, then review the details.","te-IN":"మీరు వాయిదా వేస్తున్న డిజిటల్ పని ఏది? విషయం, గడువు, కావాల్సిన ఫలితం చెప్పండి లేదా టైప్ చేయండి. తర్వాత వివరాలు సమీక్షించండి.","hi-IN":"आप कौन सा डिजिटल काम टाल रहे हैं? विषय, समयसीमा और चाहिए वाला परिणाम बोलें या लिखें। फिर विवरण जाँचें।"},"choose":{"en-IN":"Drafts are ready to compare. Listen to the route summary, read the choices, or say choose first or choose second. Review the selected draft before approval.","te-IN":"డ్రాఫ్టులు పోల్చడానికి సిద్ధంగా ఉన్నాయి. సారాంశం వినండి, ఎంపికలు చదవండి, లేదా మొదటి లేదా రెండో డ్రాఫ్ట్ ఎంచుకోండి అని చెప్పండి. ఆమోదానికి ముందు చూసుకోండి.","hi-IN":"मसौदे तुलना के लिए तैयार हैं। सारांश सुनें, विकल्प पढ़ें, या पहला या दूसरा मसौदा चुनें। मंज़ूरी से पहले जाँचें।"},"review":{"en-IN":"Read the selected draft and check the dates, names and details. If ready, tap Approve and save result. Saying yes does not save anything.","te-IN":"ఎంచుకున్న డ్రాఫ్ట్‌లో తేదీలు, పేర్లు, వివరాలు చూసుకోండి. సిద్ధమైతే ఆమోదించి సేవ్ చేయండి బటన్ నొక్కండి. అవును అని చెప్పడం వల్ల సేవ్ కాదు.","hi-IN":"चुने मसौदे की तारीखें, नाम और विवरण जाँचें। तैयार हों तो मंज़ूर करके सहेजें बटन दबाएं। हाँ कहने से कुछ नहीं सहेजता।"},"result":{"en-IN":"Your approved local file is ready. Choose PDF, formatted document, print PDF or copy text. Review any translated draft before exporting. Take the first action from your approved file.","te-IN":"మీరు ఆమోదించిన ఫైల్ సిద్ధంగా ఉంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి. అనువాదాన్ని ఎగుమతి ముందు చూసుకోండి. మొదటి చర్య మొదలుపెట్టండి.","hi-IN":"मंज़ूर फ़ाइल तैयार है। PDF, दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें। अनुवाद निर्यात से पहले जाँचें। पहला कदम शुरू करें।"},"simple":{"en-IN":"In simple terms: tell KARYA one postponed digital task. Check the two draft choices, approve the one you want, save it and take one small step.","te-IN":"సులభంగా చెప్పాలంటే: వాయిదా పడిన ఒక డిజిటల్ పని చెప్పండి. రెండు డ్రాఫ్టులను చూసి కావాల్సినది ఆమోదించండి, సేవ్ చేసి చిన్న అడుగు వేయండి.","hi-IN":"आसान शब्दों में: एक टाला हुआ डिजिटल काम बताएं। दो मसौदे देखें, पसंद वाला मंज़ूर करें, सहेजें और एक छोटा कदम लें।"}};
 const shell=$('#guideShell'),body=$('#guideBody'),toggle=$('#guideToggle'),words=$('#guideWords'),mic=$('#guideMic'),confirm=$('#guideConfirm'),apply=$('#guideApply'),useTask=$('#guideUseTask'),listen=$('#guideListen'),listenCurrent=$('#guideListenCurrent'),audio=$('#guideAudio'),status=$('#guideStatus');
 let on=false,stageView=0,epoch=0,stream=null,capture=null,starting=false,pending=false,timer=null,chosen=null,heard=null,command=null,cache=new Map();
 const floatButton=$('#aiVoiceToggle'),floatLabel=$('#aiVoiceLabel'),floatPanel=$('#voiceCompact'),floatStatus=$('#voiceCompactStatus'),floatWords=$('#voiceCompactWords'),floatPrompt=$('#voiceCompactPrompt'),floatAnswer=$('#voiceCompactAnswer');
 let floating=false,floatMessage=false,floatNoticeTimer=null,languageFallbackNeeded=false,manualLanguageChoice=null;
 function showFloatNotice(){floatMessage=true;clearTimeout(floatNoticeTimer);floatNoticeTimer=setTimeout(()=>{floatMessage=false;renderFloating()},6500)}
 function renderFloating(){
  floatButton.setAttribute('aria-pressed',String(floating));floatButton.setAttribute('aria-label',floating?'Stop KARYA Assistant':'Start KARYA Assistant');text(floatLabel,floating?'Stop':'KARYA Assistant');
  const visible=floating||(floatMessage&&!!status.textContent.trim());show(floatPanel,visible);
  if(!visible)return;
  const activeStatus=(capture||handsfree?.playing?handsfreeState.textContent.trim():status.textContent.trim())||'Voice ready.';
  text(floatStatus,floating?activeStatus:status.textContent.trim());
  const recognized=floating?words.value.trim():'';
  text(floatWords,recognized);show(floatWords,!!recognized);
  const phrase=floating&&!workPrompt.hidden?workPrompt.textContent.trim():'';
  text(floatPrompt,phrase);show(floatPrompt,!!phrase);
  // Only an actual scoped answer remains visible, never the FAQ controls.
  const answer=floating&&aiAnswer&&!aiOutput.hidden?aiOutput.textContent.trim():floating&&handsfree?.lastFaq?fixedDisplay(chosen):'';
  text(floatAnswer,answer);show(floatAnswer,!!answer);
 }
 function stopFloating(message='Voice stopped. Use your screen controls to continue.'){
  const was=floating;cancel();if(was){floating=false;floatMessage=false;clearTimeout(floatNoticeTimer);on=false;note(message);show(body,false);shell.dataset.guideOn='false'}refresh();
 }
 floatButton.onclick=async()=>{
  if(floating){stopFloating();return}
  if(handsfree||active()||blocked()||!foreground()){showFloatNotice();note('Another voice or task step is in progress.');refresh();return}
  if(!voiceAvailable||saarasExhausted||!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder||!(window.AudioContext||window.webkitAudioContext)){showFloatNotice();note('Live voice is unavailable. Type or use the existing task controls.');refresh();return}
  floating=true;floatMessage=false;clearTimeout(floatNoticeTimer);on=true;resetTurn();clearAi();shell.dataset.guideOn='true';show(body,true);displayAnswer(stageAnswer());refresh();await startHandsfree(true,true);
 };
 let confirmedWords=null,aiTurns=0,aiAnswer=null,aiToken=null,aiLanguage=null,detailField=null,detailGoal=null;
 const handsfreeButton=$('#guideHandsFree'),handsfreeState=$('#guideHandsFreeState'),workButton=$('#guideWork'),workPrompt=$('#guideWorkPrompt');
 const maxTurns=hf=>hf?.work?10+Math.min(2,hf.fixedHelpTurns||0)+(hf.languageTurnGranted?1:0)+(hf.detailAsked?2:0)+Math.min(2,hf.recoveryTurns||0)+(hf.languageSwitches?2:0)+(hf.scopeRecovered?2:0):5;
 const workPhrases={
  detail:{second:['add this detail','ఈ వివరాన్ని చేర్చండి','यह जानकारी जोड़ें','ee vivaranni cherchandi','yeh jaankari jodein']},
  task:{second:['use these words as my task','ఇదే నా పని','इन शब्दों को मेरा काम बनाएं','ee maatalanu naa paniga vaadandi','in shabdon ko mera kaam banaye']},
  question:{second:['ask this question','ఈ ప్రశ్న అడగండి','यह सवाल पूछें','ee prashna adagandi','ye sawal pooche']},
  dynamicQuestion:{second:['ask this question','ఈ ప్రశ్న అడగండి','यह सवाल पूछें','ee prashna adagandi','ye sawal pooche']},
  exportPdf:{first:['save as pdf','పిడిఎఫ్ సేవ్ చేయండి','पीडीएफ सहेजें','pdf save cheyandi','pdf save kare'],second:['confirm pdf download','పిడిఎఫ్ డౌన్‌లోడ్ నిర్ధారించండి','पीडीएफ डाउनलोड पुष्टि करें','pdf download confirm cheyandi','pdf download confirm kare']},
  exportDoc:{first:['download formatted document','డాక్యుమెంట్ డౌన్‌లోడ్ చేయండి','दस्तावेज़ डाउनलोड करें','document download cheyandi','document download kare'],second:['confirm formatted document download','డాక్యుమెంట్ డౌన్‌లోడ్ నిర్ధారించండి','दस्तावेज़ डाउनलोड पुष्टि करें','document download confirm cheyandi','document download confirm kare']},
  exportCopy:{first:['copy text','టెక్స్ట్ కాపీ చేయండి','टेक्स्ट कॉपी करें','text copy cheyandi','text copy kare'],second:['confirm copy text','టెక్స్ట్ కాపీ నిర్ధారించండి','टेक्स्ट कॉपी पुष्टि करें','text copy confirm cheyandi','text copy confirm kare']},
  exportPrint:{first:['save as print pdf','ప్రింట్ పిడిఎఫ్','प्रिंट पीडीएफ','print pdf','print pdf'],second:['confirm print pdf','ప్రింట్ పిడిఎఫ్ నిర్ధారించండి','प्रिंट पीडीएफ पुष्टि करें','print pdf confirm cheyandi','print pdf confirm kare']},
  plan:{first:['confirm task and create my result','ఫలితం తయారు చేయండి','काम की पुष्टि करके नतीजा बनाएं','task confirm chesi result tayaru cheyandi','kaam confirm karke natija banaye'],second:['confirm reviewed details and create results','వివరాలు చూశాను ఫలితం తయారు చేయండి','पाँच जानकारी जाँचकर नतीजा बनाने की पुष्टि करता हूँ','aidu vivaralu chusi result confirm chestunnanu','paanch details check karke natija confirm karta hun']},
  choose1:{first:['choose first draft','మొదటి డ్రాఫ్ట్ ఎంచుకోండి','पहला मसौदा चुनें','modati draft enchukondi','pehla draft chune'],second:['confirm option one','మొదటి ఎంపిక నిర్ధారించండి','पहले विकल्प की पुष्टि करें','modati empika nirdharinchandi','pehla option confirm kare']},
  choose2:{first:['choose second draft','రెండో డ్రాఫ్ట్ ఎంచుకోండి','दूसरा मसौदा चुनें','rendo draft enchukondi','dusra draft chune'],second:['confirm option two','రెండో ఎంపిక నిర్ధారించండి','दूसरे विकल्प की पुष्टि करें','rendo empika nirdharinchandi','dusra option confirm kare']},
  approve1:{first:['approve and save option one','మొదటి ఎంపిక ఆమోదించి సేవ్ చేయండి','पहला विकल्प मंज़ूर करके सहेजें','modati option approve chesi save cheyandi','pehla option manzoor karke save kare'],second:['confirm save option one','మొదటి ఎంపిక సేవ్ చేయడం నిర్ధారించండి','पहला विकल्प सहेजने की पुष्टि करें','modati option save confirm cheyandi','pehla option save confirm kare']},
  approve2:{first:['approve and save option two','రెండో ఎంపిక ఆమోదించి సేవ్ చేయండి','दूसरा विकल्प मंज़ूर करके सहेजें','rendo option approve chesi save cheyandi','dusra option manzoor karke save kare'],second:['confirm save option two','రెండో ఎంపిక సేవ్ చేయడం నిర్ధారించండి','दूसरा विकल्प सहेजने की पुष्टि करें','rendo option save confirm cheyandi','dusra option save confirm kare']},
  incomplete1:{first:['acknowledge missing context and approve and save option one','తెలియని వివరాలను అంగీకరించి మొదటి ఎంపిక ఆమోదించి సేవ్ చేయండి','छूटी जानकारी स्वीकार करके पहला विकल्प मंज़ूर और सहेजें','missing context accept chesi modati option approve save cheyandi','missing context accept karke pehla option approve save kare'],second:['confirm incomplete draft save option one','అసంపూర్ణ మొదటి ఎంపిక సేవ్ చేయడం నిర్ధారించండి','अधूरा पहला विकल्प सहेजने की पुष्टि करें','incomplete modati option save confirm cheyandi','incomplete pehla option save confirm kare']},
  incomplete2:{first:['acknowledge missing context and approve and save option two','తెలియని వివరాలను అంగీకరించి రెండో ఎంపిక ఆమోదించి సేవ్ చేయండి','छूटी जानकारी स्वीकार करके दूसरा विकल्प मंज़ूर और सहेजें','missing context accept chesi rendo option approve save cheyandi','missing context accept karke dusra option approve save kare'],second:['confirm incomplete draft save option two','అసంపూర్ణ రెండో ఎంపిక సేవ్ చేయడం నిర్ధారించండి','अधूरा दूसरा विकल्प सहेजने की पुष्टि करें','incomplete rendo option save confirm cheyandi','incomplete dusra option save confirm kare']}
 };
 const workExports={exportPdf:'savePdf',exportDoc:'saveFormatted',exportCopy:'copyResult',exportPrint:'printResult'};
 // Exact, short, deliberately stage-bound conversational aliases. No fuzzy
 // matching, generic yes, negated text, or change to save/export phrases.
 const workAliases={
  task:{second:['ఈ మాటలను నా పనిగా వాడండి','this is my task','use this as my task','yes this is my task','ఇదే నా పని','అవును ఇదే నా పని','ఇది నా పని','ఈ పని చేయండి','ఇదే పని చేయండి','ఇదే పని చెయ్యి','ఇదే పని చెయ్యండి','సరే ఇదే నా పని','ide naa pani','ide na pani','avunu ide naa pani','ide pani cheyandi','ye mera kaam hai','haan ye mera kaam hai','यही मेरा काम है','हाँ यही मेरा काम है']},
  question:{second:['ask my question','ఈ ప్రశ్న అడుగు','ఇదే నా ప్రశ్న','ide naa prashna','ee question adugu','यही मेरा सवाल है']},
  dynamicQuestion:{second:['ask my question','ఈ ప్రశ్న అడుగు','ఇదే నా ప్రశ్న','ide naa prashna','ee question adugu','यही मेरा सवाल है']},
  plan:{first:['పనిని నిర్ధారించి ఫలితం తయారు చేయండి','create my result','prepare the result','ఫలితం తయారు చేయండి','ఫలితం తయారు చెయ్యండి','ఫలితం తయారు చెయ్యి','రిజల్ట్ తయారు చేయండి','రిజల్ట్ ఇవ్వండి','రిజల్ట్ ఇవ్వు','result tayaru cheyandi','result ivvandi','నాకు ఫలితం తయారు చేయండి','नतीजा बनाएं'],second:['ఐదు వివరాలు చూసి ఫలితం తయారు చేయడం నిర్ధారిస్తున్నాను','i reviewed the details create the result','i checked the details create the result','వివరాలు చూసాను ఫలితం తయారు చేయండి','వివరాలు చూశాను ఫలితం తయారు చేయండి','అన్ని వివరాలు సరిగ్గా ఉన్నాయి ఫలితం ఇవ్వండి','details check chesanu result ivvandi','vivaralu chusanu result tayaru cheyandi','मैंने जानकारी जाँची नतीजा बनाएं']},
  choose1:{first:['choose option one','first draft','మొదటిది కావాలి','మొదటి డ్రాఫ్ట్ కావాలి','మొదటి ఆప్షన్','modatidi kavali','first option kavali','पहला वाला चाहिए'],second:['confirm first draft','మొదటిదే కావాలి','మొదటి డ్రాఫ్ట్ నిర్ధారించండి','మొదటి ఎంపికే కావాలి','modatide kavali','first option confirm','पहला ही चाहिए']},
  choose2:{first:['choose option two','second draft','రెండోది కావాలి','రెండో డ్రాఫ్ట్ కావాలి','రెండవ ఆప్షన్','rendodi kavali','second option kavali','दूसरा वाला चाहिए'],second:['confirm second draft','రెండోదే కావాలి','రెండో డ్రాఫ్ట్ నిర్ధారించండి','రెండో ఎంపికే కావాలి','rendode kavali','second option confirm','दूसरा ही चाहिए']}
 };
 const conversationalWords=v=>v.replace(/[,.!?।;:]+/gu,' ').replace(/\s+/g,' ').trim();
 const workMatches=(id,phase,value)=>!!workPhrases[id]&&(workPhrases[id][phase]?.includes(value)||workAliases[id]?.[phase]?.includes(conversationalWords(value)));
 const stopSpeech=v=>['stop','stop voice','cancel','cancel voice','no stop','do not save','don\'t save','do not save option one','do not save option two','don\'t save option one','don\'t save option two','సేవ్ చేయవద్దు','సేవ్ చేయొద్దు','save చేయొద్దు','save cheyaku','सेव मत करो','मत सहेजें','ఆపు','ఆపండి','ఇక ఆపండి','వద్దు','ఆపేయండి','aapu','aapandi','vaddu','band karo','रुको','बंद करो','रुकिए','नहीं चाहिए'].includes(v);
 const intakeCorrection=v=>['let me correct my task','change my task','tell my task again','నా పని మళ్ళీ చెప్తాను','నా పని మళ్లీ చెప్తాను','ఇది కాదు మళ్లీ చెప్తాను','malli cheptanu','naa pani malli cheptanu','फिर से अपना काम बताऊँगा','मेरा काम बदलना है'].includes(v);
 const nonTaskSpeech=value=>{const v=conversationalWords(value);return ['yes','yeah','ok','okay','no','sure','అవును','సరే','ఓకే','కాదు','హ్మ్','hmm','avunu','sare','kaadu','haan','ha','ठीक है','हाँ','नहीं'].includes(v)||Object.values(workPhrases).some(p=>p.first?.includes(v)||p.second?.includes(v))||Object.values(workAliases).some(p=>p.first?.includes(v)||p.second?.includes(v))};
 const languageSpeech=v=>{const choices={
  'english':'en-IN','english please':'en-IN','in english':'en-IN','please speak english':'en-IN','speak in english':'en-IN','ఇంగ్లీష్':'en-IN','ఇంగ్లీషు':'en-IN','ఇంగ్లీషులో':'en-IN','ఇంగ్లీషులో మాట్లాడండి':'en-IN','इंग्लिश':'en-IN','अंग्रेजी':'en-IN','अंग्रेज़ी':'en-IN',
  'telugu':'te-IN','telugu please':'te-IN','in telugu':'te-IN','please speak telugu':'te-IN','speak in telugu':'te-IN','telugu lo cheppu':'te-IN','తెలుగు':'te-IN','తెలుగూ':'te-IN','తెలుగులో చెప్పు':'te-IN','తెలుగులో మాట్లాడు':'te-IN','తెలుగు భాష':'te-IN','తెలుగులోనే':'te-IN','తెలుగులో':'te-IN','తెలుగులో మాట్లాడండి':'te-IN','తెలుగులో మాట్లాడుదాం':'te-IN','తెలుగులో మాట్లాడుకుందాం':'te-IN','telugu lo':'te-IN','telugu lo matladandi':'te-IN','तेलुगु':'te-IN','तेलुगू':'te-IN',
  'hindi':'hi-IN','hindi please':'hi-IN','in hindi':'hi-IN','please speak hindi':'hi-IN','speak in hindi':'hi-IN','हिंदी में बोलो':'hi-IN','हिंदी में बोलिए':'hi-IN','hindi mein bolo':'hi-IN','హిందీ':'hi-IN','హిందీలో':'hi-IN','హిందీలో మాట్లాడండి':'hi-IN','hindi me':'hi-IN','hindi mein':'hi-IN','हिंदी':'hi-IN','हिन्दी':'hi-IN','हिंदी में':'hi-IN','हिंदी में बात करें':'hi-IN'
 };const value=conversationalWords(v.normalize('NFC').toLowerCase());
 const exact=Object.prototype.hasOwnProperty.call(choices,value)?choices[value]:null;if(exact)return exact;
 // A person may repeat the same language name when unsure whether the mic heard it.
 // Never infer a choice from mixed languages, negation or a broader sentence.
 const parts=value.split(' ');if(parts.length<2||parts.length>3)return null;
 const matched=parts.map(part=>Object.prototype.hasOwnProperty.call(choices,part)?choices[part]:null);
 return matched[0]&&matched.every(item=>item===matched[0])?matched[0]:null};
 const explicitRestart=v=>['start a new task','start another task','change my task','edit my task','new task please','కొత్త పని మొదలుపెడదాం','ఇంకో పని చేద్దాం','నా పనిని మార్చండి','నా పని మార్చాలి','kotha pani cheddam','inko pani cheddam','naya kaam shuru kare','नया काम शुरू करें','मेरा काम बदलें'].includes(v)||/^(?:(?:wait|hold on|stop|pause)[, ]+.{0,100}\b(?:another|different|new)\s+task\b|(?:i (?:have|want|need)|let(?:'s| us) (?:do|start))\s+(?:another|different|a new)\s+task\b|(?:సరే[, ]*)?(?:అది కాసేపు ఆపు|ఇంకో పని|మరో పని|కొత్త పని)(?:\s|[,.!?]|$)|(?:theek hai[, ]*)?(?:dusra|naya) kaam\b|(?:ठीक है[, ]*)?(?:दूसरा|नया) काम)/iu.test(v);
 const switchLanguageSpeech=v=>{
  const forms={'switch to english':'en-IN','speak in english':'en-IN','ఇంగ్లీషులో మాట్లాడండి':'en-IN','ఇంగ్లీషులో మాట్లాడుదాం':'en-IN','english lo matladandi':'en-IN','अंग्रेज़ी में बात करें':'en-IN',
  'switch to telugu':'te-IN','speak in telugu':'te-IN','తెలుగులో మాట్లాడండి':'te-IN','తెలుగులో మాట్లాడుదాం':'te-IN','telugu lo matladandi':'te-IN','तेलुगु में बात करें':'te-IN',
  'switch to hindi':'hi-IN','speak in hindi':'hi-IN','హిందీలో మాట్లాడండి':'hi-IN','హిందీలో మాట్లాడుదాం':'hi-IN','hindi lo matladandi':'hi-IN','हिंदी में बात करें':'hi-IN'};
  return Object.prototype.hasOwnProperty.call(forms,v)?forms[v]:null
 };
 const workPhraseIndex=()=>lang()==='te-IN'?(introLang.value==='te'&&introScript.value==='roman'?3:1):lang()==='hi-IN'?(introLang.value==='hi'&&introScript.value==='roman'?4:2):0;
 function fixedDisplay(id){const language=lang(),value=localizedGuideAnswers[id]?.[language]||answers[id]||'';return [3,4].includes(workPhraseIndex())?romanizeNative(value,language):value}
 function scopeMessage(){return fixedDisplay('work_scope_retry')}
 function workPromptText(hf,phase){
  let list=[];if(hf.switchPending)list=[({ 'en-IN':'English','te-IN':'తెలుగు','hi-IN':'हिन्दी'})[hf.switchPending]+' / '+(lang()==='te-IN'?(workPhraseIndex()===3?'Ide bhasha':'ఇదే భాష'):lang()==='hi-IN'?(workPhraseIndex()===4?'Yahi bhasha':'यही भाषा'):'Keep current language')];else if(hf.languagePending)list=['English / తెలుగు / हिन्दी'];else if(phase==='confirm'&&hf.intent)list=[workPhrases[hf.intent].second[workPhraseIndex()]];
  else if(hf.detail)list=[fixedDisplay('work_detail_'+hf.detail.id)];
  else if(hf.intake)list=[lang()==='te-IN'?(workPhraseIndex()!==3?'కార్యను అడగండి లేదా మీ పని గురించి చెప్పండి. 12 సెకన్ల లోపు మాట్లాడండి.':'Karya ni adugandi leda mee pani gurinchi cheppandi. 12 seconds lopu maatladandi.'):lang()==='hi-IN'?(workPhraseIndex()!==4?'कार्य के बारे में पूछें या अपना काम बताएं। 12 सेकंड से कम बोलें।':'Karya se pooche ya apna kaam bataye. 12 seconds se kam bolein.'):'Ask about KARYA or tell us your actual digital task. Keep it under 12 seconds.'];
  else if(stageView===1)list=[workPhrases.plan.first[workPhraseIndex()]];
  else if(stageView===2)list=[workPhrases.choose1.first[workPhraseIndex()],workPhrases.choose2.first[workPhraseIndex()]];
  else if(stageView===3){const id=workApprovalIntent();if(id)list=[workPhrases[id].first[workPhraseIndex()]]}
  else if(stageView===4)list=Object.keys(workExports).filter(id=>!$('#'+workExports[id])?.disabled&&$('#'+workExports[id])).map(id=>workPhrases[id].first[workPhraseIndex()]);
  text(workPrompt,list.map(s=>'“'+s+'”').join('\n'));show(workPrompt,!!hf.work&&!!list.length);if(floating)renderFloating()
 }
 function workApprovalIntent(){const i=run?.options?.findIndex(o=>o.id===selected);if(i!==0&&i!==1)return null;const o=run.options[i];return (needsContext(o)?'incomplete':'approve')+(i+1)}
 function workSnapshot(){return JSON.stringify({stage:stageView,goal:$('#goal').value,revision:goalRevision,voice:voicePending,typed:$('#typedConfirmed').checked,confirmed:$('#voiceConfirmed').checked,fields:reviewStates(),dirty:scriptDirty,roman:$('#romanGoal').value,writing:scriptView,mode:mode.value,output:$('#outputLang').value,research:$('#researchQuery').value,consent:$('#researchConsent').checked,researchKind:$('#researchKind').value,workshop:workshopRecord(),workshopReady:workshopReady(),run:run?.id,head:run?.head,selected,context:$('#contextAcknowledged').checked,fail:$('#fail').checked,receipt:run?.receipt?.sha256,variant:coachDisplayedTranslation?.variant?.sha256||null,translationReviewed:coachDisplayedTranslation?.reviewed||false,resultLanguage:resultSpeechLanguage})}
 function workRunLock(){return run?run.id+'|'+run.head+'|'+(selected||''):null}
 function extractWorkQuestion(value){const m=value.trim().match(/^(?:ask\s+karya|కార్యను అడగండి|కార్యను అడుగు|कार्य से पूछें|कार्य से पूछो|karya ni adugandi|karya ni adugu|karya se pooche|karya se pucho)(?:\s*:\s*|\s+)(.{3,450})$/iu);if(m)return m[1].trim();
  // Explicit product-capability question framing only, never arbitrary tasks.
  return /^(?:(?:what|how|why|can|does|is|will|which)\b.{0,80}\bkarya\b|కార్య(?:లో|తో|కు)?\s+.{0,120}(?:ఏం|ఏమి|ఏవి|ఏది|ఏ\s|ఎలా|కుదురుతుందా|ఉన్నాయా|ఉన్నాయి)|कार्य(?: में| से)?\s+.{0,120}(?:क्या|कैसे|कौन)|karya\b.{0,100}(?:enti|ela|em|kya|kaise))/iu.test(value.trim())?value.trim():null
 }
 function productFaq(v){
  const s=conversationalWords(v.replace(/[-–—]/gu,' '))
   .replace(/^(?:కార్య|karya) (?=నీ పని |నువ్వు )/u,'');

  if(/^(?:how (?:long can i (?:talk|speak|record)|much can i say)|ఎంతసేపు మాట్లాడవచ్చు|कितनी देर बोल सकते हैं|(?:పెద్దగా )?(?:అది )?(?:recording|రికార్డింగ్) (?:చెప్తే |చెప్పితే )?(?:పెద్దగా చెప్తే )?చేయలేవా(?: పెద్ద text చెప్తే)?|(?:ఈ |కార్యలో )?(?:recording|రికార్డింగ్) (?:limit|లిమిట్) (?:ఎంత|ఏంటి)|how long can i speak to karya)$/u.test(s))
   return 'voice_limit';

  if(/^(?:(?:నాకు )?(?:సరే )?(?:దీని గురించి (?:ఇంకా )?అర్థం కాలే(?:దు)? )?(?:ఒకసారి )?(?:full details|ఫుల్ డీటెయిల్స్|వివరం) ?గా (?:చెప్తావా|చెబుతావా|చెప్పవా) (?:కార్య|karya) గురించి|(?:కార్య|karya) గురించి (?:వివరంగా |full details గా )?చెప్ప(?:ు|ండి)|(?:karya|కార్య) gurinchi (?:cheppu|cheppandi)|tell me more about karya|karya ke baare mein batao|कार्य के बारे में बताओ)$/u.test(s))
   return 'more_details';

  if(/^(?:అసలు )?(?:నీ పని (?:ఏంది|ఏంటి|ఏమిటి)|(?:నువ్వు (?:ఏం|ఏమి|ఏమేం)|నువ్వేం) చేస్తావ(?:ు|్)|మీరు (?:ఏం|ఏమి) చేస్తారు|నువ్వు (?:ఎలా|ఎప్పుడు) పని ?చేస్తావు|(?:కార్య|karya|ఇది) (?:ఎలా|ఎప్పుడు) పని ?చేస్తుంది|కార్యను (?:ఎలా|ఎప్పుడు) వాడాలి|(?:కార్య|karya) (?:ఎలా|ఎప్పుడు) (?:work|వర్క్) చేస్తుంది)$/u.test(s))
   return 'welcome';

  if(/^(?:(?:asalu )?nee pani (?:enti|endi)|nuvvu (?:em|emi) chesth?avu|(?:idhi|idi|karya) (?:ela|eppudu) (?:pani|work) ?chesth?undi|आप क्या करते हैं|तुम क्या करते हो|(?:कार्य|ये|यह|karya) (?:कैसे|कब) काम करता है|aap kya karte hain|tum kya karte ho|(?:karya|yeh?) (?:kaise|kab) kaam karta hai|what do you do|how can you help me|when should i use karya|(?:how|when) (?:does (?:this|it|karya) work|do you work|can i use karya))$/u.test(s))
   return 'welcome';

  return null;
 }

 function intakeIntent(v,raw){
  const q=extractWorkQuestion(v);

  // Fixed answers are local, read-only decisions.
  if(knownFaq(v)||(q&&knownFaq(normalize(q))))
   return 'question';

  // Retain the existing explicitly framed scoped-help path.
  if(q&&q!==v)return 'dynamicQuestion';

  const s=conversationalWords(v);

  // A request to create something remains a task, even when
  // the quoted subject happens to describe KARYA.
  if(/^(?:(?:can|could|would) you (?:please )?(?:help me )?|please )?(?:write|draft|prepare|make|create|design|plan|summarize|translate)\b/u.test(s)||
     /[?।.!]\s*(?:write|draft|prepare|make|create|design|translate)\b/u.test(v)||
     / (?:लिख|बना|तैयार कर) सकते हैं$/u.test(s)||
     / (?:రాయండి|రాయి|తయారు చెయ్యి|తయారు చేయండి|కావాలి|बनाओ|बनाएं|लिखो|tayaru cheyi|banao|likho)$/u.test(s))
   return 'task';

  if(q)return 'dynamicQuestion';

  // Never infer an action from an unresolved question.
  if(!s||/[?？]/u.test(raw)||
     /^(?:(?:how|why|what|when|who|which|where|can you|could you|kaise|kya|kab|ela|enti)\b|(?:ఎలా|ఏమిటి|ఏంటి|ఎప్పుడు|ఎందుకు|क्या|कैसे|कब) )/u.test(s)||
     /(?:ఏంటి|ఏంది|ఎలా|ఎప్పుడు|చేస్తావా|చెప్తావా|చేయలేవా|क्या है|कैसे होगा)$/u.test(s))
   return null;

  const task=/\b(?:i need|we need|i have|we have|i want|help me with|deadline|tomorrow|title for|remind me|organize|compare|build|give me|schedule|outline|checklist|draft|report|email|letter|message|plan|project|presentation|slides?|meeting|interview|assignment|resume|budget|proposal|agenda|kavali|chahiye|cheyyi|kar do)\b|కావాలి|చేయాలి|సిద్ధం|తయారు|చెయ్యి|రాయాలి|ప్లాన్|ప్రాజెక్ట్|ప్రెజెంటేషన్|లేఖ|జాబితా|డ్రాఫ్ట్|ఇంటర్వ్యూ|చెక్‌లిస్ట్|चाहिए|बनाना|करना है|कर दो|योजना|प्रोजेक्ट|प्रस्तुति|पत्र|सूची|मसौद|रिपोर्ट/u;

  return task.test(s)?'task':null;
 }

 function clarifyIntake(hf){
  if(handsfree!==hf)return;

  if(hf.lock!==workSnapshot()||hf.clarified){
   pauseHandsfree(
    'Voice paused. Check your task or type it. Nothing was applied.'
   );
   return;
  }

  hf.clarified=true;
  hf.scopeRecoveryLock=hf.lock;
  hf.intent=hf.first=hf.heard=hf.lock=hf.readbackMessage=null;
  hf.taskReadback=false;
  hf.lastFaq=true;

  resetTurn();

  // Reuse existing localized, bounded recovery machinery.
  return recoverWork(hf,'ask','work_scope_retry');
 }
 function eligibleWorkIntent(value,hf){
  if(hf.detail)return 'detail';
  if(floating&&hf.intake)return intakeIntent(value,hf.first);
  if(hf.intake){const q=extractWorkQuestion(value);return knownFaq(value)||(q&&knownFaq(normalize(q)))?'question':q?'dynamicQuestion':'task'}
  let ids=stageView===1?['plan']:stageView===2?['choose1','choose2']:stageView===3?[workApprovalIntent()].filter(Boolean):stageView===4?Object.keys(workExports):[];
  const id=ids.find(i=>workMatches(i,'first',value));if(!id)return null;
  if(id==='plan'&&(scriptDirty||(!hf.taskHeard&&!reviewMatchesGuideTask())||!$('#goal').value.trim()))return null;
  if(id.startsWith('choose')&&hf.choicesHeard!==run?.id+'|'+run?.head)return null;
  if((id.startsWith('approve')||id.startsWith('incomplete'))&&(!hf.reviewHeard||hf.reviewHeard!==workRunLock()||!reviewMatchesPlan()||run?.receipt||$('#fail').checked))return null;
  if(workExports[id]&&(!run?.receipt||!run.valid_chain||hf.resultHeard!==workRunLock()||!$('#'+workExports[id])||$('#'+workExports[id]).disabled||resultNavigationBusy()))return null;
  return id
 }
 let handsfree=null,handsfreeTimer=null,vad=null;
 const foreground=()=>document.visibilityState==='visible'&&document.hasFocus();
 const handsfreeReady=()=>on&&voiceAvailable&&!saarasExhausted&&!!(window.AudioContext||window.webkitAudioContext)&&!!navigator.mediaDevices?.getUserMedia&&!!window.MediaRecorder;
 function releaseVad(){if(vad){clearInterval(vad.interval);try{vad.source.disconnect();vad.analyser.disconnect()}catch(_){}vad=null}}
 function releaseHandsfree(){clearTimeout(handsfreeTimer);handsfreeTimer=null;releaseVad();if(handsfree){clearTimeout(handsfree.sessionTimer);if(handsfree.workUrl)URL.revokeObjectURL(handsfree.workUrl);handsfree.context.close().catch(()=>{});handsfree=null}show(workPrompt,false);text(handsfreeState,'');if(floating){floating=false;showFloatNotice();on=false;show(body,false);shell.dataset.guideOn='false'}}
 function pauseHandsfree(message='Hands-free guide is paused. Use the on-screen controls to continue.'){if(!handsfree)return;cancel();note(message);refresh()}
 function queueHandsfree(phase){const hf=handsfree;if(!hf)return;if(hf.scopeRecoveryLock&&hf.scopeRecoveryLock!==workSnapshot()){pauseHandsfree('The task changed. No voice action was applied.');return}clearTimeout(handsfreeTimer);
  if(hf.turns>=maxTurns(hf)){pauseHandsfree('Voice guide limit reached. Check the displayed words and use the on-screen controls.');return}
  if(!foreground()||!handsfreeReady()||blocked()){pauseHandsfree();return}
  handsfreeTimer=setTimeout(()=>{if(handsfree!==hf)return;if(!foreground()||!handsfreeReady()||blocked()||active()||!audio.paused||!voiceAudio.paused){pauseHandsfree();return}startMic(phase)},hf.work?750:350)
 }
 function startVad(acquired,turn,phase){const hf=handsfree;if(!hf||hf.context.state!=='running')throw new Error('Unavailable microphone detection');const source=hf.context.createMediaStreamSource(acquired),analyser=hf.context.createAnalyser();analyser.fftSize=1024;source.connect(analyser);const buffer=new Float32Array(analyser.fftSize),started=performance.now();let voiced=0,lastVoice=0;
  const interval=setInterval(()=>{if(handsfree!==hf||!foreground()||capture!==turn||turn.rec.state!=='recording'){if(vad?.interval===interval)releaseVad();if(handsfree===hf&&!foreground())pauseHandsfree();return}try{analyser.getFloatTimeDomainData(buffer);const rms=Math.sqrt(buffer.reduce((sum,x)=>sum+x*x,0)/buffer.length);const now=performance.now();if(rms>.025){voiced++;lastVoice=now}if(voiced>=3&&now-lastVoice>=900){turn.send=true;turn.rec.stop()}else if(now-started>=7000&&voiced<3){turn.send=false;turn.reason='quiet';turn.rec.stop()}}catch(_){pauseHandsfree()}},100);
  vad={source,analyser,interval};
  text(handsfreeState,hf.work?(hf.switchPending?'Repeat the requested language to confirm, or say keep current language.':hf.languagePending?'Choose a conversation language: Telugu, Hindi or English.':hf.intake&&phase==='ask'?'Listening. Speak one short question or task; silence stops recording.' :stageView>=3?'Say the exact phrase shown to continue; ordinary yes does not approve.':'Say the confirmation shown, or a clear equivalent. Ordinary yes does not approve.'):phase==='confirm'?'Check the displayed words. Say “Use these words” or stop and edit them.':'Listening. Speak one short question or task; silence stops recording.');if(hf.work)workPromptText(hf,phase);
 }
 const aiBox=$('#guideAiControls'),aiAsk=$('#guideAskAi'),aiOutput=$('#guideAiAnswer'),aiProof=$('#guideAiProof'),aiSpeak=$('#guideAiSpeak'),aiContext=$('#guideAiContext'),aiContextLabel=$('#guideAiContextLabel'),addDetail=$('#guideAddDetail'),skipDetail=$('#guideSkipDetail');
 const aiLeft=()=>Math.max(0,Math.min(3-aiTurns,guideAiRemaining??3));
 const clearAi=()=>{confirmedWords=null;aiAnswer=null;aiToken=null;aiLanguage=null;detailField=null;detailGoal=null;aiContext.checked=false;show(aiOutput,false);show(aiProof,false);show(aiSpeak,false);show(addDetail,false);show(skipDetail,false);show(aiBox,false)};
 function renderAi(){if(!aiAnswer)return;let value=aiAnswer;const roman=floating?[3,4].includes(workPhraseIndex()):introScript.value==='roman';if(roman&&lang()===aiLanguage&&['te-IN','hi-IN'].includes(aiLanguage))value=romanizeNative(aiAnswer,aiLanguage);text(aiOutput,value);show(aiOutput);show(aiSpeak,!!aiToken&&lang()===aiLanguage)}
 const lang=()=>handsfree?.language||({en:'en-IN',te:'te-IN',hi:'hi-IN'}[introLang.value]||'en-IN');
 const stageAnswer=()=>({0:'welcome',1:'tell',2:'choose',3:'review',4:'result'}[stageView]||'welcome');
 const note=m=>{text(status,m);if(floating||floatMessage)renderFloating()};
 const active=()=>starting||!!capture||pending;
 const blocked=()=>busy||speechBusy||manualStarting||!!recorder||resultNavigationBusy();
 function stopTracks(){if(stream){stream.getTracks().forEach(t=>t.stop());stream=null}}
 function stopAudio(){audio.pause();voiceAudio.pause()}
 function cancel(){epoch++;releaseHandsfree();clearTimeout(timer);timer=null;if(capture){capture.send=false;try{if(capture.rec.state!=='inactive')capture.rec.stop()}catch(_){}capture=null}stopTracks();starting=false;pending=false;stopAudio()}
 function resetTurn(){words.value='';heard=null;command=null;confirmedWords=null;show(apply,false);show(useTask,false);show(addDetail,false);show(aiBox,false);note('')}
 function displayAnswer(id){chosen=id;text($('#guideAnswer'),floating?fixedDisplay(id):answers[id]||fixedDisplay(id));show($('#guideAnswer'));show(listen);show($('#guideAudioNote'));audio.pause();show(audio,false);refresh()}
 function refresh(){const available=on&&!active()&&!blocked()&&!handsfree;
  show($('#guideHandsFreeControls'),on);handsfreeButton.disabled=handsfree?.work||(!handsfree&&(!available||!handsfreeReady()));handsfreeButton.setAttribute('aria-pressed',String(!!handsfree&&!handsfree.work));text(handsfreeButton,handsfree&&!handsfree.work?'Stop hands-free guide':'Start hands-free guide');
  workButton.disabled=!!handsfree&&!handsfree.work||(!handsfree&&(!available||!handsfreeReady()));workButton.setAttribute('aria-pressed',String(!!handsfree?.work));text(workButton,handsfree?.work?'Stop voice-led work':'Start voice-led work');
  mic.disabled=!on||!voiceAvailable||saarasExhausted||!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder||starting||pending||blocked();
  if(capture)mic.disabled=false;if(handsfree)mic.disabled=true;
  text(mic,capture?'Stop and show text':stageView===0?'Record question':'Record command');
  words.disabled=active()||!!handsfree;confirm.disabled=!available||!words.value.trim();
  apply.disabled=!available;useTask.disabled=!available;$('#guideSpeakTask').disabled=!available||!voiceAvailable||saarasExhausted;$('#guideTypeTask').disabled=!available;
  const key=chosen+'|'+lang();listen.disabled=!available||!chosen||(!cache.has(key)&&(!voiceAvailable||bulbulExhausted));
  const actual=!!run&&run.mode!=='demo'&&(stageView===2||stageView===3||stageView===4);show(listenCurrent,actual);
  text(listenCurrent,stageView===4?'Listen to result summary · Bulbul v3':'Listen to draft choices · Bulbul v3');
  const spokenLang=stageView===4?(resultSpeechLanguage||selectedReplyLanguage()):lang(),liveKey=run?run.id+'|'+run.head+'|'+spokenLang:'';listenCurrent.disabled=!available||!voiceAvailable||(bulbulExhausted&&!(cachedReply===liveKey&&audioUrl));
  const contextReady=stageView===1&&reviewMatchesGuideTask()&&!!$('#goal').value.trim();show(aiContextLabel,contextReady);if(!contextReady)aiContext.checked=false;
  show(aiBox,!!confirmedWords&&!command&&!detailField);aiAsk.disabled=!available||!voiceAvailable||!confirmedWords||aiLeft()===0;aiContext.disabled=!available;
  text($('#guideAiLimit'),aiLeft()===0?'Guide AI limit reached. Fixed guide answers are still available.':'');
  aiSpeak.disabled=!available||!aiToken||lang()!==aiLanguage||(!cache.has('ai:'+aiToken)&&(!voiceAvailable||bulbulExhausted));addDetail.disabled=!available;show(skipDetail,!!detailField);skipDetail.disabled=!available;if(aiAnswer)renderAi();
  if(on&&!voiceAvailable&&!status.textContent)note('Live voice is unavailable. Use the guide choices or type your task.');renderFloating();
 }
 function stage(v){const transition=v!==stageView&&handsfree?.work&&handsfree.expected===v&&foreground();if(v!==stageView){if(transition){handsfree.expected=null;handsfree.suspended=false;handsfree.intent=null;handsfree.reviewHeard=null;handsfree.choicesHeard=null;}else cancel();resetTurn();clearAi()}stageView=v;shell.dataset.guideOn=String(on);show(body,on);show($('#guideFAQ'),stageView===0);show($('#guideStageText'),stageView===0);show($('.guide-actions'),stageView<=1);text($('#guideStageText'),stageView===0?'Ask about KARYA or tell us the task you are putting off.':answers[stageAnswer()]);if(on)displayAnswer(stageAnswer());refresh();if(transition)scheduleWorkStage(handsfree)}
 toggle.onclick=()=>{on=!on;if(!on){cancel();resetTurn();clearAi();chosen=null;show(audio,false);show($('#guideAnswer'),false);show(listen,false);show($('#guideAudioNote'),false)}else displayAnswer(stageAnswer());shell.dataset.guideOn=String(on);toggle.setAttribute('aria-expanded',String(on));text(toggle,on?'Voice guide · ON':'Voice guide · OFF');show(body,on);if(!on&&view>0)requestAnimationFrame(()=>scrollStageTop());refresh()};
 document.querySelectorAll('[data-guide-answer]').forEach(b=>b.onclick=()=>{if(on&&!active()&&!handsfree){resetTurn();clearAi();displayAnswer(b.dataset.guideAnswer)}});
 words.oninput=()=>{confirmedWords=null;command=null;show(apply,false);show(useTask,false);show(addDetail,false);note('');refresh()};
 function normalize(v){return v.toLowerCase().trim().replace(/[.!?।,;:]+$/u,'').replace(/\s+/g,' ')}
 const is=(value,phrases)=>phrases.includes(value);
 function faq(v){
  if(/^(?:what is this|what is it|how do i use it|how to use it|how does this work|ఇది ఏంటి|ఇది ఏమిటి|ఇది ఎలా వాడాలి|ఇది ఎలా పనిచేస్తుంది|idi enti|idi emiti|idi ela vadali|idi ela vaadali|idhi enti|idhi ela vaadali|idi em chestundi|ये क्या है|यह क्या है|इसे कैसे इस्तेमाल करें|इसे कैसे यूज़ करें|ye kya hai|yeh kya hai|ise kaise use kare|isse kaise use kare|ye kaise kaam karta hai)$/iu.test(v))return 'welcome';
  if(/(?:\b(?:explain simply|explain again|simple words|simpler|malli cheppandi|malli cheppu|simple ga cheppandi|simple ga cheppu|phir samjhao|simple mein samjhao|dobara batao)\b|సులభంగా|మళ్లీ చెప్ప|మళ్ళీ చెప్ప|सरल|फिर समझा)/u.test(v))return 'simple';
  if(/(?:\b(?:language|languages|telugu|hindi|english)\b|భాష|తెలుగు|హిందీ|भाषा|तेलुगु|हिंदी)/u.test(v)&&/(?:\?|which|what|support|ఏ|ఏవి|భాష|कौन|क्या)/u.test(v))return 'languages';
  if(/(?:\b(?:credit|credits|cost|free|price)\b|క్రెడిట్|ఉచితం|డబ్బు|क्रेडिट|मुफ़्त|पैसे)/u.test(v))return 'credits';
  if(/(?:\b(?:save|download|pdf|approve|approval)\b|సేవ్|డౌన్‌లోడ్|ఆమోద|पीडीएफ|सहेज|मंज़ूर)/u.test(v))return 'approve';
  if(/(?:\b(?:details|deadline|context|requirements|information)\b|వివర|గడువు|సమయం|जानकारी|विवरण|समयसीमा)/u.test(v))return 'details';
  if(/(?:\b(?:karya|what can you do|how do you work|what do you do|how does it work)\b|కార్య|कार्य)/u.test(v))return 'welcome';
  return null;
 }
 function knownFaq(original){
  original=original.replace(/[,.!?।;:]+/gu,' ').replace(/\s+/g,' ').trim();
  if(floating){const id=productFaq(original);if(id)return id}
  const phrases={
   more_details:/^(?:more details|tell me more|give me more details|explain in more detail|ఇంకా వివరంగా చెప్పండి|ఇంకొంచెం వివరంగా చెప్పు|మరిన్ని వివరాలు చెప్పండి|ఇంకా చెప్పు|ఇంకొంచెం చెప్పు|ఇంకా ఏమేం చేయగలవు|inka details cheppu|inka vivaranga cheppu|inka cheppu|और विस्तार से बताएं|और बताओ|aur details batao)$/iu,
   examples:/^(?:give (?:me )?(?:some )?examples|show (?:me )?(?:some )?examples|can you give (?:me )?(?:some )?examples|what are (?:some )?examples|what can i use karya for|ఉదాహరణలు చెప్పండి|ఉదాహరణలు చెప్పు|కొన్ని ఉదాహరణలు ఇవ్వండి|ఉదాహరణ ఇవ్వు|ఉదాహరణలు ఇవ్వు|examples ivvu|examples cheppu|examples cheppandi|కొన్ని examples చెప్పు|उदाहरण बताएं|उदाहरण बताओ|कुछ उदाहरण दो|examples batao|examples bataiye)$/iu,
   details:/^(?:what (?:details|information) (?:do you need|should i give|should i provide)|what should i (?:say|tell you|give you)|what input do you need|how should i describe my task|ఏ వివరాలు చెప్పాలి|నేను ఏమి చెప్పాలి|ఏ ఇన్‌పుట్ ఇవ్వాలి|em cheppali|emi cheppali|ఏం చెప్పాలి|क्या जानकारी चाहिए|मुझे क्या बताना है|क्या इनपुट देना है|kya batana hai|kya details chahiye)$/iu,
   output:/^(?:what (?:will i get|do i get|results will i get|output will i get|output do you give|output do you provide)|what does karya give me|what will karya create|నాకు ఏమి వస్తుంది|నాకు ఏం వస్తుంది|ఏ ఫలితం వస్తుంది|output ఏంటి|naku em vastundi|naku emi vastundi|मुझे क्या मिलेगा|क्या नतीजा मिलेगा|क्या आउटपुट मिलेगा|mujhe kya milega|kya output milega)$/iu,
   welcome:/^(?:what can you do|what can you help me with|what can karya do|what is karya|what does karya do|how do you work|how does karya work|కార్య ఏం చేస్తుంది|కార్య ఏమి చేస్తుంది|కార్య ఏం చేయగలదు|నువ్వు ఏం చేయగలవు|నువ్వు ఏమేం చేయగలవు|ఏం ఏం చేయగలవు|నువ్వు నాకు ఎలా సహాయం చేస్తావు|ఏ పనులు చేస్తావు|ఎలాంటి పనులు చేస్తావు|నువ్వు ఎలాంటి పనులు చేయగలవు|karya em chestundi|कार्य क्या करता है|आप क्या कर सकते हैं|karya kya karta hai)$/iu
  };for(const [id,re] of Object.entries(phrases))if(re.test(original))return id;
  return faq(original)&&(/^(?:what is this|what is it|what can karya do|what is karya|what does karya do|how do i use karya|how does karya work|కార్య ఏంటి|కార్య ఏమిటి|कार्य क्या है|karya enti|karya kya hai|how do i use it|how does this work|explain simply|explain again|which languages|which languages are supported|do live calls use credits|how do i save|what details should i give|ఇది ఏంటి|ఇది ఏమిటి|ఇది ఎలా వాడాలి|సులభంగా చెప్పండి|మళ్లీ చెప్పండి|idi enti|idi emiti|idi ela vadali|idi ela vaadali|malli cheppu|simple ga cheppu|ये क्या है|यह क्या है|इसे कैसे इस्तेमाल करें|सरल शब्दों में समझाएं|फिर समझाओ|ye kya hai|yeh kya hai|ise kaise use kare|phir samjhao)$/iu.test(original))?faq(original):null
 }
 function recognize(v){
  if(stageView===1&&is(v,['continue and create results','create my result','create results','continue create my result','ఫలితాలు తయారు చేయండి','ఫలితం తయారు చేయండి','results create cheyandi','result create chey','नतीजा बनाएं','नतीजा तैयार करें']))return {id:'continue',label:'Continue to create results'};
  if(stageView===2||stageView===3){
   if(is(v,['choose first','choose first draft','choose option one','first draft','option one','మొదటి డ్రాఫ్ట్ ఎంచుకోండి','మొదటి ఎంపిక','modati draft enchukondi','पहला मसौदा चुनें','पहला विकल्प']))return {id:'choose',index:0,label:'Review first draft'};
   if(is(v,['choose second','choose second draft','choose option two','second draft','option two','రెండో డ్రాఫ్ట్ ఎంచుకోండి','రెండవ ఎంపిక','rendo draft enchukondi','दूसरा मसौदा चुनें','दूसरा विकल्प']))return {id:'choose',index:1,label:'Review second draft'};
   if(stageView===3&&is(v,['approve and save result','approve and save this draft','approve and save','ఈ డ్రాఫ్ట్‌ను ఆమోదించి సేవ్ చేయండి','ఆమోదించి సేవ్ చేయండి','approve chesi save cheyandi','इस मसौदे को मंज़ूर करके सहेजें','मंज़ूर करके सहेजें']))return {id:'approve',label:'Go to Approve & save'};
  }
  if(stageView===4){
   const phrases={savePdf:['save as pdf','download pdf','pdf save cheyandi','pdf డౌన్‌లోడ్ చేయండి','పిడిఎఫ్ సేవ్ చేయండి','पीडीएफ डाउनलोड करें','पीडीएफ सहेजें'],saveFormatted:['download formatted document','download document','డాక్యుమెంట్ డౌన్‌లోడ్ చేయండి','document download cheyandi','दस्तावेज़ डाउनलोड करें'],copyResult:['copy text','టెక్స్ట్ కాపీ చేయండి','text copy cheyandi','टेक्स्ट कॉपी करें'],printResult:['save as print pdf','print pdf','ప్రింట్ pdf','प्रिंट पीडीएफ']};
   for(const [id,list] of Object.entries(phrases))if(is(v,list))return {id:'export',target:id,label:'Use selected export'};
  }
  return null;
 }
 confirm.onclick=()=>{if(!on||active()||blocked()||!words.value.trim())return;const value=normalize(words.value);confirmedWords=words.value.trim();if(/^(?:don't save|do not save|no|save cheyaku|సేవ్ చేయవద్దు|సేవ్ చేయొద్దు|मत सहेजें|सेव मत करो)$/iu.test(value)){command=null;confirmedWords=null;show(apply,false);show(useTask,false);show(addDetail,false);note('No action taken. Nothing was saved.');refresh();return}if(detailField&&stageView===1&&detailGoal===$('#goal').value){command=null;show(apply,false);show(useTask,false);show(addDetail);note('Check this detail and add it to your task if correct.');refresh();return}command=recognize(value);show(apply,!!command);show(useTask,stageView<=1);if(command){show(aiBox,false);text(apply,command.label);note('Check the recognized command. Tap to apply it.');return}const id=faq(value);if(id){displayAnswer(id);note('Guide answer ready.')}else note('I only answer KARYA help topics and clear commands. Choose a help topic or tell us your task.');refresh()};
 apply.onclick=()=>{if(!on||active()||blocked()||!command)return;const cmd=command;command=null;show(apply,false);
  if(cmd.id==='choose'){const card=$$('#cards .option')[cmd.index];if(card&&!card.disabled){card.click();return}}
  if(cmd.id==='continue'&&stageView===1){if(!$('#plan').disabled&&reviewMatchesGuideTask()){guidePlanToken=epoch;$('#plan').click();return}note('Review and confirm your task first.');navigate($('#goalEditor'));return}
  if(cmd.id==='approve'&&stageView===3){note('Tap Approve & save result on screen to confirm.');$('#execute').scrollIntoView({block:'center'});$('#execute').focus({preventScroll:true});return}
  if(cmd.id==='export'&&stageView===4){const b=$('#'+cmd.target);if(b&&!b.disabled){b.click();note('Export requested. Use the browser download or print controls if prompted.');return}note('Review the displayed result before exporting.');return}
  note('That command is not available in this step. Use the on-screen controls.');
 };
 function $$(sel){return [...document.querySelectorAll(sel)]}
 function reviewMatchesGuideTask(){return voicePending?voiceReviewReady():$('#typedConfirmed').checked}
 useTask.onclick=()=>{if(!on||active()||blocked()||!words.value.trim()||stageView>1)return;adoptGuideWords(words.value.trim(),heard,false)};
 function adoptGuideWords(value,d,work){if(!work)cancel();resetTurn();editTask();if(d){replyLanguage=d.reply_language||lang();setInputSource('voice');acceptVoiceTranscript(d,d.language||lang());if(value!==d.transcript){$('#goal').value=value;$('#goal').dispatchEvent(new Event('input'));retainOriginalHeard(d.transcript,value);refreshCharacterCounts()}}else{clearVoiceReview();setInputSource('text');$('#goal').value=value;$('#goal').dispatchEvent(new Event('input'));document.body.dataset.input='text';$('#goal').focus()}note('Review the task details before continuing.') }
 $('#guideSpeakTask').onclick=()=>{if(!on||active()||blocked())return;cancel();resetTurn();editTask();$('#voiceTask').click()};
 $('#guideTypeTask').onclick=()=>{if(!on||active()||blocked())return;cancel();resetTurn();editTask();$('#typeTask').click()};
 mic.onclick=()=>startMic(null);
 async function startMic(phase){if(!on||(!phase&&handsfree))return;if(capture){if(capture.rec.state==='recording'){capture.send=true;clearTimeout(timer);timer=null;capture.rec.stop()}return}
  if(active()||blocked()||!voiceAvailable||saarasExhausted)return;const hf=phase&&handsfree;if(hf?.scopeRecoveryLock&&hf.scopeRecoveryLock!==workSnapshot()){pauseHandsfree('The task changed. No voice action was applied.');return}if(phase&&(!hf||!foreground()||hf.turns>=maxTurns(hf)||!audio.paused||!voiceAudio.paused)){pauseHandsfree();return}if(hf)hf.turns++;const t=++epoch;starting=true;if(phase!=='confirm')resetTurn();stopAudio();refresh();
  try{const acquired=await navigator.mediaDevices.getUserMedia({audio:true});if(!on||t!==epoch||(hf&&(!foreground()||handsfree!==hf))){acquired.getTracks().forEach(x=>x.stop());if(handsfree===hf)pauseHandsfree();return}stream=acquired;const formats=['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/mp4','audio/webm'];const mime=formats.find(x=>MediaRecorder.isTypeSupported(x));if(!mime)throw new Error('Unsupported microphone');
   const rec=new MediaRecorder(stream,{mimeType:mime,audioBitsPerSecond:48000}),chunks=[],turn={rec,send:false,reason:null};capture=turn;
   rec.ondataavailable=e=>{if(t===epoch&&capture===turn&&e.data.size)chunks.push(e.data)};
   rec.onerror=()=>{if(t!==epoch||capture!==turn){acquired.getTracks().forEach(track=>track.stop());return}cancel();note('Microphone unavailable. Use text or the guide choices.');refresh()};
   rec.onstop=async()=>{if(t!==epoch||capture!==turn){acquired.getTracks().forEach(track=>track.stop());return}releaseVad();if(capture===turn)capture=null;acquired.getTracks().forEach(track=>track.stop());if(stream===acquired)stream=null;if(t===epoch){clearTimeout(timer);timer=null}if(!on||t!==epoch||!turn.send||(hf&&(!foreground()||handsfree!==hf))){if(on&&t===epoch){if(hf&&floating&&hf.work&&!turn.send){if(hf.switchPending){pauseHandsfree(turn.reason==='max_duration'?'Recording reached the time limit. No language change was applied.':'No clear language change confirmation. Your task and prior language are unchanged.');return}if(turn.reason==='max_duration'){if(hf.languagePending)hf.languageFailure='max_duration';recoverWork(hf,phase,'work_recover_duration');return}if(hf.languagePending)hf.languageFailure='quiet';recoverWork(hf,phase,hf.languagePending?'work_recover_language':phase==='confirm'?'work_recover_confirm':hf.intake?'work_recover_intake':'work_recover_action');}else if(hf)pauseHandsfree('No clear speech detected. Nothing was sent.');else {note('Recording limit reached. Record again or type.');refresh()}}return}
    const blob=new Blob(chunks,{type:rec.mimeType||mime});if(!blob.size||blob.size>400000){if(hf)pauseHandsfree();else{note('Recording empty or too large. Try a shorter clip.');refresh()}return}
    pending=true;note('Transcribing with Saaras v4…');refresh();try{const ready=limitedLive?await canonicalShortWav(blob):blob,encoded=asBase64(await ready.arrayBuffer());if(!on||t!==epoch||(hf&&(!foreground()||handsfree!==hf)))return;const d=await post('/api/voice/transcribe',{audio:encoded,mime:ready.type,language:floating&&hf?.work&&hf.languageChosen&&!hf.languagePending&&!hf.switchPending?lang():'unknown',keyterms:[],consent:true,...(floating&&hf?.work?{guide_allow_empty:true}:{}),...(hf?.work&&(hf.intake||hf.detail)&&!hf.languagePending&&!hf.switchPending&&phase==='ask'?{guide_readback:true,...(hf.detail?{guide_readback_kind:'detail'}:{}),...(hf.language?{guide_reply_language:lang()}: {})}:{})});if(!on||t!==epoch||(hf&&(!foreground()||handsfree!==hf)))return;if(hf?.scopeRecoveryLock&&hf.scopeRecoveryLock!==workSnapshot()){pauseHandsfree('The task changed. No voice action was applied.');return}if(d.no_speech===true&&typeof d.transcript==='string'&&!d.transcript.trim()&&floating&&hf?.work){pending=false;if(hf.switchPending){pauseHandsfree('No language change confirmation was heard. Your task and prior language are unchanged.');return}if(hf.languagePending)hf.languageFailure='blank';recoverWork(hf,phase,hf.languagePending?'work_recover_language':phase==='confirm'?'work_recover_confirm':hf.intake?'work_recover_intake':'work_recover_action');return}if(typeof d.transcript!=='string'||!d.transcript.trim())throw new Error('Empty transcript');if(hf?.scopeRecoveryLock)hf.scopeRecoveryLock=null;
     if(hf){pending=false;if(hf.work){const spoken=normalize(d.transcript);if(stopSpeech(spoken)&&floating&&!(hf.switchPending&&['వద్దు','नहीं चाहिए'].includes(spoken))){pauseHandsfree('Voice stopped. No action was applied.');return}if(hf.languagePending){if(hf.languageLock!==workSnapshot()){pauseHandsfree('The task or selected draft changed. No voice action was applied.');return}const chosenLanguage=languageSpeech(spoken);if(!chosenLanguage){hf.languageFailure='unrecognized';words.value=d.transcript.slice(0,120);recoverWork(hf,'ask','work_recover_language');return}hf.language=chosenLanguage;hf.languagePending=false;hf.languageChosen=true;hf.languageTurnGranted=true;languageFallbackNeeded=false;manualLanguageChoice=null;resetTurn();scheduleWorkStage(hf);return}if(floating){if(hf.switchPending){const target=hf.switchPending,choice=switchLanguageSpeech(spoken)||languageSpeech(spoken);if(hf.switchLock!==workSnapshot()){pauseHandsfree('The task changed. No language change was applied.');return}hf.switchPending=null;hf.switchLock=null;if(choice===target){hf.language=target;hf.languageChosen=true;}else if(!['keep current language','keep this language','no','same language','ఇదే భాష','భాష మార్చవద్దు','వద్దు','यही भाषा','भाषा मत बदलें','नहीं','नहीं चाहिए'].includes(conversationalWords(spoken))){pauseHandsfree('Language change was not confirmed. Your task and prior language are unchanged.');return}hf.intent=null;hf.lock=null;hf.detail=null;resetTurn();scheduleWorkStage(hf);return}const nextLanguage=switchLanguageSpeech(spoken);if(nextLanguage){if(nextLanguage===lang()){resetTurn();scheduleWorkStage(hf);return}if(hf.languageSwitches){pauseHandsfree('Voice language change limit reached. Your task is unchanged.');return}hf.languageSwitches=1;hf.switchPending=nextLanguage;hf.switchLock=workSnapshot();resetTurn();displayAnswer('work_confirm_language_switch');playFixedAnswer(true);return}if(explicitRestart(spoken)&&!(hf.intake&&phase==='confirm'&&intakeCorrection(spoken))){pauseHandsfree('Your current task is unchanged. Use Edit task or Start another task to begin a new one.');return}}if(hf.detail&&hf.detail.lock!==workSnapshot()){pauseHandsfree('The task changed. No detail was added.');return}if(hf.detail&&['skip detail','skip this detail','do not add this detail','ఈ వివరాన్ని వదిలేయండి','ఈ వివరాన్ని చేర్చవద్దు','vivaram vadileyandi','यह जानकारी छोड़ें','यह जानकारी न जोड़ें'].includes(conversationalWords(spoken))){hf.detail=null;resetTurn();scheduleWorkStage(hf);return}if(phase==='confirm'){await finishWorkConfirmation(d.transcript);return}if(floating&&(hf.intake||hf.detail)&&nonTaskSpeech(spoken)){recoverWork(hf,'ask','work_recover_intake');return}heard=d;words.value=d.transcript.slice(0,500);hf.first=words.value;hf.heard=d;hf.lastFaq=false;hf.intent=eligibleWorkIntent(normalize(hf.first),hf);hf.lock=workSnapshot();note('Saaras v4 · Check these words before using them.');refresh();
       if(floating&&hf.intake&&!hf.detail){clearAi();if(hf.first!==d.transcript){pauseHandsfree('Too long for a safe read-back. Please type the full text.');return}if(!hf.intent){await clarifyIntake(hf);return}}
       if(!hf.intent){recoverWork(hf,'ask','work_recover_action');return}
       // A clearly recognized fixed product question is read-only help. In
       // normal one-button mode answer it directly, never treat it as a task.
       if(floating&&hf.intake&&hf.intent==='question'){const q=extractWorkQuestion(hf.first),answer=knownFaq(normalize(hf.first))||(q&&knownFaq(normalize(q)));if(answer){hf.intent=null;hf.fixedHelpTurns=(hf.fixedHelpTurns||0)+1;if(hf.fixedHelpTurns>2){pauseHandsfree('Voice guide limit reached. Check the displayed words and use the on-screen controls.');return}hf.lastFaq=true;displayAnswer(answer);note('Guide answer ready. No actions taken.');await playFixedAnswer(true);return}}
       if(hf.intake||hf.detail){if(!d.guide_readback_token||typeof d.guide_readback_message!=='string'||!d.guide_readback_message.startsWith(hf.first+' ')||d.transcript!==hf.first){pauseHandsfree('Read-back is unavailable for this task. Check the text and continue manually.');return}hf.readbackMessage=d.guide_readback_message;await playWorkAudio(hf,'task',{token:d.guide_readback_token,language:d.guide_readback_language||d.reply_language,consent:true});return}
       queueHandsfree('confirm');return}
     if(phase==='confirm'){finishHandsfreeConfirmation(d.transcript);return}heard=d;words.value=d.transcript.slice(0,500);hf.first=words.value;hf.heard=d;note('Saaras v4 · Check these words before using them.');refresh();queueHandsfree('confirm');return}
     heard=d;words.value=d.transcript.slice(0,500);note('Saaras v4 · Check these words before using them.')}catch(_){if(on&&t===epoch){if(hf)pauseHandsfree();else note('Speech could not be transcribed. Type or choose a guide topic.')}}finally{if(t===epoch){pending=false;refresh()}}};
   rec.start();if(hf){startVad(acquired,turn,phase)}else note('Recording… maximum 12 seconds. Tap Stop to send.');timer=setTimeout(()=>{if(capture===turn&&rec.state==='recording'){turn.send=false;turn.reason='max_duration';rec.stop()}},12000);
  }catch(_){if(t===epoch){cancel();note('Microphone unavailable. Use text or the guide choices.');refresh()}}finally{if(t===epoch){starting=false;refresh()}}
 }
 listen.onclick=()=>playFixedAnswer(false);
 async function playFixedAnswer(automated){if(!on||active()||blocked()||!chosen||(!automated&&handsfree)){if(automated&&handsfree)pauseHandsfree();return}const id=chosen,language=lang(),key=id+'|'+language,t=epoch,hf=automated&&handsfree;
  const play=()=>{show(audio);if(hf){if(handsfree!==hf||!foreground()){pauseHandsfree();return}hf.afterAudio='fixed';hf.playing=true;text(handsfreeState,'Guide audio is playing. The microphone is off.');audio.play().catch(()=>{if(handsfree===hf)pauseHandsfree()})}else audio.play().catch(()=>{})};
  if(cache.has(key)){audio.src=cache.get(key);play();note('Guide answer ready. Replay uses no new call.');return}
  if(!voiceAvailable||bulbulExhausted){if(hf)pauseHandsfree();return}pending=true;stopAudio();note('Preparing guide audio with Bulbul v3…');refresh();try{const d=await post('/api/voice/guide',{answer:id,language,consent:true});if(!on||epoch!==t||chosen!==id||lang()!==language)return;const raw=atob(d.audio),buf=Uint8Array.from(raw,c=>c.charCodeAt(0));if(!buf.length)throw new Error('Missing audio');const url=URL.createObjectURL(new Blob([buf],{type:'audio/mpeg'}));cache.set(key,url);audio.src=url;play();note('Guide answer ready. Replay uses no new call.')}catch(_){if(on&&epoch===t){if(hf)pauseHandsfree();else note('Guide audio unavailable. The written answer is still here.')}}finally{if(epoch===t){pending=false;refresh()}}
 }
 function finishHandsfreeConfirmation(value){const hf=handsfree;if(!hf)return;const normalized=normalize(value),valid=['use these words','ఈ మాటలు వాడండి','ఈ మాటలు ఉపయోగించండి','ee maatalu vaadandi','ee matalu vadandi','ये शब्द इस्तेमाल करें','इन शब्दों का इस्तेमाल करें','ye shabd istemal kare','ye shabd istemaal kare'];
  // A generic yes, approval request, negation or playback words never confirm.
  if(!valid.includes(normalized)){pauseHandsfree('Confirmation was not recognized. Check the displayed words; nothing was applied.');return}
  words.value=hf.first;heard=hf.heard;const original=normalize(hf.first),candidate=faq(original),cmd=recognize(original);
  // Broad manual FAQ matching is not sufficient to keep an automatic session
  // running: only clearly recognized onboarding questions may re-arm the mic.
  const fixed=knownFaq(original);
  if(!fixed||cmd||detailField){releaseHandsfree();refresh();confirm.onclick();return}
  confirm.onclick();if(handsfree!==hf)return;if(hf.turns>=5){pauseHandsfree('Voice guide limit reached. Check the displayed words and use the on-screen controls.');return}playFixedAnswer(true)
 }
 handsfreeButton.onclick=()=>startHandsfree(false);
 workButton.onclick=()=>startHandsfree(true);
 async function startHandsfree(work,preflight=false){if(handsfree){pauseHandsfree();return}if(!handsfreeReady()||active()||blocked()||!foreground())return;const AudioCtx=window.AudioContext||window.webkitAudioContext;let context;
  try{context=new AudioCtx();const hf={work,context,turns:0,languagePending:false,languageChosen:false,recoveryTurns:0,recoveryKeys:new Set(),first:null,heard:null,playing:false,sessionTimer:null,intake:false,intent:null,expected:null,suspended:false,workUrl:null,taskHeard:false};handsfree=hf;hf.sessionTimer=setTimeout(()=>{if(handsfree===hf)pauseHandsfree()},work?180000:90000);stopAudio();resetTurn();refresh();await context.resume();if(handsfree!==hf||!foreground()){if(handsfree===hf)pauseHandsfree();return}if(context.state!=='running'){pauseHandsfree();return}
   if(preflight){const t=epoch;starting=true;note('Allow microphone access. No recording starts until the welcome ends.');refresh();
    try{const permission=await navigator.mediaDevices.getUserMedia({audio:true});permission.getTracks().forEach(track=>track.stop());if(handsfree!==hf||t!==epoch||!foreground()){if(handsfree===hf)pauseHandsfree();return}}
    catch(_){if(handsfree===hf&&t===epoch)pauseHandsfree('Microphone permission unavailable. Type or use Speak your task.');return}
    finally{if(handsfree===hf&&t===epoch){starting=false;refresh()}}
   }
   if(work){if(floating&&manualLanguageChoice){hf.language=manualLanguageChoice;hf.languageChosen=true;languageFallbackNeeded=false;manualLanguageChoice=null;}scheduleWorkStage(hf)}else{displayAnswer(stageAnswer());playFixedAnswer(true)}}catch(_){if(handsfree)pauseHandsfree();else if(context)context.close().catch(()=>{})}
 }
 function scheduleWorkStage(hf){if(!hf||handsfree!==hf)return;clearTimeout(handsfreeTimer);
  handsfreeTimer=setTimeout(()=>{if(handsfree!==hf)return;if(!foreground()||active()||blocked()){if(foreground()&&blocked()){scheduleWorkStage(hf);return}pauseHandsfree('Voice work paused. Check the screen and continue manually.');return}
   hf.intake=stageView===0||(stageView===1&&!$('#goal').value.trim());hf.intent=null;hf.lock=null;hf.taskReadback=false;
   if(hf.turns>=maxTurns(hf)){if(stageView===4){pauseHandsfree('Voice work ended. Your approved file is ready; choose an export on screen.');return}pauseHandsfree('Voice guide limit reached. Check the displayed words and use the on-screen controls.');return}
   if(floating&&!hf.languageChosen){hf.languagePending=true;hf.languageLock=workSnapshot();displayAnswer('work_language_offer');playFixedAnswer(true)}
   else if(hf.intake){displayAnswer('work_welcome');playFixedAnswer(true)}
   else if(stageView===1){const goal=$('#goal').value.trim(),suggested=floating&&hf.taskHeard&&!hf.detailAsked&&goal.length<=65&&window.KaryaContext?.questions(goal)?.[0];if(suggested&&Object.hasOwn(answers,'work_detail_'+suggested.id)){hf.detailAsked=true;hf.detail={id:suggested.id,lock:workSnapshot(),base:goal};displayAnswer('work_detail_'+suggested.id)}else displayAnswer('work_confirm');playFixedAnswer(true)}
   else if(stageView===2&&run&&!run.receipt)playWorkAudio(hf,'choices',{run:run.id,language:lang(),consent:true,work_stage:'choices',head:run.head})
   else if(stageView===3&&run&&selected&&!run.receipt)playWorkAudio(hf,'selected',{run:run.id,language:lang(),consent:true,review_choice:selected,head:run.head})
   else if(stageView===4&&run?.receipt){if(!Object.values(workExports).some(id=>$('#'+id)&&!$('#'+id).disabled)){pauseHandsfree('Review the displayed result before exporting.');return}playWorkAudio(hf,'result',{run:run.id,language:lang(),consent:true,work_stage:'result',head:run.head})}
   else pauseHandsfree('Voice work paused. Check the screen and continue manually.');
  },250)
 }
 async function playWorkAudio(hf,kind,payload){if(handsfree!==hf||!foreground()||active()||blocked()||bulbulExhausted||!voiceAvailable){pauseHandsfree('Voice work paused. Check the screen and continue manually.');return}
  const t=epoch,lock=workRunLock();pending=true;stopAudio();note('Preparing guide audio with Bulbul v3…');refresh();
  try{
   const d=await post(kind==='task'||kind==='dynamic'?'/api/guide/speak':'/api/voice/speak',payload);if(handsfree!==hf||t!==epoch||!foreground())return;
   if(d.context_read===false){pauseHandsfree('The complete draft and context must be reviewed on screen before saving.');return}
   if(typeof d.text!=='string'||!d.text.trim()||!d.audio||(kind==='task'&&d.text!==hf.readbackMessage)||(kind==='dynamic'&&d.text!==hf.dynamicAnswer)||(kind!=='task'&&kind!=='dynamic'&&lock!==workRunLock()))throw Error('Mismatched spoken review');
   if(kind==='selected'){const o=run?.options?.find(x=>x.id===selected);hf.selectedContextRead=d.review_choice===selected&&d.head===run.head&&d.context_read===true&&!!o&&d.text.includes(o.title)&&(!o.caveat||d.text.includes(o.caveat.trim()))&&(!run.warning||d.text.includes(run.warning.trim()));if(!hf.selectedContextRead){pauseHandsfree('The complete draft and context must be reviewed on screen before saving.');return}}
   if(kind==='choices'&&(d.work_stage!=='choices'||d.head!==run.head||d.context_read!==true||!run.options.slice(0,2).every(o=>d.text.includes(o.title))))throw Error('Mismatched spoken choices');
   if(kind==='result'&&(d.work_stage!=='result'||d.head!==run.head||d.context_read!==true||!run.receipt))throw Error('Mismatched result');
   const raw=atob(d.audio),buf=Uint8Array.from(raw,c=>c.charCodeAt(0));if(!buf.length)throw Error('No audio');
   if(hf.workUrl)URL.revokeObjectURL(hf.workUrl);hf.workUrl=URL.createObjectURL(new Blob([buf],{type:'audio/mpeg'}));audio.src=hf.workUrl;show(audio);hf.afterAudio=kind;hf.audioLock=lock;hf.playing=true;text(handsfreeState,'Guide audio is playing. The microphone is off.');audio.play().catch(()=>{if(handsfree===hf)pauseHandsfree()});
  }catch(_){if(handsfree===hf&&t===epoch)pauseHandsfree('Voice work paused. Check the screen and continue manually.')}finally{if(t===epoch){pending=false;refresh()}}
 }
 async function askWorkQuestion(hf){
  const question=extractWorkQuestion(hf.first);
  if(!hf.taskReadback||!question||handsfree!==hf||!foreground()||!voiceAvailable||aiLeft()<=0||active()||blocked()){pauseHandsfree('Voice work paused. Check the screen and continue manually.');return}
  // Explicit spoken confirmation authorizes one scoped guide question only.
  // No goal, transcript history or private reviewed task is supplied.
  const t=epoch,language=lang(),previous=hf.previousDynamic||'';pending=true;aiTurns++;aiToken=null;aiLanguage=language;show(aiSpeak,false);show(aiOutput,false);show(aiProof,false);stopAudio();note('Preparing a bounded 105B guide answer…');refresh();
  try{
   const d=await post('/api/guide/ask',{question,language,context:'',previous,consent:true});
   if(handsfree!==hf||t!==epoch||!foreground()||lang()!==language)return;
   if(!['help','unsupported'].includes(d.kind)||d.field!=='none'||typeof d.message!=='string'||!d.message.trim()||d.message.length>350)throw Error('Invalid guide answer');
   if(d.model_used===false)aiTurns=Math.max(0,aiTurns-1);aiAnswer=d.message;aiLanguage=language;aiToken=typeof d.token==='string'?d.token:null;
   show(aiProof,d.model_used===true&&d.kind==='help');renderAi();pending=false;refresh();
   if(d.kind==='unsupported'&&d.model_used===false&&d.token===null&&floating&&hf.intake&&!hf.scopeRecovered&&hf.lock===workSnapshot()){
    // Only a positively classified scope refusal, one per session. Keep task/language unchanged.
    hf.scopeRecovered=true;hf.scopeRecoveryLock=hf.lock;hf.intent=null;hf.lock=null;hf.taskReadback=false;hf.first=null;hf.heard=null;
    clearAi();resetTurn();hf.lastFaq=true;displayAnswer('work_scope_retry');note(scopeMessage());await playFixedAnswer(true);return
   }
   if(d.model_used!==true||d.kind!=='help'||!aiToken){pauseHandsfree(d.kind==='unsupported'?scopeMessage():'Voice work paused. Check the screen and continue manually.');return}
   hf.dynamicAnswer=aiAnswer;hf.previousDynamic=aiAnswer;hf.intent=null;note('Guide answer ready. No actions taken.');await playWorkAudio(hf,'dynamic',{token:aiToken,language,consent:true});
  }catch(e){if(handsfree===hf&&t===epoch)pauseHandsfree(e.guideContract?scopeMessage():'Voice work paused. Check the screen and continue manually.')}finally{if(t===epoch){pending=false;refresh()}}
 }
 function recoverWork(hf,phase,answer){
  // Only one rephrase for the same stage/action, two total. No mutation,
  // planner or save occurs; existing epoch, snapshot and foreground gates
  // still apply after the recovery audio and next explicit speech turn.
  const failed=()=>{if(hf.languagePending&&floating&&handsfree===hf){languageFallbackNeeded=true;manualLanguageChoice=null;const reason=hf.languageFailure==='max_duration'?'Recording reached the time limit; no partial speech was sent.':hf.languageFailure==='quiet'?'No clear microphone speech was detected.':hf.languageFailure==='blank'?'Speech service returned no words.':'Speech was received, but I could not identify one language.';pauseHandsfree(reason+' Choose a different language in the existing Language menu, or tap KARYA Assistant and say your language again.');}else pauseHandsfree(answer==='work_recover_duration'?'Recording reached the time limit. Nothing was sent; use a shorter phrase.':'Confirmation was not recognized. Check the displayed words; nothing was applied.')};
  if(!floating||handsfree!==hf||!foreground()||hf.recoveryTurns>=2){failed();return}
  const key=[stageView,hf.languagePending?'language':hf.intent||'none',phase].join('|');
  if(hf.recoveryKeys.has(key)){failed();return}
  hf.recoveryKeys.add(key);hf.recoveryTurns++;hf.recoveryPhase=phase;
  if(hf.detail&&phase==='ask'&&answer!=='work_recover_duration')answer='work_detail_'+hf.detail.id;
  displayAnswer(answer);note('Nothing was applied. Let us try again.');return playFixedAnswer(true);
 }
 async function finishWorkConfirmation(value){const hf=handsfree;if(!hf?.work||!hf.intent)return;const id=hf.intent,v=normalize(value);
  if(hf.lock!==workSnapshot()){pauseHandsfree('The task or selected draft changed. No voice action was applied.');return}
  if(floating&&hf.intake&&hf.taskReadback){
   const w=conversationalWords(v),other=id==='task'?'question':id==='dynamicQuestion'?'task':null;
   if(other&&(workMatches(other,'second',v)||workPhrases[other].second.some(x=>w.startsWith(x+' ')))){await clarifyIntake(hf);return}
  }
  if(floating&&hf.intake&&id==='task'&&intakeCorrection(v)){hf.intent=null;hf.first=null;hf.heard=null;hf.taskReadback=false;resetTurn();recoverWork(hf,'ask','work_recover_intake');return}
  if(!workMatches(id,'second',v)||conversationalWords(normalize(hf.first))===conversationalWords(v)){recoverWork(hf,'confirm','work_recover_confirm');return}
  if(id==='detail'){
   const detail=hf.detail,d=hf.heard,original=hf.baseHeard;if(!detail||detail.lock!==workSnapshot()||!hf.taskReadback||!d||hf.first!==d.transcript||!original){pauseHandsfree('The current task is unchanged. Check the detail on screen.');return}
   const label={topic:'Topic',date:'Date/time',format:'Deliverable',group:'Group',place:'Location',budget:'Budget/limit',purpose:'Purpose',recipient:'Recipient',output:'Deliverable'}[detail.id];
   const combined=original.transcript+'\n'+label+': '+d.transcript;if(combined.length>$('#goal').maxLength){pauseHandsfree('The task is too long. Check and edit it on screen.');return}
   // Both utterances were read back and explicitly confirmed. No guessed details or merged task history.
   const speech={transcript:combined,language:original.language===d.language?original.language:'unknown',reply_language:lang(),words:[]};
   hf.detail=null;hf.suspended=true;adoptGuideWords(combined,speech,true);if(handsfree!==hf)return;hf.suspended=false;scheduleWorkStage(hf);return;
  }
  if(id==='dynamicQuestion'){await askWorkQuestion(hf);return}
  if(id==='question'){
   const q=extractWorkQuestion(hf.first),answer=knownFaq(normalize(hf.first))||(q&&knownFaq(normalize(q)));if(!hf.taskReadback||!answer){pauseHandsfree();return}hf.intent=null;resetTurn();displayAnswer(answer);playFixedAnswer(true);return
  }
  if(id==='task'){
   if(!hf.taskReadback||!hf.heard||hf.first!==hf.heard.transcript){pauseHandsfree('Read-back is unavailable for this task. Check the text and continue manually.');return}
   hf.taskHeard=true;hf.baseHeard=hf.heard;hf.expected=stageView===0?1:null;hf.suspended=true;const initialStage=stageView,value=hf.first,d=hf.heard;adoptGuideWords(value,d,true);if(handsfree!==hf)return;hf.suspended=false;if(initialStage===1)scheduleWorkStage(hf);return
  }
  if(eligibleWorkIntent(normalize(hf.first),hf)!==id){pauseHandsfree('The task or selected draft changed. No voice action was applied.');return}
  hf.suspended=true;
  if(id==='plan'){
   if(voicePending){if(scriptDirty){pauseHandsfree();return}$('#quickReview').onclick()}else if(!$('#typedConfirmed').checked){$('#typedConfirmed').checked=true;refreshTypedReview()}
   if(!reviewMatchesGuideTask()||$('#plan').disabled){pauseHandsfree();return}
   hf.expected=2;guidePlanToken=epoch;await $('#plan').onclick();if(handsfree===hf&&hf.expected===2)pauseHandsfree('Voice work paused. Check the screen and continue manually.');return
  }
  if(id.startsWith('choose')){
   const index=Number(id.slice(-1))-1,card=$$('#cards .option')[index];if(!card||card.disabled||!reviewMatchesPlan()){pauseHandsfree();return}hf.expected=3;card.click();if(handsfree===hf&&hf.expected===3)pauseHandsfree();return
  }
  if(id.startsWith('approve')||id.startsWith('incomplete')){
   const i=Number(id.slice(-1))-1,o=run?.options?.[i];if(!o||o.id!==selected||hf.reviewHeard!==workRunLock()||!reviewMatchesPlan()||$('#fail').checked){pauseHandsfree();return}
   if(needsContext(o)&&!$('#contextAcknowledged').checked){if(!id.startsWith('incomplete')){pauseHandsfree();return}$('#contextAcknowledged').checked=true;refreshContextApproval()}
   if($('#execute').disabled){pauseHandsfree();return}hf.expected=4;await $('#execute').onclick();if(handsfree===hf&&hf.expected===4)pauseHandsfree('Voice work paused. Check the screen and continue manually.');return
  }
  if(workExports[id]){const b=$('#'+workExports[id]);if(!b||b.disabled||!run?.receipt||hf.resultHeard!==workRunLock()||resultNavigationBusy()){pauseHandsfree();return}releaseHandsfree();refresh();b.click();note('Export requested. Use the browser download or print controls if prompted.');return}
  pauseHandsfree()
 }
 audio.addEventListener('ended',()=>{const hf=handsfree;if(hf&&hf.playing){hf.playing=false;const kind=hf.afterAudio;if(hf.work){
   if(hf.recoveryPhase){const phase=hf.recoveryPhase;hf.recoveryPhase=null;queueHandsfree(phase);return}
   if(kind==='task'){hf.taskReadback=true;queueHandsfree('confirm');return}
   if(kind==='choices'&&hf.audioLock===workRunLock())hf.choicesHeard=run.id+'|'+run.head;
   if(kind==='selected'&&hf.audioLock===workRunLock()&&hf.selectedContextRead)hf.reviewHeard=hf.audioLock;
   if(kind==='result'&&hf.audioLock===workRunLock()){hf.resultHeard=hf.audioLock;if(hf.turns>=maxTurns(hf)){pauseHandsfree('Voice work ended. Your approved file is ready; choose an export on screen.');return}}
   if((kind==='choices'&&!hf.choicesHeard)||(kind==='selected'&&!hf.reviewHeard)||(kind==='result'&&!hf.resultHeard)){pauseHandsfree();return}
  }queueHandsfree('ask')}});
 audio.addEventListener('pause',()=>{if(handsfree&&handsfree.playing&&!audio.ended)pauseHandsfree()});
 audio.addEventListener('error',()=>{if(handsfree)pauseHandsfree()});
 document.addEventListener('play',e=>{if(handsfree&&(e.target!==audio||capture||starting))pauseHandsfree()},true);
 window.addEventListener('blur',()=>{if(handsfree)pauseHandsfree()});
 document.addEventListener('visibilitychange',()=>{if(handsfree&&!foreground())pauseHandsfree()});

 aiAsk.onclick=async()=>{if(!on||active()||blocked()||!confirmedWords||!voiceAvailable||aiLeft()<=0)return;const t=epoch,language=lang(),question=confirmedWords,context=aiContext.checked&&stageView===1&&reviewMatchesGuideTask()?$('#goal').value.trim():'',previous=aiAnswer||'';pending=true;aiTurns++;aiToken=null;aiLanguage=language;detailField=null;detailGoal=null;show(aiSpeak,false);show(aiOutput,false);show(aiProof,false);stopAudio();note('Preparing a bounded 105B guide answer…');refresh();try{const d=await post('/api/guide/ask',{question,language,context,previous,consent:true});if(!on||t!==epoch||lang()!==language||words.value.trim()!==question)return;if(!['help','clarify','unsupported'].includes(d.kind)||typeof d.message!=='string'||!d.message.trim()||d.message.length>350||!['none','task','deadline','audience','requirements','output'].includes(d.field))throw new Error('Invalid guide answer');if(d.model_used===false)aiTurns=Math.max(0,aiTurns-1);aiAnswer=d.message;aiToken=typeof d.token==='string'?d.token:null;aiLanguage=language;show(aiProof,d.model_used===true);if(d.kind==='clarify'&&context&&d.field!=='none'&&stageView===1&&context===$('#goal').value.trim()){detailField=d.field;detailGoal=$('#goal').value;note('Answer this clarification, then confirm the words before adding them to your task.');confirmedWords=null}else note(d.model_used===true?'Guide answer ready. No actions taken.':'Using the fixed guide scope. No live AI call made.');renderAi()}catch(_){if(on&&t===epoch)note('Live guide answer unavailable. Use the fixed guide choices or type your task.')}finally{if(t===epoch){pending=false;refresh()}}};
 aiSpeak.onclick=async()=>{if(!on||active()||blocked()||!aiToken||lang()!==aiLanguage)return;const token=aiToken,key='ai:'+token,t=epoch,language=aiLanguage;if(cache.has(key)){audio.src=cache.get(key);show(audio);audio.play().catch(()=>{});note('Guide answer ready. Replay uses no new call.');return}if(!voiceAvailable||bulbulExhausted)return;pending=true;stopAudio();note('Preparing guide audio with Bulbul v3…');refresh();try{const d=await post('/api/guide/speak',{token,language,consent:true});if(!on||t!==epoch||aiToken!==token||lang()!==language)return;const raw=atob(d.audio),buf=Uint8Array.from(raw,c=>c.charCodeAt(0));if(!buf.length)throw new Error('Missing audio');const url=URL.createObjectURL(new Blob([buf],{type:'audio/mpeg'}));cache.set(key,url);audio.src=url;show(audio);audio.play().catch(()=>{});note('Guide answer ready. Replay uses no new call.')}catch(_){if(on&&t===epoch){aiToken=null;note('Guide audio expired or unavailable. The written answer is still here.')}}finally{if(t===epoch){pending=false;refresh()}}};
 skipDetail.onclick=()=>{if(!on||active()||blocked())return;detailField=null;detailGoal=null;confirmedWords=null;show(addDetail,false);show(skipDetail,false);note('Clarification skipped. Unknown details remain unknown.');refresh()};
 addDetail.onclick=()=>{if(!on||active()||blocked()||!detailField||stageView!==1||detailGoal!==$('#goal').value||!confirmedWords||confirmedWords!==words.value.trim())return;const label=({task:'Topic',deadline:'Date/time',audience:'Audience',requirements:'Requirements',output:'Deliverable'}[detailField]||'Detail'),goal=$('#goal'),value=goal.value+'\n'+label+': '+confirmedWords;if(value.length>goal.maxLength){note('Task is too long. Edit the task box before continuing.');return}goal.value=value;goal.dispatchEvent(new Event('input'));resetTurn();clearAi();note('Detail added. Review and confirm your task again.');navigate($('#goalEditor'));refresh()};
 listenCurrent.onclick=()=>{if(on&&!active()&&!blocked()){stopAudio();speakCurrent(stageView===4,true)}};
 introLang.addEventListener('change',()=>{if(handsfree)pauseHandsfree();if(languageFallbackNeeded){manualLanguageChoice=({en:'en-IN',te:'te-IN',hi:'hi-IN'})[introLang.value]||null;}stopAudio();show(audio,false);renderAi();refresh()});introScript.addEventListener('change',()=>{if(handsfree)pauseHandsfree();renderAi()});
 window.addEventListener('pagehide',()=>{cancel();cache.forEach(url=>URL.revokeObjectURL(url));cache.clear()});
 new MutationObserver(()=>{if(floating)renderFloating()}).observe(handsfreeState,{childList:true,characterData:true,subtree:true});
 window.KaryaGuide={stage,refresh,busy:()=>active()||!!handsfree&&!handsfree.suspended,token:()=>epoch,isOn:()=>on};stage(view);
})();