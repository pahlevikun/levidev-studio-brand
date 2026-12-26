from build import *
index=out/'index.html'
s=index.read_text()
if 'icon-themes.html' not in s:
    s=s.replace('</nav>','<a href="icon-themes.html">Light / dark icons</a><a href="levidev/assets/kit/presentation-board.html">Levidev logo</a></nav>',1)
    save(index,s)
head=s.split('</style>',1)[0]
head=re.sub('<title>.*?</title>','<title>Light / dark icons · Levidev Studio</title>',head)
head+='''.comparison{display:grid;grid-template-columns:1fr 1fr;gap:12px}.mode{padding:22px 14px;border-radius:18px;text-align:center;background:#fffefa;color:#1c2925}.mode.dark{background:#10151b;color:#fff7e5}.mode img{width:120px;margin:0 auto 18px}.mode a{display:inline-block;margin:4px;font-size:14px}.comparison+div{padding:14px 4px}.mode small{display:block}h2.product{font-size:24px;margin:0 0 16px}.card{padding:20px}@media(max-width:600px){.mode{padding:18px 8px}.card{padding:14px}}@media(prefers-color-scheme:dark){body{background:#10151b;color:#fff7e5}.card{background:#1b222b;border-color:#ffffff25}nav,footer{border-color:#ffffff25}}
</style>'''
cards=''
for r in roots:
    d=json.loads((r/'assets/brand.json').read_text());slug=r.name
    cards+=f'<article class="card"><h2 class="product">{html.escape(d["product"])}</h2><div class="comparison">'
    for theme,title in [('light','Light'),('dark','Dark')]:
        path=slug+'/assets/themes/'+theme
        cards+=f'<div class="mode {theme}"><img src="{path}/icon-animated.svg" data-motion="{path}/icon-animated.svg" alt="{html.escape(d["product"])} {title}"><small>{title}</small><a href="{path}/icon.svg" download>SVG</a><a href="{path}/icon.png" download>PNG</a><a href="{path}/icon-animated.svg" download>Motion</a></div>'
    cards+=f'</div><div><a href="{slug}/assets/kit/presentation-board.html">View brand kit</a></div></article>'
script='''<script>function toggle(b){const on=b.getAttribute('aria-pressed')==='false';document.querySelectorAll('[data-motion]').forEach(i=>i.src=on?i.dataset.motion:i.dataset.motion.replace('-animated',''));b.setAttribute('aria-pressed',on);b.textContent=on?'Pause motion':'Play motion'}</script>'''
save(out/'icon-themes.html',head+'<nav><a href="index.html">Identity collection</a><button aria-pressed="true" onclick="toggle(this)">Pause motion</button></nav><header><h1>Light &amp; dark icons</h1><p>25 identities in two palettes. Motion follows device settings.</p></header><main class="grid">'+cards+'</main><footer><a href="levidev/assets/kit/presentation-board.html">Levidev Studio</a><a href="index.html">Back to catalog</a></footer>'+script+'</html>')
for r in roots:
    p=r/'assets/kit/presentation-board.html';s=p.read_text()
    if 'Download dark icon' not in s:
        s=s.replace('<h2>App icons</h2>','<div class="links"><a download href="../themes/light/icon.svg">Download light icon</a><a download href="../themes/dark/icon.svg">Download dark icon</a><a download href="../themes/dark/icon-animated.svg">Dark icon motion</a></div><h2>App icons</h2>')
        save(p,s)
print('Gallery links and icon theme comparison ready')