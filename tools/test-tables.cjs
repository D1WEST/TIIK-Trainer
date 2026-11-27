const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const format=require('../app/format.js'),marked=require('../app/vendor/marked.min.js'),katex=require('../app/vendor/katex.min.js');
const bank=JSON.parse(fs.readFileSync(path.join(__dirname,'../app/bank.json'),'utf8'));let count=0;
const problems=[];
for(const topic of bank.topics){
 const html=format.render(topic.theory,marked,katex);
 for(const match of html.matchAll(/<table>([\s\S]*?)<\/table>/g)){
  count++;const table=match[1],columns=[...table.matchAll(/<th(?:\s[^>]*)?>/g)].length;
  for(const row of (table.match(/<tbody>([\s\S]*?)<\/tbody>/)||[]).slice(1)){
   for(const tr of row.matchAll(/<tr>([\s\S]*?)<\/tr>/g)){
    const cells=[...tr[1].matchAll(/<td(?:\s[^>]*)?>([\s\S]*?)<\/td>/g)];
    if(cells.length!==columns||cells.some(c=>!c[1].replace(/<[^>]*>/g,'').trim()))problems.push({topic:topic.id,columns,cells:cells.map(c=>c[1].slice(0,80))});
   }
  }
 }
}
assert.deepEqual(problems,[],'All table rows must have a nonempty cell for every column');
for(const cell of ['&#124;5−12&#124; = 7','`a|b`','$|x-y|$']){
 const html=format.render('| A | B |\n|---|---|\n| '+cell+' | filled |',marked,katex);
 assert.equal((html.match(/<td>/g)||[]).length,2);assert.ok(html.includes('filled'));
}
console.log(`PASS: ${count} rendered theory tables; all columns populated; absolute-value, code and math pipes stay inside their cells.`);
