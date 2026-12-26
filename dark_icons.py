"""Recolor approved illustrations without changing gallery surfaces or geometry."""
from build import *
# Each palette keeps the product's existing hue and separates its foreground layers.
palettes={
'applydiff':('39372b','1e211d',{'3a3025':'282b27','ffa07d':'e9ad89','9b8971':'9eab94','fff6da':'3b5047','313529':'dce9c6'}),
'asuh':('4c3039','281e2c',{'f8b293':'a16c70','a33235':'ffaaa3','ffdb9a':'d9aa82','fff6da':'efd8bf'}),
'eave':('353c35','181f1d',{'191c19':'202c28','ffbc56':'e8bc76','fff6da':'f1e8d2'}),
'evidence-first-app-builder':('2e4354','16242f',{'e47b49':'c48960','fff6da':'304959','253950':'8daab7','314c65':'d5e4df','d8642e':'ffb47a','7e96ab':'7898a7'}),
'feel-close':('593347','2a1c2f',{'992648':'703449','ffe2a7':'f6d7a3','fff6da':'d6a1a8','ffc9d6':'a96e83'}),
'gym-super':('38432c','1b261f',{'364311':'a5b877','243009':'d1dda5','53601e':'748b54','fff6da':'f5eac6'}),
'kertascan':('2d405b','182638',{'273964':'99b8dc','fff8df':'304657','00c7ae':'67e0c5','00bfae':'7ce9d5','dcfffb':'477880','fff6cb':'d5eac6'}),
'kliping':('49352a','281f20',{'bc2f13':'6f362d','fff8df':'e0c8a5','ffc783':'c8946c','e6381b':'df784e','fff6cb':'ffedc7','ffab25':'e9b365'}),
'lekuk':('39284f','1e192e',{'fff8df':'e4d9f1','ffdb70':'eac38a'}),
'levistack':('3b304e','211d30',{'312343':'88759c','ff9767':'ddab91','fff6da':'dccbb8','432541':'412b45','ffdfab':'f6d3ac'}),
'logo-kit-svg':('294539','152a27',{'153e30':'82aa90','fff6da':'d6dfc2','1b7546':'426b54','ffcb53':'eac384'}),
'mdz':('263e57','142537',{'fff6da':'2c485b','9cdafe':'739db6','15466c':'d0e9ee','107cca':'7bcbf2'}),
'nemurin':('2d2c51','141a31',{'ffdf94':'e2cda2','fff6da':'f4e8d0','a4acfd':'929cdb','6464c4':'555c9c','30317b':'343856'}),
'polyglot-copywriter':('22494a','142b32',{'123f47':'76b9b6','fff6da':'e4d8b6','00a999':'3e8f86'}),
'proofmint':('352c50','1d1b30',{'fffaed':'3c3550','b9a5ff':'8975b3','452888':'dfd4f2','fffaf0':'f6e9d6','ff5c48':'e78676'}),
'ramu':('4d2b40','281b2c',{'591039':'b97195','ee78ac':'b48b9e','370729':'251b2c','fff1cf':'dfc6a5','ff96c5':'e4b7cd','fff8df':'f0dcc1'}),
'rona':('483024','231d21',{'28180e':'211c1c','ffe3b5':'c5a281','53311c':'765439','f0783d':'d89765','ba885f':'987450','fa7431':'e5ad78','ffe8a4':'f2d5a1','913f26':'a86d50','ffd799':'dfba83','fff5df':'eee0c3','fff8df':'e9d2af'}),
'seatpack':('4d2b38','291c2b',{'66182c':'b08491','691831':'7c4e5e','fff6da':'d8c9b4','ff7655':'9e5d58','ffcb53':'e1b47b','98212d':'693c47'}),
'seatsweep':('244757','142c39',{'084e73':'8eb4c8','fff6da':'d4dfd8','6bd4ee':'74bacb','ffcb53':'e8c28b'}),
'shotframe':('48352a','271f24',{'79321f':'9f7557','fff6da':'e5d0af','60301e':'4a3029','eb7729':'ba7950','ffda76':'edc583','ef8b39':'d49a61'}),
'sorot':('35432a','1b2b25',{'30441c':'243528','aed661':'b1c68a','edff83':'e9edb5','334018':'293727','fff6da':'f2e9ca'}),
'stowly':('214638','122b29',{'81e8bf':'649d8b','064d3d':'203b32','fffae9':'dfdbc0','07805a':'417761','ffcb58':'e8c38d'}),
'tidepost':('493343','261f32',{'ffdf98':'d6b68c','fff6da':'f0dcc1','552e4d':'523447','db986b':'ab786b','9d3150':'e3a1a3','693e6a':'704967','432843':'32253e'}),
'tumbuh':('28483f','142d2d',{'ffce72':'e4bd8a','aeecba':'92bd9b','124d40':'183e36','fff6da':'dfdcc0','d9fd97':'c8dda6','409268':'648c70','e18b52':'dba276'}),
'wellness-log':('224a3e','132c2c',{'61dcaa':'4b967b','fff6da':'304e42','caf16b':'9ab86b','045243':'d8eac4'}),
}

