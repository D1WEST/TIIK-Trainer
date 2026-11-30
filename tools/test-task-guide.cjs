const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),b=JSON.parse(fs.readFileSync(path.join(root,'app/bank.json'),'utf8')),g=b.taskGuide;
const F=require('../app/format.js'),marked=require('../app/vendor/marked.min.js'),katex=require('../app/vendor/katex.min.js');
const assigned=g.groups.flatMap(x=>x.taskIds),samples=g.groups.flatMap(x=>x.examples);
assert.equal(assigned.length,529);assert.equal(new Set(assigned).size,529);
assert.deepEqual([...assigned].sort((a,b)=>a-b),b.tasks.map(t=>t.id).sort((a,b)=>a-b));
for(const group of g.groups){
 assert.ok(group.examples.length && group.route && group.goal);
 for(const id of group.examples)assert.ok(group.taskIds.includes(id));
 for(const id of group.taskIds)assert.equal(b.tasks.find(t=>t.id===id).topic,group.topic);
}
for(const [id,text] of Object.entries(g.workedExamples)){
 const errors=[];const rendered=F.render(text,marked,katex,errors);assert.deepEqual(errors,[],`guide formula ${id}`);
 assert.ok(!rendered.includes('TIIKMATHSLOT'));
}
for(const id of [197,200,219,268,269,341,342,357,360])assert.ok(samples.includes(id),`special method example ${id}`);
console.log(`PASS: ${g.groups.length} methods/variants; ${samples.length} samples; all 529 IDs assigned exactly once; guide examples render correctly.`);
