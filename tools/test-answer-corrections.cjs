const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),bank=JSON.parse(fs.readFileSync(path.join(root,'app/bank.json'),'utf8'));
const corrections=JSON.parse(fs.readFileSync(path.join(root,'sources/answer-corrections.json'),'utf8'));
const E=require('../app/engine.js');
for(const [id,fix] of Object.entries(corrections)){
  const task=bank.tasks.find(t=>t.id===Number(id));
  assert.deepEqual(task.answer,fix.answer,`corrected answer ${id}`);
  assert.ok(task.sourceAnswer && task.answerCorrection,`provenance ${id}`);
  assert.ok(E.grade(task,fix.answer),`correct computation accepted ${id}`);
  if(task.type!=='number')assert.ok(!E.grade(task,task.sourceAnswer),`known incorrect legacy answer rejected ${id}`);
  if(task.type==='number')assert.deepEqual(task.fields.map(f=>f.value),fix.answer.map(a=>Number(a.replace(',','.'))));
}
console.log(`PASS: ${Object.keys(corrections).length} corrected keys and provenance; incorrect discrete keys rejected; numerical tolerance preserved.`);
