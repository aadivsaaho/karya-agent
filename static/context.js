/* Small optional context prompts. No network requests, personal-data collection or blocking. */
(function(root){
'use strict';
const dates=/(?:\b(?:today|tomorrow|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|jan(?:uary)?|feb(?:ruary)?|march|april|may|june|july|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|deadline|due|date|time|am|pm|week|month|year|repati|repu|ee roju|kal|aaj|samay|tareekh)\b|\d{1,4}[/:.-]\d{1,2}|\d{1,2}\s*(?:am|pm|గంట|बजे)|రేపు|ఈరోజు|తేదీ|గడువు|సమయం|వారం|कल|आज|तारीख|समय|बजे|दिन)/iu;
const formats=/(?:\b(?:slides?|outline|report|poster|presentation|checklist|draft|email|letter|schedule|agenda|plan|essay|summary|pdf|notes?|model|prototype|format|formatting|code|writeup|list)\b|స్లైడ్|రూపురేఖ|రిపోర్ట్|ప్రెజెంటేషన్|చెక్.?లిస్ట్|జాబితా|డ్రాఫ్ట్|ప్లాన్|ఈమెయిల్|నోట్|स्लाइड|रूपरेखा|रिपोर्ट|प्रेजेंटेशन|सूची|ड्राफ्ट|योजना|ईमेल)/iu;
const subject=/(?:\b(?:about|topic|subject|theme|course|branch|department|discipline|regarding|titled|gurinchi|vishayam|vishay|baare)\b|గురించి|విషయం|టాపిక్|సబ్జెక్ట్|కోర్సు|विषय|बारे|टॉपिक|कोर्स)/iu;
const budget=/(?:\b(?:budget|free|cost|rupees|inr|price|spend|kharcha|bajet)\b|[₹$]\s*\d|బడ్జెట్|ఖర్చు|ఉచితం|ధర|बजट|खर्च|मुफ्त|कीमत)/iu;
const loc=/(?:\b(?:from|to|at|in|destination|location|route|city|village|district|nunchi|varaku|se|tak|mein)\s+\S+|నుంచి|నుండి|వరకు|వద్ద|స్థలం|से\s+\S+|तक|स्थान)/iu;
const group=/(?:\b(?:grade|class|year|semester|course|branch|group|team|beginner|advanced|undergraduate|postgraduate|bsc|btech|bcom|degree)\b|తరగతి|గ్రూప్|సంవత్సరం|సెమిస్టర్|డిగ్రీ|కోర్సు|कक्षा|समूह|वर्ष|सेमेस्टर|कोर्स)/iu;
const purpose=/(?:\b(?:purpose|use|for|breed|dairy|milk|farming|farm|business|home|requirements|garju|zaroorat)\b|అవసరం|కోసం|జాతి|పాలు|व्यवसाय|उद्देश्य|दूध|नस्ल|लिए)/iu;
function questions(value){
 const q=String(value||'').trim();if(q.length<8)return [];
 if(/(?:drowning|under (?:the )?water|cannot breathe|medical emergency|self harm|suicide|ఆత్మహత్య|అత్యవసరం|आपातकाल)/iu.test(q))return [];
 const out=[]; const add=(id,text)=>{if(out.length<2)out.push({id,text})};
 const academic=/(?:\b(?:college project|school project|assignment|presentation|seminar|college submission|project for college|college ki project|college project)\b|కాలేజీ?\s*ప్రాజెక్ట|ప్రాజెక్టు|అసైన్‌?మెంట్|ప్రెజెంటేషన్|कॉलिज|कॉलेज|प्रोजेक्ट|असाइनमेंट|प्रेजेंटेशन)/iu.test(q);
 const academicDraft=academic&&!/\b(?:email|letter|message)\b|ఈమెయిల్|లేఖ|संदेश|ईमेल/iu.test(q);
 const trip=/(?:\b(?:temple|pilgrimage|trip|itinerary|travel|mandir|yatra|gudi)\b|గుడి|దేవాలయ|యాత్ర|ప్రయాణ|मंदिर|यात्रा|सफ़र)/iu.test(q);
 const buy=/(?:\b(?:buy|purchase|cattle|livestock|procurement|shopping|kettle|kharid)\b|కొన|పశువ|खरीद|मवेशी)/iu.test(q);
 const communication=/(?:\b(?:email|letter|notice|message|invitation|reply|follow-up)\b|ఈమెయిల్|లేఖ|మెసేజ్|నోటీసు|ईमेल|पत्र|संदेश|नोटिस)/iu.test(q);
 if(academicDraft){
  if(!subject.test(q))add('topic','Which subject or project topic?');
  if(!dates.test(q))add('date','When is it due, including time if important?');
  if(!formats.test(q.replace(/\b(?:presentation|assignment|project)\b/giu,'')))add('format','What should the final submission include (slides, report or model)?');
  if(!group.test(q)&&/\b(?:group|team|course)\b|గ్రూప్|समूह/iu.test(q))add('group','Which course, year or group should it suit?');
 }else if(trip){
  if(!loc.test(q))add('place','Which place or temple, and where are you starting from?');
  if(!dates.test(q))add('date','Which date or time window?');
  if(!budget.test(q))add('budget','Any budget or travel constraints?');
 }else if(buy){
  if(!purpose.test(q))add('purpose','What is it for, and what requirements matter?');
  if(!budget.test(q))add('budget','Any budget or quantity limit?');
 }else if(communication){
  if(!/\b(?:to|for|recipient|audience|teacher|parent|manager|client|residents|colleagues)\b|కోసం|ఉపాధ్యాయ|కి|के लिए|को|शिक्षक/iu.test(q))add('recipient','Who should receive it?');
  if(!subject.test(q)&&!/(?:\b(?:asking|request|inform|announce|invite|regarding|extension|because|about)\b|అడగ|తెలియజేయ|గురించి|अनुरोध|बताने|आमंत्रण)/iu.test(q))add('purpose','What should the message achieve?');
 }else{
  if(!formats.test(q)&&!purpose.test(q)&&q.length<60)add('output','What usable result would help: a draft, plan or checklist?');
 }
 return out;
}
const api={questions};if(typeof module==='object'&&module.exports)module.exports=api;else root.KaryaContext=api;
})(typeof globalThis==='object'?globalThis:this);
