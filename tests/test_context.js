'use strict';
const assert=require('node:assert/strict');
const {questions}=require('../static/context');
const cases=[
 ['I need a college project tomorrow',['topic','format']],
 ['Prepare a college project about Ramanujan tomorrow at 10am, five slides with speaking points',[]],
 ['నాకు రేపు కాలేజీ ప్రాజెక్టు చేయాలి',['topic','format']],
 ['कल कॉलेज प्रोजेक्ट बनाना है',['topic','format']],
 ['Plan a temple trip',['place','date']],
 ['I want to buy cattle',['purpose','budget']],
 ['Draft an email to my teacher asking for an extension',[]],
 ['Prepare a college project about climate for my group. I have a deadline; five slides',['date','group']],
 ['Prepare a college project about AI with my group, tomorrow, five slides',['group']],
 ['Need a college project about climate, deadline not given, five slides',[]],
 ['నేను BSc కంప్యూటర్ సైన్స్ మొదటి సంవత్సరం విద్యార్థిని. డిసెంబర్ 29 ఉదయం 10 గంటలకు 4 మంది గ్రూపుతో కాలేజీలో AI ప్రాజెక్ట్ సమర్పించాలి. బడ్జెట్ 0 రూపాయలు. 6 స్లైడ్ల ప్రెజెంటేషన్ రూపురేఖలు, ప్రతి సభ్యుని బాధ్యతలు, చివరి సమర్పణ చెక్‌లిస్ట్ కావాలి. అంశం ఇంకా నిర్ణయించలేదు. తెలుగు భాషలో ఇవ్వండి.',[]],
 ['Prepare a temple trip from Hyderabad with a deadline, budget ₹4000',['date']],
 ['Prepare a temple trip from Hyderabad, budget ₹4000, date undecided',[]],
 ['कल कॉलेज प्रोजेक्ट का विषय AI है, 6 स्लाइड और 4 सदस्य',['group']],
 ['Hello I am under water please help',[]],
 ['',[]],
 ['hi',[]],
];
for(const [task,expected] of cases){const got=questions(task);assert.deepEqual(got.map(x=>x.id),expected,task);assert.ok(got.length<=2);console.log('PASS:',task||'empty');}
