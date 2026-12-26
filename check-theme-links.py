from build import *
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  at=dict(attrs)
  if tag=='img':
   url=at.get('src','')
   if '://' in url:return
   f=(self.p.parent/url).resolve()
   assert f.exists(),(self.p,f)
   if '/assets/' in str(f) and '/assets/themes/' not in str(f):
    for theme in ['light','dark']:
     target=Path(str(f).replace('/assets/',f'/assets/themes/{theme}/'))
     assert target.exists(),target
for p in out.rglob('*.html'):
 if '/themes/' in str(p):continue
 c=Check();c.p=p;c.feed(p.read_text())
for r in roots:
 files=list((r/'assets').rglob('*.svg'))
 for f in files:assert f.with_suffix('.png').exists(),f
save(out/'theme-verification.json',dict(products=len(roots),themes=['light','dark'],primaryFont='Lekuk',secondaryFont='Fraunces',svgCount=sum(len(list((r/'assets').rglob('*.svg'))) for r in roots),studioFont='Lekuk',motion=json.loads((out/'motion-verification.json').read_text()),checks=['SVG XML parsing','PNG companion coverage','theme image paths','25 Full kit audits','archive CRC']))
print('Theme paths and SVG/PNG coverage OK')
