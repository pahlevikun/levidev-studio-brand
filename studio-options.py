"""Present three treatments of Levidev's existing four-bar L, without replacing it."""
from themes import primary, svg, rect, save, render, place, out, mix
from pathlib import Path
import re, base64
from xml.etree import ElementTree as ET
folder=out/'levidev/options'
cream='#fff6da'
rose='#98585c'
peach='#ffb38e'
ink='#14110d'
paper='#f0e7d6'
notes={
 'a':('Halus','Paling dekat dengan logo sekarang. Batang sedikit lebih tebal dan sudut lebih lunak.'),
 'b':('Berlapis','Warna krem dan persik di atas rose. Lapisan tipis memberi kedalaman seperti ikon produk.'),
 'c':('Kapsul','Empat batang berujung bulat. Bentuk lebih padat dan mudah terbaca di ukuran kecil.')
}
def mark(key,dark=False,mono=None):
    c,p=('#e9e1ce','#d79b9d') if key=='a' else (cream,peach)
    if dark and key=='a':p='#d79b9d'
    if not dark and key=='a':c='#b2a994';p=rose
    if key=='c':c=p=cream if not dark else '#e9e1ce'
    if mono:c=p=mono
    if key=='c':
        shapes=f'<g class="pillars" fill="none" stroke="{c}" stroke-width="32" stroke-linecap="round"><path d="M62 177V379"/><path d="M100 195V400"/></g><g class="arms" fill="none" stroke="{p}" stroke-width="25" stroke-linecap="round"><path d="M134 357L184 328"/><path d="M137 397L223 347"/></g>'
    else:
        w=28 if key=='a' else 34
        x=50 if key=='a' else 44
        shapes=f'<g class="pillars" fill="{c}"><rect x="{x}" y="162" width="{w}" height="232" rx="{w/2}"/><rect x="86" y="180" width="{w}" height="234" rx="{w/2}"/></g><g class="arms" fill="{p}" stroke="{p}" stroke-width="3" stroke-linejoin="round"><path d="M128 352 L182 320 L202 331 L128 374 Z"/><path d="M128 390 L218 338 L239 350 L149 402 Z"/></g>'
    shadow=''
    if key=='b' and not mono:
        shadow='<g transform="translate(0 7)" opacity=".34">'+re.sub(r'#[0-9a-fA-F]{6}','#4f2639',shapes).replace('class="pillars"','').replace('class="arms"','')+'</g>'
    return '<g transform="translate(256 256) scale(1.46) translate(-141.5 -288)">'+shadow+shapes+'</g>'
def icon(key,dark=False,animated=False,clear=False,mono=None):
    top,base=(mix(rose,peach,.34),mix(rose,'#490e26',.56))
    if key=='a':top,base=paper,'#e9e1ce'
    if key=='c':top,base=rose,mix(rose,'#490e26',.35)
    if dark:top,base=('#49303c','#241d2c')
    css='''<style>@media(prefers-reduced-motion:no-preference){.pillars{animation:rise 4.6s ease-in-out infinite}.arms{animation:slide 4.6s ease-in-out infinite}@keyframes rise{0%,60%,100%{transform:translateY(0)}20%{transform:translateY(-5px)}38%{transform:translateY(0)}}@keyframes slide{0%,60%,100%{transform:translateX(0)}29%{transform:translateX(4px)}45%{transform:translateX(0)}}}</style>''' if animated else ''
    bg='' if clear else f'<defs><linearGradient id="plate" x2=".75" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{base}"/></linearGradient></defs>'+rect(512,512,'url(#plate)',118)
    return svg(512,512,css+bg+mark(key,dark,mono),'Levidev Studio '+notes[key][0])
def pair(file,s):
    ET.fromstring(s)
    save(file.with_suffix('.svg'),s)
    save(file.with_suffix('.png'),render(s,int(ET.fromstring(s).get('width'))))
def placed(s,x,y,n,prefix):
    return place(re.sub(r'(id="|url\(#)([\w-]+)',lambda m:m[1]+prefix+m[2],s),x,y,n)
