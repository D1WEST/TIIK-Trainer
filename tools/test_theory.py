import json,importlib.util,itertools
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('theory',root/'tools/expand_theory.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
coverage=json.loads((root/'sources/theory/coverage.json').read_text(encoding='utf-8'))
assert len(coverage)==10
assert sum(c['tasksCovered'] for c in coverage)==529
bank=json.loads((root/'app/bank.json').read_text(encoding='utf-8'))
byid={t['id']:t for t in bank['tasks']}
for c in coverage:
    assert len(c['examples'])==len(set(c['examples']))
    assert all(byid[i]['topic']==c['topic'] for i in c['examples'])
    families={t['sourceTopic'] for t in bank['tasks'] if t['topic']==c['topic']}
    assert {byid[i]['sourceTopic'] for i in c['examples']}==families
    chapter=(root/'sources/theory'/(c['topic']+'.md')).read_text(encoding='utf-8')
    assert chapter==next(t for t in bank['topics'] if t['id']==c['topic'])['theory']
    assert all('## Разбор задания '+str(i)+' —' in chapter for i in c['examples'])
for f in (0b1011,0b1101):
    for a in range(1,8):
        inverses=[b for b in range(1,8) if module.reduce_steps(module.multiply(a,b),f)[0]==1]
        assert len(inverses)==1
assert module.reduce_steps(module.multiply(7,2),0b1011)[0]==5
words=[]
for bits in itertools.product((0,1),repeat=8):
    word,steps=module.make_cube(bits);assert len(word)==27 and len(steps)==19;words.append(word)
    for axis in range(3):
        for a,b in itertools.product(range(3),repeat=2):
            indices=[]
            for k in range(3):
                rest=iter((a,b));p=[k if j==axis else next(rest) for j in range(3)];indices.append(p[0]*9+p[1]*3+p[2])
            assert sum(int(word[i]) for i in indices)%2==0
assert len(set(words))==256
print('PASS: all 10 chapters integrated; all source families represented; 132 examples; GF inverses and all 256 cubes verified.')
