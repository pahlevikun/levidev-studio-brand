from build import *
fonts=''.join('@font-face{font-family:Lekuk;font-weight:'+str(weight)+';src:url(data:font/woff2;base64,'+base64.b64encode((lab/f'Lekuk-{face}.woff2').read_bytes()).decode()+')}' for weight,face in [(400,'Regular'),(700,'Bold')])
def page(title,s,ink='#1c2925',paper='#f1f3ed'):
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · Levidev Studio</title><style>{fonts} :root{{--ink:{ink};--paper:{paper}}}'''+'''
*{box-sizing:border-box}body{margin:auto;padding:0 5vw 7vw;max-width:1440px;background:#fffefa;color:var(--ink);font:18px/1.45 Lekuk}nav,footer,.row{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}nav{padding:24px 0;border-bottom:1px solid #0002}a{color:inherit;text-underline-offset:5px}nav a,.card a{text-decoration:none}small,nav,button,.pill{font:700 14px Lekuk;letter-spacing:.03em}.pill,button{background:var(--ink);padding:13px 19px;color:white;border-radius:30px;text-decoration:none;border:0;cursor:pointer}a:hover,button:hover{opacity:.72}h1,h2,p{margin:0}h1{font-size:clamp(36px,6vw,86px);line-height:1.03;letter-spacing:-.045em}h2{font-size:clamp(24px,3vw,40px);letter-spacing:-.03em;margin:52px 0 18px}header{padding:48px 0 34px}header p{margin-top:15px;max-width:620px}img{max-width:100%;display:block}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,450px),1fr));gap:28px}.card{padding:12px;border:1px solid #0002;border-radius:22px;background:white}.card .row{padding:16px 9px 5px}.card img,.wide{width:100%}.swatch{flex:1;min-width:115px}.swatch div{height:86px;border-radius:14px;margin-bottom:9px;border:1px solid #0001}.tray{background:var(--paper);border-radius:25px;padding:32px;display:flex;align-items:center;justify-content:space-around;gap:20px;flex-wrap:wrap;text-align:center}.tray img{margin:0 auto 14px}.tray b{display:block}.links{display:flex;flex-wrap:wrap;gap:22px;margin:20px 0}footer{margin-top:55px;padding-top:23px;border-top:1px solid #0002}button[aria-pressed=false]{background:var(--paper);color:var(--ink)}@media(max-width:600px){header{padding:30px 0}.card{padding:7px}.grid{gap:16px}.tray{padding:16px}nav{font-size:13px}}
</style>'''+s+'''<script>function toggle(b){let on=b.getAttribute('aria-pressed')==='false';document.querySelectorAll('[data-motion]').forEach(img=>img.src=on?img.dataset.motion:img.dataset.motion.replace('-animated',''));b.setAttribute('aria-pressed',on);b.textContent=on?'Pause motion':'Play motion'}</script></html>'''
def button():return '<button aria-pressed="true" onclick="toggle(this)">Pause motion</button>'
def motion(path,name):return f'<img class="wide" src="{path}" data-motion="{path}" alt="{name}">'
def links(pairs):return '<div class="links">'+''.join(f'<a href="{url}">{text}</a>' for url,text in pairs)+'</div>'
cards=''
assert len(roots)==25
for r in sorted(roots,key=lambda r:r.name!='wellness-log'):
    d=json.loads((r/'assets/brand.json').read_text())
    name=d['product']
    pick='Legacy logo' if d['selection']=='Lama' else f'Option {d["selection"]}'
    top,base,ink,paper=d['colors']
    k=r/'assets/kit'
    slug=r.name
    view=slug+'/assets/kit/presentation-board.html'
    cards+=f'<article class="card"><a href="{view}">'+motion(slug+'/assets/logo-animated.svg',name)+f'</a><div class="row"><a href="{view}"><b>{name} ↗</b></a><small>{pick}</small><a download href="zip/{slug}.zip">ZIP ↓</a></div></article>'
    samples=''
    for title,path,rad in [('iOS','ios/AppIcon.appiconset/icon-180.png','23%'),('Android','android/play-store-icon.png','50%'),('macOS','macos/AppIcon.appiconset/icon-128@2x.png','0'),('Chrome','chrome-web-store/store-icon-128.png','0'),('Web','web/icon-192.png','0')]:
        samples+=f'<div><img src="{path}" width="96" style="border-radius:{rad}" alt="{title}"><b>{title}</b></div>'
    save(k/'platform/platform-shape-preview.html',page(name,f'<nav><a href="../presentation-board.html">← {name}</a>Levidev Studio</nav><header><h1>Icon preview</h1></header><div class="tray">{samples}</div>',ink,paper))
    samples=samples.replace('src="','src="platform/')
    hero=motion('../logo-animated.svg',name)
    save(k/'preview_sheet_lite.html',page(name,f'<nav><a href="presentation-board.html">← {name}</a>{button()}</nav><header>{hero}</header><img src="tiles-board.svg" class="wide" alt="Color variants"><img class="wide" src="concept-sheet.svg" alt="Concept exploration"><img class="wide" src="social/og-image.png" alt="Social card"><a href="platform/platform-shape-preview.html">Icon preview</a>',ink,paper))
    swatches=''.join(f'<div class="swatch"><div style="background:{c}"></div>{c.upper()}</div>' for c in d['colors'])
    s=f'''<nav><a href="../../README.md">Levidev Studio / README</a>{button()}</nav>
<header><small>{pick} · Lekuk Bold + Regular</small><h1>{name}</h1><p>{d['tagline']}</p></header>{hero}'''
    s+=links([('../logo-animated.svg','Animated banner'),('../logo.svg','Static banner'),('../icon-animated.svg','Animated icon'),('../icon.svg','Static icon'),('lockup-animated.svg','Horizontal logo'),('wordmark.svg','Wordmark')])
    s+=f'<h2>Color palette</h2><div class="row">{swatches}</div><h2>App icons</h2><div class="tray">{samples}</div>'
    s+=links([('platform/'+path+'/',title) for path,title in [('android','Android & Play Store'),('ios','iOS'),('macos','macOS'),('chrome-web-store','Chrome Web Store'),('web','Web & PWA')]])
    s+='<h2>Color variants</h2><img class="wide" src="tiles-board.svg" alt="Full color, mono, and reverse">'
    if pick!='Legacy logo':s+=f'<h2>Exploration · {pick} selected</h2><img class="wide" src="concept-sheet.svg" alt="Initial concept, A and B">'
    s+='<h2>Social cards</h2><div class="grid"><img class="wide" src="social/og-image.png" alt="Open Graph"><img class="wide" src="social/github-social-preview.png" alt="GitHub"></div>'
    s+=links([('social/twitter-card.png','Twitter'),('social/square-1080.png','Square'),('platform/chrome-web-store/small-promo.png','Chrome 440 × 280'),('platform/chrome-web-store/marquee.png','Chrome 1400 × 560')])
    save(k/'presentation-board.html',page(name,s+'<footer><a href="brand-brief.md">Brand guide</a><a href="#">Back to top ↑</a></footer>',ink,paper))
    shutil.copyfile(lab/'LICENSE-Lekuk.md',k/'LICENSE-Lekuk.md')
refs=[('Koi','6844187301'),('Kuma','6807298886'),('Frenzy','6753807741'),('Pok Pok','1550204730'),('Waterllama','1454778585')]
save(out/'index.html',page('25 identities',f'''<nav>Levidev Studio / 25 products {button()}</nav><header class="row"><div><h1>Identity collection</h1><p>15 option A · 3 option B · 7 legacy logos</p></div><a class="pill" href="Levidev-25-Full.zip" download>Download all 25 ↓</a></header><main class="grid">{cards}</main><h2>App Store references</h2>'''+links([('https://apps.apple.com/us/app/id'+i,n) for n,i in refs])+'<footer>Lekuk typography<a href="#">Back to top ↑</a></footer>'))