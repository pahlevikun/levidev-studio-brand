from build import *
from html.parser import HTMLParser
from collections import Counter
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,url in attrs:
            if key in ['src','href','data-motion'] and not url.startswith(('https:', '#')):
                assert (self.path.parent/url).exists(),(self.path,url)
def bundle(path,files):
    path.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for f in files:
            if f.is_file():z.write(f,f.relative_to(out))
    with zipfile.ZipFile(path) as z:assert z.testzip()==None
counts=Counter()
log=[]
for r in roots:
    a=r/'assets'
    k=a/'kit'
    d=json.loads((a/'brand.json').read_text())
    counts[d['selection']]+=1
    for f in a.rglob('*.svg'):
        ET.parse(f)
        if 'animated' in f.name:assert '@keyframes' in f.read_text(),f
    for f in a.rglob('*.png'):
        with Image.open(f) as img:img.verify()
    for f in k.rglob('Contents.json'):
        for entry in json.loads(f.read_text())['images']:
            n=round(float(entry['size'].split('x')[0])*int(entry['scale'][0]))
            with Image.open(f.parent/entry['filename']) as im:
                assert im.size==(n,n) and ('ios' not in f.parts or im.mode=='RGB')
    for f in [k/'platform/macos/AppIcon.icns',k/'platform/web/favicon.ico']:
        with Image.open(f) as im:im.load()
    log.append(d)
    bundle(out/'zip'/f'{r.name}.zip',r.rglob('*'))
assert counts==dict(A=15,B=3,Lama=7)
save(out/'catalog.json',log)
save(out/'README.md','''# Levidev Studio · 25 products

Open [index.html](index.html) in a browser after extracting the archive. Pick a product name for the presentation board. Includes 15 option A, 3 option B, and 7 legacy logos. Stowly uses catalog id tabshelf.

## Moving assets into a repo

1. Use a product folder or extract one archive from `zip/`.
2. Merge `assets/` into the repo. Copy the README header from the product README into your existing README. Keep other docs. Adjust image paths when using `design/brand/assets/`.
3. Use `assets/kit/platform/` per target. For Android, copy mipmap folders into res. For iOS and macOS, take each AppIcon.appiconset. For Chrome, merge manifest-fragment.json and the icons folder. Promo images are separate from extension icons.
4. Review on device before release. Social cards live in `assets/kit/social/`. Concept sheets are for comparison only.

Banners and icons respect prefers-reduced-motion. SVG labels use outlined Lekuk. HTML pages embed Lekuk Regular and Bold plus Fraunces for companion copy. Every asset has light and dark under assets/themes/. Each SVG has a PNG sibling. Animated PNGs are still frames.
''')
with (out/'README.md').open('a') as f:f.write('\nSee [light / dark icon comparison](icon-themes.html). Parent logo [Levidev Studio](levidev/assets/kit/presentation-board.html) uses the four original bars and Lekuk throughout.\n')
studio=out/'levidev'
bundle(out/'zip/levidev.zip',studio.rglob('*'))
top=[out/f for f in ('README.md','catalog.json','review.png','theme-review.png','theme-verification.json','icon-theme-review.png','icon-themes.html','catalog-dark-review.png','motion-verification.json')]
index=(out/'index.html').read_text()
with zipfile.ZipFile(out/'Levidev-25-Full.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for f in top+[out/'zip/levidev.zip']+[f for r in [*roots,studio] for f in r.rglob('*') if f.is_file()]:z.write(f,f.relative_to(out))
    index=re.sub('<a [^>]*download[^>]*>[^<]*</a>','',index)
    z.writestr('index.html',index)
with zipfile.ZipFile(out/'Levidev-25-Full.zip') as z:assert z.testzip()==None
for f in out.rglob('*.html'):
    parser=Links()
    parser.path=f
    parser.feed(f.read_text())
print(counts,len(list(out.rglob('*.html'))),'pages, archives OK')
