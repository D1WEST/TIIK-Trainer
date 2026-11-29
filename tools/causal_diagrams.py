"""Concrete arrow diagrams: every highlighted bit is computed from the example."""
import textwrap,itertools
from visual_theory import svg,t,box,line

BLUE='#1263d9';GREEN='#12805a';ORANGE='#ffe1b6';PALE='#e2ecfa'


class Drawing:
    def __init__(self,name):self.name=name;self.body='';self.y=28
    def text(self,text,size=16,color='#193657'):
        size=max(size,18)
        for row in textwrap.wrap(text,35 if size<17 else 31,break_long_words=False):
            self.body+=t(16,self.y,row,size,color);self.y+=25
        self.y+=10
        return self
    def arrow(self,label=''):
        rows=textwrap.wrap(label,30,break_long_words=False);y=self.y;height=max(26,len(rows)*23)
        self.body+=line(28,y,28,y+height-2,BLUE,2)
        self.body+=f'<path d="M23,{y+height-8} L28,{y+height} L33,{y+height-8}" stroke="{BLUE}" fill="none" stroke-width="2"/>'
        for j,row in enumerate(rows):self.body+=t(46,y+18+j*23,row,16,BLUE)
        self.y+=height+20;return self
    def word(self,word,active=(),labels=False):
        step=min(42,320/len(word));size=min(20,int(step*.7));top=self.y
        for j,ch in enumerate(word):
            x=16+j*step
            if labels:self.body+=t(x+step*.32,top,str(j+1),10)
            y=top+(10 if labels else 0)
            self.body+=box(x,y,step-4,34,ORANGE if j in active else PALE)+t(x+step*.28,y+24,ch,size)
        self.y+=65 if labels else 52;return self
    def matrix(self,rows,selected=(),columns=(),labels=None,row_labels=None):
        n=len(rows[0]);step=min(39,296/n);size=min(19,int(step*.70));x0=42
        if labels:
            for j,label in enumerate(labels):self.body+=t(x0+j*step+step*.28,self.y,label,11)
            self.y+=18
        self.body+=line(33,self.y,33,self.y+len(rows)*42-7,BLUE,2)
        self.body+=line(33,self.y,38,self.y,BLUE,2)
        self.body+=line(33,self.y+len(rows)*42-7,38,self.y+len(rows)*42-7,BLUE,2)
        for r,row in enumerate(rows):
            y=self.y+r*42;self.body+=t(8,y+24,row_labels[r] if row_labels else r+1,11)
            for j,ch in enumerate(row):
                x=x0+j*step;fill=ORANGE if j in columns else PALE if r in selected else '#fff'
                self.body+=box(x,y,step-3,34,fill)+t(x+step*.27,y+24,ch,size)
        X=x0+n*step+1
        self.body+=line(X,self.y,X,self.y+len(rows)*42-7,BLUE,2)
        self.body+=line(X-5,self.y,X,self.y,BLUE,2)+line(X-5,self.y+len(rows)*42-7,X,self.y+len(rows)*42-7,BLUE,2)
        self.y+=len(rows)*42+22;return self
    def finish(self,alt):
        return svg(self.name,self.body,self.y+8).replace('Пошаговая схема: '+self.name,alt)


def hamming_construction():
    d=Drawing('05-cause-addresses').text('Сначала адреса, потом матрица H',18)
    d.text('Номер j раскладываем на 1, 2, 4. Строка H отмечает наличие своего веса.')
    d.text('Столбцы H — позиции 1–7.')
    d.matrix(['1010101','0110011','0001111'],columns=(5,),labels=list('1234567'),row_labels=['s₁','s₂','s₄'])
    for weight,positions in [(1,'1, 3, 5, 7'),(2,'2, 3, 6, 7'),(4,'4, 5, 6, 7')]:
        d.text(f'Вес {weight}: единицы в столбцах {positions}.',16,BLUE)
    d.arrow('Смотрим шестой столбец')
    d.text('6 = 0·1 + 1·2 + 1·4. Столбец 6: сверху 0, затем 1 и 1.')
    d.text('Проверка 1 его не берёт; проверки 2 и 4 берут. Мы не выбирали группы наугад.',16,GREEN)
    return d.finish('Полная H и происхождение групп из двоичных адресов позиций')


