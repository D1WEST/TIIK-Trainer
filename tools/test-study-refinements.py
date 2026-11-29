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
