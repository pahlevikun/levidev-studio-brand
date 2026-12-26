from build import *
from html.parser import HTMLParser
missing=[]
for r in roots:
 a=r/'assets'
 d=json.loads((a/'brand.json').read_text())
 for t in ['light','dark']:
  target=a/'themes'/t/'kit/typography.svg'
  s=(a/'kit/typography.svg').read_text()
  if t=='dark':s=s.replace(d['colors'][3],mix(d['colors'][1],'#0c1017',.86)).replace(d['colors'][2],'#fff7e5')
  save(target,s)
  save(target.with_suffix('.png'),render(s,1000))
 for f in a.rglob('*.svg'):
  ET.parse(f)
  if not f.with_suffix('.png').exists():
   save(f.with_suffix('.png'),render(f.read_text(),min(1808,int(float(ET.parse(f).getroot().get('viewBox').split()[2])))))
 for t in ['light','dark']:
  assert (a/'themes'/t/'logo-animated.svg').exists()
  assert (a/'themes'/t/'icon.png').exists()
 print(r.name,flush=True)
print('All SVG files have PNG companions')
