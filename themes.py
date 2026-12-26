from build import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
font=TTFont(lab/'Fraunces.ttf')
glyphs=font.getGlyphSet()
cmap=font.getBestCmap()
def secondary(text,x,y,size,maxwidth,color):
    advance=sum(glyphs[cmap[ord(c)]].width for c in text)
    scale=min(size/font['head'].unitsPerEm,maxwidth/max(advance,1))
    parts=[]
    offset=0
    for c in text:
        g=glyphs[cmap[ord(c)]]
        pen=SVGPathPen(glyphs)
        g.draw(pen)
        parts.append(f'<path transform="translate({offset} 0)" d="{pen.getCommands()}"/>')
        offset+=g.width
    return f'<g aria-label="{html.escape(text)}" fill="{color}" transform="translate({x} {y}) scale({scale} {-scale})">{"".join(parts)}</g>'
import build
primary=build.label
support={a['promise'] for a in apps}|{s for a in apps for s in a['steps']}
build.label=lambda text,*args: (secondary if text in support else primary)(text,*args)
if __name__=='__main__':
    run(build.details)
    jobs=[]
    for root in roots:
        a=root/'assets'
        d=json.loads((a/'brand.json').read_text())
        d['secondaryFont']='Fraunces'
        d['themes']=['light','dark']
        save(a/'brand.json',d)
        top,base,ink,paper=d['colors']
        for theme in ('light','dark'):
            dest=a/'themes'/theme
            sources=list(a.rglob('*.svg'))
            sources=[f for f in sources if 'themes' not in f.relative_to(a).parts and 'concepts' not in f.parts]
            for f in sources:
                s=f.read_text()
                if theme=='dark':
                    # Keep the approved illustration colors while changing surrounding surfaces.
                    tokens={}
                    def protect(m):
                        key=f'PROTECTED{len(tokens)}'
                        tokens[key]=m[0]
                        return key
                    s=re.sub(r'<g transform="translate\([^"]*\) scale\([^"]*\)">.*?</g>(?=<g aria-label)',protect,s)
                    for old,new in [(paper,mix(base,'#0c1017',.86)),(ink,'#fff7e5'),(mix(top,'#ffffff',.69),mix(base,'#1b2530',.76)),('#fbf7ee','#151923'),('#23241e','#fff7e5')]:
                        s=s.replace(old,new)
                    # White workflow panel gets a dark surface, cream art stays untouched.
                    s=s.replace('width="296" height="192" rx="23" fill="#ffffff"','width="296" height="192" rx="23" fill="#222b35"')
                    if f.name.startswith('icon') or f.name.startswith('mark') or f.name=='foreground.svg':
                        for c in (top,base):s=s.replace('stop-color="'+c+'"','stop-color="'+mix(c,'#080d19',.4)+'"')
                    for key,value in tokens.items():s=s.replace(key,value)
                target=dest/f.relative_to(a)
                save(target,s)
                jobs.append((target,s))
        save(a/'kit/typography.svg',svg(1000,260,rect(1000,260,paper)+primary(d['product'],30,95,64,940,ink)+secondary(d['tagline'],32,170,40,936,ink),d['product']))
        save(a/'kit/brand-brief.md',(a/'kit/brand-brief.md').read_text()+'\nFraunces is the companion serif. The kit includes light and dark themes. Animated PNGs are still frames.\n')
        for file in ('Fraunces.ttf','OFL-Fraunces.txt'):
            save(a/'kit/fonts'/file,(lab/file).read_bytes())
    def convert(job):
        f,s=job
        box=ET.fromstring(s).get('viewBox').split()
        w=min(1808,int(float(box[2])))
        if f.name.startswith(('icon','mark','foreground')):w=1024
        save(f.with_suffix('.png'),render(s,w))
    with ThreadPoolExecutor(6) as pool:list(pool.map(convert,jobs))
    # Every source SVG also has a PNG companion, including static snapshots of animation.
    jobs=[(f,f.read_text()) for r in roots for f in (r/'assets').rglob('*.svg') if 'themes' not in f.relative_to(r/'assets').parts]
    with ThreadPoolExecutor(6) as pool:list(pool.map(convert,jobs))
    from dark_icons import polish
    polish()
    print('Theme and PNG exports complete',flush=True)
