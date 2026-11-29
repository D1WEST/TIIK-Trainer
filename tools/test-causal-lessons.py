"""Verify concrete causal explanations cover all six requested topics."""
from pathlib import Path
import json,re
from audit_bank import mul,rem
root=Path(__file__).resolve().parents[1]
bank=json.loads((root/'app/bank.json').read_text(encoding='utf-8'))
count=0
for task in bank['tasks']:
    expected=task['topic'] in ('05','06','07','08','09','10')
    assert task['solution'].count('### Почему выбираем именно эти данные и действия')==int(expected),task['id']
    assert not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',task['solution']),task['id']
    if expected:
        count+=1
        assert task['solution'].count('### Решение по исходным данным')==1
        # Every referenced concrete diagram is actually packaged.
        for name in re.findall(r'\]\(assets/study/([^()]+)\)',task['solution']):
            assert (root/'app/assets/study'/name).exists(),(task['id'],name)
assert count==300
examples=0
for topic in ('05','06','07','08','09','10'):
    chapter=(root/f'sources/theory/{topic}.md').read_text(encoding='utf-8')
    chunks=re.split(r'(?=^## Разбор задания )',chapter,flags=re.M)[1:]
    for chunk in chunks:
        assert '### Почему выбираем именно эти данные и действия' in chunk
        assert chunk.index('### Почему выбираем')<chunk.index('### Рассуждение и вычисления')
    examples+=len(chunks)
assert examples==91
# Newly introduced complete examples, independently checked.
H=['1010101','0110011','0001111'];c='0110011';damaged='0110001'
assert all(sum(int(a)*int(b) for a,b in zip(row,c))%2==0 for row in H)
assert [sum(int(a)*int(b) for a,b in zip(row,damaged))%2 for row in H]==[0,1,1]
assert mul(0b0101,0b1101,1<<30)==0b0111001
assert rem(0b0101000,0b1101)==0b110
assert rem(0b0101110,0b1101)==0
assert '### Почему' not in (root/'sources/solutions-before-causal.md').read_text(encoding='utf-8-sig')
print('PASS: 300 task explanations; 91 self-contained worked examples; concrete images packaged; Hamming and both cyclic encoding examples verified.')
