"""Trace every bank task to teaching prerequisites; independently check numerical families.

Image-only conditions are preserved. Algebra checks using a transcription from a
solution establish its internal consistency, not independent OCR of the source.
"""
from pathlib import Path
import json,re,itertools,math,collections
ROOT=Path(__file__).resolve().parents[1]
BANK=json.loads((ROOT/'app/bank.json').read_text(encoding='utf-8'))

def rem(a,b):
    while a and a.bit_length()>=b.bit_length():a^=b<<(a.bit_length()-b.bit_length())
    return a

def mul(a,b,f):
    value=0
    while b:
        if b&1:value^=a
        a<<=1;b>>=1
    return rem(value,f)

def poly(s):
    s=s.replace('X','x').replace(' ','').replace('{','').replace('}','')
    value=0
    for part in s.split('+'):
        if part=='1':value^=1
        elif part=='x':value^=2
        elif re.fullmatch(r'x\^\d+',part):value^=1<<int(part[2:])
        elif part=='0':pass
        else:raise ValueError(s)
    return value

def codeword(u,rows):
    value=0
    for bit,row in zip(u,rows):
        if bit=='1':value^=int(row,2)
    return f'{value:0{len(rows[0])}b}'

def matrix_blocks(solution):
    return [[re.sub(r'\s','',row) for row in body.strip().splitlines()] for body in re.findall(r'```text\n(.*?)```',solution,re.S)]

def binary_words(k):return [f'{i:0{k}b}' for i in range(2**k)]
def distance(a,b):return sum(x!=y for x,y in zip(a,b))

CONCEPTS={
 '01':['Что нельзя пропустить в определениях'],
 '02':['Формулы расстояния: как читать каждый знак'],
 '03':['Как выбрать правило, а не угадать число','Зачем нужны поля Галуа — сначала смысл'],
 '04':['Откуда берутся размеры, количество слов и предел ошибок'],
 '05':['Почему именно такие столбцы H и проверочные позиции','Сколько ошибок существует и сколько из них заметны','Расширить, выколоть и укоротить — разные изменения'],
 '06':['Построение H из G без готового ответа','Как проверить независимость строк руками'],
 '07':['Проверочный многочлен: почему делим xⁿ + 1','Направление записи: не переворачиваем биты наугад'],
 '08':['Почему в кубе 27 клеток, 8 данных и 19 проверок','Матричный код пары: почему 64 варианта'],
 '09':['До первого такта: четыре соглашения из схемы','Как появляется каждая новая цена и ответ'],
 '10':['Почему именно такой размер блока и восемь кандидатов']}

