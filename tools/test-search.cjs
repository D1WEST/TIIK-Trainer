const assert=require('node:assert/strict'),S=require('../app/search.js'),bank=require('../app/bank.json');
const index=S.index(bank.tasks),first=q=>index.search(q,5)[0]?.task.id;
assert.equal(first('нейтралным элментом'),3,'two misspelled words');
assert.equal(first('дeление пoле Галуа'),118,'mixed Latin/Cyrillic OCR');
assert.equal(first('№ 529'),529);assert.equal(first('задание 7'),7);
assert.deepEqual(index.search('и на укажите'),[]);
assert.deepEqual(index.search('qzvxxqqzzzz'),[]);
assert.equal(first('нейтральным элементом в группе рациональных чисел относительно операции сложения и умножения'),3);
assert(index.search('расстаяние Хемминга',5).some(r=>/Х[еэ]мминга/i.test(r.task.prompt)));
assert.equal(S.normalize('дeление пoле'),S.normalize('деление поле'));
assert.equal(S.normalize('раз-\nделить'),S.normalize('разделить'));
assert.equal(S.normalize('0,25'),S.normalize('0.25'));
assert.notEqual(S.normalize('−1'),S.normalize('1'));
assert(S.segments('Нейтральным элементом','нейтралным элментом').filter(s=>s.match).length===2);
const fixtures=S.index([
  {id:1,prompt:'Разделить 5 : 3 над полем Галуа',answer:['секретныйключ'],solution:'уникальноерешение'},
  {id:2,prompt:'Разделить 3 : 5 над полем Галуа',template:'Результат [скрытыйответ]'},
  {id:3,prompt:'Расстояние между словами 110010 и 111000'},
  {id:4,prompt:'Расстояние между словами 110010 и 111001'},
  {id:5,prompt:'Координата −1'},
  {id:6,prompt:'Координата 1'}
]);
assert.equal(fixtures.search('Разделить 3 : 5')[0].task.id,2,'operand order matters');
assert.equal(fixtures.search('Расстояние 110010 111001')[0].task.id,4,'binary data must match exactly');
assert.equal(fixtures.search('Координата −1')[0].task.id,5,'negative sign matters');
for(const q of ['секретныйключ','уникальноерешение','скрытыйответ'])assert.deepEqual(fixtures.search(q),[],'answer keys and solutions excluded');
// Every exact source question must retrieve an identical question, even when variants are tied.
for(const id of [3,5,7,36,118,171,194,287,400,529]){
  const task=bank.tasks.find(t=>t.id===id),r=index.search(task.prompt,5);
  assert(r.length&&r.some(d=>d.task.prompt===task.prompt),`source question ${id}`);
}
console.log('PASS: fuzzy search, OCR substitutions, inflections, IDs, ordered operands, exact binary values, signed numbers, no answer-key indexing, bank retrieval.');