board=rect(1440,1010,'#fcf6ed')+primary('Levidev Studio',56,76,50,790,ink)+primary('Studi styling L empat batang',58,117,23,970,rose)
for j,(key,(title,desc)) in enumerate(notes.items()):
    for dark,theme in [(False,'light'),(True,'dark')]:
        for animated,suffix in [(False,''),(True,'-animated')]:
            tile=icon(key,dark,animated)
            pair(folder/key/theme/('icon'+suffix),tile)
            color=cream if dark else ink
            pair(folder/key/theme/('lockup'+suffix),svg(820,230,place(tile,0,10,210)+primary('Levidev',250,132,104,540,color)+primary('Studio',253,184,36,420,'#d79b9d' if dark else rose),'Levidev Studio'))
        pair(folder/key/theme/'mark',icon(key,dark,clear=True))
    pair(folder/key/'mono',icon(key,clear=True,mono=ink))
    x=54+j*472
    board+=primary(key.upper()+' / '+title,x,186,32,410,ink)
    board+=placed(icon(key),x,216,330,key+'main')
    board+=primary('Light',x,590,19,110,rose)+primary('Dark',x+122,590,19,110,rose)+primary('Mono',x+244,590,19,110,rose)
    board+=placed(icon(key),x,610,98,key+'small')+placed(icon(key,True),x+122,610,98,key+'dark')+place(icon(key,clear=True,mono=ink),x+244,610,98)
    board+=placed(icon(key),x,754,100,key+'lock')+primary('Levidev',x+120,815,47,282,ink)+primary('Studio',x+122,847,24,260,rose)
board+=primary('Bentuk L tetap berasal dari dua batang vertikal dan dua batang horizontal.',58,944,23,1324,ink)+primary('Semua tulisan memakai Lekuk. Aset saat ini tetap menjadi versi aktif.',58,980,21,1324,rose)
pair(folder/'comparison',svg(1440,1010,board,'Tiga opsi styling Levidev Studio'))
fonts=''.join('@font-face{font-family:Lekuk;font-weight:'+str(w)+';src:url(data:font/woff2;base64,'+base64.b64encode((out.parent/'brand-lab'/f'Lekuk-{f}.woff2').read_bytes()).decode()+')}' for w,f in [(400,'Regular'),(700,'Bold')])
cards=''
for key,(title,desc) in notes.items():
 cards+=f'''<article><h2>{key.upper()} / {title}</h2><img class="preview" src="{key}/light/icon-animated.svg" data-option="{key}" data-file="icon" alt="{title}"><p>{desc}</p><img class="lockup" src="{key}/light/lockup-animated.svg" data-option="{key}" data-file="lockup" alt="Levidev Studio {title}"><div class="samples"><img src="{key}/light/icon.svg" width="40" alt="40 piksel"><img src="{key}/light/icon.svg" width="24" alt="24 piksel"><img src="{key}/mono.svg" width="64" alt="Satu warna"></div><p><a href="{key}/light/icon.svg" download>SVG light</a> · <a href="{key}/dark/icon.svg" download>SVG dark</a> · <a href="{key}/light/icon-animated.svg" download>Animasi</a></p></article>'''
