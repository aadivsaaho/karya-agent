/* Hand-authored UI strings; local only. Never translate user input or model artifacts. */
(function(){
'use strict';
const rows=`
Voice language change limit reached. Your task is unchanged.|వాయిస్ భాష మార్పు పరిమితి చేరింది. మీ పని మారలేదు.|वॉइस भाषा की बदलाव सीमा पूरी हुई। आपका काम बदला नहीं है।
Your current task is unchanged. Use Edit task or Start another task to begin a new one.|మీ ప్రస్తుత పని మారలేదు. కొత్త పని మొదలుపెట్టడానికి Edit task లేదా Start another task వాడండి.|आपका मौजूदा काम बदला नहीं है। नया काम शुरू करने के लिए Edit task या Start another task चुनें।
Hi, welcome to KARYA. I can speak Telugu, Hindi or English. Which language would you like?|నమస్తే! కార్యకు స్వాగతం. నేను తెలుగు, హిందీ, ఇంగ్లీషులో మాట్లాడగలను. మీకు ఏ భాష కావాలి?|नमस्ते! कार्य में स्वागत है। मैं तेलुगु, हिंदी या अंग्रेज़ी में बात कर सकता हूँ। आप कौन-सी भाषा चाहेंगे?
Please say Telugu, Hindi or English to choose. No task was changed.|తెలుగు, హిందీ లేదా ఇంగ్లీషు అని చెప్పండి. మీ పనిలో ఏ మార్పూ చేయలేదు.|तेलुगु, हिंदी या अंग्रेज़ी बोलकर चुनें। आपके काम में कोई बदलाव नहीं हुआ।
I didn't recognize your reply. Nothing was changed. Please tell me your task again.|మీ మాట నాకు సరిగ్గా అర్థం కాలేదు. ఏదీ మార్చలేదు. దయచేసి మీ పని మళ్లీ చెప్పండి.|आपकी बात ठीक से समझ नहीं आई। कुछ बदला नहीं गया। कृपया अपना काम फिर बताएं।
Nothing has been applied. Repeat the confirmation shown on screen, or say stop if it is not correct.|ఇంకా ఏదీ అమలు చేయలేదు. స్క్రీన్‌పై ఉన్న నిర్ధారణ మాటలను మళ్లీ చెప్పండి. వివరాలు తప్పయితే ఆపండి.|अभी कुछ लागू नहीं हुआ है। स्क्रीन पर दिखी पुष्टि दोहराएँ। जानकारी ठीक नहीं है तो रुकें।
I didn't recognize the action. Nothing was applied. Please repeat the action for this step.|మీరు చెప్పిన చర్య అర్థం కాలేదు. ఏదీ అమలు చేయలేదు. ఈ దశలో చేయాల్సిన చర్యను మళ్లీ చెప్పండి.|बताई गई कार्रवाई समझ नहीं आई। कुछ लागू नहीं हुआ। इस चरण की कार्रवाई फिर बताएं।
KARYA prepares digital drafts, plans and checklists in Telugu, Hindi or English. Tell us your task and details. Compare two drafts, review one, and approve it before saving. You can download a document or PDF. Nothing is sent or booked automatically.|కార్య డిజిటల్ పనికి డ్రాఫ్ట్‌లు, ప్లాన్‌లు, చెక్‌లిస్ట్‌లు సిద్ధం చేస్తుంది. మీ పని, వివరాలు చెప్పండి. రెండు డ్రాఫ్ట్‌లను పోల్చి చూడండి. ఒకటి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా పిడిఎఫ్ డౌన్‌లోడ్ చేసుకోవచ్చు. ఏదీ ఆటోమేటిక్‌గా పంపదు, బుక్ చేయదు.|कार्य डिजिटल काम के लिए मसौदे, योजनाएँ और चेकलिस्ट बनाता है। अपना काम और विवरण बताएं। दो मसौदे देखें, एक की मंज़ूरी दें, तभी फ़ाइल सहेजी जाएगी। दस्तावेज़ या पीडीएफ डाउनलोड कर सकते हैं। कुछ अपने आप भेजा या बुक नहीं होता।
Choose a conversation language: Telugu, Hindi or English.|మాట్లాడే భాష ఎంచుకోండి: తెలుగు, హిందీ లేదా ఇంగ్లీషు.|बातचीत की भाषा चुनें: तेलुगु, हिंदी या अंग्रेज़ी।
Say the confirmation shown, or a clear equivalent. Ordinary yes does not approve.|చూపిన నిర్ధారణ లేదా అదే అర్థం వచ్చే స్పష్టమైన మాట చెప్పండి. కేవలం అవును అంటే ఆమోదం కాదు.|दिखी पुष्टि या उसी अर्थ के स्पष्ट शब्द बोलें। केवल हाँ से मंज़ूरी नहीं होती।
Nothing was applied. Let us try again.|ఏదీ అమలు కాలేదు. ఇంకోసారి ప్రయత్నిద్దాం.|कुछ लागू नहीं हुआ। फिर कोशिश करें।
Voice stopped. No action was applied.|వాయిస్ ఆగింది. ఏ చర్య అమలు కాలేదు.|वॉइस रुकी। कोई कार्रवाई नहीं हुई।
Guide audio expired or unavailable. The written answer is still here.|గైడ్ ఆడియో గడువు ముగిసింది లేదా అందుబాటులో లేదు. రాసిన జవాబు అందుబాటులో ఉంది.|गाइड ऑडियो की अवधि खत्म हुई या उपलब्ध नहीं है। लिखा जवाब मौजूद है।
Skip this clarification|ఈ స్పష్టీకరణ వదిలేయండి|यह स्पष्टीकरण छोड़ें
Clarification skipped. Unknown details remain unknown.|స్పష్టీకరణ వదిలాం. తెలియని వివరాలు తెలియనివిగానే ఉంటాయి.|स्पष्टीकरण छोड़ा। अज्ञात जानकारी अज्ञात ही है।
Include my reviewed task in this question|ఈ ప్రశ్నలో నేను చూసిన పనిని కలపండి|इस सवाल में मेरा जाँचा काम शामिल करें
Ask 105B for a simple explanation|105Bతో సులభంగా వివరించండి|105B से आसान जवाब पूछें
Optional live AI: one call per question, up to three per session. Only the question, visible previous answer and selected reviewed task are sent. No actions.|ఐచ్ఛిక లైవ్ AI: ప్రశ్నకు ఒక కాల్, సెషన్‌కు మూడు వరకు. ప్రశ్న, కనిపించే ముందు జవాబు, ఎంచుకున్న సమీక్షించిన పని మాత్రమే పంపుతుంది. ఏ చర్య లేదు.|वैकल्पिक लाइव AI: हर सवाल पर एक कॉल, सत्र में तीन तक। सिर्फ सवाल, दिखाई देने वाला पिछला जवाब और चुना जाँचा काम भेजा जाता है। कोई कार्रवाई नहीं।
Sarvam 105B · Guide answer|Sarvam 105B · గైడ్ జవాబు|Sarvam 105B · गाइड जवाब
Listen to guide answer · Bulbul v3|గైడ్ జవాబు వినండి · Bulbul v3|गाइड जवाब सुनें · Bulbul v3
Add these words to my task|ఈ మాటలను నా పనికి కలపండి|इन शब्दों को मेरे काम में जोड़ें
Guide AI limit reached. Fixed guide answers are still available.|గైడ్ AI పరిమితి చేరింది. స్థిర గైడ్ జవాబులు అందుబాటులో ఉన్నాయి.|गाइड AI सीमा पूरी हुई। तय जवाब अभी उपलब्ध हैं।
No action taken. Nothing was saved.|ఏ చర్య చేయలేదు. ఏదీ సేవ్ కాలేదు.|कोई कार्रवाई नहीं हुई। कुछ सहेजा नहीं गया।
Check this detail and add it to your task if correct.|ఈ వివరాన్ని చూసి సరైతే మీ పనికి కలపండి.|इस जानकारी को जाँचें और सही हो तो काम में जोड़ें।
Preparing a bounded 105B guide answer…|పరిమిత 105B గైడ్ జవాబు సిద్ధమవుతోంది…|सीमित 105B गाइड जवाब तैयार हो रहा है…
Answer this clarification, then confirm the words before adding them to your task.|ఈ స్పష్టీకరణకు జవాబు చెప్పి, పనికి కలిపే ముందు మాటలను చూసి నిర్ధారించండి.|इस सवाल का जवाब दें, फिर काम में जोड़ने से पहले शब्दों की पुष्टि करें।
Guide answer ready. No actions taken.|గైడ్ జవాబు సిద్ధం. ఏ చర్య చేయలేదు.|गाइड जवाब तैयार है। कोई कार्रवाई नहीं हुई।
Using the fixed guide scope. No live AI call made.|స్థిర గైడ్ పరిధిలో ఉంది. లైవ్ AI కాల్ చేయలేదు.|तय गाइड सीमा इस्तेमाल हुई। लाइव AI कॉल नहीं हुई।
Live guide answer unavailable. Use the fixed guide choices or type your task.|లైవ్ గైడ్ జవాబు లేదు. స్థిర గైడ్ ఎంపికలు లేదా టైపింగ్ వాడండి.|लाइव गाइड जवाब उपलब्ध नहीं। तय गाइड विकल्प या लिखना इस्तेमाल करें।
Task is too long. Edit the task box before continuing.|పని చాలా పెద్దది. కొనసాగించే ముందు పని బాక్స్ మార్చండి.|काम बहुत लंबा है। आगे बढ़ने से पहले काम का बॉक्स बदलें।
Detail added. Review and confirm your task again.|వివరం కలిపాం. పని మళ్లీ చూసి నిర్ధారించండి.|जानकारी जुड़ी। काम फिर जाँचकर पुष्टि करें।
Tap the audio player to listen.|వినడానికి ఆడియో ప్లేయర్ నొక్కండి.|सुनने के लिए ऑडियो प्लेयर दबाएं।
Spoken reply ready. You can replay it without another API call.|వాయిస్ జవాబు సిద్ధం. కొత్త API కాల్ లేకుండా మళ్లీ వినవచ్చు.|बोला जवाब तैयार है। नई API कॉल के बिना दोबारा सुन सकते हैं।
Spoken reply ready. Tap play if your browser blocks autoplay.|వాయిస్ జవాబు సిద్ధం. బ్రౌజర్ అడ్డుకుంటే ప్లే నొక్కండి.|बोला जवाब तैयार है। ब्राउज़र रोके तो प्ले दबाएं।
Preparing spoken reply…|వాయిస్ జవాబు సిద్ధమవుతోంది…|बोला जवाब तैयार हो रहा है…

The guide was turned off. The planning response was not shown; your task is unchanged.|గైడ్ ఆపబడింది. ప్లాన్ జవాబు చూపలేదు; మీ పని మారలేదు.|गाइड बंद हुआ। योजना का जवाब नहीं दिखाया गया; आपका काम नहीं बदला।
In simple terms: tell KARYA one postponed digital task. Check the two draft choices, approve the one you want, save it and take one small step.|సులభంగా చెప్పాలంటే: వాయిదా పడిన ఒక డిజిటల్ పని చెప్పండి. రెండు డ్రాఫ్టులను చూసి కావాల్సినది ఆమోదించండి, సేవ్ చేసి చిన్న అడుగు వేయండి.|आसान शब्दों में: एक टाला हुआ डिजिटल काम बताएं। दो मसौदे देखें, पसंद वाला मंज़ूर करें, सहेजें और एक छोटा कदम लें।
Explain simply|సులభంగా చెప్పండి|आसान शब्दों में समझाएं
KARYA helps you start postponed digital work. Tell us your task, deadline and requirements. Review two drafts, approve one, and save your file.|కార్య వాయిదా పడిన డిజిటల్ పనిని మొదలుపెట్టడంలో సహాయపడుతుంది. పని, గడువు, అవసరాలు చెప్పండి. డ్రాఫ్టులను చూసి ఒకటి ఆమోదించి ఫైల్ సేవ్ చేయండి.|कार्य टाले हुए डिजिटल काम को शुरू करने में मदद करता है। काम, समयसीमा और ज़रूरतें बताएं। मसौदे जाँचकर एक मंज़ूर करें और फ़ाइल सहेजें।
Tell us what you need, the date and time, who it is for, your limits and the finished output you want. Say when a detail is unknown.|ఏం కావాలి, తేదీ, సమయం, ఎవరి కోసం, పరిమితులు, చివరి ఫలితం చెప్పండి. తెలియని వివరాన్ని తెలియదని చెప్పండి.|क्या चाहिए, तारीख और समय, किसके लिए, सीमाएँ और अंतिम परिणाम बताएं। कोई जानकारी अज्ञात हो तो बताएं।
Speak or type in Telugu, Hindi or English. Check your transcript before planning. Choose a result language separately if needed.|తెలుగు, హిందీ లేదా ఇంగ్లీషులో చెప్పండి లేదా టైప్ చేయండి. ప్లాన్ ముందు మాటలను చూసుకోండి. అవసరమైతే ఫలిత భాషను విడిగా ఎంచుకోండి.|तेलुगु, हिंदी या अंग्रेज़ी में बोलें या लिखें। योजना से पहले लिखे शब्द जाँचें। ज़रूरत हो तो परिणाम की भाषा अलग चुनें।
You choose and review a draft. Only your explicit approval saves a local file. You can download the document or PDF; nothing is sent or scheduled automatically.|డ్రాఫ్ట్ ఎంచుకుని చూసుకోండి. మీ స్పష్టమైన ఆమోదంతోనే స్థానిక ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా PDF డౌన్‌లోడ్ చేసుకోవచ్చు; ఏదీ ఆటోమేటిక్‌గా పంపదు లేదా షెడ్యూల్ చేయదు.|मसौदा चुनकर जाँचें। केवल आपकी स्पष्ट मंज़ूरी से स्थानीय फ़ाइल सहेजी जाती है। दस्तावेज़ या PDF डाउनलोड करें; कुछ अपने आप भेजा या तय नहीं होता।
Live speech and AI use the shared credit budget only when requested. Replaying a prepared voice guide answer uses no new call. The fixed workshop sample is free, not AI-generated.|లైవ్ మాటలు, AI మీరు కోరినప్పుడే షేర్డ్ క్రెడిట్లు వాడతాయి. సిద్ధమైన గైడ్ జవాబు మళ్లీ వినడానికి కొత్త కాల్ లేదు. స్థిర వర్క్‌షాప్ ఉదాహరణ ఉచితం, AI తయారు చేసింది కాదు.|लाइव आवाज़ और AI अनुरोध पर साझा क्रेडिट इस्तेमाल करते हैं। तैयार गाइड जवाब दोबारा सुनने पर नई कॉल नहीं होती। तय वर्कशॉप उदाहरण मुफ़्त है, AI ने नहीं बनाया।
Tell me the digital task you keep postponing. What is it about, when is it due, and what finished result do you need? Speak or type, then review the details.|మీరు వాయిదా వేస్తున్న డిజిటల్ పని ఏది? విషయం, గడువు, కావాల్సిన ఫలితం చెప్పండి లేదా టైప్ చేయండి. తర్వాత వివరాలు సమీక్షించండి.|आप कौन सा डिजिटल काम टाल रहे हैं? विषय, समयसीमा और चाहिए वाला परिणाम बोलें या लिखें। फिर विवरण जाँचें।
Drafts are ready to compare. Listen to the route summary, read the choices, or say choose first or choose second. Review the selected draft before approval.|డ్రాఫ్టులు పోల్చడానికి సిద్ధంగా ఉన్నాయి. సారాంశం వినండి, ఎంపికలు చదవండి, లేదా మొదటి లేదా రెండో డ్రాఫ్ట్ ఎంచుకోండి అని చెప్పండి. ఆమోదానికి ముందు చూసుకోండి.|मसौदे तुलना के लिए तैयार हैं। सारांश सुनें, विकल्प पढ़ें, या पहला या दूसरा मसौदा चुनें। मंज़ूरी से पहले जाँचें।
Read the selected draft and check the dates, names and details. If ready, tap Approve and save result. Saying yes does not save anything.|ఎంచుకున్న డ్రాఫ్ట్‌లో తేదీలు, పేర్లు, వివరాలు చూసుకోండి. సిద్ధమైతే ఆమోదించి సేవ్ చేయండి బటన్ నొక్కండి. అవును అని చెప్పడం వల్ల సేవ్ కాదు.|चुने मसौदे की तारीखें, नाम और विवरण जाँचें। तैयार हों तो मंज़ूर करके सहेजें बटन दबाएं। हाँ कहने से कुछ नहीं सहेजता।
Your approved local file is ready. Choose PDF, formatted document, print PDF or copy text. Review any translated draft before exporting. Take the first action from your approved file.|మీరు ఆమోదించిన ఫైల్ సిద్ధంగా ఉంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి. అనువాదాన్ని ఎగుమతి ముందు చూసుకోండి. మొదటి చర్య మొదలుపెట్టండి.|मंज़ूर फ़ाइल तैयार है। PDF, दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें। अनुवाद निर्यात से पहले जाँचें। पहला कदम शुरू करें।
Voice guide · OFF|వాయిస్ గైడ్ · OFF|वॉइस गाइड · OFF
Voice guide · ON|వాయిస్ గైడ్ · ON|वॉइस गाइड · ON
KARYA voice guide|కార్య వాయిస్ గైడ్|कार्य वॉइस गाइड
Ask about KARYA or tell us the task you are putting off.|కార్య గురించి అడగండి లేదా వాయిదా పడిన పని చెప్పండి.|कार्य के बारे में पूछें या टाला हुआ काम बताएं।
What can KARYA do?|కార్య ఏం చేయగలదు?|कार्य क्या कर सकता है?
What details should I give?|ఏ వివరాలు చెప్పాలి?|क्या जानकारी दें?
Which languages?|ఏ భాషలు?|कौन सी भाषाएँ?
How do I save?|ఎలా సేవ్ చేయాలి?|कैसे सहेजें?
Do live calls use credits?|లైవ్ కాల్స్ క్రెడిట్లు వాడతాయా?|क्या लाइव कॉल में क्रेडिट लगते हैं?
Listen · Bulbul v3|వినండి · Bulbul v3|सुनें · Bulbul v3
Listen to draft choices · Bulbul v3|డ్రాఫ్ట్ ఎంపికలు వినండి · Bulbul v3|मसौदे के विकल्प सुनें · Bulbul v3
Listen to result summary · Bulbul v3|ఫలిత సారాంశం వినండి · Bulbul v3|नतीजे का सारांश सुनें · Bulbul v3
Optional live audio. One request per new answer; replay uses no new call.|ఐచ్ఛిక లైవ్ ఆడియో. కొత్త జవాబుకు ఒక కాల్; మళ్లీ వినడానికి కొత్త కాల్ లేదు.|वैकल्पिक लाइव ऑडियो। नए जवाब के लिए एक कॉल; दोबारा सुनने में नई कॉल नहीं।
Optional live status summary, not the full document. Replay uses no new call.|ఐచ్ఛిక లైవ్ స్థితి సారాంశం, పూర్తి డాక్యుమెంట్ కాదు. మళ్లీ వినడానికి కొత్త కాల్ లేదు.|वैकल्पिक लाइव स्थिति का सारांश, पूरा दस्तावेज़ नहीं। दोबारा सुनने में नई कॉल नहीं।
Your question or command|మీ ప్రశ్న లేదా ఆదేశం|आपका सवाल या निर्देश
Ask about KARYA or use a clear command|కార్య గురించి అడగండి లేదా స్పష్టమైన ఆదేశం చెప్పండి|कार्य के बारे में पूछें या स्पष्ट निर्देश दें
Hi, welcome to KARYA. I help you start digital work you've been putting off, from presentations and interview prep to plans and checklists. Tell me your task, deadline and important details. We review and save only after your approval. What would you like to do today?|నమస్తే! నేను కార్య. మీరు వాయిదా వేసిన పనిని మొదలుపెట్టడానికి సహాయం చేస్తాను. ప్రెజెంటేషన్, ఇంటర్వ్యూ సిద్ధత, ప్లాన్ లేదా చెక్‌లిస్ట్ తయారు చేయవచ్చు. మీ పని ఏంటి? గడువు, ముఖ్య వివరాలు చెప్పండి. మీరు చూసి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది.|नमस्ते, कार्य में स्वागत है। मैं टाले हुए डिजिटल काम, प्रेजेंटेशन, इंटरव्यू तैयारी, योजनाएँ और चेकलिस्ट शुरू करने में मदद करता हूँ। अपना काम, समयसीमा और ज़रूरी जानकारी बताएं। आपकी मंज़ूरी के बाद ही सहेजेंगे। आज आप क्या करना चाहेंगे?
Review all five task details on screen. Only say the two exact confirmation phrases if they are correct.|స్క్రీన్‌పై ఐదు వివరాలు చూసుకోండి. సరైనప్పుడు, ఫలితం తయారు చేయండి అని చెప్పండి. తర్వాత, వివరాలు చూశాను ఫలితం తయారు చేయండి అని నిర్ధారించండి.|स्क्रीन पर काम की पाँचों जानकारी जाँचें। सही होने पर ही दिखे दो पुष्टि वाले वाक्य बोलें।
For college, ask for a project outline and checklist; for a job, interview prep or an application draft; for work, a meeting agenda; for travel, an itinerary and packing list. KARYA does not book or send anything.|కాలేజీకి ప్రాజెక్ట్ రూపురేఖలు, చెక్‌లిస్ట్; ఉద్యోగానికి ఇంటర్వ్యూ సిద్ధత లేదా దరఖాస్తు డ్రాఫ్ట్; ఆఫీసుకు మీటింగ్ అజెండా; ప్రయాణానికి ప్రణాళిక, ప్యాకింగ్ జాబితా అడగండి. కార్య బుక్ చేయదు, ఏదీ పంపదు.|कॉलेज के लिए प्रोजेक्ट रूपरेखा और चेकलिस्ट; नौकरी के लिए इंटरव्यू तैयारी या आवेदन मसौदा; काम के लिए मीटिंग एजेंडा; यात्रा के लिए योजना और पैकिंग सूची पूछें। कार्य बुक या भेजता नहीं है।
You get useful digital drafts, plans or checklists to compare and review. Approve one before saving a local file; then download PDF, formatted document, print PDF or copy text.|పోల్చి చూసుకోవడానికి డిజిటల్ డ్రాఫ్టులు, ప్రణాళికలు లేదా చెక్‌లిస్టులు వస్తాయి. ఒకటి ఆమోదించిన తర్వాత స్థానిక ఫైల్ సేవ్ అవుతుంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి.|तुलना और समीक्षा के लिए डिजिटल मसौदे, योजनाएँ या चेकलिस्ट मिलती हैं। एक मंज़ूर करने के बाद स्थानीय फ़ाइल सहेजें। PDF, फ़ॉर्मेटेड दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें।
Start AI voice|AI వాయిస్ ప్రారంభించండి|AI आवाज़ शुरू करें
Stop AI voice|AI వాయిస్ ఆపండి|AI आवाज़ रोकें
AI voice|AI వాయిస్|AI आवाज़
Stop|ఆపు|रोकें
Voice ready.|వాయిస్ సిద్ధం.|आवाज़ तैयार है।
Voice stopped. Use your screen controls to continue.|వాయిస్ ఆగింది. కొనసాగించడానికి స్క్రీన్ నియంత్రణలు వాడండి.|आवाज़ रुकी है। आगे बढ़ने के लिए स्क्रीन नियंत्रण इस्तेमाल करें।
Another voice or task step is in progress.|మరో వాయిస్ లేదా పని దశ నడుస్తోంది.|दूसरा आवाज़ या काम का चरण चल रहा है।
Live voice is unavailable. Type or use the existing task controls.|లైవ్ వాయిస్ అందుబాటులో లేదు. టైప్ చేయండి లేదా పని నియంత్రణలు వాడండి.|लाइव आवाज़ उपलब्ध नहीं है। लिखें या मौजूदा काम नियंत्रण इस्तेमाल करें।
Allow microphone access. No recording starts until the welcome ends.|మైక్ అనుమతించండి. స్వాగతం ముగిసిన తర్వాతే రికార్డింగ్ మొదలవుతుంది.|माइक की अनुमति दें। स्वागत पूरा होने के बाद ही रिकॉर्डिंग शुरू होगी।
Microphone permission unavailable. Type or use Speak your task.|మైక్ అనుమతి లేదు. టైప్ చేయండి లేదా మీ పని చెప్పండి వాడండి.|माइक अनुमति नहीं मिली। लिखें या अपना काम बोलें।
Voice and task navigation|వాయిస్, పని నావిగేషన్|आवाज़ और काम नेविगेशन
Start voice-led work|వాయిస్‌తో పని ప్రారంభించండి|आवाज़ से काम शुरू करें
Stop voice-led work|వాయిస్‌తో పని ఆపండి|आवाज़ से काम रोकें
Optional voice-led work: up to ten short mic turns and three minutes. Audio goes to Saaras, read-back and replies to Bulbul; an explicitly confirmed guide question goes to 105B (up to three, no task context). Shared live credits apply. Check the full draft. Exact two-step confirmations create, save and request exports; browser taps may still be needed. Stop anytime.|ఐచ్ఛిక వాయిస్ పని: గరిష్ఠంగా పది చిన్న మైక్ టర్న్‌లు, మూడు నిమిషాలు. ఆడియో Saarasకు, తిరిగి చదవడం మరియు జవాబులు Bulbulకు; స్పష్టంగా నిర్ధారించిన గైడ్ ప్రశ్న 105Bకు (మూడు వరకు, పని వివరాలు పంపవు). షేర్డ్ లైవ్ క్రెడిట్లు వాడతాయి. పూర్తి డ్రాఫ్ట్ చూడండి. రెండు స్పష్టమైన నిర్ధారణలతో తయారు, సేవ్, ఎగుమతి అభ్యర్థన; బ్రౌజర్ ట్యాప్ అవసరం కావచ్చు. ఎప్పుడైనా ఆపండి.|वैकल्पिक आवाज़ वाला काम: अधिकतम दस छोटे माइक टर्न और तीन मिनट। ऑडियो Saaras को, दोहराव और जवाब Bulbul को; स्पष्ट रूप से पुष्ट गाइड सवाल 105B को (तीन तक, काम का संदर्भ नहीं)। साझा लाइव क्रेडिट लगते हैं। पूरा मसौदा जाँचें। दो सटीक पुष्टियों पर बनाएँ, सहेजें और निर्यात माँगें; ब्राउज़र टैप लग सकता है। कभी रोकें।
Voice work paused. Check the screen and continue manually.|వాయిస్ పని ఆగింది. స్క్రీన్ చూసి చేతితో కొనసాగించండి.|आवाज़ वाला काम रुका है। स्क्रीन जाँचकर हाथ से जारी रखें।
Voice work ended. Your approved file is ready; choose an export on screen.|వాయిస్ పని ముగిసింది. ఆమోదించిన ఫైల్ సిద్ధం; స్క్రీన్‌పై ఎగుమతి ఎంచుకోండి.|आवाज़ वाला काम समाप्त। मंज़ूर फ़ाइल तैयार है; स्क्रीन पर निर्यात चुनें।
The complete draft and context must be reviewed on screen before saving.|సేవ్ చేయడానికి ముందు స్క్రీన్‌పై పూర్తి డ్రాఫ్ట్, వివరాలు చూడండి.|सहेजने से पहले पूरा मसौदा और संदर्भ स्क्रीन पर जाँचें।
Read-back is unavailable for this task. Check the text and continue manually.|ఈ పనిని తిరిగి చదవడం అందుబాటులో లేదు. వచనం చూసి చేతితో కొనసాగించండి.|इस काम का बोलकर दोहराना उपलब्ध नहीं है। शब्द जाँचकर हाथ से जारी रखें।
The task or selected draft changed. No voice action was applied.|పని లేదా ఎంచుకున్న డ్రాఫ్ట్ మారింది. వాయిస్ చర్య ఏదీ అమలు కాలేదు.|काम या चुना मसौदा बदल गया। कोई आवाज़ वाला कदम लागू नहीं हुआ。
Say the exact phrase shown to continue; ordinary yes does not approve.|కొనసాగించడానికి చూపిన వాక్యం యథాతథంగా చెప్పండి; సాధారణ అవును ఆమోదం కాదు.|आगे बढ़ने के लिए दिखा वाक्य ठीक बोलें; सामान्य हाँ मंज़ूरी नहीं है।
Start hands-free guide|హ్యాండ్స్-ఫ్రీ గైడ్ ప్రారంభించండి|हैंड्स-फ़्री गाइड शुरू करें
Stop hands-free guide|హ్యాండ్స్-ఫ్రీ గైడ్ ఆపండి|हैंड्स-फ़्री गाइड रोकें
Optional microphone access while this tab is active. Up to five short voice turns; detected speech is sent to Saaras and guide audio uses Bulbul credits. Stop anytime. Plan, approval and download still need your confirmation on screen.|ఈ ట్యాబ్ చురుకుగా ఉన్నప్పుడు మాత్రమే ఐచ్ఛిక మైక్. గరిష్ఠంగా ఐదు చిన్న వాయిస్ టర్న్‌లు. మాటలు Saarasకు, గైడ్ ఆడియో Bulbulకు క్రెడిట్లు వాడతాయి. ఎప్పుడైనా ఆపండి. ప్రణాళిక, ఆమోదం, డౌన్‌లోడ్‌కు స్క్రీన్‌పై నిర్ధారణ అవసరం.|यह टैब सक्रिय होने पर ही वैकल्पिक माइक। अधिकतम पाँच छोटे वॉइस टर्न। बोली Saaras को भेजी जाती है और गाइड ऑडियो Bulbul क्रेडिट इस्तेमाल करता है। कभी भी रोकें। योजना, मंज़ूरी और डाउनलोड के लिए स्क्रीन पर पुष्टि चाहिए।
Listening. Speak one short question or task; silence stops recording.|వింటున్నాను. ఒక చిన్న ప్రశ్న లేదా పని చెప్పండి; మౌనంగా ఉంటే రికార్డింగ్ ఆగుతుంది.|सुन रहा हूँ। एक छोटा सवाल या काम बोलें; चुप होने पर रिकॉर्डिंग रुकेगी।
Check the displayed words. Say “Use these words” or stop and edit them.|చూపిన మాటలు చూడండి. “ఈ మాటలు వాడండి” అని చెప్పండి లేదా ఆపి సవరించండి.|दिखे शब्द जाँचें। “ये शब्द इस्तेमाल करें” बोलें या रोककर बदलें।
Hands-free guide is paused. Use the on-screen controls to continue.|హ్యాండ్స్-ఫ్రీ గైడ్ ఆగింది. కొనసాగించడానికి స్క్రీన్ నియంత్రణలు వాడండి.|हैंड्स-फ़्री गाइड रुकी है। आगे बढ़ने के लिए स्क्रीन नियंत्रण इस्तेमाल करें।
No clear speech detected. Nothing was sent.|స్పష్టమైన మాటలు వినబడలేదు. ఏదీ పంపలేదు.|स्पष्ट बोली नहीं मिली। कुछ नहीं भेजा गया।
Confirmation was not recognized. Check the displayed words; nothing was applied.|నిర్ధారణ గుర్తించలేదు. చూపిన మాటలను చూసుకోండి; ఏదీ అమలు కాలేదు.|पुष्टि पहचान में नहीं आई। दिखे शब्द जाँचें; कुछ लागू नहीं हुआ।
Voice guide limit reached. Check the displayed words and use the on-screen controls.|వాయిస్ గైడ్ పరిమితి చేరింది. చూపిన మాటలు చూసి స్క్రీన్ నియంత్రణలు వాడండి.|वॉइस गाइड सीमा पूरी हुई। दिखे शब्द जाँचकर स्क्रीन नियंत्रण इस्तेमाल करें।
Guide audio is playing. The microphone is off.|గైడ్ ఆడియో వస్తోంది. మైక్ ఆఫ్‌లో ఉంది.|गाइड ऑडियो चल रहा है। माइक बंद है।
Microphone unavailable. Use text or the guide choices.|మైక్ అందుబాటులో లేదు. వచనం లేదా గైడ్ ఎంపికలు వాడండి.|माइक उपलब्ध नहीं है। लिखें या गाइड विकल्प इस्तेमाल करें।
Record question|ప్రశ్న రికార్డ్ చేయండి|सवाल रिकॉर्ड करें
Record command|ఆదేశం రికార్డ్ చేయండి|निर्देश रिकॉर्ड करें
Stop and show text|ఆపి వచనం చూపించండి|रोकें और शब्द दिखाएं
Tap Record, allow the microphone, then Stop and show text. In manual mode, only explicit Stop sends audio to Saaras v4. Check the words before continuing.|రికార్డ్ నొక్కి మైక్ అనుమతించండి. ఆపితేనే Saaras v4కు ఆడియో వెళ్తుంది. మాటలను చూసి కొనసాగించండి.|रिकॉर्ड दबाकर माइक की अनुमति दें। स्पष्ट रूप से रोकने पर ही ऑडियो Saaras v4 को जाएगा। आगे बढ़ने से पहले शब्द जाँचें।
Use these words|ఈ మాటలు వాడండి|ये शब्द इस्तेमाल करें
Apply command|ఆదేశం అమలు చేయండి|निर्देश लागू करें
Use these words as my task|ఈ మాటలను నా పనిగా వాడండి|इन शब्दों को मेरा काम बनाएं
Speak my task|నా పని చెప్పండి|मेरा काम बोलें
Type my task|నా పని టైప్ చేయండి|मेरा काम लिखें
The guide answers only KARYA help topics and clear on-screen commands. It never approves or saves automatically.|గైడ్ కార్య సహాయ విషయాలు, స్పష్టమైన స్క్రీన్ ఆదేశాలకు మాత్రమే జవాబిస్తుంది. ఆటోమేటిక్‌గా ఆమోదించదు లేదా సేవ్ చేయదు.|गाइड केवल कार्य की मदद और स्पष्ट स्क्रीन निर्देशों के जवाब देता है। अपने आप मंज़ूर या सहेजता नहीं।
Live voice is unavailable. Use the guide choices or type your task.|లైవ్ వాయిస్ లేదు. గైడ్ ఎంపికలు లేదా టైపింగ్ వాడండి.|लाइव आवाज़ उपलब्ध नहीं है। गाइड विकल्प या लिखने का उपयोग करें।
Continue to create results|ఫలితాల కోసం కొనసాగించండి|नतीजा बनाने के लिए आगे बढ़ें
Review first draft|మొదటి డ్రాఫ్ట్ చూడండి|पहला मसौदा जाँचें
Review second draft|రెండో డ్రాఫ్ట్ చూడండి|दूसरा मसौदा जाँचें
Go to Approve & save|ఆమోదించి సేవ్ చేయడానికి వెళ్లండి|मंज़ूर करके सहेजने पर जाएं
Use selected export|ఎంచుకున్న ఎగుమతి వాడండి|चुना निर्यात इस्तेमाल करें
Check the recognized command. Tap to apply it.|గుర్తించిన ఆదేశాన్ని చూసి నొక్కండి.|पहचाना निर्देश जाँचकर दबाएं।
Guide answer ready.|గైడ్ జవాబు సిద్ధం.|गाइड जवाब तैयार है।
I only answer KARYA help topics and clear commands. Choose a help topic or tell us your task.|కార్య సహాయ విషయాలు, స్పష్టమైన ఆదేశాలకే జవాబు ఇస్తాను. సహాయ విషయం లేదా మీ పని ఎంచుకోండి.|मैं केवल कार्य की मदद और स्पष्ट निर्देशों का जवाब देता हूँ। मदद का विषय या अपना काम चुनें।
Review and confirm your task first.|ముందుగా పనిని చూసి నిర్ధారించండి.|पहले काम जाँचकर पुष्टि करें।
Tap Approve & save result on screen to confirm.|నిర్ధారించడానికి స్క్రీన్‌పై ఆమోదించి సేవ్ చేయండి నొక్కండి.|पुष्टि के लिए स्क्रीन पर मंज़ूर करके सहेजें दबाएं।
Export requested. Use the browser download or print controls if prompted.|ఎగుమతి కోరారు. బ్రౌజర్ అడిగితే డౌన్‌లోడ్ లేదా ప్రింట్ నియంత్రణలు వాడండి.|निर्यात माँगा गया। ब्राउज़र कहे तो डाउनलोड या प्रिंट नियंत्रण इस्तेमाल करें।
Review the displayed result before exporting.|ఎగుమతికి ముందు చూపిన ఫలితాన్ని చూసుకోండి.|निर्यात से पहले दिखा नतीजा जाँचें।
That command is not available in this step. Use the on-screen controls.|ఆ ఆదేశం ఈ దశలో లేదు. స్క్రీన్ నియంత్రణలు వాడండి.|यह निर्देश इस चरण में उपलब्ध नहीं है। स्क्रीन नियंत्रण इस्तेमाल करें।
Review the task details before continuing.|కొనసాగించే ముందు పని వివరాలు చూసుకోండి.|आगे बढ़ने से पहले काम के विवरण जाँचें।
Microphone unavailable. Use text or the guide choices.|మైక్ అందుబాటులో లేదు. టైపింగ్ లేదా గైడ్ ఎంపికలు వాడండి.|माइक उपलब्ध नहीं है। लिखें या गाइड विकल्प इस्तेमाल करें।
Recording limit reached. Record again or type.|రికార్డింగ్ పరిమితి చేరింది. మళ్లీ రికార్డ్ చేయండి లేదా టైప్ చేయండి.|रिकॉर्डिंग सीमा पूरी हुई। फिर रिकॉर्ड करें या लिखें।
Transcribing with Saaras v4…|Saaras v4తో మాటలను వచనంగా మారుస్తున్నాం…|Saaras v4 से शब्द लिखे जा रहे हैं…
Saaras v4 · Check these words before using them.|Saaras v4 · వాడే ముందు ఈ మాటలు చూసుకోండి.|Saaras v4 · इस्तेमाल से पहले ये शब्द जाँचें।
Speech could not be transcribed. Type or choose a guide topic.|మాటలు వచనంగా మారలేదు. టైప్ చేయండి లేదా సహాయ విషయం ఎంచుకోండి.|आवाज़ लिखी नहीं जा सकी। लिखें या मदद का विषय चुनें।
Recording… maximum 12 seconds. Tap Stop to send.|రికార్డింగ్… గరిష్ఠం 12 సెకన్లు. పంపడానికి ఆపండి నొక్కండి.|रिकॉर्डिंग… अधिकतम 12 सेकंड। भेजने के लिए रोकें दबाएं।
Guide answer ready. Replay uses no new call.|గైడ్ జవాబు సిద్ధం. మళ్లీ వినడానికి కొత్త కాల్ లేదు.|गाइड जवाब तैयार है। दोबारा सुनने में नई कॉल नहीं।
Preparing guide audio with Bulbul v3…|Bulbul v3తో గైడ్ ఆడియో సిద్ధమవుతోంది…|Bulbul v3 से गाइड ऑडियो तैयार हो रहा है…
Guide audio unavailable. The written answer is still here.|గైడ్ ఆడియో లేదు. రాసిన జవాబు అందుబాటులో ఉంది.|गाइड ऑडियो उपलब्ध नहीं है। लिखा जवाब मौजूद है।
Saaras v4 · Speech-to-text|Saaras v4 · మాటల నుంచి వచనం|Saaras v4 · आवाज़ से टेक्स्ट
Sarvam 105B · Draft generation|Sarvam 105B · డ్రాఫ్ట్ తయారీ|Sarvam 105B · मसौदा निर्माण
Sarvam Prism · Advisory review|Sarvam Prism · సలహా సమీక్ష|Sarvam Prism · सलाह वाली समीक्षा

Same draft text; compare route titles and review the full draft.|డ్రాఫ్ట్ వచనం ఒకటే. మార్గాల శీర్షికలను పోల్చి పూర్తి డ్రాఫ్ట్‌ను సమీక్షించండి.|मसौदे का पाठ एक जैसा है। विकल्पों के शीर्षक मिलाएं और पूरा मसौदा देखें।
Draft details overlap; compare route titles and full previews.|డ్రాఫ్ట్ వివరాలు కలిసివస్తున్నాయి. మార్గాల శీర్షికలు, పూర్తి నమూనాలను పోల్చండి.|मसौदों की जानकारी मिलती-जुलती है। विकल्पों के शीर्षक और पूरे मसौदे की तुलना करें।
Important details may be missing. Edit the task if you can resolve them, or keep this as an incomplete draft.|ముఖ్యమైన వివరాలు ఇంకా ఉండకపోవచ్చు. తెలిస్తే పనిని మార్చండి, లేకపోతే అసంపూర్ణ డ్రాఫ్ట్‌గా ఉంచండి.|ज़रूरी जानकारी छूटी हो सकती है। यदि पता है तो काम बदलें, या अधूरा मसौदा रखें।
I understand this draft may need more information.|ఈ డ్రాఫ్ట్‌కు ఇంకా సమాచారం అవసరమవచ్చని నాకు అర్థమైంది.|मैं समझता हूँ कि इस मसौदे में और जानकारी की ज़रूरत हो सकती है।
Important details may be missing. Acknowledge saving an incomplete draft or edit the task.|ముఖ్యమైన వివరాలు ఉండకపోవచ్చు. అసంపూర్ణ డ్రాఫ్ట్‌ను సేవ్ చేయడానికి అంగీకరించండి లేదా పనిని మార్చండి.|ज़रूरी जानकारी छूटी हो सकती है। अधूरा मसौदा सहेजने की पुष्टि करें या काम बदलें।
Saved as a draft with possible missing information. Verify the remaining details before relying on it.|సమాచారం ఇంకా అవసరమయ్యే డ్రాఫ్ట్‌గా సేవ్ అయింది. ఉపయోగించే ముందు మిగిలిన వివరాలను నిర్ధారించండి.|संभवतः अधूरी जानकारी वाला मसौदा सहेजा गया। उपयोग से पहले बाकी जानकारी जांच लें।
I compared dates, amounts and anything marked unknown with the original.|అసలు డ్రాఫ్ట్‌తో తేదీలు, మొత్తాలు, తెలియని వివరాలను పోల్చాను.|मैंने मूल मसौदे से तारीखें, रकम और अज्ञात जानकारी मिलाई है।
Compare with original saved draft|అసలు సేవ్ చేసిన డ్రాఫ్ట్‌తో పోల్చండి|मूल सहेजे मसौदे से तुलना करें
Another step is in progress. Your draft is unchanged.|మరో పని జరుగుతోంది. మీ డ్రాఫ్ట్ మారలేదు.|एक और काम जारी है। आपका मसौदा नहीं बदला।

I checked the translated details and dates.|అనువదించిన వివరాలు, తేదీలు చెక్ చేశాను.|मैंने अनुवादित विवरण और तारीखें जांच ली हैं।
New language sends saved draft to Sarvam and may use live credits. Original stays unchanged.|కొత్త భాషకు సేవ్ చేసిన డ్రాఫ్ట్ Sarvamకు వెళ్తుంది; క్రెడిట్లు వాడవచ్చు. అసలు డ్రాఫ్ట్ మారదు.|नई भाषा के लिए मसौदा Sarvam को जाएगा; लाइव क्रेडिट लग सकते हैं। मूल नहीं बदलेगा।
Draft saved · Result language|డ్రాఫ్ట్ సేవ్ అయింది · ఫలిత భాష|मसौदा सहेजा गया · नतीजे की भाषा
Live translation unavailable. Your original saved draft remains available.|లైవ్ అనువాదం అందుబాటులో లేదు. అసలు డ్రాఫ్ట్ ఇంకా అందుబాటులో ఉంది.|लाइव अनुवाद उपलब्ध नहीं है। मूल मसौदा उपलब्ध है।
Original saved draft.|అసలు సేవ్ చేసిన డ్రాఫ్ట్.|मूल सहेजा हुआ मसौदा।
Original saved draft|అసలు సేవ్ చేసిన డ్రాఫ్ట్|मूल सहेजा हुआ मसौदा
Preparing a separate translated draft…|విడిగా అనువాద డ్రాఫ్ట్ సిద్ధం చేస్తున్నాం…|अलग अनुवादित मसौदा तैयार हो रहा है…
Review the translated details before using or downloading this draft.|ఈ డ్రాఫ్ట్ వాడే ముందు అనువదించిన వివరాలను చెక్ చేయండి.|मसौदा इस्तेमाल या डाउनलोड करने से पहले अनुवादित विवरण जांच लें।
Translation unavailable or unverified. Your previous draft remains unchanged.|అనువాదం అందుబాటులో లేదు లేదా నిర్ధారించబడలేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद उपलब्ध नहीं है या सत्यापित नहीं हुआ। पिछला मसौदा अपरिवर्तित है।
Your session expired. Reload KARYA to continue. Your previous draft remains unchanged.|మీ సెషన్ ముగిసింది. కొనసాగించడానికి KARYAను మళ్లీ తెరవండి. మీ ముందు డ్రాఫ్ట్ మారలేదు.|आपका सत्र समाप्त हुआ। आगे बढ़ने के लिए KARYA फिर खोलें। पिछला मसौदा अपरिवर्तित है।
Live translation quota reached. Your previous draft remains unchanged.|లైవ్ అనువాద క్రెడిట్ పరిమితి చేరింది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|लाइव अनुवाद की क्रेडिट सीमा पूरी हुई। पिछला मसौदा अपरिवर्तित है।
Live translation is currently unavailable. Your previous draft remains unchanged.|లైవ్ అనువాదం ప్రస్తుతం అందుబాటులో లేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|लाइव अनुवाद अभी उपलब्ध नहीं है। पिछला मसौदा अपरिवर्तित है।
This saved document is too long for one bounded live translation. Your previous draft remains unchanged.|సేవ్ చేసిన డాక్యుమెంట్ ఒక లైవ్ అనువాదానికి చాలా పెద్దది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|सहेजा दस्तावेज़ एक लाइव अनुवाद के लिए बहुत लंबा है। पिछला मसौदा अपरिवर्तित है।
Live translation is temporarily unavailable. Your previous draft remains unchanged.|లైవ్ అనువాదం తాత్కాలికంగా అందుబాటులో లేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|लाइव अनुवाद अस्थायी रूप से उपलब्ध नहीं है। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: Sarvam returned an incomplete or unreadable result. Your previous draft remains unchanged.|Sarvam పూర్తి లేదా చదవగల అనువాదాన్ని ఇవ్వలేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|Sarvam से अधूरा या पढ़ने योग्य नतीजा नहीं मिला। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: a number, link, currency or document layout changed. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: సంఖ్య, లింక్, కరెన్సీ లేదా డాక్యుమెంట్ అమరిక మారింది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: संख्या, लिंक, मुद्रा या दस्तावेज़ का स्वरूप बदला। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: an unresolved detail changed. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: నిర్ధారించని వివరంలో మార్పు వచ్చింది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: एक अनसुलझा विवरण बदल गया। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: an unconfirmed detail was not preserved. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: నిర్ధారించని వివరాన్ని అలాగే ఉంచలేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: एक अपुष्ट विवरण सुरक्षित नहीं रहा। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: a deadline or appointment date changed. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: గడువు లేదా అపాయింట్‌మెంట్ తేదీ మారింది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: समयसीमा या मुलाक़ात की तारीख बदली। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: the response repeated the original language. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: మూల భాషలోనే సమాధానం వచ్చింది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: मूल भाषा में ही जवाब आया। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: the requested language or script was not returned. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: కోరిన భాష లేదా లిపి రాలేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: माँगी गई भाषा या लिपि नहीं मिली। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: the translated text was empty or too long. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: అనువాదం ఖాళీగా లేదా చాలా పెద్దగా ఉంది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: अनुवाद खाली या बहुत लंबा था। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: unsupported characters were returned. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: సపోర్ట్ లేని అక్షరాలు వచ్చాయి. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: असमर्थित अक्षर आए। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: the translation response was incomplete. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: అనువాదం అసంపూర్తిగా ఉంది. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: अनुवाद अधूरा था। पिछला मसौदा अपरिवर्तित है।
Translation unavailable or unverified: the translated details did not pass verification. Your previous draft remains unchanged.|అనువాదం నిర్ధారించలేదు: అనువాద వివరాలు ధృవీకరించబడలేదు. మీ ముందు డ్రాఫ్ట్ మారలేదు.|अनुवाद सत्यापित नहीं हुआ: अनुवाद के विवरण सत्यापन में सफल नहीं हुए। पिछला मसौदा अपरिवर्तित है।

Language|భాష|भाषा
Your progress|మీ పురోగతి|आपकी प्रगति
Execution stages|పని దశలు|काम के चरण
Task characters|పనిలోని అక్షరాలు|काम के अक्षर
English-letter characters|ఇంగ్లీషు అక్షరాల సంఖ్య|अंग्रेज़ी अक्षरों की संख्या
Editable draft preview|మార్చుకోగల నమూనా|बदलने योग्य मसौदा
First action|మొదటి చర్య|पहला कदम
Comparison table|పోలిక పట్టిక|तुलना तालिका
I keep putting off… I need…|నేను వాయిదా వేస్తున్న పని… నాకు కావాల్సింది…|मैं यह काम टाल रहा हूँ… मुझे चाहिए…
Roman-script version|ఇంగ్లీషు అక్షరాల రూపం|अंग्रेज़ी लिपि का रूप
This creates a local file only.|ఇది ఒక ఫైలును మాత్రమే తయారు చేస్తుంది.|इससे केवल एक स्थानीय फ़ाइल बनेगी।
Prism suggests important context may be missing. Review carefully.|కొన్ని ముఖ్యమైన వివరాలు మిస్సయ్యాయని Prism సూచిస్తోంది. జాగ్రత్తగా చూసుకోండి.|Prism का सुझाव है कि ज़रूरी जानकारी छूटी हो सकती है। ध्यान से जाँचें।
Script|లిపి|लिपि
STOP PROCRASTINATING|పనిని వాయిదా వేయొద్దు|काम टालना छोड़ें
Think ahead.|ముందే ఆలోచించండి.|आगे की सोचें।
Act with proof.|ఆధారంతో కార్యం చేయండి.|प्रमाण के साथ काम करें।
Tell us|మాకు చెప్పండి|हमें बताएं
Choose|ఎంచుకోండి|चुनें
Choose & review|ఎంచుకొని సమీక్షించండి|चुनें और जाँचें
Review selected draft|ఎంచుకున్న డ్రాఫ్ట్‌ను సమీక్షించండి|चुना मसौदा जाँचें
Review|సమీక్షించండి|जाँचें
Get result|ఫలితం పొందండి|नतीजा पाएं
← Back|← వెనక్కి|← वापस
Edit task|పని మార్చండి|काम बदलें
Task navigation|పని నావిగేషన్|काम नेविगेशन
Review your task|మీ పనిని సమీక్షించండి|अपना काम जांचें
Check your details, dates, times and requirements before continuing.|కొనసాగించే ముందు వివరాలు, తేదీలు, సమయాలు మరియు అవసరాలను తనిఖీ చేయండి.|आगे बढ़ने से पहले विवरण, तारीखें, समय और ज़रूरतें जांचें।
Review and confirm your typed task before continuing.|కొనసాగించే ముందు మీ పనిని సమీక్షించి నిర్ధారించండి.|आगे बढ़ने से पहले अपना लिखा काम जांच कर पुष्टि करें।
View saved result|సేవ్ చేసిన ఫలితాన్ని చూడండి|सहेजा गया नतीजा देखें
Shared voice budget is used up. You can still type your task.|పంచుకున్న వాయిస్ బడ్జెట్ అయిపోయింది. మీరు ఇంకా మీ పనిని టైప్ చేయవచ్చు.|साझा वॉइस बजट खत्म है। आप अपना काम लिख सकते हैं।
Shared live budget is used up. Try a free workshop example (not AI).|పంచుకున్న లైవ్ బడ్జెట్ అయిపోయింది. ఉచిత వర్క్‌షాప్ ఉదాహరణను ప్రయత్నించండి (AI కాదు).|साझा लाइव बजट खत्म है। मुफ़्त वर्कशॉप उदाहरण आज़माएं (AI नहीं)।
Use free workshop example|ఉచిత వర్క్‌షాప్ ఉదాహరణ వాడండి|मुफ़्त वर्कशॉप उदाहरण इस्तेमाल करें
← Edit task|← పని మార్చండి|← काम बदलें
Advanced view|మరిన్ని ఎంపికలు|अधिक विकल्प
01 / INTENT|01 / మీ పని|01 / आपका काम
What are you putting off?|మీరు ఏ పనిని వాయిదా వేస్తున్నారు?|आप कौन सा काम टाल रहे हैं?
How to describe your task|మీ పని ఎలా చెప్పాలి|अपना काम कैसे बताएं
Tell us what you need, when, who it is for, and the finished result you want. Include important limits or requirements.|ఏం కావాలి, ఎప్పటిలోపు, ఎవరికోసం, చివరి ఫలితం ఎలా ఉండాలో చెప్పండి. ముఖ్యమైన పరిమితులు కూడా చెప్పండి.|क्या चाहिए, कब तक, किसके लिए और अंतिम नतीजा कैसा हो, बताएं। ज़रूरी सीमाएं भी बताएं।
Example: I am a first-year BSc maths student. Our four-person Ramanujan project is due Friday at 10 AM. We need six slides and a short presentation. Create the slide outline, suggest reliable research topics, assign each team member a role, and make a final submission checklist. Our budget is ₹0; do not invent facts or sources.|ఉదాహరణ: నేను మొదటి సంవత్సరం BSc గణిత విద్యార్థిని. మా నలుగురి రామానుజన్ ప్రాజెక్ట్ శుక్రవారం ఉదయం 10కి సమర్పించాలి. ఆరు స్లైడ్లు, చిన్న ప్రదర్శన కావాలి. స్లైడ్ల రూపురేఖలు, నమ్మదగిన పరిశోధన అంశాలు, ప్రతి సభ్యుని బాధ్యతలు, చివరి చెక్‌లిస్ట్ ఇవ్వండి. బడ్జెట్ ₹0; వాస్తవాలు, మూలాలు ఊహించవద్దు.|उदाहरण: मैं प्रथम वर्ष का BSc गणित छात्र हूँ। चार सदस्यों का रामानुजन प्रोजेक्ट शुक्रवार सुबह 10 बजे जमा करना है। छह स्लाइड और छोटी प्रस्तुति चाहिए। स्लाइड रूपरेखा, विश्वसनीय शोध विषय, हर सदस्य की जिम्मेदारी और अंतिम चेकलिस्ट दें। बजट ₹0 है; तथ्य या स्रोत न गढ़ें।
Type your task|మీ పని టైప్ చేయండి|अपना काम लिखें
Speak your task|మీ పని చెప్పండి|अपना काम बोलें
VOICE WORKSPACE|మాటల ద్వారా|बोलकर बताएं
Speak your goal|మీ లక్ష్యం చెప్పండి|अपना लक्ष्य बताएं
You can speak in Telugu, Hindi or English.|మీరు తెలుగు, హిందీ లేదా ఇంగ్లీషులో మాట్లాడవచ్చు.|आप तेलुगु, हिंदी या अंग्रेज़ी में बोल सकते हैं।
Recording help|రికార్డింగ్ సహాయం|रिकॉर्डिंग सहायता
Tap Speak your task and allow the mic. When you finish, tap Stop to see your text. Review or edit it.|పని చెప్పండి నొక్కి మైక్ అనుమతించండి. పూర్తయ్యాక ఆపండి; వచ్చిన మాటలను చూసి మార్చవచ్చు.|काम बोलें दबाकर माइक की अनुमति दें। पूरा होने पर रोकें; लिखे शब्दों को जाँचें या बदलें।
Your audio is sent to Sarvam when you tap Stop. For Telugu or Hindi, switch to English letters without translating the words. Converting changed English letters back to native writing uses Sarvam.|ఆపినప్పుడు ఆడియో సర్వంకి వెళ్తుంది. తెలుగు లేదా హిందీ మాటలను అనువదించకుండా ఇంగ్లీషు అక్షరాల్లో చూడవచ్చు. మార్చిన అక్షరాలను మళ్లీ స్వలిపిలోకి మార్చడానికి సర్వం ఉపయోగపడుతుంది.|रोकने पर ऑडियो सर्वम को भेजा जाता है। तेलुगु या हिंदी शब्दों का अनुवाद किए बिना अंग्रेज़ी अक्षरों में देखें। बदले हुए अक्षरों को मूल लिपि में बदलने के लिए सर्वम का उपयोग होता है।
Record|రికార్డ్ చేయండి|रिकॉर्ड करें
Stop|ఆపండి|रोकें
Show text|మాటలను చూడండి|लिखे शब्द देखें
Recording|రికార్డింగ్|रिकॉर्डिंग
Spoken language|మాట్లాడే భాష|बोलने की भाषा
Auto-detect / code-mix|భాషను గుర్తించండి|भाषा अपने आप पहचानें
Vocabulary hints (optional)|ముఖ్య పదాలు (ఐచ్ఛికం)|ज़रूरी शब्द (वैकल्पिक)
Comma-separated terms, up to 12|గరిష్ఠంగా 12 పదాలు, కామాలతో|12 तक शब्द, कॉमा से अलग
Voice is optional; text mode remains available.|మాట్లాడడం ఐచ్ఛికం; టైప్ చేయవచ్చు.|बोलना ज़रूरी नहीं; लिख भी सकते हैं।
Voice reply options|మాటల సమాధాన ఎంపికలు|बोले गए जवाब के विकल्प
Speak short replies after successful planning and execution (1 API call per reply)|ప్రణాళిక, పని విజయవంతమైన తర్వాత చిన్న సమాధానాలను వినిపించండి (ప్రతి సమాధానానికి 1 API కాల్)|योजना और काम सफल होने पर छोटे जवाब सुनाएं (प्रति जवाब 1 API कॉल)
Speak current result (1 call)|ప్రస్తుత ఫలితాన్ని వినిపించండి (1 కాల్)|मौजूदा नतीजा सुनाएं (1 कॉल)
A voice request never approves or executes a route. Review and approve on screen.|మాటల ద్వారా చేసిన అభ్యర్థన పని మార్గాన్ని ఆమోదించదు, అమలు చేయదు. స్క్రీన్‌పై చూసి ఆమోదించండి.|बोलकर किया गया अनुरोध किसी विकल्प को मंज़ूर या लागू नहीं करता। स्क्रीन पर जांचकर मंज़ूरी दें।
Voice availability and limits depend on this deployment.|ఈ సేవ అమరికను బట్టి వాయిస్ అందుబాటు, పరిమితులు ఉంటాయి.|इस सेवा की व्यवस्था के अनुसार वॉइस की उपलब्धता और सीमाएं होती हैं।
Live voice is unavailable here. You can still type your task.|ఇక్కడ లైవ్ వాయిస్ అందుబాటులో లేదు. మీరు మీ పనిని టైప్ చేయవచ్చు.|यहां लाइव वॉइस उपलब्ध नहीं है। आप अपना काम लिख सकते हैं।
Public voice calls and paid script conversion use the shared credit budget, not individual allowances.|పబ్లిక్ వాయిస్ కాల్స్, చెల్లింపు లిపి మార్పులకు ఒకే షేర్డ్ క్రెడిట్ బడ్జెట్ ఉంటుంది; వ్యక్తిగత కోటా కాదు.|सार्वजनिक वॉइस कॉल और सशुल्क लिपि परिवर्तन साझा क्रेडिट बजट इस्तेमाल करते हैं, अलग-अलग व्यक्तिगत कोटा नहीं।
Voice transcription and replies count toward both local daily API and speech limits. Script conversion uses the daily API limit.|మాటలను టెక్స్ట్‌గా మార్చడం, మాట్లాడే సమాధానాలు రెండూ స్థానిక రోజువారీ API, వాయిస్ పరిమితుల్లో లెక్కవుతాయి. లిపి మార్పు రోజువారీ API పరిమితిలో లెక్కవుతుంది.|वॉइस से टेक्स्ट और बोले गए जवाब दोनों स्थानीय दैनिक API और वॉइस सीमाओं में गिने जाते हैं। लिपि परिवर्तन दैनिक API सीमा में गिना जाता है।
Your task|మీ పని|आपका काम
Your task in English letters|ఇంగ్లీషు అక్షరాల్లో మీ పని|अंग्रेज़ी अक्षरों में आपका काम
⇄ English letters|⇄ ఇంగ్లీషు అక్షరాలు|⇄ अंग्रेज़ी अक्षर
Show: English letters|ఇంగ్లీషు అక్షరాలు చూపించండి|अंग्रेज़ी अक्षर दिखाएं
⇄ Telugu script|⇄ తెలుగు లిపి|⇄ तेलुगु लिपि
⇄ Hindi script|⇄ హిందీ లిపి|⇄ हिंदी लिपि
Sync edit to original script|మూల లిపిలో మార్పు చేయండి|मूल लिपि में बदलाव करें
Sync edit to English letters|ఇంగ్లీషు అక్షరాల్లో మార్పు చేయండి|अंग्रेज़ी अक्षरों में बदलाव करें
Use original script only|మూల లిపి మాత్రమే వాడండి|केवल मूल लिपि इस्तेमाल करें
Use edited English letters|మార్చిన ఇంగ్లీషు అక్షరాలను వాడండి|बदले हुए अंग्रेज़ी अक्षर इस्तेमाल करें
Discard English-letter edits|ఇంగ్లీషు అక్షరాల మార్పులను వదిలేయండి|अंग्रेज़ी अक्षरों के बदलाव हटाएं
Use your edited English letters or update the other writing style before confirming.|నిర్ధారించే ముందు మార్చిన ఇంగ్లీషు అక్షరాలను వాడండి లేదా మరో లిపిని నవీకరించండి.|पुष्टि से पहले बदले हुए अंग्रेज़ी अक्षर इस्तेमाल करें या दूसरी लिपि अपडेट करें।
Using your edited English letters. Review and confirm the corrected task.|మార్చిన ఇంగ్లీషు అక్షరాలను వాడుతున్నాం. సరిచేసిన పనిని చూసి నిర్ధారించండి.|बदले हुए अंग्रेज़ी अक्षर इस्तेमाल हो रहे हैं। सुधारे गए काम की समीक्षा करके पुष्टि करें।
Need research sources?|పరిశోధన ఆధారాలు కావాలా?|शोध के स्रोत चाहिए?
Find background information or research-paper links from Wikipedia or Crossref. Enter a public topic only. Live fares and opening hours are not verified.|వికీపీడియా లేదా క్రాస్‌రెఫ్ నుంచి సమాచారం, పరిశోధన లింకులు పొందండి. వ్యక్తిగత వివరాలు వద్దు. తాజా ధరలు, వేళలు నిర్ధారించబడవు.|विकिपीडिया या क्रॉसरेफ से जानकारी और शोध लिंक पाएं। निजी जानकारी न दें। मौजूदा किराए और समय सत्यापित नहीं हैं।
Public topic (no personal details)|పబ్లిక్ అంశం (వ్యక్తిగత వివరాలు వద్దు)|सार्वजनिक विषय (निजी जानकारी नहीं)
Source type|ఆధార రకం|स्रोत का प्रकार
Background information|ప్రాథమిక సమాచారం|बुनियादी जानकारी
Research papers (metadata)|పరిశోధన పత్రాల వివరాలు|शोध पत्रों के विवरण
Use this public topic to look up sources.|ఈ అంశానికి ఆధారాలు వెతకండి.|इस विषय के स्रोत खोजें।
Result language|ఫలితం ఏ భాషలో కావాలి?|नतीजा किस भाषा में चाहिए?
Same as your task|మీ పని భాషలోనే|आपके काम की भाषा में
Review what you said|మీరు చెప్పినది చూసుకోండి|आपने जो कहा, उसे जाँचें
Detected language: Telugu.|గుర్తించిన భాష: తెలుగు.|पहचानी गई भाषा: तेलुगु।
Detected language: Hindi.|గుర్తించిన భాష: హిందీ.|पहचानी गई भाषा: हिंदी।
Detected language: English.|గుర్తించిన భాష: ఇంగ్లీష్.|पहचानी गई भाषा: अंग्रेज़ी।
Detected language unavailable.|భాష గుర్తింపు సమాచారం అందుబాటులో లేదు.|भाषा की पहचान की जानकारी उपलब्ध नहीं है।
Check the detected language in Review details, or record again.|వివరాల్లో గుర్తించిన భాషను చూడండి లేదా మళ్లీ రికార్డ్ చేయండి.|विवरण में पहचानी गई भाषा देखें या फिर से रिकॉर्ड करें।
Check names, dates, amounts and what you need.|పేర్లు, తేదీలు, మొత్తాలు, అవసరాలు చూసుకోండి.|नाम, तारीख, रकम और ज़रूरत जाँचें।
Original speech transcript (unchanged)|మూల మాటల టెక్స్ట్ (మార్పు లేదు)|मूल बोलकर दिया गया पाठ (अपरिवर्तित)
Common English words were shown in Telugu letters. Check the meaning before confirming.|కొన్ని సాధారణ ఇంగ్లీషు పదాలను తెలుగు అక్షరాల్లో చూపించాం. నిర్ధారించే ముందు అర్థాన్ని చూసుకోండి.|कुछ सामान्य अंग्रेज़ी शब्द तेलुगु अक्षरों में दिखाए गए हैं। पुष्टि से पहले अर्थ जांचें।
Confirm task|పని నిర్ధారించండి|काम की पुष्टि करें
Confirmed ✓|నిర్ధారించారు ✓|पुष्टि हुई ✓
Review details / wrong language?|వివరాలు / భాష తప్పిందా?|विवरण / गलत भाषा?
Wrong language?|భాష తప్పిందా?|गलत भाषा?
Choose the language you meant and record again.|సరైన భాష ఎంచుకుని మళ్లీ రికార్డ్ చేయండి.|सही भाषा चुनकर दोबारा रिकॉर्ड करें।
Check critical details|ముఖ్య వివరాలు చూసుకోండి|ज़रूरी विवरण जाँचें
People & quantities|వ్యక్తులు, సంఖ్యలు|लोग और संख्या
Headcount, units, amounts|వ్యక్తుల సంఖ్య, పరిమాణాలు|लोगों की संख्या, मात्रा
Time & dates|సమయం, తేదీలు|समय और तारीख
Duration, deadlines, schedules|వ్యవధి, గడువు, వేళలు|अवधि, अंतिम तारीख, समय
Budget & limits|బడ్జెట్, పరిమితులు|बजट और सीमाएं
Zero budget, maximum spend|సున్నా బడ్జెట్, గరిష్ఠ ఖర్చు|शून्य बजट, अधिकतम खर्च
Context & uncertainty|పరిస్థితి, అనిశ్చితి|स्थिति और अनिश्चितता
Venue, names, negation, unknowns|స్థలం, పేర్లు, తెలియని వివరాలు|स्थान, नाम, अज्ञात बातें
Requested outputs|కావలసిన ఫలితాలు|चाहिए गए नतीजे
Actions, agenda, checklist, exclusions|చర్యలు, కార్యక్రమం, జాబితా|कार्रवाई, कार्यक्रम, सूची
Choose status|స్థితి ఎంచుకోండి|स्थिति चुनें
Reviewed & accurate|చూశాను, సరైనది|जाँचा, सही है
Not relevant|వర్తించదు|लागू नहीं
Needs correction|సరిచేయాలి|सुधार चाहिए
Advanced settings and workshop examples|మరిన్ని సెట్టింగులు, ఉదాహరణలు|अधिक सेटिंग और उदाहरण
Try a sample goal ↗|నమూనా పని ప్రయత్నించండి ↗|नमूना काम आज़माएं ↗
Workshop example ↗|వర్క్‌షాప్ ఉదాహరణ ↗|कार्यशाला का उदाहरण ↗
Continue — create my result|కొనసాగించండి — ఫలితం తయారు చేయండి|आगे बढ़ें — नतीजा बनाएं
Continue — create my result →|కొనసాగించండి — ఫలితం తయారు చేయండి →|आगे बढ़ें — नतीजा बनाएं →
Try a free sample draft (not AI)|ఉచిత నమూనా (AI కాదు)|मुफ्त नमूना (AI नहीं)
02 / FORESIGHT|02 / ఎంపిక|02 / चुनाव
Choose what you want to create|ఏది తయారు చేయాలో ఎంచుకోండి|क्या बनाना है, चुनें
Help choosing a draft|ఫలితం ఎంచుకోవడంలో సహాయం|सही मसौदा चुनने में मदद
Help|సహాయం|मदद
Select the recommended draft or another version. You can review it before saving, or go back to edit your task.|సూచించిన నమూనా లేదా మరో రూపాన్ని ఎంచుకోండి. సేవ్ చేసే ముందు చూసుకోండి లేదా పని మార్చండి.|सुझाया गया मसौदा या दूसरा रूप चुनें। सहेजने से पहले जाँचें या काम बदलें।
Retrieved public sources|పొందిన పబ్లిక్ ఆధారాలు|मिले सार्वजनिक स्रोत
← Edit your task|← మీ పని మార్చండి|← अपना काम बदलें
RECOMMENDED DRAFT|సూచించిన నమూనా|सुझाया गया मसौदा
ANOTHER VERSION|మరో రూపం|दूसरा रूप
SAVED DRAFT|సేవ్ చేసిన నమూనా|सहेजा मसौदा
TRIED DRAFT|ప్రయత్నించిన నమూనా|आज़माया मसौदा
TASK COMPLETE|పని ఫైలు సిద్ధం|काम की फ़ाइल तैयार
03 / REVIEW YOUR RESULT|03 / ఫలితం సమీక్ష|03 / नतीजा जाँचें
Help reviewing your result|ఫలితాన్ని సమీక్షించడంలో సహాయం|नतीजा जाँचने में मदद
Read your draft. If it does not fit your task, go back and edit or choose another version. Save when it is ready.|తయారైనది చదవండి. సరిపోకపోతే పని మార్చండి లేదా మరో రూపాన్ని ఎంచుకోండి. సిద్ధమైతే సేవ్ చేయండి.|मसौदा पढ़ें। काम के मुताबिक न हो तो बदलें या दूसरा रूप चुनें। तैयार होने पर सहेजें।
Approve & save result|ఆమోదించి సేవ్ చేయండి|मंज़ूर कर सहेजें
Approve & save result →|ఆమోదించి సేవ్ చేయండి →|मंज़ूर कर सहेजें →
← Other options|← ఇతర ఎంపికలు|← दूसरे विकल्प
04 / YOUR DRAFT|04 / మీ ఫలితం|04 / आपका मसौदा
Your result is ready|మీ ఫలితం సిద్ధం|आपका नतीजा तैयार है
Your draft is saved|మీ నమూనా సేవ్ అయింది|आपका मसौदा सहेजा गया
Help saving your result|ఫలితం సేవ్ చేయడంలో సహాయం|नतीजा सहेजने में मदद
Download the formatted document or save a PDF. Save as Print PDF opens the print preview. Copy text for editing.|డాక్యుమెంట్ డౌన్‌లోడ్ చేయండి లేదా PDF సేవ్ చేయండి. ప్రింట్ PDF ఎంపిక ప్రింట్ ప్రివ్యూను తెరుస్తుంది. మార్చడానికి టెక్స్ట్ కాపీ చేయండి.|दस्तावेज़ डाउनलोड करें या PDF सहेजें। प्रिंट PDF विकल्प प्रिंट प्रीव्यू खोलता है। संपादन के लिए टेक्स्ट कॉपी करें।
Download text ↓|టెక్స్ట్ డౌన్‌లోడ్ ↓|टेक्स्ट डाउनलोड ↓
Copy text|టెక్స్ట్ కాపీ చేయండి|टेक्स्ट कॉपी करें
Copied|కాపీ అయింది|कॉपी हो गया
Copy unavailable — use download|కాపీ కుదరలేదు — డౌన్‌లోడ్ చేయండి|कॉपी नहीं हुआ — डाउनलोड करें
Download formatted document|డాక్యుమెంట్ డౌన్‌లోడ్|दस्तावेज़ डाउनलोड
Save as Print PDF|ప్రింట్ PDFగా సేవ్ చేయండి|प्रिंट PDF के रूप में सहेजें
PDF could not be saved — try Print PDF|PDF సేవ్ కాలేదు — ప్రింట్ PDF ప్రయత్నించండి|PDF नहीं सहेजी जा सकी — प्रिंट PDF आज़माएं
Save as PDF|PDFగా సేవ్ చేయండి|PDF में सहेजें
NEXT STEP|తదుపరి అడుగు|अगला कदम
Next step|తదుపరి అడుగు|अगला कदम
Mark when you start|మొదలుపెట్టినప్పుడు గుర్తించండి|शुरू करने पर दर्ज करें
Try one action from your approved file for two minutes.|ఆమోదించిన ఫైలులోని ఒక్క పనిని రెండు నిమిషాలు ప్రయత్నించండి.|मंज़ूर फ़ाइल का एक काम दो मिनट करके देखें।
Select if blocked|అడ్డంకి ఉంటే ఎంచుకోండి|रुकावट हो तो चुनें
Suggestions only. Nothing is sent or scheduled; a changed task needs review.|ఇవి సూచనలు మాత్రమే. ఏదీ పంపలేదు, షెడ్యూల్ చేయలేదు; పని మారితే మళ్లీ సమీక్షించండి.|केवल सुझाव। कुछ भेजा या तय नहीं हुआ; काम बदले तो फिर जाँचें।
Progress (optional)|పురోగతి (ఐచ్ఛికం)|प्रगति (वैकल्पिक)
You reported starting; not proof of completion.|మీరు మొదలుపెట్టినట్లు గుర్తించారు; పూర్తి అయినట్లు కాదు.|आपने शुरू करने की सूचना दी; यह काम पूरा होने का प्रमाण नहीं है।
Start now.|ఇప్పుడే మొదలుపెట్టండి.|अभी शुरू करें।
I have started my first step|మొదటి అడుగు మొదలుపెట్టాను|मैंने पहला कदम शुरू किया
First step marked started|మొదటి అడుగు మొదలైంది|पहला कदम शुरू हुआ
Something in your way?|ఏదైనా అడ్డుగా ఉందా?|कोई रुकावट?
No blocker selected|అడ్డంకి ఎంచుకోలేదు|रुकावट नहीं चुनी
Not enough time|సమయం సరిపోదు|समय कम है
Missing information|సమాచారం లేదు|जानकारी कम है
Task feels too big|పని చాలా పెద్దగా ఉంది|काम बहुत बड़ा लगता है
Missing resources|వనరులు లేవు|साधन नहीं हैं
Something else|మరో కారణం|कोई और बात
Track my progress (optional)|నా పురోగతి (ఐచ్ఛికం)|मेरी प्रगति (वैकल्पिक)
Start tracking|పురోగతి నమోదు చేయండి|प्रगति दर्ज करें
Not reported|నమోదు కాలేదు|दर्ज नहीं
Not yet complete|ఇంకా పూర్తికాలేదు|अभी पूरा नहीं
Partly complete|కొంత పూర్తయింది|कुछ पूरा हुआ
Complete|పూర్తయింది|पूरा हुआ
Time to start|మొదలుపెట్టిన సమయం|शुरू करने का समय
Not started|మొదలు కాలేదు|शुरू नहीं
Goal progress|లక్ష్య పురోగతి|लक्ष्य की प्रगति
File evidence|ఫైలు ఆధారం|फ़ाइल का प्रमाण
View progress record|పురోగతి వివరాలు చూడండి|प्रगति का रिकॉर्ड देखें
Clear measurements and turn off tracking|పురోగతి వివరాలు తొలగించండి|प्रगति का रिकॉर्ड मिटाएं
Start another task|మరో పని మొదలుపెట్టండి|दूसरा काम शुरू करें
Think ahead|ముందే ఆలోచించండి|आगे की सोचें
Mark started only when you actually begin.|నిజంగా మొదలుపెట్టినప్పుడు మాత్రమే గుర్తించండి.|वास्तव में शुरू करने पर ही दर्ज करें।
Start with this one action from your approved file. Take two minutes; you can stop after that.|ఆమోదించిన ఫైలులోని ఒక్క పనితో మొదలుపెట్టండి. రెండు నిమిషాలు ప్రయత్నించండి.|मंज़ूर फ़ाइल के इस एक काम से शुरू करें। दो मिनट कोशिश करें।
Open the verified draft and review or edit its first paragraph for two minutes. Check the recipient before sending anything yourself.|సేవ్ చేసిన డ్రాఫ్ట్ తొలి పేరాను రెండు నిమిషాలు చూసి మార్చండి. పంపే ముందు అందుకునే వ్యక్తిని నిర్ధారించండి.|सहेजे मसौदे का पहला अनुच्छेद दो मिनट जाँचें या बदलें। खुद भेजने से पहले प्राप्तकर्ता जाँचें।
Open the verified file and review its first actionable item for two minutes.|సేవ్ చేసిన ఫైలులో మొదటి పనిని రెండు నిమిషాలు చూసుకోండి.|सहेजी फ़ाइल खोलकर पहला काम दो मिनट जाँचें।
Open the verified checklist and act on its first applicable item for two minutes.|సేవ్ చేసిన జాబితాలో మొదటి వర్తించే పనిని రెండు నిమిషాలు చేయండి.|सहेजी सूची का पहला लागू काम दो मिनट करें।
Find one real supplier contact first. Then use the approved quote checklist; stop after two minutes if needed.|ముందుగా సంప్రదించగల నిజమైన సరఫరాదారుడి వివరాలు కనుక్కోండి. ఆ తర్వాత ఆమోదించిన కొటేషన్ చెక్‌లిస్ట్ వాడండి. అవసరమైతే రెండు నిమిషాల తర్వాత ఆపండి.|पहले संपर्क करने योग्य एक वास्तविक सप्लायर ढूंढें। फिर स्वीकृत कोटेशन चेकलिस्ट इस्तेमाल करें; ज़रूरत हो तो दो मिनट बाद रुकें।
Open the verified artifact and review its first item for two minutes.|సేవ్ చేసిన ఫైలు తెరిచి మొదటి అంశాన్ని రెండు నిమిషాలు చూడండి.|सहेजी फ़ाइल खोलकर पहली बात दो मिनट जाँचें।
Set a two-minute window now. Read only the first item in your approved file; stop after that if needed.|ఇప్పుడు రెండు నిమిషాలు పెట్టుకోండి. ఆమోదించిన ఫైలులో మొదటి అంశాన్ని మాత్రమే చదవండి; అవసరమైతే అక్కడితో ఆపండి.|अभी दो मिनट रखें। मंज़ूर फ़ाइल की पहली बात पढ़ें; ज़रूरत हो तो वहीं रुकें।
Identify one missing fact in the approved file. Leave it marked unknown; do not guess. Review the goal again when you learn it.|ఆమోదించిన ఫైలులో లేని ఒక వివరాన్ని గుర్తించండి. తెలియదని గుర్తు పెట్టండి; ఊహించవద్దు. తెలిసినప్పుడు పనిని మళ్లీ సమీక్షించండి.|मंज़ूर फ़ाइल की एक गायब जानकारी पहचानें। उसे अज्ञात रखें, अनुमान न लगाएं। पता चलने पर काम फिर जाँचें।
Shrink the task: open the file and work on just the first item. You do not need to finish the entire goal now.|పనిని చిన్నదిగా చేసుకోండి: ఫైలు తెరిచి మొదటి అంశంపై పని చేయండి. ఇప్పుడే మొత్తం పని పూర్తిచేయాల్సిన అవసరం లేదు.|काम छोटा करें: फ़ाइल खोलकर पहली बात पर काम करें। अभी पूरा लक्ष्य खत्म करना ज़रूरी नहीं।
Identify one resource you already have, or one free alternative. If none is available, revise the goal and seek a new approval.|మీ దగ్గర ఉన్న ఒక వనరు లేదా ఉచిత ప్రత్యామ్నాయం గుర్తించండి. ఏదీ దొరకకపోతే పనిని మార్చి మళ్లీ ఆమోదించండి.|एक उपलब्ध साधन या मुफ़्त विकल्प पहचानें। कुछ न मिले तो काम बदलकर फिर मंज़ूरी दें।
Name the obstacle to yourself, then choose the smallest reversible thing you can do with the approved file.|అడ్డంకి ఏంటో గుర్తించండి. ఆమోదించిన ఫైలుతో ఇప్పుడు చేయగల చిన్న, మార్చుకోగల పనిని ఎంచుకోండి.|रुकावट पहचानें, फिर मंज़ूर फ़ाइल से अभी किया जा सकने वाला छोटा और बदलने योग्य कदम चुनें।
I could not prepare a reliable result. Your task is still here; try a shorter request.|నమ్మదగిన ఫలితం సిద్ధం కాలేదు. మీ పని అలాగే ఉంది; కొంచెం చిన్నగా ప్రయత్నించండి.|भरोसेमंद नतीजा नहीं बना। आपका काम वहीं है; छोटा अनुरोध आज़माएं।
The live AI limit has been reached. You can still try a free sample draft.|లైవ్ AI పరిమితి ముగిసింది. ఉచిత నమూనా ప్రయత్నించవచ్చు.|लाइव AI की सीमा पूरी हुई। मुफ्त नमूना आज़मा सकते हैं।
The live AI limit has been reached. Your task is unchanged. You can try a free sample draft.|లైవ్ AI పరిమితి ముగిసింది. మీ పని అలాగే ఉంది. ఉచిత నమూనా ప్రయత్నించవచ్చు.|लाइव AI की सीमा पूरी हुई। आपका काम वहीं है। मुफ्त नमूना आज़मा सकते हैं।
Live AI reached its response limit before finishing the drafts. Your task is unchanged. Shorten the request before trying again.|డ్రాఫ్ట్‌లు పూర్తికాకముందే లైవ్ AI సమాధాన పరిమితి ముగిసింది. మీ పని అలాగే ఉంది. మళ్లీ ప్రయత్నించే ముందు అభ్యర్థనను కొంచెం చిన్నగా చేయండి.|मसौदे पूरे होने से पहले लाइव AI की जवाब की सीमा पूरी हो गई। आपका काम वहीं है। फिर आज़माने से पहले अनुरोध छोटा करें।
A presentation first action was in a different language. Your task is unchanged; no incomplete result was saved. You can specify your preferred language before another attempt.|ప్రెజెంటేషన్‌లో మొదటి చర్య వేరే భాషలో వచ్చింది. మీ పని అలాగే ఉంది; అసంపూర్ణ ఫలితాన్ని సేవ్ చేయలేదు. మళ్లీ ప్రయత్నించే ముందు మీకు కావాల్సిన భాషను పేర్కొనవచ్చు.|प्रेजेंटेशन की पहली कार्रवाई किसी दूसरी भाषा में आई। आपका काम वहीं है; अधूरा परिणाम सहेजा नहीं गया। फिर आज़माने से पहले अपनी पसंद की भाषा बता सकते हैं।
The presentation drafts repeat the same outline and team responsibilities. Your task is unchanged; no duplicate alternatives were saved. You can specify a different approach before another attempt.|ప్రెజెంటేషన్ డ్రాఫ్ట్‌లలో స్లైడ్ రూపురేఖలు, బృంద బాధ్యతలు ఒకేలా వచ్చాయి. మీ పని అలాగే ఉంది; ఒకేలా ఉన్న ప్రత్యామ్నాయాలను సేవ్ చేయలేదు. మరోసారి ప్రయత్నించే ముందు వేరే విధానాన్ని పేర్కొనవచ్చు.|प्रेजेंटेशन के मसौदों में वही रूपरेखा और टीम की जिम्मेदारियाँ दोहराई गईं। आपका काम वहीं है; एक जैसे विकल्प सहेजे नहीं गए। फिर आज़माने से पहले अलग तरीका बता सकते हैं।
A presentation draft did not meet the requested details. Your task is unchanged; no incomplete result was saved.|ప్రెజెంటేషన్ డ్రాఫ్ట్‌లో అడిగిన వివరాలు సరిగ్గా రాలేదు. మీ పని అలాగే ఉంది; అసంపూర్ణ ఫలితాన్ని సేవ్ చేయలేదు.|प्रेजेंटेशन मसौदे में मांगी गई जानकारी सही नहीं आई। आपका काम वहीं है; अधूरा परिणाम सहेजा नहीं गया।
A draft did not meet the requested format or include all required parts. Your task is unchanged; no incomplete result was saved.|ఒక డ్రాఫ్ట్ అడిగిన ఫార్మాట్‌లో లేదు లేదా కావాల్సిన భాగాలన్నీ రాలేదు. మీ పని అలాగే ఉంది; అసంపూర్ణ ఫలితాన్ని సేవ్ చేయలేదు.|एक मसौदा मांगे गए प्रारूप में नहीं था या सभी जरूरी भाग नहीं थे। आपका काम वहीं है; अधूरा परिणाम सहेजा नहीं गया।
A draft did not preserve a deadline or unconfirmed detail. Your task is unchanged; no incomplete result was saved.|ఒక డ్రాఫ్ట్‌లో గడువు లేదా ఇంకా నిర్ధారించని వివరాలు సరిగ్గా రాలేదు. మీ పని అలాగే ఉంది; అసంపూర్ణ ఫలితాన్ని సేవ్ చేయలేదు.|एक मसौदे में समय सीमा या अपुष्ट जानकारी सही नहीं रही। आपका काम वहीं है; अधूरा परिणाम सहेजा नहीं गया।
Live AI returned placeholder or duplicate drafts. Your task is unchanged; no incomplete result was saved.|లైవ్ AI అసంపూర్ణమైన లేదా ఒకేలా ఉన్న డ్రాఫ్ట్‌లను ఇచ్చింది. మీ పని అలాగే ఉంది; అసంపూర్ణ ఫలితాన్ని సేవ్ చేయలేదు.|लाइव AI ने अधूरे या एक जैसे मसौदे दिए। आपका काम वहीं है; अधूरा परिणाम सहेजा नहीं गया।
Live AI is temporarily unavailable or did not respond in time. Your task is unchanged. Try again later.|లైవ్ AI తాత్కాలికంగా అందుబాటులో లేదు లేదా సమయానికి స్పందించలేదు. మీ పని అలాగే ఉంది. తర్వాత ప్రయత్నించండి.|लाइव AI कुछ समय के लिए उपलब्ध नहीं है या समय पर जवाब नहीं आया। आपका काम वहीं है। बाद में कोशिश करें।
Live AI is currently unavailable. Your task is unchanged. You can try a free sample draft.|ప్రస్తుతం లైవ్ AI అందుబాటులో లేదు. మీ పని అలాగే ఉంది. ఉచిత నమూనా ప్రయత్నించవచ్చు.|लाइव AI अभी उपलब्ध नहीं है। आपका काम वहीं है। मुफ्त नमूना आज़मा सकते हैं।
KARYA could not complete this step. Your task is unchanged. Try again later.|ఈ దశ పూర్తికాలేదు. మీ పని అలాగే ఉంది. తర్వాత ప్రయత్నించండి.|यह चरण पूरा नहीं हुआ। आपका काम वहीं है। बाद में कोशिश करें।
Sample draft (not AI-generated).|నమూనా ఫలితం (AI తయారు చేసింది కాదు).|नमूना मसौदा (AI से नहीं बना)।
Your result is saved.|మీ ఫలితం సేవ్ అయింది.|आपका नतीजा सहेजा गया।
No drafts remain. Start another task.|మరో నమూనా లేదు. కొత్త పని మొదలుపెట్టండి.|कोई मसौदा बाकी नहीं। दूसरा काम शुरू करें।
Executing…|సేవ్ చేస్తున్నాం…|सहेज रहे हैं…
Planning…|తయారు చేస్తున్నాం…|तैयार कर रहे हैं…
Helpful details (optional)|ఉపయోగపడే వివరాలు (ఐచ్ఛికం)|मददगार जानकारी (वैकल्पिक)
Add only what matters to your task above.|అవసరమైన వివరాలు మాత్రమే పైన చేర్చండి.|ऊपर केवल ज़रूरी जानकारी जोड़ें।
Which subject or project topic?|ఏ సబ్జెక్టు లేదా ప్రాజెక్టు విషయం?|कौन सा विषय या प्रोजेक्ट?
When is it due, including time if important?|గడువు ఎప్పుడు? అవసరమైతే సమయం కూడా చెప్పండి.|कब तक करना है? ज़रूरी हो तो समय भी बताएं।
What should the final submission include (slides, report or model)?|చివరికి ఏది కావాలి (స్లైడ్లు, రిపోర్టు లేదా మోడల్)?|अंत में क्या चाहिए (स्लाइड, रिपोर्ट या मॉडल)?
Which course, year or group should it suit?|ఏ కోర్సు, సంవత్సరం లేదా గ్రూపుకు కావాలి?|किस कोर्स, वर्ष या समूह के लिए?
Which place or temple, and where are you starting from?|ఏ స్థలం లేదా దేవాలయం? ఎక్కడి నుంచి వెళ్తారు?|कौन सा स्थान या मंदिर, और कहाँ से जाएंगे?
Which date or time window?|ఏ తేదీ లేదా సమయం?|किस तारीख या समय में?
Any budget or travel constraints?|బడ్జెట్ లేదా ప్రయాణ పరిమితులు?|बजट या यात्रा की कोई सीमा?
What is it for, and what requirements matter?|దేనికోసం, ముఖ్యమైన అవసరాలు ఏమిటి?|किसलिए और क्या ज़रूरतें हैं?
Any budget or quantity limit?|బడ్జెట్ లేదా పరిమాణ పరిమితి ఉందా?|बजट या मात्रा की कोई सीमा?
Who should receive it?|ఎవరికి పంపాలి?|किसे भेजना है?
What should the message achieve?|ఈ సందేశంతో ఏమి సాధించాలి?|संदेश का उद्देश्य क्या है?
What usable result would help: a draft, plan or checklist?|ఏది ఉపయోగపడుతుంది: డ్రాఫ్ట్, ప్లాన్ లేదా పనుల జాబితా?|कौन सा नतीजा मदद करेगा: मसौदा, योजना या सूची?
Exploring alternatives…|ఫలితాలు సిద్ధం చేస్తున్నాం…|नतीजे तैयार कर रहे हैं…
Describe your goal first.|ముందుగా మీ పని చెప్పండి.|पहले अपना काम बताएं।
Confirm the public topic lookup before continuing.|కొనసాగించే ముందు పబ్లిక్ అంశం వెతకడానికి అనుమతించండి.|आगे बढ़ने से पहले सार्वजनिक विषय खोजने की अनुमति दें।
One quick question: what is the topic or recipient, and what should the finished draft contain? Add that here and continue.|ఒక చిన్న ప్రశ్న: విషయం లేదా అందుకునే వ్యక్తి ఎవరు? ఫలితంలో ఏం కావాలి? పైన చేర్చి కొనసాగించండి.|एक छोटा सवाल: विषय या प्राप्तकर्ता कौन है और मसौदे में क्या चाहिए? ऊपर जोड़कर आगे बढ़ें।
Recording failed. You can type instead.|రికార్డింగ్ కాలేదు. టైప్ చేయవచ్చు.|रिकॉर्डिंग नहीं हुई। आप लिख सकते हैं।
Microphone unavailable. Allow microphone permission or type your goal.|మైక్ అందుబాటులో లేదు. అనుమతి ఇవ్వండి లేదా టైప్ చేయండి.|माइक उपलब्ध नहीं है। अनुमति दें या लिखें।
Text ready. Check or edit what you said.|టెక్స్ట్ సిద్ధం. మీరు చెప్పినది చూసి మార్చండి.|लिखे शब्द तैयार हैं। उन्हें जाँचें या बदलें।
Text ready. Recording reached its limit; check the ending.|టెక్స్ట్ సిద్ధం. రికార్డింగ్ పరిమితి ముగిసింది; చివరి మాటలు చూసుకోండి.|लिखे शब्द तैयार हैं। रिकॉर्डिंग की सीमा पूरी हुई; आखिरी शब्द जाँचें।
Transcribing with Saaras…|మాటలను టెక్స్ట్‌గా మారుస్తున్నాం…|बोले शब्द लिख रहे हैं…
Recording ready. Tap Show text.|రికార్డింగ్ సిద్ధం. టెక్స్ట్ చూడండి నొక్కండి.|रिकॉर्डिंग तैयार है। लिखे शब्द देखें।
Your session expired. Reload KARYA and try again.|సెషన్ ముగిసింది. పేజీ మళ్లీ తెరిచి ప్రయత్నించండి.|सत्र खत्म हुआ। पेज खोलकर दोबारा कोशिश करें।
Something went wrong. Please try again.|ఏదో సమస్య వచ్చింది. మళ్లీ ప్రయత్నించండి.|कुछ समस्या हुई। दोबारा कोशिश करें।
These are suggestions only; nothing is scheduled or sent. If your goal changes, explore and approve a new strategy.|ఇవి సూచనలు మాత్రమే; ఏదీ పంపలేదు లేదా షెడ్యూల్ చేయలేదు. పని మారితే కొత్త ఫలితాన్ని సమీక్షించండి.|ये केवल सुझाव हैं; कुछ भेजा या तय नहीं किया गया। काम बदले तो नया नतीजा जाँचें।
With consent, this tab stores timing markers, a broad blocker category and your self-reported progress for this run. The JSON report omits timestamps and run identifiers. The timer starts when you enable tracking; no background monitoring, goal text, audio or server upload. Clear it anytime; starting a new plan replaces these measurements. Verified file creation is not proof that your real-world goal is complete.|మీ అనుమతితో ఈ ట్యాబ్ మొదలుపెట్టిన సమయం, అడ్డంకి, మీరు తెలిపిన పురోగతిని మాత్రమే ఉంచుతుంది. పని టెక్స్ట్ లేదా ఆడియో నిల్వ చేయదు, సర్వర్‌కి పంపదు. ఎప్పుడైనా తొలగించవచ్చు. ఫైలు తయారవడం అసలు పని పూర్తయిందనే ఆధారం కాదు.|आपकी अनुमति से यह टैब शुरू करने का समय, रुकावट और बताई गई प्रगति रखता है। काम का टेक्स्ट या ऑडियो सर्वर पर नहीं भेजता। कभी भी मिटा सकते हैं। फ़ाइल बनना वास्तविक काम पूरा होने का प्रमाण नहीं है।
Your original goal status (self-reported)|మీరు తెలిపిన లక్ష్య స్థితి|आपके बताए लक्ष्य की स्थिति
Verification receipt exists|ఫైలు నిర్ధారణ రికార్డు ఉంది|फ़ाइल सत्यापन का रिकॉर्ड है
You marked your first action started. This is your report, not independent proof.|మొదటి పనిని మొదలుపెట్టినట్లు మీరు తెలిపారు. ఇది మీ సమాచారం మాత్రమే.|आपने पहला काम शुरू बताया है। यह आपकी जानकारी है, स्वतंत्र प्रमाण नहीं।
Text edited. Update the other writing style before confirming.|టెక్స్ట్ మార్చారు. నిర్ధారించే ముందు మరో లిపిని నవీకరించండి.|टेक्स्ट बदला है। पुष्टि से पहले दूसरी लिपि अपडेट करें।
Check what was meant, not just the text. Edit missing or uncertain details and mark unknown facts explicitly.|అర్థాన్ని చూసుకోండి. తెలియని లేదా తప్పు వివరాలను సరిచేయండి.|अर्थ जाँचें। गलत या अज्ञात जानकारी स्पष्ट करें।
Your task is still here; try a shorter request.|మీ పని అలాగే ఉంది; చిన్నగా ప్రయత్నించండి.|आपका काम वहीं है; छोटा अनुरोध करें।
`;
const dictionary=new Map(rows.trim().split('\n').map(line=>{const [en,te,hi]=line.split('|');return[en,{te,hi}]}));
let language='en',script='roman',romanizer=null;
const memo=new WeakMap(), attributes=new WeakMap();
const ignore='[data-guide-model-answer],#preview,.final-document,.option-top,.option-intro:not(.preview-note),#actionTitle,#caveatModel,#sourceList,#coachReport,#voiceWords,[data-original-speech],#introCopy,#aboutKarya,#exampleHeading,.example-carousel,.example-grid,.hero-cta,#introLang,#introScript,textarea,script,style,#providerBrand';
// Translate only application-owned recovery templates around the literal
 // approved action. The quoted user/model content is never transliterated.
const recoveryTemplates=[
 [/^Spend only two minutes on the first part of “(.+)”\. Stop there if needed\.$/s,
  ['“','” మొదటి భాగంపై రెండు నిమిషాలు మాత్రమే పని చేయండి. అవసరమైతే అక్కడితో ఆపండి.'],
  ['“','” के पहले हिस्से पर सिर्फ दो मिनट लगाएं। ज़रूरत हो तो वहीं रुकें।']],
 [/^For “(.+)”, write down the one fact you are missing\. Leave it marked unknown; do not guess\.$/s,
  ['“','” కోసం తెలియని ఒక్క వివరాన్ని రాసుకోండి. తెలియదని గుర్తు పెట్టండి; ఊహించవద్దు.'],
  ['“','” के लिए एक गायब जानकारी लिखें। उसे अज्ञात रखें; अनुमान न लगाएं।']],
 [/^Break “(.+)” into one tiny action you can do now\. You do not have to finish the rest\.$/s,
  ['“','” పనిని ఇప్పుడే చేయగల ఒక్క చిన్న అడుగుగా మార్చుకోండి. మిగతావన్నీ ఇప్పుడే పూర్తిచేయనవసరం లేదు.'],
  ['“','” को अभी किए जा सकने वाले एक छोटे कदम में बाँटें। बाकी सब अभी पूरा करना ज़रूरी नहीं।']],
 [/^For “(.+)”, check what you already have\. If a required resource is missing, keep it unresolved and revise the plan before acting\.$/s,
  ['“','” కోసం మీ దగ్గర ఉన్న వనరులు చూసుకోండి. అవసరమైనది లేకుంటే ఊహించకుండా, పని మొదలుపెట్టే ముందు ప్లాన్ మార్చండి.'],
  ['“','” के लिए उपलब्ध साधन देखें। कोई ज़रूरी साधन न हो तो उसे अनसुलझा रखें और काम से पहले योजना बदलें।']],
 [/^What is stopping “(.+)”\? Name the obstacle and choose one small reversible step\.$/s,
  ['“','” పనికి అడ్డంకి ఏమిటి? దాన్ని గుర్తించి చిన్న, మార్చుకోగల అడుగును ఎంచుకోండి.'],
  ['“','” में रुकावट क्या है? उसे पहचानकर एक छोटा, बदलने योग्य कदम चुनें।']]
];
function romanUI(value){return romanizer(value,language==='te'?'te-IN':'hi-IN').replace(/॥/g,'..').replace(/।/g,'.')}
function translated(s){
 if(language==='en')return s;
 for(const [pattern,te,hi] of recoveryTemplates){const m=s.match(pattern);if(m){const parts=language==='te'?te:hi;const convert=piece=>script==='roman'&&romanizer?romanUI(piece):piece;return convert(parts[0])+m[1]+convert(parts[1])}}
 const entry=dictionary.get(s);
 let value=entry?.[language];
 if(!value){
  const route=s.match(/^(\d+ \/ )(.+)$/);
  if(route&&dictionary.has(route[2]))value=route[1]+dictionary.get(route[2])[language];
  const advisory=s.match(/^Prism goal fit (\d+)% · Missing-context opinion (\d+)%$/);if(advisory)value=language==='te'?'Prism లక్ష్య సరిపోలిక '+advisory[1]+'% · లేని వివరాల అభిప్రాయం '+advisory[2]+'%':'Prism लक्ष्य मेल '+advisory[1]+'% · छूटी जानकारी का अनुमान '+advisory[2]+'%';
  const coach=s.match(/^First action from (approved original|reviewed translation): (.+)$/s);if(coach){let prefix=language==='te'?(coach[1]==='reviewed translation'?'సమీక్షించిన అనువాదంలోని మొదటి చర్య: ':'ఆమోదించిన అసలు ఫైలులో మొదటి చర్య: '):(coach[1]==='reviewed translation'?'जाँचे अनुवाद का पहला कदम: ':'मंज़ूर मूल का पहला कदम: ');if(script==='roman'&&romanizer)prefix=romanUI(prefix);return prefix+coach[2]}
  const first=s.match(/^First action: (.+)$/s);
  if(first){let prefix=language==='te'?'మొదటి చర్య: ':'पहला कदम: ';if(script==='roman'&&romanizer)prefix=romanUI(prefix);return prefix+first[1]}
  const detect=s.match(/^Language detection score: (\d+)% \(not transcription accuracy\)\.$/);
  if(detect)value=language==='te'?'భాష గుర్తింపు స్కోర్: '+detect[1]+'% (ట్రాన్స్‌క్రిప్షన్ ఖచ్చితత్వం కాదు).':'भाषा पहचान स्कोर: '+detect[1]+'% (लिप्यंतरण की सटीकता नहीं)।';
  const length=s.match(/^This saved draft is longer than the ([\d,]+)-character live translation limit\. Your original remains available\.$/);
  if(length)value=language==='te'?'ఈ డ్రాఫ్ట్ లైవ్ అనువాదానికి '+length[1]+' అక్షరాల పరిమితి కంటే పెద్దది. అసలు డ్రాఫ్ట్ అందుబాటులో ఉంది.':'यह मसौदा लाइव अनुवाद की '+length[1]+' अक्षरों की सीमा से लंबा है। मूल मसौदा उपलब्ध है।';
  const max=s.match(/^Max (\d+) sec$/);
  if(max)value=language==='te'?'గరిష్ఠం '+max[1]+' సెకన్లు':'अधिकतम '+max[1]+' सेकंड';
  const duration=s.match(/^Record up to (\d+) seconds\. Allow microphone access to start\.$/);
  if(duration)value=language==='te'?duration[1]+' సెకన్ల వరకు రికార్డ్ చేయండి. మైక్ అనుమతించండి।':duration[1]+' सेकंड तक रिकॉर्ड करें। माइक की अनुमति दें।';
 }
 if(value==null)return s;
 return script==='roman'&&romanizer?romanUI(value):value;
}
function process(root){
 if(root.nodeType===Node.TEXT_NODE){
  const parent=root.parentElement;if(!parent||parent.closest(ignore))return;
  const old=root.nodeValue||'', prior=memo.get(root);
  const original=prior&&old===prior.rendered?prior.original:old;
  const key=original.trim();if(!key)return;
  const value=translated(key);
  const rendered=original.replace(key,()=>value);
  memo.set(root,{original,rendered});
  if(old!==rendered)root.nodeValue=rendered;
  return;
 }
 if(root.nodeType!==Node.ELEMENT_NODE&&root.nodeType!==Node.DOCUMENT_NODE)return;
 if(root.nodeType===Node.ELEMENT_NODE&&root.closest(ignore))return;
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 let n;while((n=walker.nextNode()))process(n);
}
function translateAttributes(root){
 const targets=[...(root.nodeType===Node.ELEMENT_NODE?[root]:[]),...root.querySelectorAll('[aria-label],[placeholder]')];
 for(const el of targets){for(const name of ['aria-label','placeholder']){
  const current=el.getAttribute(name);if(current==null)continue;
  const cached=attributes.get(el)||{}, before=cached[name], original=before&&current===before.rendered?before.original:current;
  if(!dictionary.has(original))continue;
  const rendered=translated(original);cached[name]={original,rendered};attributes.set(el,cached);
  if(current!==rendered)el.setAttribute(name,rendered);
 }}
}
function setLocale(lang,writing,converter){
 language=['en','te','hi'].includes(lang)?lang:'en';script=writing==='native'?'native':'roman';romanizer=converter;
 document.documentElement.lang=language;process(document.body);translateAttributes(document.body);
}
const observer=new MutationObserver(records=>{
 for(const r of records){
  if(r.type==='characterData')process(r.target);
  else if(r.type==='attributes')translateAttributes(r.target);
  else for(const n of r.addedNodes){process(n);if(n.nodeType===Node.ELEMENT_NODE)translateAttributes(n)}
 }
});
observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-label','placeholder']});
window.KaryaLocale={setLocale,translated};
})();
