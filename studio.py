"""Polish the original four-bar Levidev monogram and set every label in Lekuk."""
from themes import primary, svg, rect, save, render, place, platforms, out, mix, body
import shutil, re
from xml.etree import ElementTree as ET
root=out/'levidev'
a=root/'assets'
k=a/'kit'
name='Levidev Studio'
paper='#f0e7d6'
ink='#14110d'
light_background=('#fff7e6',mix(paper,'#98585c',.25))
dark_background=(mix('#98585c',ink,.14),mix('#98585c',ink,.70))

def surface(w,h,dark,r=0):
    top,base=(mix('#b2a994',ink,.68),mix('#b2a994',ink,.82)) if dark else ('#fffdf8',mix(paper,'#b2a994',.22))
    return f'<defs><linearGradient id="surface" x2=".75" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{base}"/></linearGradient></defs>'+rect(w,h,'url(#surface)',r)


def icon(dark=False,animated=False,clear=False,mono=None):
    # The chosen B artwork is the geometry source for every export.
    source=root/'options/b'/('dark' if dark else 'light')/('icon-animated.svg' if animated else 'icon.svg')
    art=ET.fromstring(source.read_text())
    ns='{http://www.w3.org/2000/svg}'
    if clear:
        for child in list(art):
            if child.tag in (ns+'defs',ns+'rect'):art.remove(child)
    for parent in art.iter():
        for child in list(parent):
            if child.get('transform')=='translate(0 7)':
                if mono:parent.remove(child)
                else:child.set('opacity','.20' if not dark else '.34')
    colors={'#fff6da':'#dfd4be' if dark else '#b2a994',
            '#ffb38e':'#d79b9d' if dark else '#98585c',
            '#4f2639':'#0a0908' if dark else '#6a6355'}
    stops=iter(dark_background if dark else light_background)
    for node in art.iter():
        for attribute in ('fill','stroke'):
            value=node.get(attribute)
            if value and value.startswith('#'):node.set(attribute,mono or colors.get(value,value))
        if node.tag==ns+'stop':node.set('stop-color',next(stops))
    ET.register_namespace('','http://www.w3.org/2000/svg')
    return ET.tostring(art,encoding='unicode')

def pair(path,s):
    ET.fromstring(s)
    save(path.with_suffix('.svg'),s)
    save(path.with_suffix('.png'),render(s,int(ET.fromstring(s).get('width'))))

