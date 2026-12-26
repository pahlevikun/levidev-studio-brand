from build import *
def finish(root):
    a=root/'assets'
    original=list((a/'kit/platform').rglob('*.png'))
    for theme in ('light','dark'):
        dest=a/'themes'/theme
        icon=(dest/'icon.svg').read_text()
        large=render(icon,1024)
        for f in original:
            rel=f.relative_to(a)
            target=dest/rel
            if target.exists():continue
            with Image.open(f) as old:
                size=old.size
                mode=old.mode
            nearest=dest/rel.with_suffix('.svg')
            s=icon
            if 'foreground' in f.name:s=(dest/'kit/foreground.svg').read_text()
            if 'background' in f.name:
                bg=re.search(r'<linearGradient .*?</linearGradient>',icon,re.S)[0]
                key=re.search('id="(.*?)"',bg)[1]
                s=svg(512,512,'<defs>'+bg+'</defs>'+rect(512,512,'url(#'+key+')'))
            if 'ios' in f.parts or f.name=='play-store-icon.png':
                s=re.sub(r'(<clipPath id="(?:edge|mask)"><rect [^>]*?)rx="\d+"',r'\1rx="0"',s)
            save(nearest,s)
            im=large if s==icon else render(s,1024)
            im=im.resize(size,Image.Resampling.LANCZOS)
            if mode=='RGB':im=im.convert('RGB')
            save(target,im)
        # Include vector counterparts for source platform PNG exports too.
        if theme=='light':
            for f in original:
                vector=a/f.relative_to(a).with_suffix('.svg')
                if not vector.exists():save(vector,(dest/f.relative_to(a).with_suffix('.svg')).read_text())
        for file in (a/'kit/platform').rglob('*'):
            if file.is_file() and file.suffix in ('.json','.xml','.webmanifest'):
                save(dest/file.relative_to(a),file.read_bytes())
    print(root.name,flush=True)
with ThreadPoolExecutor(5) as pool:list(pool.map(finish,roots))