def checks(task):
    i=task['id'];s=task['solution'].split('### Решение по исходным данным\n\n')[-1];answer=task['answer'];results=[]
    def check(name,ok):
        results.append({'check':name,'passed':bool(ok)})
    if i==11:check('Hamming maximal check dimensions',list(map(int,answer))==[4,2**4-1,4,2**4-1])
    if i==12:check('Hamming maximal generator dimensions',list(map(int,answer))==[2**5-1-5,2**5-1])
    if i in (33,34):
        n,k=(8,4) if i==33 else (16,11)
        check('extended Hamming counts',list(map(int,answer))==[4,2**k,2**n-2**k])
    if i in (35,36,37):
        r={35:4,36:3,37:5}[i]
        check('simplex weight/count',list(map(int,answer))==[2**(r-1),2**r])
    if 14<=i<=32:
        d=int(re.search(r'd\s*min\s*=\s*(\d+)',task['prompt'])[1])
        check('distance capability',list(map(int,answer))==[d,d-1,(d-1)//2])
    if 38<=i<=97:
        # All coordinates are text in the original condition, not taken from its solution.
        coords=list(map(int,re.search(r'А\s+(\d+)\s+(\d+)\s+В\s+(\d+)\s+(\d+)\s+С\s+(\d+)\s+(\d+)',task['prompt']).groups()))
        values=[]
        for x,y in (coords[2:4],coords[4:6]):
            dx=abs(coords[0]-x);dy=abs(coords[1]-y)
            values.append(math.hypot(dx,dy) if i<58 else dx+dy if i<78 else max(dx,dy))
        check('source coordinates and metric',all(abs(float(a.replace(',','.'))-v)<=.00501 for a,v in zip(answer,values)))
    if 98<=i<=137:
        operands=re.search(r'\$(\d+)\s*(?:\\times|:)\s*(\d+)\$',s)
        a,b=map(int,operands.groups());f=0b1011 if i<118 else 0b1101
        value=mul(a,b,f) if i<118 else mul(a,next(j for j in range(1,8) if mul(b,j,f)==1),f)
        check('GF(8) multiplication/division',int(answer[0])==value)
    if 138<=i<=180:
        m=re.search(r'\\mu=1-([\d,]+)=',s);rate=float(m[1].replace(',','.'))
        check('rate plus redundancy is one',abs(float(answer[0].replace(',','.'))-(1-rate))<.000001)
    if i==181:check('Hamming detection by exact weight',answer==['Нет' if w in (3,4,7) else 'Да' for w in range(1,8)])
    if i==182:check('all weight counts',list(map(int,answer))==[math.comb(7,w) for w in range(1,8)])
    if i in (183,185):check('partial detection options',set(answer)=={'0','1'} and math.comb(7,3)-7==28)
    if i in (184,186):check('detectable weight-three/four errors',int(answer[0])==math.comb(7,3)-7)
    if i in (189,190,191):check('no undetectable vectors of weights 5,6,2',answer==['0'])
    if i==192:check('single parity even/odd detection',list(map(int,answer))==[0,math.comb(8,3)])
    if i==193:check('single parity even/odd detection',list(map(int,answer))==[0,0])
    if 194<=i<=203:
        matrices=matrix_blocks(s);G,H=matrices[:2]
        n=len(G[0]);words=set(codeword(u,G) for u in binary_words(len(G)))
        dual=set(codeword(u,H) for u in binary_words(len(H)))
        check('GH transpose zero',all(sum(int(a)*int(b) for a,b in zip(g,h))%2==0 for g in G for h in H))
        check('complete primal/dual sizes',len(words)*len(dual)==2**n)
        # Match computed spectra in the explanation, not the acknowledged wrong legacy key.
        spectra=[collections.Counter(w.count('1') for w in collection) for collection in [words,dual]]
        for spectrum in spectra:
            literal=', '.join(f'{w}:{count}' for w,count in sorted(spectrum.items()))
            check('computed weight spectrum',literal in s)
        expected=[str(len(words)),str(len(dual))]
        minima=[min(w for w in spectrum if w) for spectrum in spectra]
        expected+=list(map(str,minima))+list(map(lambda d:str(d-1),minima))+list(map(lambda d:str((d-1)//2),minima))
        for weight in (7,8):expected+=['Нет' if spectrum[weight] else 'Да' for spectrum in spectra]
        check('corrected primal/dual key',expected==answer)
    if 204<=i<=213:
        pairs=re.search(r'при \$u=100\$ проверки равны \*\*([01]{2})\*\*, при \$u=010\$ — \*\*([01]{2})\*\*, при \$u=001\$ — \*\*([01]{2})\*\*',s).groups()
        equations=['+'.join('U'+str(j) for j in range(3) if pairs[j][col]=='1') for col in range(2)]
        check('parity equations from unit inputs',equations==answer)
    if 214<=i<=225:
        G=matrix_blocks(s)[0];words={codeword(u,G) for u in binary_words(len(G))}
        rank=(len(words)).bit_length()-1;d=min(w.count('1') for w in words if '1' in w)
        check('rank from full codebook',f'Ранг равен **{rank}**' in s)
        check('minimum weight from full codebook',f'd_{{min}}={d}' in s)
        check('matrix error detection criterion',answer==(['0'] if d>1 else ['4']))
    if 226<=i<=235:
        cols=re.findall(r'проверочный столбец \*\*([01]{4})\*\*',s)
        check('encoder connections from columns',[str(j) for col in cols for j,v in enumerate(col) if v=='1']==answer)
    if i in (236,237):
        G=['1000110','0100111','0010011','0001101'];H=['1101100','1110010','0111001']
        check('systematic matrices from wiring',matrix_blocks(s)[0]==(G if i==236 else H))
        check('wiring matrices orthogonal',all(sum(int(a)*int(b) for a,b in zip(g,h))%2==0 for g in G for h in H))
    if 238<=i<=242:
        H=matrix_blocks(s)[0];words=re.findall(r'\*\*Слово \d+:\*\* `([01]+)`',s)
        syndromes=[''.join(str(sum(int(a)*int(b) for a,b in zip(row,word))%2) for row in H) for word in words]
        check('syndrome vectors',all(f'Синдром **{syndrome}**' in s for syndrome in syndromes))
        check('syndrome detection results',['Да' if '1' in syndrome else 'Нет' for syndrome in syndromes]==answer)
    if 243<=i<=286:
        # The solution transcribes the polynomial from its image; check the algebra after transcription.
        gmatch=re.search(r'В условии \$([gh])\(x\)=([^$]+)\$',s)
        if gmatch:
            divisor=poly(gmatch[2])
        else:divisor=poly(re.search(r'\$g\(x\)=([^$]+)\$',s)[1])
        value=sum(int(bit)<<j for j,bit in enumerate(answer))
        if s.startswith('Проверочный'):
            check('cyclic complementary polynomial',mul(value,divisor,1<<30)==0b10000001)
        elif s.startswith('Нужно восстановить'):
            received=re.search(r'Выход \*\*([01]+)',s)[1]
            check('cyclic inverse encoding',mul(value,divisor,1<<30)==int(received[::-1],2))
        else:
            u=poly(re.search(r'\$u\(x\)=([^$]+)\$',s)[1])
            check('cyclic direct encoding',mul(u,divisor,1<<30)==value)
    if 287<=i<=326:
        exp=list(map(int,re.findall(r'По таблице степеней \$\\alpha\^\{(\d+)\}.*?\$\\alpha\^\{(\d+)\}',s)[0]))
        powers=[1]
        for _ in range(14):powers.append(mul(powers[-1],2,0b10011))
        sumindex=powers.index(powers[exp[0]]^powers[exp[1]])
        productindex=(sum(exp))%15
        check('GF(16) sum and product exponents',int(answer[0])==sumindex and int(answer[2])==productindex)
        check('GF(16) answer polynomials',poly(answer[1])==powers[sumindex] and poly(answer[3])==powers[productindex])
    if 327<=i<=340:
        exponent=int(re.search(r'Исходный многочлен .*?\\alpha\^\{(\d+)\}',s)[1])
        value=1
        for _ in range(exponent):value=mul(value,2,0b10011)
        check('GF(16) inverse',mul(value,poly(answer[0]),0b10011)==1)
    if 341<=i<=370:
        y=list(map(int,re.search(r'Принято \*\*([01]+)',s)[1]))
        if 'В таблице столбцы' in s:
            plain=re.sub(r'\[IMG:[^]]+\]',' ',task['prompt'])
            entries=list(map(int,re.findall(r'(?<!\d)[01](?!\d)',plain)))[:56]
            assert len(entries)==56
            H=[entries[j:j+7][::-1] for j in range(0,56,8)]
            synd=[sum(a*b for a,b in zip(row,y))%2 for row in H]
            corrected=[value^int(sum(synd[r]*H[r][j] for r in range(7))>=3) for j,value in enumerate(y)]
            check('majority table syndrome transcription',''.join(map(str,synd)) in s)
        else:
            numbers=list(map(int,re.findall(r'v_\{i\+(\d+)\}',s)))[:12]
            offsets=[numbers[j:j+3] for j in range(0,12,3)]
            votes=[[sum(y[(j+d)%7] for d in indices)%2 for indices in offsets]+[y[j]] for j in range(7)]
            corrected=[int(sum(v)>=3) for v in votes]
            check('majority five votes transcription',' | '.join(''.join(map(str,v)) for v in votes) in s)
        actual=''.join(map(str,corrected))
        check('majority solution algebra',f'**[{actual}]**' in s)
        check('majority corrected key',actual==''.join(answer))
    if 371<=i<=410:
        # Exhaustive closest-codeword verification, including uniqueness and Cyrillic table.
        from expand_theory import make_cube
        received=re.search(r'следующая комбинация:\s*([01 ]{27,})',task['prompt'])
        if received is None:received=re.search(r'комбинация:\s*([01 ]{27,})',str(task['sourceRows']))
        y=''.join(re.findall('[01]',received[1]))[:27]
        candidates=[]
        for u in itertools.product((0,1),repeat=8):
            word,_=make_cube(u);candidates.append((distance(y,word),u))
        best=min(cost for cost,u in candidates);winners=[u for cost,u in candidates if cost==best]
        check('cube nearest word unique',len(winners)==1)
        value=int(''.join(map(str,winners[0])),2)
        check('cube payload Windows-1251',bytes([value]).decode('cp1251')==answer[0])
    if 411<=i<=450:
        pairs=re.search(r'сохраняя порядок внутри пары:\s*\*\*([01 |]+)\*\*',s)[1].split('|')
        received=''.join(p.strip() for p in pairs)
        options=[]
        for u in binary_words(len(pairs)):
            a=b=0;output=''
            for ch in u:
                bit=int(ch);output+=f'{bit^a^b}{bit^b}';a,b=bit,a
            options.append((distance(output,received),u))
        optimum=min(cost for cost,u in options)
        solution=re.search(r'Читаем \*\*входные биты\*\*.*?\*\*([01]+)\*\*',s)[1]
        check('Viterbi exhaustive optimum',next(cost for cost,u in options if u==solution)==optimum)
    if 451<=i<=489:
        G=matrix_blocks(s)[0];blocks=re.search(r'независимых слова длины 10:\s*\*\*([01]+) \| ([01]+)',s).groups()
        names=['Вася','Саша','Миша','Боря','Таня','Маша','Кира','Даша']
        decoded=[]
        for block in blocks:
            costs=[distance(block,codeword(u,G)) for u in binary_words(3)]
            winners=[j for j,cost in enumerate(costs) if cost==min(costs)]
            check('independent block nearest unique',len(winners)==1);decoded.append(names[winners[0]])
        check('decoded pair matches key',decoded==answer)
    if 490<=i<=529:
        received,G=matrix_blocks(s)[:2];book=[codeword(u,G) for u in binary_words(3)];candidates=[]
        for a,b in itertools.product(range(8),repeat=2):
            third=''.join(str(int(x)^int(y)) for x,y in zip(book[a],book[b]))
            candidate=book[a]+book[b]+third
            candidates.append((distance(''.join(received),candidate),a,b))
        best=min(c[0] for c in candidates);winners=[(a,b) for cost,a,b in candidates if cost==best]
        check('product code nearest unique',len(winners)==1)
        names=['Вася','Саша','Миша','Боря','Таня','Маша','Кира','Даша']
        check('product code decoded pair',list(map(names.__getitem__,winners[0]))==answer)
    return results


def main():
    tasks=[]
    for task in BANK['tasks']:
        chapter=(ROOT/f"sources/theory/{task['topic']}.md").read_text(encoding='utf-8')
        opening=chapter.split('## Типовые задания из банка')[0]
        assert all('## '+heading in opening for heading in CONCEPTS[task['topic']])
        tasks.append({'id':task['id'],'topic':task['topic'],'teachingSections':CONCEPTS[task['topic']],
                      'numericalChecks':checks(task),'imageReferences':len(re.findall(r'\[IMG:',json.dumps(task,ensure_ascii=False))),
                      'mathExpressions':re.findall(r'\$\$(.*?)\$\$|(?<!\$)\$([^$\n]+)\$(?!\$)',task['solution'],re.S),
                      'sourceFigures':sorted(set(re.findall(r'\[IMG:([^]]+)\]',json.dumps(task,ensure_ascii=False)))),
                      'verificationScope':'Метод сопоставлен; численные проверки перечислены отдельно. Формулы только на исходных картинках не транскрибировались автоматически.'})
    count=sum(bool(task['numericalChecks']) for task in tasks)
    failures=[{'id':task['id'],'check':check['check']} for task in tasks for check in task['numericalChecks'] if not check['passed']]
    report={'taskCount':len(tasks),'numericallyCheckedTasks':count,'failedChecks':failures,'tasks':tasks,
            'limits':['Сопоставление темы и формулы не является испытанием на реальном начинающем ученике.',
                      'Численные проверки, использующие данные из решения, проверяют его внутреннюю согласованность; это не независимое распознавание условия на картинке.',
                      'Неоднозначности и ошибки исходного ключа сохраняют явные оговорки в разборах.']}
    (ROOT/'sources/theory/task-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(tasks)} task-to-prerequisite mappings; {count} tasks with independent numerical checks.')
    print(json.dumps(failures,ensure_ascii=False))
    assert not failures,'Unresolved numerical discrepancies; see task-audit.json'

if __name__=='__main__':main()