def hamming_encoding():
    d=Drawing('05-cause-encode').text('Данные 1011 → слово из 7 бит',18)
    d.text('1, 2, 4 — места проверок; 3, 5, 6, 7 — данные по порядку.')
    d.word('??1?011',active=(0,1,3),labels=True)
    for p,indices,known,value in [(1,[1,3,5,7],'1 ⊕ 0 ⊕ 1',0),(2,[2,3,6,7],'1 ⊕ 1 ⊕ 1',1),(4,[4,5,6,7],'0 ⊕ 1 ⊕ 1',0)]:
        d.arrow(f'Заполняем проверочную позицию {p}')
        d.text('Берём позиции '+', '.join(map(str,indices))+'.')
        d.text(f'Известные биты: {known} = {value}.')
        d.text(f'Ставим p{p} = {value}: {value} ⊕ {value} = 0.',17,GREEN)
    d.arrow('Все клетки теперь заполнены')
    d.word('0110011',active=(0,1,3),labels=True)
    d.text('Передаём 0110011. При приёме проверяем те же три группы заново.')
    return d.finish('Заполнение каждого проверочного бита Хэмминга с объяснением выбора')


def hamming_decoding():
    d=Drawing('05-syndrome-computation').text('Проверяем то самое переданное слово',18)
    d.text('Отправили 0110011. Шестой бит изменился: получили 0110001.')
    d.word('0110001',active=(5,),labels=True)
    H=['1010101','0110011','0001111'];y='0110001'
    d.text('Полная H: столбцы — позиции 1–7.');d.matrix(H,columns=(5,),labels=list('1234567'),row_labels=['s₁','s₂','s₄'])
    for weight,row in zip((1,2,4),H):
        positions=[j+1 for j,b in enumerate(row) if b=='1'];bits=[y[p-1] for p in positions]
        d.text(f's{weight}: берём позиции '+', '.join(map(str,positions))+'.')
        d.word(''.join(bits));d.arrow('XOR = '+str(sum(map(int,bits))%2))
    d.text('Сверху вниз: (s₁,s₂,s₄) = (0,1,1). Совпало с шестым столбцом H.')
    d.text('Адрес: 0·1 + 1·2 + 1·4 = 6.',17,BLUE)
    d.arrow('Переворачиваем только позицию 6: 0 → 1')
    d.word('0110011',active=(5,),labels=True)
    d.text('Все проверки снова 0. Берём данные из позиций 3,5,6,7: 1011.',16,GREEN)
    return d.finish('Один полный путь Хэмминга: матрица, синдром, исправление и извлечение сообщения')


def row_flow(name,rows,u):
    assert len(rows)==len(u)
    d=Drawing(name).text('Цель: вход превратить в кодовое слово',18)
    d.text('Задан вход u = '+u+'. Его биты относятся к строкам G по порядку.')
    # The input bits visibly point to their own rows; they are not row numbers.
    d.text('Бит u → его строка G',16,BLUE)
    y0=d.y+5;step=min(36,250/len(rows[0]))
    for r,(bit,row) in enumerate(zip(u,rows)):
        y=y0+r*44;d.body+=box(12,y,30,34,ORANGE)+t(21,y+24,bit,20)
        color=BLUE if bit=='1' else '#a2afbf'
        d.body+=line(46,y+17,78,y+17,color,2)+f'<path d="M73,{y+12} L79,{y+17} L73,{y+22}" stroke="{color}" fill="none" stroke-width="2"/>'
        for j,b in enumerate(row):
            x=88+j*step;d.body+=box(x,y,step-3,34,PALE if bit=='1' else '#f0f1f4')+t(x+step*.26,y+24,b,min(19,int(step*.68)))
    d.y=y0+len(rows)*44+20
    d.text('Синие стрелки включают вклад; серые показывают выключенную строку.',15)
    terms=[]
    for r,(bit,row) in enumerate(zip(u,rows)):
        result=row if bit=='1' else '0'*len(row)
        d.arrow(f'Бит входа {r+1} = {bit}')
        d.text(f'{bit} · строка {r+1} → {result}.',17,BLUE)
        d.text('Единица пропускает строку без изменений.' if bit=='1' else 'Ноль выключает всю строку. Не только один её столбец.')
        terms.append(result)
    answer=''.join(str(sum(int(row[j]) for row in terms)%2) for j in range(len(rows[0])))
    d.arrow('XOR по одинаковым столбцам')
    for j in range(len(rows[0])):
        d.text(f'Столбец {j+1}: '+' ⊕ '.join(row[j] for row in terms)+' = '+answer[j],16)
    d.word(answer)
    d.text('Это весь выход c. Он длиннее u за счёт проверочных позиций. Теперь кодирование закончено.',16,GREEN)
    return d.finish('Путь каждого входного бита через строки матрицы и каждый выходной столбец')