for dark,dest in [(False,a),(False,a/'themes/light'),(True,a/'themes/dark')]:
    color,bg,accent=('#e9e1ce',dark_background[1],'#d79b9d') if dark else (ink,paper,'#98585c')
    for animated,suffix in [(False,''),(True,'-animated')]:
        mark=icon(dark,animated,clear=True)
        tile=icon(dark,animated)
        pair(dest/('icon'+suffix),tile)
        pair(dest/('mark'+suffix),mark)
        lock=place(mark,0,0,200)+primary('Levidev',220,118,96,424,color)+primary('Studio',223,170,38,260,accent)
        pair(dest/('full'+suffix),svg(680,200,lock,name))
        banner=surface(904,256,dark,28)+place(tile,36,48,160)+primary('Levidev',224,135,64,220,color)+primary('Studio',226,179,32,210,accent)
        for n,word in enumerate(['Software','Games','AI','Interface','Publishing']):
            x=505+(n%2)*185;y=85+(n//2)*54
            banner+=primary('0'+str(n+1),x,y,16,25,accent)+primary(word,x+34,y,21,140,color)
        pair(dest/('logo'+suffix),svg(904,256,banner,name))
        pair(dest/'kit'/('lockup'+suffix),svg(680,200,lock,name))
    pair(dest/'kit/foreground',icon(dark,clear=True))
    pair(dest/'kit/wordmark',svg(680,160,primary('Levidev',10,100,108,540,color)+primary('Studio',14,149,34,420,accent),name))
    pair(dest/'kit/typography',svg(1000,260,surface(1000,260,dark)+primary(name,30,95,64,940,color)+primary('Software, Games, AI, Interface, Publishing',32,170,30,936,color),name))
    for file,w,h in [('twitter-card',1200,600),('square-1080',1080,1080),('og-image',1200,630),('github-social-preview',1280,640)]:
        pair(dest/'kit/social'/file,svg(w,h,surface(w,h,dark)+f'<g transform="translate({w/2-425} {h/2-125}) scale(1.25)">{lock}</g>',name))
    tile=icon(dark)
    platforms(dest/'kit/platform',name,tile.replace('rx="118"','rx="0"'),render(tile,1024))

pair(k/'icon-mono',icon(clear=True,mono=ink))
pair(k/'icon-reversed',icon(clear=True,mono='#ffffff'))
for filename in ['concept-sheet','tiles-board']:
    board=rect(1200,620,paper)+primary(name,60,80,54,700,ink)+primary('Empat batang, satu L',60,555,32,900,'#98585c')
    for x,dark in [(80,False),(475,True)]:board+=place(icon(dark).replace('plate','plate'+str(x)),x,140,290)
    board+=place(icon(clear=True,mono=ink),870,180,220)
    pair(k/filename,svg(1200,620,board,name))
review=rect(944,584,'#e6e3de',22)
for j,theme in enumerate(('light','dark')):
    art=(a/'themes'/theme/'logo.svg').read_text()
    art=re.sub(r'(id="|url\(#)([\w-]+)',lambda m:m[1]+theme+m[2],art)
    review+=f'<g transform="translate(20 {20+j*288})">'+body(art)+'</g>'
pair(k/'banner-theme-review',svg(944,584,review,name+' light and dark'))
fonts=''.join('@font-face{font-family:Lekuk;font-weight:'+str(weight)+';src:url(data:font/woff2;base64,'+__import__('base64').b64encode((out.parent/'brand-lab'/f'Lekuk-{face}.woff2').read_bytes()).decode()+')}' for weight,face in [(400,'Regular'),(700,'Bold')])
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Levidev Studio</title><style>'''+fonts+'''body{max-width:940px;margin:5% auto;padding:20px;background:#fcf6ed;color:#40212a;font:18px/1.5 Lekuk}a{color:inherit}img{max-width:100%}.row{display:flex;flex-wrap:wrap;gap:28px}.row figure{margin:15px 0}button{font:inherit;padding:10px 18px;border:1px solid;border-radius:22px;background:transparent;color:inherit;cursor:pointer}@media(prefers-color-scheme:dark){body{background:#25191b;color:#fff6da}}</style><nav><a href="../../../index.html">Identity collection</a></nav><h1>Levidev Studio</h1><p>Option B keeps the original Levidev palette. Two vertical stone bars and two horizontal rose arms sit over a paper-to-soft-rose icon field. Light banners use pale paper; dark icons use deep rose and dark banners use stone. All copy is set in Lekuk.</p><button aria-pressed="true" onclick="const on=this.getAttribute('aria-pressed')!=='true';this.setAttribute('aria-pressed',on);this.textContent=on?'Pause motion':'Play motion';document.querySelectorAll('[data-motion]').forEach(i=>i.src=on?i.dataset.motion:i.dataset.motion.replace('-animated',''))">Pause motion</button><div class="row"><figure><img width="256" src="../themes/light/icon-animated.svg" data-motion="../themes/light/icon-animated.svg" alt="Light icon"><figcaption>Light theme</figcaption></figure><figure><img width="256" src="../themes/dark/icon-animated.svg" data-motion="../themes/dark/icon-animated.svg" alt="Dark icon"><figcaption>Dark theme</figcaption></figure></div><p><a href="../mark.svg">Transparent mark</a> · <a href="../full.svg">Full logo</a> · <a href="../../../zip/levidev.zip">Download kit</a></p><img src="../logo-animated.svg" data-motion="../logo-animated.svg" alt="Light banner"><p><img src="../themes/dark/logo-animated.svg" data-motion="../themes/dark/logo-animated.svg" alt="Dark banner"></p></html>'''
save(k/'presentation-board.html',page)
save(k/'preview_sheet_lite.html',page)
save(k/'platform/platform-shape-preview.html','<!doctype html><title>Levidev Studio</title>'+''.join(f'<img width="25%" style="border-radius:{r}%" src="android/play-store-icon.png" alt="Levidev">' for r in [0,22,50]))
for file in (out.parent/'brand-lab').glob('Lekuk-*.woff2'):save(k/'fonts'/file.name,file.read_bytes())
save(root/'README.md','''![Levidev Studio](assets/logo-animated.svg)

# <img src="assets/icon.svg" width="28" alt=""> Levidev Studio

[View light and dark logos](assets/kit/presentation-board.html)

Option B adds thicker bars and a light shadow layer. The two vertical and two horizontal bars stay. Light theme uses paper, stone bars, and rose arms; the light icon field gradients paper to soft rose, separate from the pale paper banner. Dark icons gradient deep rose, separate from the stone dark banner. Icon and banner gradients use different stops so both read clearly. Dark-theme bars use cream and brighter rose. All type is outlined Lekuk. Animated PNGs are still frames.

Geometry source: levidevstudio/public/brand/icon-only-light.svg. Palette: levidev-gbp/assets/kit/logo-brief.md.
''')
save(k/'brand-brief.md',(root/'README.md').read_text())
shutil.make_archive(str(out/'zip/levidev'),'zip',out,'levidev')
print('Selected B exported with the original paper, stone and rose palette')
