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
 ['Hello I am under water please help',[]],
 ['',[]],
 ['hi',[]],
];
for(const [task,expected] of cases){const got=questions(task);assert.deepEqual(got.map(x=>x.id),expected,task);assert.ok(got.length<=2);console.log('PASS:',task||'empty');}