def equations_picture(name,pairs):
    d=Drawing(name).text('Из таблицы кодера → две формулы',18)
    d.text('Полная таблица, восстановленная по вкладам. Три входа и две проверки:')
    rows=[]
    for value in range(8):
        u=f'{value:03b}'[::-1]
        checks=''.join(str(sum(int(u[j])*int(pairs[j][col]) for j in range(3))%2) for col in range(2))
        rows.append(u+checks)
    d.matrix(rows,selected=(1,2,4),labels=['U0','U1','U2','C0','C1'])
    d.text('Выделены строки 100, 010, 001. Последние две клетки каждой — проверки.')
    d.text('В каждой строке ниже включён ровно один вход. Поэтому виден его личный вклад.')
    for j,(u,pair) in enumerate(zip(['100','010','001'],pairs)):
        d.text(f'u = {u}: включён U{j}. Проверки C₀C₁ = {pair}.',16)
        d.word(u,active=(j,));d.arrow('Считываем два последних столбца');d.word(pair)
    for col in range(2):
        coefficients=''.join(pair[col] for pair in pairs)
        terms=[f'U{j}' for j,bit in enumerate(coefficients) if bit=='1']
        d.text(f'C{col}: вклады входов → {coefficients}.',17,BLUE)
        d.text('Единицы выбирают '+', '.join(terms)+'. Поэтому C'+str(col)+' = '+' ⊕ '.join(terms)+'.')
    d.text('Проверяем на 111: XOR всех трёх вкладов. Это не выбор случайных строк таблицы.',16,GREEN)
    return d.finish('Выделение единичных входов и вывод коэффициентов двух проверочных разрядов')


def register_picture():
    d=Drawing('09-cause-wires').text('Один такт: u = 0, память a b = 1 0',17)
    for number,selected in [(1,(0,1,2)),(2,(0,2))]:
        d.text(f'Выход {number}: соединения его сумматора',16,BLUE)
        top=d.y
        for j,(label,value) in enumerate([('u',0),('a',1),('b',0)]):
            x=28+j*110;d.body+=t(x+15,top,label,17)+box(x,top+12,48,36,ORANGE if j in selected else '#eceff4')+t(x+17,top+37,value,20)
            if j in selected:
                d.body+=line(x+24,top+50,180,top+104,BLUE,2)
        d.body+=f'<circle cx="180" cy="{top+116}" r="19" fill="#fff" stroke="{BLUE}" stroke-width="2"/>'+t(169,top+123,'⊕',24)
        d.y=top+160
        d.text(('0 ⊕ 1 ⊕ 0 = 1' if number==1 else '0 ⊕ 0 = 0; a не подключён.'),18,GREEN)
    d.text('Значит выходная пара 10. Лишь теперь сдвигаем память.',17)
    d.text('Новая память: [u, a] = [0, 1]. Старый b больше не помещается.')
    d.word('01')
    return d.finish('Провода двух XOR-сумматоров, вычисление выходов и новый состав памяти')


