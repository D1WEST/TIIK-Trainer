const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {control,plan}=require('../app/blank-fields.js'),E=require('../app/engine.js');
const bank=JSON.parse(fs.readFileSync(path.join(__dirname,'../app/bank.json'),'utf8')),byId=id=>bank.tasks.find(t=>t.id===id);let dropdowns=0,inputs=0;
for(const task of bank.tasks.filter(t=>t.type==='blanks')){
 const layout=plan(task),fields=layout.fields||layout.groups.flatMap(g=>g.fields);
 assert.equal(fields.length,task.answer.length,`all fields retained ${task.id}`);
 assert.deepEqual(fields.map(f=>f.index),task.answer.map((_,i)=>i),`answer order retained ${task.id}`);
 for(const f of fields){if(f.type==='select'){dropdowns++;assert.ok(f.options.some(o=>E.normalize(o)===E.normalize(task.answer[f.index])));assert.ok(f.options.length>=2);}else inputs++;}
 assert.ok(E.grade(task,task.answer));
}
for(const id of [5,7,181,238])assert.ok(plan(byId(id)).fields.every(f=>f.type==='select'));
for(const id of [3,98,451,490])assert.ok(plan(byId(id)).fields.every(f=>f.type==='input'));
assert.equal(plan(byId(243)).layout,'bits');assert.equal(plan(byId(411)).layout,'bits');
assert.equal(plan(byId(194)).layout,'paired');assert.equal(plan(byId(194)).groups.length,6);
assert.ok(plan(byId(194)).groups.slice(0,4).flatMap(g=>g.fields).every(f=>f.type==='input'));
assert.ok(plan(byId(194)).groups.slice(4).flatMap(g=>g.fields).every(f=>f.type==='select'));
assert.ok(plan(byId(7)).fields.at(-1).before.includes('простого'));
console.log(`PASS: all 400 blank tasks; ${dropdowns} semantic dropdowns; ${inputs} free inputs; mixed fields, bit groups and old answer values preserved.`);
