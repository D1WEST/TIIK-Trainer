"""Check the final distribution, including SQLite and all offline resources."""
import json,re,sqlite3,hashlib
from pathlib import Path

app=Path(__file__).resolve().parents[1]/'app'
bank=json.loads((app/'bank.json').read_text(encoding='utf-8'))
replacement=app.parent/'sources'/'Ответы с gemini.md'
if replacement.exists():
    text=replacement.read_text(encoding='utf-8-sig')
    sections=list(re.finditer(r'^##\s+Вопрос\s+(\d+)\s*:\s*$',text,re.M))
    assert len(sections)==529
    for i,m in enumerate(sections):
        end=sections[i+1].start() if i+1<len(sections) else len(text)
        assert next(t for t in bank['tasks'] if t['id']==int(m[1]))['solution']==text[m.end():end].strip()
database=sqlite3.connect(app/'bank.sqlite')
assert database.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
assert database.execute('SELECT count(*) FROM tasks').fetchone()[0]==529
assert database.execute('SELECT count(*) FROM topics').fetchone()[0]==10
assert json.loads(database.execute("SELECT payload_json FROM study_guides WHERE id='all-types'").fetchone()[0])==bank['taskGuide']
for payload, in database.execute('SELECT payload_json FROM tasks'):
    task=json.loads(payload)
    assert task==next(t for t in bank['tasks'] if t['id']==task['id'])
for path,data in database.execute('SELECT path,data FROM assets'):
    assert (app/path).read_bytes()==data,path
for t in bank['topics']+bank['tasks']:
    for ref in re.findall(r'!\[\[([^\]]+)\]\]',t.get('theory',t.get('solution',''))):
        folder='slides' if 'Иллюстрации' in ref else 'tasks'
        assert (app/'assets'/folder/ref.split('/')[-1]).exists(),ref
offline=json.loads((app/'precache.json').read_text(encoding='utf-8'))
assert 'index.html' in offline and 'bank.js' in offline and 'bank.sqlite' in offline
for name in offline:assert (app/name).is_file(),name
css=(app/'vendor/katex.min.css').read_text(encoding='utf-8')
for font in set(re.findall(r'url\((fonts/[^)]+\.woff2)\)',css)):
    assert (app/'vendor'/font).is_file(),font
print(f'PASS: SQLite integrity, 529 identical records, all image BLOBs, note images, fonts, {len(offline)} offline resources.')

# All neural OCR dependencies must be distributable with a static/offline PWA.
model_root=app/'vendor'/'handwriting'
if model_root.exists():
    for entry in json.loads((model_root/'manifest.json').read_text(encoding='utf-8')):
        if entry.get('parts'):
            digest=hashlib.sha256();total=0
            for part in entry['parts']:
                file=model_root/part['file'];data=file.read_bytes()
                assert len(data)==part['size'] and len(data)<=20*1024*1024,part['file']
                assert hashlib.sha256(data).hexdigest()==part['sha256'],part['file']
                assert file.relative_to(app).as_posix() in offline,part['file']
                digest.update(data);total+=len(data)
            assert total==entry['size'] and digest.hexdigest()==entry['sha256'],entry['file']
        else:
            file=model_root/entry['file']
            assert file.stat().st_size==entry['size'],entry['file']
            assert hashlib.sha256(file.read_bytes()).hexdigest()==entry['sha256'],entry['file']
            assert file.relative_to(app).as_posix() in offline,entry['file']
    for name in ['local-ocr.js','local-ocr-core.js','local-ocr-worker.js']:
        assert name in offline,name
    for name in ['ONNXRuntime-MIT.txt','ONNXRuntime-ThirdPartyNotices.txt','PaddleOCR-Apache.txt','PP-OCRv6-Cyrillic-Apache.txt','PP-OCRv6-Cyrillic-NOTICE.txt']:
        file=model_root/'licenses'/name
        assert file.stat().st_size>100 and file.relative_to(app).as_posix() in offline,name
    print('PASS: both pinned local recognition models, detector, dictionary, WASM runtime and licenses are intact and precached.')