def build_cube_picture():
    d=Drawing('08-cause-build-cube').text('Байт 11011110 → весь допустимый куб',17)
    d.text('Первые четыре данных: 11 | 01. Это квадрат 2×2 первого слоя.')
    d.matrix(['11?','01?','???'])
    d.arrow('Третий бит строки = XOR её первых двух')
    d.text('1 ⊕ 1 = 0;  0 ⊕ 1 = 1. Строки стали 110 и 011.')
    d.arrow('Третья строка = XOR первых двух строк')
    d.text('110 ⊕ 011 = 101. Первый слой:');d.matrix(['110','011','101'])
    d.text('Другие четыре данных: 11 | 10. Тем же правилом получаем второй слой:');d.matrix(['110','101','011'])
    d.arrow('Третий слой = XOR соответствующих клеток')
    d.text('110 ⊕ 110 = 000; 011 ⊕ 101 = 110; 101 ⊕ 011 = 110.')
    d.matrix(['000','110','110'])
    d.text('В каждой линии теперь чётное число единиц. Мы вычислили 19 дополнений к восьми данным.',16,GREEN)
    return d.finish('Заполнение строк, столбцов и третьего слоя куба без готовых проверочных чисел')


def subset_picture(name,rows):
    d=Drawing(name).text('Зачем складываем строки: ищем слабое слово',17)
    d.matrix(rows)
    d.text('Каждый ненулевой вход выбирает свой набор строк. Проверяем все наборы, а не одну пару.')
    weights=[];words=set()
    for mask in itertools.product((0,1),repeat=len(rows)):
        if not any(mask):continue
        result=''.join(str(sum(mask[r]*int(rows[r][j]) for r in range(len(rows)))%2) for j in range(len(rows[0])))
        selected='+'.join(str(r+1) for r,b in enumerate(mask) if b)
        d.text(f'Строки {selected} → {result}; вес {result.count("1")}.',16)
        words.add(result)
        if '1' in result:weights.append(result.count('1'))
    d.arrow('Берём минимальный ненулевой вес')
    d.text(f'd = {min(weights)}. До другого слова можно добраться за {min(weights)} изменений.',17,GREEN)
    d.text('Поэтому обнаруживаются любые ошибки до d−1. Нулевая XOR-сумма может показать зависимость строк.')
    return d.finish('Полный перебор XOR строк для вычисления минимального расстояния')


def division_picture(name,value,divisor,width=None):
    width=width or value.bit_length();d=Drawing(name).text('Деление: выравниваем старшие единицы',17)
    d.text('Делитель '+format(divisor,'b')+'. Его старшая единица должна погасить старшую единицу остатка.')
    q=0
    while value and value.bit_length()>=divisor.bit_length():
        shift=value.bit_length()-divisor.bit_length();copy=divisor<<shift;after=value^copy;q^=1<<shift
        d.text(f'Разность степеней {value.bit_length()-1}−{divisor.bit_length()-1} = {shift}: сдвиг на {shift}.')
        d.word(f'{value:0{width}b}');d.text('XOR со сдвинутым делителем',15,BLUE);d.word(f'{copy:0{width}b}')
        d.arrow('Одинаковые старшие биты гасятся');d.word(f'{after:0{width}b}')
        value=after
    d.text('Остановились: остаток нулевой или его степень меньше степени делителя.')
    d.text('Частное '+format(q,'b')+'; остаток '+format(value,'b')+'. Это два разных результата.',17,GREEN)
    return d.finish('Каждый сдвиг делителя, XOR и условие остановки деления')


def multiply_picture(name,u,g,n):
    d=Drawing(name).text('Кодирование = заданное произведение u·g',17)
    d.text('Ниже старшие степени слева. В ответе банка порядок может быть обратным.')
    k=n-(g.bit_length()-1);d.text('Вход u:');d.word(f'{u:0{k}b}');d.text('Данный g:');d.word(format(g,'b'))
    result=0
    for shift in range(k):
        bit=(u>>shift)&1
        if bit:
            term=g<<shift;result^=term
            d.arrow(f'Коэффициент при x^{shift} равен 1')
            d.text(f'Приписываем g со сдвигом {shift}:');d.word(f'{term:0{n}b}')
        else:d.text(f'При x^{shift} стоит 0 → эту копию g не берём.',15)
    d.arrow('Складываем выбранные копии через XOR')
    d.word(f'{result:0{n}b}')
    d.text('Проверяем делением на g: остаток 0. Это и было условием допустимости.',16,GREEN)
    d.text('Для порядка от младшей степени слева разворачиваем только готовую запись: '+f'{result:0{n}b}'[::-1]+'.')
    return d.finish('Происхождение каждой сдвинутой копии порождающего многочлена')


