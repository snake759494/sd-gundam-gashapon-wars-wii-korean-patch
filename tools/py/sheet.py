"""DOL 텍스처 뱅크 접촉 시트: python tools/py/sheet.py [dol] [시작] [끝] → work/v/s_XXX.png"""
import sys,struct; sys.path.insert(0,'tools/py'); import htex
from PIL import Image,ImageDraw
def dolbank(p='work/main.dol'):
    d=open(p,'rb').read(); B=0x2A3440; secs=[(struct.unpack_from('>I',d,i*4)[0],struct.unpack_from('>I',d,0x48+i*4)[0],struct.unpack_from('>I',d,0x90+i*4)[0]) for i in range(18)]
    r={}
    for i in range(720):
        o=struct.unpack_from('<I',d,B+i*4)[0]; a=0x802A7340+o
        try: q=next(x+a-v for x,v,s in secs if s and v<=a<v+s)
        except StopIteration: continue
        if d[q:q+8]==b'@Texture': r[i]=(d,q)
    return r
def sheet(items,name,W=1500,H=1100,cap=230):
    """items: [(이름, PIL RGBA)]"""
    pages=[];im=Image.new('RGB',(W,H),(90,60,110));d=ImageDraw.Draw(im);x=y=rh=0
    for n,a in items:
        s=min(1,cap/max(a.size)); a=a.resize((max(1,int(a.width*s)),max(1,int(a.height*s))),Image.LANCZOS) if s<1 else a
        w=max(a.width,46)+4;h=a.height+14
        if x+w>W: x=0;y+=rh;rh=0
        if y+h>H: pages.append(im);im=Image.new('RGB',(W,H),(90,60,110));d=ImageDraw.Draw(im);x=y=rh=0
        d.text((x+1,y),n,fill=(255,255,0)); im.paste(a,(x,y+12),a); x+=w; rh=max(rh,h)
    pages.append(im)
    for k,p in enumerate(pages): p.save(f'work/v/{name}_{k}.png')
    print(name,len(pages))
if __name__=='__main__':
    b=dolbank(); L=[]
    from collections import Counter; print(len(b))
    for i in sorted(b):
        if 0x28b<=i<=0x290: continue
        d,q=b[i]; a=Image.fromarray(htex.img(d,q)).convert('RGBA'); L.append(('%x'%i,a))
    print(Counter(a.size for _,a in L).most_common(12)); sheet(L,'s')
