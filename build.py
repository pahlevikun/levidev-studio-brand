from pathlib import Path
import sys, re, json, subprocess, io, zipfile, shutil, base64, html, struct
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageColor, ImageOps
from xml.etree import ElementTree as ET
out=Path(__file__).resolve().parent
lab=out.parent/'brand-lab'
scripts=out.parent/'logo-kit-svg/scripts'
sys.path[:0]=[str(lab),str(scripts)]
from build_catalog import outline as label
from platform_contracts import IOS_APPICON,ANDROID_MIPMAP,ANDROID_CHROME_PNGS,WEB_FAVICON_PNGS
src=lab/'volume-02/logos'
apps=json.loads((lab/'catalog.json').read_text())
assert len(apps)==25
def save(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(s,Image.Image):s.save(p)
    elif isinstance(s,bytes):p.write_bytes(s)
    else:p.write_text(s if isinstance(s,str) else json.dumps(s,indent=2))
def svg(w,h,s,name=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(name)}">{s}</svg>'
def body(s):return s.split('<svg',1)[1].split('>',1)[1].rsplit('</svg>',1)[0]
def place(s,x,y,n):
    return f'<g transform="translate({x} {y}) scale({n/512})">{body(s)}</g>'
def rect(w,h,c,r=0,x=0,y=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def render(s,w):
    return Image.open(io.BytesIO(subprocess.check_output(['rsvg-convert','-w',str(w)],input=s.encode()))).convert('RGBA')
def resize(im,n):return im.resize((n,n),Image.Resampling.LANCZOS)
def mix(c,t,f):
    return '#'+bytes(round(a*(1-f)+b*f) for a,b in zip(ImageColor.getrgb(c),ImageColor.getrgb(t))).hex()
def normalized(s,name):
    return svg(512,512,body(s) if 'viewBox="0 0 512 512"' in s else f'<g transform="scale(2.56)">{body(s)}</g>',name)
def platforms(p,name,icon,im):
    full=re.sub(r'(<clipPath id="(?:edge|mask)"><rect [^>]*?)rx="\d+"',r'\1rx="0"',icon)
    flat=render(full,1024)
    assert flat.getchannel('A').getextrema()==(255,255),name
    flat=flat.convert('RGB')
    for os in ['ios','macos']:
        d=p/os/'AppIcon.appiconset'
        slots=list(IOS_APPICON) if os=='ios' else []
        for n in ([20,29,40,76] if os=='ios' else [16,32,128,256,512]):
            for r in [1,2]:
                item=(os=='ios' and 'ipad' or 'mac',f'{n}x{n}',f'{r}x')
                if not any(row[2:]==item for row in slots):slots.append((f'icon-{n}@{r}x.png',n*r,*item))
        images=[]
        for file,size,idiom,points,scale in slots:
            save(d/file,resize(flat if os=='ios' else im,size))
            images.append(dict(filename=file,idiom=idiom,size=points,scale=scale))
        save(d/'Contents.json',dict(images=images,info=dict(version=1,author='xcode')))
    save(p/'macos/AppIcon.icns',im)
    save(p/'ios/apple-touch-icon.png',resize(flat,180))
    a=p/'android'
    save(a/'play-store-icon.png',resize(flat,512).convert('RGBA'))
    fg,count=re.subn(r'<rect [^>]*fill="url\(#(?:bg|plate)\)"[^>]*/>','',icon)
    assert count==1,name
    bg=re.search(r'<linearGradient .*?</linearGradient>',icon,re.S)[0]
    background=render(svg(512,512,'<defs>'+bg+'</defs>'+rect(512,512,'url(#'+re.search('id="(.*?)"',bg)[1]+')')),432)
    front=render(svg(512,512,place(fg,110,110,292)),432)
    for folder,scale in ANDROID_MIPMAP.items():
        for suffix,img in [('foreground',front),('background',background)]:save(a/folder/f'ic_launcher_{suffix}.png',resize(img,int(108*scale)))
        save(a/folder/'ic_launcher.png',resize(im,int(48*scale)))
    xml='<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@mipmap/ic_launcher_background"/><foreground android:drawable="@mipmap/ic_launcher_foreground"/></adaptive-icon>'
    save(a/'adaptive-icon.xml',xml)
    save(a/'mipmap-anydpi-v26/ic_launcher.xml',xml)
    for file,size in ANDROID_CHROME_PNGS.items():save(a/file,resize(im,size))
    web=p/'web'
    for file,size in WEB_FAVICON_PNGS.items():save(web/file,resize(im,size))
    save(web/'favicon.ico',im)
    save(web/'favicon.svg',icon)
    for n in (192,512):save(web/f'icon-{n}.png',resize(im,n))
    save(web/'site.webmanifest',dict(name=name,icons=[dict(src=f'icon-{n}.png',sizes=f'{n}x{n}',type='image/png') for n in (192,512)]))
    c=p/'chrome-web-store'
    icons={str(n):f'icons/icon-{n}.png' for n in [16,32,48,128]}
    for n,file in icons.items():save(c/file,resize(im,int(n)))
    save(c/'manifest-fragment.json',dict(icons=icons))
    padded=Image.new('RGBA',(128,128))
    padded.paste(resize(im,96),(16,16))
    save(c/'store-icon-128.png',padded)
    return fg
def product(app):
    tag=app['promise']
    i,name=app['id'],app['name']
    pick='Lama' if (src/'Lama'/i).is_dir() else 'B' if i in ('seatsweep','logo-kit-svg','feel-close') else 'A'
    root=out/('stowly' if i=='tabshelf' else i)
    a=root/'assets'
    k=a/'kit'
    p=k/'platform'
    source=src/pick/i
    icon,motion=[normalized((source/f'icon{suffix}.svg').read_text(),name) for suffix in ('','-animated')]
    for suffix,data in [('',icon),('-animated',motion)]:
        save(a/f'icon{suffix}.svg',data)
        save(k/f'lockup{suffix}.svg',(source/f'logo{suffix}.svg').read_text())
    im=render(icon,1024)
    for n in [16,32,48,128,192,512,1024]:save(a/f'icon-{n}.png',resize(im,n))
    fg=platforms(p,name,icon,im)
    save(k/'foreground.svg',fg)
    print(i,flush=True)
def run(fn):
    with ThreadPoolExecutor(5) as pool:list(pool.map(fn,apps))
if __name__=='__main__' and 'platform' in sys.argv:run(product)
def details(app):
    tag=app['promise']
    i,name=app['id'],app['name']
    pick='Lama' if (src/'Lama'/i).is_dir() else 'B' if i in ('seatsweep','logo-kit-svg','feel-close') else 'A'
    root=out/('stowly' if i=='tabshelf' else i)
    a=root/'assets'
    k=a/'kit'
    p=k/'platform'
    icon,motion=[(a/f'icon{suffix}.svg').read_text() for suffix in ('','-animated')]
    top,base=re.findall('stop-color="(.*?)"',icon)[:2]
    ink=mix(base,'#101522',.65)
    paper=mix(top,'#fffef9',.884)
    tint=mix(top,'#ffffff',.69)
    fg=(k/'foreground.svg').read_text()
    variants=[]
    for file,col in [('mono','#16191e'),('reversed','#ffffff')]:
        solid={
          'asuh':'f8b293 ffdb9a', 'feel-close':'992648 ffc9d6',
          'gym-super':'364311 243009 53601e fff6da','seatsweep':'084e73 fff6da ffcb53',
          'kertascan':'273964 00c7ae 00bfae','polyglot-copywriter':'123f47 fff6da',
          'proofmint':'fffaed b9a5ff ff5c48','tumbuh':'ffce72 aeecba fff6da d9fd97 409268',
          'tidepost':'552e4d fff6da 9d3150 432843','mdz':'fff6da',
          'nemurin':'ffdf94 fff6da a4acfd 30317b','rona':'28180e 53311c ba885f 913f26',
          'evidence-first-app-builder':'fff6da','seatpack':'66182c 691831 fff6da ffcb53'
        }.get(i)
        def tone(m):
            c=m[2]
            bright=sum(ImageColor.getrgb(c))>414
            dark_plate=sum(ImageColor.getrgb(top))+sum(ImageColor.getrgb(base))<=850
            painted=c[1:] in solid.split() if solid else bright==dark_plate
            return m[1]+('white' if painted else 'black')+'"'
        original=body(fg).replace('"white"','"#ffffff"')
        if i=='seatsweep':original=original.replace('stroke="#084e73" stroke-width="18"', 'stroke="#ffffff" stroke-width="18"').replace('#084e73','#111111').replace('#ffffff','#084e73')
        mask=re.sub(r'((?:stroke|fill)=")(#[A-Fa-f0-9]{3,6})"',tone,original)
        variant=svg(512,512,'<mask id="mono">'+mask+'</mask><g mask="url(#mono)">'+rect(512,512,col)+'</g>',name)
        variants.append(variant)
        save(k/f'icon-{file}.svg',variant)
    for suffix in ('','-animated'):
        save(a/f'mark{suffix}.svg',fg if not suffix else re.sub(r'<rect [^>]*fill="url\(#(?:bg|plate)\)"[^>]*/>','',motion))
    save(k/'wordmark.svg',svg(720,130,label(name,8,97,96,704,ink),name))
    steps=app['steps']
    title=label(name,205,126,44,320,ink)
    if len(name)>17:
        split=name.rsplit(' ',1) if len(name)<22 else name.split(' ',1)
        title=''.join(label(t,205,89+j*40,37,319,ink) for j,t in enumerate(split))
    core=rect(904,256,paper,30)+title+label(tag,206,162,21,322,ink)
    core+=rect(296,192,'#ffffff',23,576,32)
    for j,word in enumerate(steps):
        x=628+94*j
        core+=f'<circle cx="{x}" cy="110" r="22" fill="{tint}"/>'+label(str(j+1),x-6,117,20,13,ink)
        core+=label(word,x-4.3*len(word),166,16,78,ink)
        if j<2:core+=f'<path d="M{x+29} 110h35m-6 -6 6 6 -6 6" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>'
    for suffix,mark in [('',icon),('-animated',motion)]:
        trail='<circle cx="628" cy="72" r="5" fill="'+base+'"/>'
        if suffix:trail='<style>@media(prefers-reduced-motion:no-preference){.stage{animation:progress 4.8s ease-in-out infinite}@keyframes progress{0%,18%,100%{transform:translateX(0)}33%,51%{transform:translateX(94px)}66%,85%{transform:translateX(188px)}}}</style><g class="stage">'+trail+'</g>'
        banner=svg(904,256,core+place(mark,30,53,150)+(trail if suffix else ''),name+' — '+tag)
        save(a/f'logo{suffix}.svg',banner)
    save(a/'full.svg',(k/'lockup.svg').read_text())
    save(a/'animated.svg',(k/'lockup-animated.svg').read_text())
    save(root/'README.md',f'''<p align="center">
  <img src="assets/logo-animated.svg" alt="{name} — {tag}" width="100%" />
</p>

# <img src="assets/icon.svg" alt="" width="28" height="28" align="top" /> {name}

{app['promise']}
''')
    save(a/'brand.json',dict(product=name,id=i,selection=pick,tagline=tag,workflow=steps,colors=[top,base,ink,paper],font='Lekuk',tier='Full'))
    save(k/'brand-brief.md',f'''# {name}

{app['promise']}

Full · Option {pick} · Lekuk Bold / Regular

{' → '.join(steps)}

Gradient {top} to {base}. Text {ink} on {paper}. Use the selected icon in the app launcher. Keep a one-color version for print. Motion follows the device reduced-motion setting.

Banner composition follows KertaScan; typography follows Wellness Log. App Store reference mood includes Koi, Kuma, Frenzy, Pok Pok, and Waterllama. Shape and motion come from option {pick} for {name}.
''')
    def board(files,titles):
        s=''
        for j,(v,t) in enumerate(zip(files,titles)):
            x=320*j
            # Isolate paint servers shared by the compared source files.
            v=re.sub(r'(id="|url\(#)([\w-]+)',lambda m:m[1]+f'v{j}'+m[2],v)
            s+=rect(308,308,ink if t=='Reverse' else paper,24,x)+place(v,x+64,42,180)+label(t,x+40,269,25,240,'#fff' if t=='Reverse' else ink)
        return svg(948,308,s,name)
    files=[icon,*variants]
    titles=['Final','Mono','Reverse']
    if pick!='Lama':
        files=[(lab/'brands'/i/'icon.svg').read_text()]+[normalized((src/v/i/'icon.svg').read_text(),name) for v in ['A','B']]
        titles=['Initial','A','B']
    for v,t in zip(files,titles):save(k/'concepts'/f'{t}.svg',v)
    for file in ('concept-sheet','tiles-board-directions'):save(k/f'{file}.svg',board(files,titles))
    save(k/'tiles-board.svg',board([icon,*variants],['Final','Mono','Reverse']))
    for file,w,h in [('og-image',1200,630),('github-social-preview',1280,640),('twitter-card',1200,600),('square-1080',1080,1080),('small-promo',440,280),('marquee',1400,560)]:
        dest=(p/'chrome-web-store' if file in ('small-promo','marquee') else k/'social')/file
        square=w==h
        x,y,n=(100,96,420) if square else (.066*w,.5*h-.145*w,.29*w)
        tx,ty=(90,729) if square else (.41*w,.52*h)
        content=rect(w,h,paper)+place(icon,x,y,n)+label(name,tx,ty,w*.085,w-tx-w*.05,ink)+label(tag,tx+1,ty+w*.072,w*.039,w-tx-w*.06,ink)
        art=svg(w,h,content,name)
        save(dest.with_suffix('.svg'),art)
        save(dest.with_suffix('.png'),render(art,w).convert('RGB'))
    save(a/'social.png',(k/'social/og-image.png').read_bytes())
    print(i,flush=True)
if __name__=='__main__' and 'details' in sys.argv:run(details)
def audit(root):
    a=root/'assets'
    for cmd in ['svg_audit_repo_logo.py assets/icon.svg assets/icon-animated.svg assets/logo.svg assets/logo-animated.svg','render_qa.py --icon assets/icon.svg --banner assets/logo.svg --out-icon assets/kit/render-icon.png --out-banner assets/logo.png','check_readme_embed.py --target-repo','validate_kit.py --kit-dir assets/kit --tier full --require-presentation']:
        if 'validate_kit' in cmd and 'audit' not in sys.argv:continue
        result=subprocess.run([sys.executable,'-B',str(scripts/cmd.split()[0]),*cmd.split()[1:]],cwd=root,capture_output=True,text=True)
        if result.returncode:raise ValueError((root.name,cmd,result.stdout,result.stderr))
    print(root.name,flush=True)
roots=sorted(q.parent.parent for q in out.glob('*/assets/brand.json'))
if __name__=='__main__' and ('audit' in sys.argv or 'render' in sys.argv):
    with ThreadPoolExecutor(5) as pool:list(pool.map(audit,roots))