def recolor(source,slug):
    colors=palettes[slug][2]
    def group(s):
        return re.sub(r'#[0-9a-fA-F]{6}',lambda c:'#'+colors.get(c[0][1:].lower(),c[0][1:]),s)
    # Match balanced groups so type and surrounding surfaces remain byte-for-byte intact.
    spans=[]
    wrappers=list(re.finditer(r'<g transform="scale\((?:2\.56|2)\)">',source))
    if not wrappers:
        wrappers=list(re.finditer(r'<g clip-path="url\(#[\w-]*(?:mask|edge)\)">',source))
    for m in wrappers:
        level=0
        for tag in re.finditer(r'<g\b[^>]*>|</g>',source[m.start():]):
            level+= -1 if tag[0]=='</g>' else 1
            if level==0:
                spans.append((m.start(),m.start()+tag.end()));break
    for start,end in reversed(spans):
        source=source[:start]+group(source[start:end])+source[end:]
    top,base,_=palettes[slug]
    def tile_gradient(m):
        colors=iter([top,base])
        return re.sub(r'stop-color="#[0-9a-fA-F]{6}"',lambda c:'stop-color="#'+next(colors)+'"',m[0])
    source=re.sub(r'<linearGradient\b[^>]*id="(?:[\w-]*bg|[\w-]*plate)".*?</linearGradient>',tile_gradient,source)
    return source


def polish():
    changed=[]
    for r in roots:
        slug=r.name
        if slug not in palettes:continue
        a=r/'assets'
        for f in a.rglob('*.svg'):
            if 'concepts' in f.parts:continue
            s=f.read_text();updated=s
            if slug=='eave':updated=updated.replace('transform:opacity:.1','opacity:.1')
            if 'dark' in f.relative_to(a).parts:
                updated=recolor(updated,slug)
            if updated!=s:
                save(f,updated);changed.append(f)
        d=json.loads((a/'brand.json').read_text())
        d['darkIconColors']=['#'+v for v in palettes[slug][:2]]
        save(a/'brand.json',d)
    def export(f):
        s=f.read_text();png=f.with_suffix('.png')
        if png.exists():
            with Image.open(png) as old:w,h=old.size;mode=old.mode
        else:
            w,h=map(int,ET.fromstring(s).get('viewBox').split()[2:]);mode='RGBA'
        im=render(s,w)
        assert im.size==(w,h),(f,im.size,(w,h))
        save(png,im.convert(mode))
    with ThreadPoolExecutor(6) as pool:list(pool.map(export,changed))
    # Refresh binary containers too, preserving the platform's expected format.
    for r in roots:
        if r.name not in palettes:continue
        d=r/'assets/themes/dark/kit/platform'
        tile=render((r/'assets/themes/dark/icon.svg').read_text(),1024)
        save(d/'web/favicon.ico',tile)
        save(d/'macos/AppIcon.icns',tile)
        save(r/'assets/themes/dark/social.png',(r/'assets/themes/dark/kit/social/og-image.png').read_bytes())
    print('Updated',len(changed),'SVG/PNG pairs across',len(palettes),'products',flush=True)

if __name__=='__main__':polish()
