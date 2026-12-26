from build import *
from dark_icons import palettes, recolor
import hashlib
# Compare against the pre-polish assets to catch unintended changes to light artwork.
snapshot=out.parent/'.polish-work/levidev-dark-icons'
changes=[]
for filename,old in json.loads((snapshot/'hashes.json').read_text()).items():
 f=out.parent/filename
 if hashlib.sha256(f.read_bytes()).hexdigest()!=old:
  assert f.parent.parent.name=='eave' or '/eave/' in str(f),f
  assert 'animated' in f.name,f
  changes.append(f)
for r in roots:
 a=r/'assets'
 for theme in ['light','dark']:
  for file in ['icon.svg','icon-animated.svg','logo.svg','logo-animated.svg','mark.svg','mark-animated.svg']:
   target=a/'themes'/theme/file
   ET.parse(target)
   with Image.open(target.with_suffix('.png')) as im:im.verify()
 dark=(a/'themes/dark/icon.svg').read_text()
 assert re.findall('stop-color="(.*?)"',dark)[:2]==['#'+v for v in palettes[r.name][:2]],r.name
 assert recolor(dark,r.name)==dark,('Recolor is not stable',r.name)
 for file in ['logo.svg','logo-animated.svg','full.svg','kit/lockup.svg']:
  s=(a/'themes/dark'/file).read_text()
  colors=re.findall('stop-color="(.*?)"',s)
  assert all('#'+c in colors for c in palettes[r.name][:2]),(r.name,file)
 # Geometry is identical to the approved light icon, including clip paths and transforms.
 def geometry(s):
  s=re.sub('<style>.*?</style>','',s,flags=re.S)
  s=re.sub('#[0-9a-fA-F]{6}','COLOR',s)
  return s
 assert geometry(dark)==geometry((snapshot/r.name/'dark-icon.svg').read_text()),r.name
 # Platform vector and image exports must use the new tile, not the preceding dark theme.
 for f in (a/'themes/dark/kit/platform').rglob('*.svg'):
  if 'foreground' in f.name:continue
  s=f.read_text()
  assert all('#'+c in s for c in palettes[r.name][:2]),f
selected=ET.parse(out/'levidev/options/b/light/icon.svg').getroot()
current=ET.parse(out/'levidev/assets/icon.svg').getroot()
ns={'s':'http://www.w3.org/2000/svg'}
for group in ('pillars','arms'):
 old=selected.find('.//s:g[@class="'+group+'"]',ns)
 now=current.find('.//s:g[@class="'+group+'"]',ns)
 assert len(old)==len(now)==2
 for before,after in zip(old,now):
  assert before.tag==after.tag
  for key in ('x','y','width','height','rx','d'):
   assert before.get(key)==after.get(key),(key,before.get(key),after.get(key))
colors={n.get('fill') for n in current.iter()}
assert {'#b2a994','#98585c'}<=colors
assert {n.get('stop-color') for n in current.findall('.//s:stop',ns)}=={'#fff7e6',mix('#f0e7d6','#98585c',.25)}
for theme in ('light','dark'):
 banner=ET.parse(out/'levidev/assets/themes'/theme/'logo-animated.svg').getroot()
 gradients={g.get('id'):tuple(n.get('stop-color') for n in g.findall('s:stop',ns)) for g in banner.findall('.//s:linearGradient',ns)}
 assert gradients['surface']!=gradients['plate']
 standalone=ET.parse(out/'levidev/assets/themes'/theme/'icon-animated.svg').getroot()
 assert gradients['plate']==tuple(n.get('stop-color') for n in standalone.findall('.//s:stop',ns))
 assert all(len(set(stops))==2 for stops in gradients.values())
print('25 app palettes and exports OK. Studio matches selected B geometry and original paper, stone and rose colors.')