def cube_picture(name,before,after):
    d=Drawing(name).text('Куб: сначала принятые слои, затем исправление',17)
    for phase,word in [('Принято',before),('Проверенный кандидат',after)]:
        d.text(phase,18,BLUE)
        for layer in range(3):
            d.text(f'Слой {layer+1}',16)
            for r in range(3):
                start=layer*9+r*3;row=word[start:start+3]
                changed=tuple(c for c in range(3) if before[start+c]!=after[start+c])
                d.word(row,active=changed)
        if phase=='Принято':d.arrow('Меняем только отмеченные клетки')
    d.text('Оранжевым отмечены реальные различия. После замены проверяем каждую линию по трём направлениям.',16,GREEN)
    return d.finish('Полные три слоя принятого и исправленного куба с отмеченными изменениями')


def pair_picture(name,received,rows,u1,u2):
    def encode(u):return ''.join(str(sum(int(b)*int(rows[r][j]) for r,b in enumerate(u))%2) for j in range(len(rows[0])))
    a,b=encode(u1),encode(u2);third=''.join(str(int(x)^int(y)) for x,y in zip(a,b))
    d=Drawing(name).text('Два входа → две строки → общая проверка',17)
    d.text('Кандидаты входов '+u1+' и '+u2+' кодируем той же G, что дана в условии.')
    for i,(u,word) in enumerate([(u1,a),(u2,b)]):
        d.text(f'Вход {u} → строка {i+1}:');d.word(word)
    d.arrow('Третья строка = XOR двух первых')
    d.word(third)
    d.text('Полная допустимая матрица:');d.matrix([a,b,third])
    d.text('Принято по условию:');d.matrix(received)
    costs=[sum(x!=y for x,y in zip(r,c)) for r,c in zip(received,[a,b,third])]
    d.text('Цена кандидата = '+' + '.join(map(str,costs))+' = '+str(sum(costs))+'.')
    d.text('Сравниваем все 64 пары по полной цене. Проверочная строка тоже влияет на выбор.',16,GREEN)
    return d.finish('Построение полной матрицы пары и совместный подсчёт ошибок')


def compare_picture(name,received,candidate,u):
    changed=tuple(j for j,(a,b) in enumerate(zip(received,candidate)) if a!=b)
    d=Drawing(name).text('От принятого блока → к сообщению',18)
    d.text('Принятый блок:');d.word(received,changed,True)
    d.arrow('Сравниваем одинаковые позиции')
    d.text('Выбранное слово uG для входа '+u+':');d.word(candidate,changed,True)
    d.text('Отличающиеся позиции: '+', '.join(str(j+1) for j in changed)+'.')
    d.text('Расстояние = '+str(len(changed))+'. Каждая отмеченная клетка даёт ровно единицу цены.')
    d.arrow('Остальные кандидаты дальше')
    d.text('Возвращаем вход '+u+', который породил это слово. Затем ищем его имя в условии.',16,GREEN)
    return d.finish('Сравнение каждого бита принятого и выбранного слова с восстановлением входа')


def path_picture(name,path):
    d=Drawing(name).text('Проверяем восстановленный путь по тактам',17);total=0
    for step,(old,u,out,received,cost,new) in enumerate(path,1):
        d.text(f'Такт {step}: память {old}, вход {u}.',17,BLUE)
        d.text('Схема даёт '+out+'; принято '+received+'.')
        total+=cost
        d.text(f'Различий {cost}. Накоплено {total}.')
        d.arrow('Новая память '+new)
    d.text('Входы по времени: '+''.join(str(p[1]) for p in path)+'. Это ответ декодера, не выходные пары.',16,GREEN)
    return d.finish('Каждый такт реального пути Витерби: вход, память, выход и накопленная цена')
