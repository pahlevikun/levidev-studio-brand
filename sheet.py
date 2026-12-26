from build import *
sheet=Image.new('RGB',(1200,13*114),'white')
for j,r in enumerate(roots):
    a=r/'assets'
    for offset,file,w in [(0,'logo.svg',395),(400,'kit/tiles-board.svg',197)]:
        im=render((a/file).read_text(),w)
        sheet.paste(im,(j%2*600+offset,j//2*114),im)
sheet.save(out/'review.png')
