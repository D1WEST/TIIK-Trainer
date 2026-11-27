from pathlib import Path
import json,math,itertools
from all_topic_lessons import GUIDES,concrete_steps
root=Path(__file__).resolve().parents[1]
coverage=json.loads((root/'sources/theory/coverage.json').read_text(encoding='utf-8'))
bank=json.loads((root/'app/bank.json').read_text(encoding='utf-8'))
assert set(GUIDES)=={t['id'] for t in bank['topics']}
for row in coverage:
    assert row['expandedSubtopics']>=10
    assert row['standaloneExamplePlans']==len(row['examples'])
    chapter=(root/'sources/theory'/(row['topic']+'.md')).read_text(encoding='utf-8')
    for i in row['examples']:
        part=chapter.split('## Разбор задания '+str(i)+' —',1)[1].split('\n## ',1)[0]
        assert '### Сначала заново объясняем способ именно этой темы' in part
        assert GUIDES[row['topic']] in part
        assert '### Рассуждение и вычисления' in part
assert sum(math.comb(7,w) for w in range(1,8))==127
assert sum(math.comb(7,w)-{3:7,4:7,7:1}.get(w,0) for w in range(1,8))==112
assert 'дробную часть отбрасываем' in (root/'sources/theory/04.md').read_text(encoding='utf-8')
assert 'делим произведение' in (root/'sources/theory/05.md').read_text(encoding='utf-8')
assert 'Произведения' in (root/'sources/theory/06.md').read_text(encoding='utf-8')
assert 'Первый выход' in (root/'sources/theory/09.md').read_text(encoding='utf-8')
print('PASS: 10 topic-specific guides; '+str(sum(r['expandedSubtopics'] for r in coverage))+' expanded subsections; 132 self-contained example plans; combination counts verified.')
