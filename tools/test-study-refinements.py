from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
chapters=[p.read_text(encoding='utf-8') for p in sorted((root/'sources/theory').glob('*.md'))]
for text in chapters:
    assert not re.search(r'^\|Из первой скобки\|Из второй скобки\|',text,re.M)
    assert not re.search(r'^\|Метка\|Три бита\|Откуда десятичная метка\|',text,re.M)
hamming=(root/'sources/theory/05.md').read_text(encoding='utf-8')
intro=hamming.split('## Разбор задания ')[0]
assert all(term in intro for term in ['Синдром —','Проверочная матрица','Общая чётность','Дуальный код','05-syndrome-computation.svg'])
body=re.search(r'H=\\begin\{bmatrix\}(.*?)\\end\{bmatrix\}',intro,re.S)[1]
matrix=[[int(x) for x in row.split('&')] for row in body.split('\\\\')]
assert len(matrix)==3 and all(len(row)==7 for row in matrix)
for position in range(7):
    received=[int(i==position) for i in range(7)]
    syndrome=[sum(a*b for a,b in zip(row,received))%2 for row in matrix]
    assert sum(bit*2**i for i,bit in enumerate(syndrome))==position+1
    received[position]^=1
    assert all(sum(a*b for a,b in zip(row,received))%2==0 for row in matrix)
assert all(sum(row)%2==0 for row in matrix),'all-ones error demonstrates undetected nonzero error'
print('PASS: calculation tables removed; syndrome defined before tasks; H locates all seven single errors with the documented bit order.')

# Check the mathematical claims of the new mini examples independently.
from itertools import product
for topic in range(1,11):
    text=(root/f'sources/theory/{topic:02}.md').read_text(encoding='utf-8')
    opening=text.split('## Разбор задания ')[0]
    expected={5:'05-cause-addresses',6:'06-cause-small',7:'07-cause-product',8:'08-cause-build-cube',9:'09-cause-wires',10:'10-cause-name-flow'}.get(topic,f'{topic:02}-purpose')
    assert expected+'.svg' in opening
    assert '{picture}' not in opening and '{votes}' not in opening

def remainder(value,divisor):
    while value.bit_length()>=divisor.bit_length():
        value^=divisor<<(value.bit_length()-divisor.bit_length())
    return value

def multiply(a,b):
    raw=0
    for i in range(b.bit_length()):
        if b>>i&1:raw^=a<<i
    return remainder(raw,0b1011)

assert multiply(4,2)==3 and multiply(7,2)==5
assert multiply(2,5)==1 and multiply(5,5)==7
cycle=[1]
for _ in range(7):cycle.append(multiply(cycle[-1],2))
assert cycle==[1,2,4,3,6,7,5,1]
assert remainder(0b1000,0b111)==1
assert remainder(0b1001,0b111)==0
assert [sum(int('0110011'[i-1]) for i in positions)%2 for positions in [(1,3,5,7),(2,3,6,7),(4,5,6,7)]]==[0,0,0]
book=['000','101','011','110']
assert [sum(a!=b for a,b in zip('100',word)) for word in book]==[1,1,3,1]
# Viterbi example: enumerate every two-step path, compare only those ending in 0.
paths=[]
for inputs in product(range(2),repeat=2):
    memory=0;outputs=[]
    for bit in inputs:
        outputs.append(f'{bit}{bit^memory}');memory=bit
    cost=sum(a!=b for a,b in zip(''.join(outputs),'1001'))
    if memory==0:paths.append((inputs,cost))
assert sorted(paths,key=lambda p:p[1])==[((1,0),1),((0,0),2)]
print('PASS: all ten purpose-first introductions; GF arithmetic/cycle, cyclic remainder, Hamming encoding, ambiguous decoding and Viterbi mini examples checked.')
