"""Concrete geometry and computations; imported by visual_theory before main()."""
from visual_theory import svg,t,line,box,OUT
def word(word,y,highlight=(),color='#ffe1bc'):
    body=''
    step=min(44,310/len(word))
    for i,b in enumerate(word):
        x=22+i*step;body+=box(x,y,step-5,40,color if i in highlight else '#fff')+t(x+10,y+26,b,20)+t(x+11,y-7,i+1,11)
    return body
def hamming():
    body='';data='0000100';checks=[[0,2,4,6],[1,2,5,6],[3,4,5,6]]
    for i,indices in enumerate(checks):
        y=30+i*150;body+=t(14,y,f'Проверка позиции {2**i}',17)+word(data,y+32,indices)
        bits=[int(data[j]) for j in indices];body+=t(20,y+109,' ⊕ '.join(map(str,bits))+' = '+str(sum(bits)%2),19)
    body+=t(16,498,'Синдром (s₄ s₂ s₁) = 101₂ = 5',18)+word(data,530,[4],'#ffd5d2')+t(16,604,'Переворачиваем бит № 5: 1 → 0.',16)+word('0000000',635,[4],'#d9f5e7')+t(16,704,'Повторные проверки дают 000.',16)
    return svg('05-parity-checks',body,730)
def codeparts():
    body=t(16,30,'Семь позиций одного слова',18)+word('1011010',65,range(4),'#dceaff')
    body+=line(22,120,190,120,'#1263eb',3)+line(198,120,315,120,'#159a77',3)+t(30,148,'k = 4 данных',15)+t(202,148,'r = 3 проверки',14)+t(20,190,'n = k + r = 4 + 3 = 7',20)
    return svg('04-word-parts',body,220)
def longdivision():
    body=t(14,28,'Делим 1101 на 101 через XOR',17)
    for i,(a,b,result,caption) in enumerate([('1101','1010','0111','Убираем старшую единицу'),('0111','0101','0010','Ещё раз совмещаем старшие единицы')]):
        y=65+i*240;body+=t(16,y,caption,14)
        for r,w in enumerate([a,b,result]):
            for c,v in enumerate(w):body+=box(75+c*45,y+18+r*52,36,40,'#dceaff' if r==2 else '#fff')+t(85+c*45,y+45+r*52,v,21)
        body+=t(40,y+95,'⊕',24)+line(65,y+115,275,y+115,'#1263eb')
    body+=t(16,568,'Остаток 0010 = x; его степень 1 < 2.',15)
    return svg('07-division-columns',body,600)
def register():
    body=t(16,30,'Сначала выход, затем сдвиг',18)
    for i,(title,data) in enumerate([('До такта: вход и старая память','110'),('После такта: новая память','11')]):
        y=75+i*220;body+=t(16,y,title,15)
        for j,v in enumerate(data):body+=box(32+j*105,y+25,70,55,'#ffe1bc' if j==0 else '#dceaff')+t(58+j*105,y+61,v,25)
        for j in range(len(data)-1):body+=line(103+j*105,y+52,130+j*105,y+52,'#1263eb',3)
    body+=t(20,208,'y₁ = 1 ⊕ 1 ⊕ 0 = 0',18)+t(20,240,'y₂ = 1 ⊕ 0 = 1 → выход 01',18)
    body+=t(16,425,'Новый вход → первая ячейка.',15)+t(16,453,'Прежняя первая → вторая.',15)
    return svg('09-memory-shift',body,480)
def trellis():
    body=t(16,28,'Два пути пришли в одно состояние',16)
    body+=line(65,110,290,210,'#d36a65',3)+line(65,310,290,210,'#159a77',5)
    for x,y,label in [(65,110,'2'),(65,310,'0'),(290,210,'S')]:body+=f'<circle cx="{x}" cy="{y}" r="22" fill="#fff" stroke="#9eb8dc"/>'+t(x-6,y+6,label,20)
    body+=t(20,72,'Цена до шага',14)+t(134,125,'+ 1 → цена 3',16,'#ba4949')+t(134,300,'+ 1 → цена 1',16,'#12805a')+t(16,367,'Оставляем зелёный путь: 1 < 3.',17)+t(16,399,'Решение относится к состоянию S.',15)
    return svg('09-survivor',body,430)
def matrix_columns():
    rows=['100101','010110','001011'];body=''
    for c in range(6):
        top=c*285;body+=t(16,top+28,f'Считаем столбец {c+1}',18)
        for r,row in enumerate(rows):
            for j,v in enumerate(row):
                x=25+j*49;y=top+48+r*40;body+=box(x,y,37,32,'#ffe0b3' if j==c else ('#e1edff' if r!=1 else '#f0f1f4'))+t(x+11,y+23,v,18)
        vals=[int(row[c]) for row in rows];answer=vals[0]^vals[2]
        body+=t(18,top+204,f'1·{vals[0]} ⊕ 0·{vals[1]} ⊕ 1·{vals[2]} = {answer}',20)+t(18,top+241,'Вторую строку умножили на 0.',14)
    body+=t(16,1740,'Собираем по порядку: 101110.',18)
    return svg('06-column-products',body,1770)
def reversal():
    body=t(14,28,'Разворот меняет порядок позиций',17)+word('10110',65)
    for i in range(5):body+=line(40+i*44,115,40+(4-i)*44,210,'#9eb8dc',1)
    body+=word('01101',220)+t(14,300,'Первый бит стал последним.',15)+t(14,328,'Биты не инвертировались: 1 осталась 1.',14)
    body+=t(14,385,'Удаление — другое действие',17)+word('10110',420,[1],'#ffd5d2')+t(14,498,'Убираем вторую позицию: 1110.',16)+word('1110',530)
    return svg('05-reverse-cut',body,600)
def polynomial_bits():
    body=t(14,28,'Каждый столбец — своя степень',17)
    for j,label in enumerate(['x²','x','1']):body+=t(105+j*75,65,label,18)
    for r,(label,data) in enumerate([('5','101'),('3','011'),('6','110')]):
        y=[82,142,232][r];body+=t(24,y+32,label,22)
        for j,v in enumerate(data):body+=box(88+j*75,y,52,46,'#ffdcd9' if j==2 and r<2 else '#dfeaff')+t(106+j*75,y+31,v,24)
    body+=t(20,220,'⊕',25)+line(78,209,310,209,'#1263eb',2)+t(16,315,'Последний столбец: 1 ⊕ 1 = 0.',16)+t(16,347,'(x² + 1) ⊕ (x + 1) = x² + x',17)
    return svg('03-coefficients-xor',body,375)
def install():
    return {'03':[polynomial_bits()],'04':[codeparts()],'05':[hamming(),reversal()],'06':[matrix_columns()],'07':[longdivision()],'09':[register(),trellis()],'10':[matrix_columns()]}
