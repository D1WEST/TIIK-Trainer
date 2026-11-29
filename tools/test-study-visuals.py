"""Check text bounds and intersections in every authored study SVG."""
from pathlib import Path
import xml.etree.ElementTree as E
from PIL import ImageFont
root=Path(__file__).resolve().parents[1]
fontpath=Path('C:/Windows/Fonts/arial.ttf')
assert fontpath.exists(),'This typography check uses the actual Arial font of the Windows build.'
count=0
for p in (root/'app/assets/study').glob('*.svg'):
    doc=E.parse(p).getroot();width,height=map(float,doc.attrib['viewBox'].split()[2:]);bounds=[]
    for el in doc.iter('{http://www.w3.org/2000/svg}text'):
        text=''.join(el.itertext());size=int(float(el.get('font-size','15')))
        x=float(el.get('x','0'));y=float(el.get('y','0'));font=ImageFont.truetype(str(fontpath),size)
        right=x+font.getlength(text)
        assert 0<=x and right<=width-5 and y<=height-3,(p.name,'outside bounds',text)
        bounds.append((x,y-size*.78,right,y+size*.1,text))
    for i,a in enumerate(bounds):
        for b in bounds[i+1:]:
            overlap_x=min(a[2],b[2])-max(a[0],b[0]);overlap_y=min(a[3],b[3])-max(a[1],b[1])
            assert not(overlap_x>3 and overlap_y>3),(p.name,'text overlap',a[4],b[4])
    count+=1
print(f'PASS: {count} authored SVGs; all text within bounds; no intersecting label bounds.')
