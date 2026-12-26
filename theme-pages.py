from build import *
exec((out/'pages.py').read_text())
font=TTFont(lab/'Fraunces.ttf') if False else None
fraunces=base64.b64encode((lab/'Fraunces.ttf').read_bytes()).decode()
css='''@font-face{font-family:Fraunces;src:url(data:font/ttf;base64,FONT)}header p, .swatch,footer{font-family:Fraunces}html[data-theme=dark] body{background:#10151b;color:#fff7e5}html[data-theme=dark] .card{background:#1b222b;border-color:#ffffff25}html[data-theme=dark] .tray{background:#1b222b}html[data-theme=dark] nav,html[data-theme=dark] footer{border-color:#ffffff25}html[data-theme=dark] button,html[data-theme=dark] .pill{background:#fff7e5;color:#14211c}html[data-theme=dark] a{color:inherit}'''.replace('FONT',fraunces)
js='''let theme=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
function setTheme(){document.documentElement.dataset.theme=theme;document.querySelectorAll('img').forEach(img=>{let raw=img.dataset.original||img.getAttribute('src');img.dataset.original=raw;let u=new URL(raw,location.href);if(u.pathname.includes('/assets/')){u.pathname=u.pathname.replace('/assets/','/assets/themes/'+theme+'/');img.src=u.href;}});document.querySelectorAll('[data-theme-toggle]').forEach(b=>b.textContent=theme==='dark'?'Light theme':'Dark theme')}
function switchTheme(){theme=theme==='light'?'dark':'light';setTheme()}
function toggle(b){let on=b.getAttribute('aria-pressed')==='false';document.querySelectorAll('[data-motion]').forEach(img=>{img.dataset.original=on?img.dataset.motion:img.dataset.motion.replace('-animated','')});b.setAttribute('aria-pressed',on);b.textContent=on?'Pause motion':'Play motion';setTheme()}
setTheme();'''
for f in out.rglob('*.html'):
    if '/themes/' in str(f):continue
    s=f.read_text().replace('</style>',css+'</style>')
    s=s.replace('</nav>','<button data-theme-toggle onclick="switchTheme()">Dark theme</button></nav>')
    s=s.replace('</html>','<script>'+js+'</script></html>')
    s=s.replace('Lekuk Bold + Regular','Lekuk + Fraunces')
    if f.name=='presentation-board.html':
        s=s.replace('<h2>Color palette</h2>','<h2>Typography</h2><img class="wide" src="typography.svg" alt="Lekuk and Fraunces"><h2>Color palette</h2>')
        s=s.replace('<h2>App icons</h2>', '<p>SVG and PNG ship under assets/themes/light/ and assets/themes/dark/. Animated PNGs are still frames.</p><h2>App icons</h2>')
    save(f,s)
print('Pages updated')