page='''<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Opsi logo Levidev Studio</title><style>'''+fonts+'''*{box-sizing:border-box}body{background:#fcf6ed;color:#40212a;font:18px/1.5 Lekuk;margin:auto;max-width:1440px;padding:32px 4vw}h1{font-size:clamp(36px,5vw,66px);line-height:1.1;margin:32px 0 12px}h2{font-size:28px}nav,.tools{display:flex;gap:20px;flex-wrap:wrap;align-items:center}a{color:inherit;text-underline-offset:4px}button{font:700 16px Lekuk;padding:12px 20px;border-radius:28px;border:1px solid #98585c;color:inherit;background:transparent;cursor:pointer}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:32px 0}article{border:1px solid #98585c33;border-radius:26px;padding:24px;background:#fffcf5}img{max-width:100%;height:auto}img.preview{display:block;width:260px;margin:26px auto}img.lockup{width:100%;margin-top:12px}.samples{display:flex;flex-wrap:wrap;align-items:center;gap:20px;margin-top:24px}.samples img:last-child{margin-left:auto}body.dark{background:#211b25;color:#fff6da}body.dark article{background:#2e2330;border-color:#fff6da30}footer{display:flex;gap:24px;flex-wrap:wrap;margin:40px 0}small{font-size:15px}.current{display:flex;align-items:center;gap:16px;margin-top:32px}.current img{width:80px}@media(max-width:900px){.grid{grid-template-columns:1fr}article{max-width:620px;width:100%;margin:auto}}</style><nav><a href="../../index.html">Koleksi identitas</a><a href="../assets/kit/presentation-board.html">Logo saat ini</a></nav><header><h1>Tiga styling untuk L yang sama</h1><p>Susunan empat batang tetap dipertahankan. Warna dan bentuk mengikuti keluarga 25 ikon produk.</p></header><div class="tools"><button id="theme" aria-pressed="false">Lihat tema gelap</button><button id="motion" aria-pressed="true">Jeda animasi</button></div><div class="current"><img src="../assets/icon.svg" alt="Logo saat ini"><span>Logo saat ini<br><small>Pembanding bentuk dan susunan batang.</small></span></div><main class="grid">'''+cards+'''</main><p><b>Rekomendasi awal B / Berlapis.</b> Warna, volume, dan bidang ikonnya paling dekat dengan keluarga produk. A mempertahankan karakter visual logo saat ini lebih kuat. C membuat keempat batang terasa lebih membulat.</p><footer><a href="comparison.png">Lembar perbandingan PNG</a><a href="comparison.svg">Lembar perbandingan SVG</a><small>Eksplorasi. Seluruh teks menggunakan Lekuk.</small></footer><script>let dark=false,motion=true;function update(){document.body.classList.toggle('dark',dark);document.querySelectorAll('[data-option]').forEach(i=>i.src=i.dataset.option+'/'+(dark?'dark':'light')+'/'+i.dataset.file+(motion?'-animated':'')+'.svg');document.getElementById('theme').setAttribute('aria-pressed',dark);document.getElementById('theme').textContent=dark?'Lihat tema terang':'Lihat tema gelap';document.getElementById('motion').setAttribute('aria-pressed',motion);document.getElementById('motion').textContent=motion?'Jeda animasi':'Putar animasi'}document.getElementById('theme').onclick=()=>{dark=!dark;update()};document.getElementById('motion').onclick=()=>{motion=!motion;update()};</script></html>'''
references='<h2>Bersama keluarga produk</h2><div class="samples">'+''.join(f'<img width="76" src="../../{slug}/assets/icon.svg" alt="{title}">' for slug,title in [('wellness-log','Wellness Log'),('shotframe','Shotframe'),('asuh','Asuh'),('lekuk','Lekuk'),('levistack','Levistack')])+'</div>'
page=page.replace('<footer>',references+'<footer>')
save(folder/'index.html',page)
save(folder/'brief.md','''# Studi styling Levidev Studio

Tujuan presentasi ini adalah mendekatkan logo induk ke gaya 25 ikon produk dengan mempertahankan empat batang pembentuk L. Semua teks memakai Lekuk. Sasaran dan fungsi studio mengikuti brand brief saat ini.

Sumber bentuk adalah levidevstudio/public/brand/icon-only-light.svg. Sumber warna adalah levidev-gbp/assets/kit/logo-brief.md dan aset keluarga Levidev-Brand-Kits. Ketebalan, pembulatan, skala, dan pembagian warna merupakan eksplorasi yang belum dipilih.

A mempertahankan palet stone dan rose pada bidang paper. B memakai krem dan persik dengan lapisan bayangan sederhana di bidang rose. C mengubah batang menjadi kapsul dengan satu warna. Ketiganya memakai metode construction geometry pada monogram yang sudah ada.

Dihindari bentuk pita menyambung, wajah, ornamen tambahan, dan perubahan jumlah batang. Logo aktif belum diganti.
''')
print(folder/'index.html')
