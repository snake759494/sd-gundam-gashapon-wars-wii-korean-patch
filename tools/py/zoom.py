"""python zoom.py 배율 해시… → work/v/z.png (알파를 회색 바탕에, 옆에 알파 자체)"""
import sys,pickle,io,os; from PIL import Image,ImageDraw; import glob
T={}
for f in glob.glob('work/tex_*.pkl'): T.update(pickle.load(open(f,'rb')))
s=float(sys.argv[1]); L=[]; H={k.hex()[:5]:v for k,v in T.items()}
for a in sys.argv[2:]:
    w,h,b,S=H[a]; im=Image.open(io.BytesIO(b)).convert('RGBA'); 
    for m in ((im,'c'),) if s>=3 or len(sys.argv)>14 else ((im,'c'),(im.split()[3].convert('RGBA'),'a')):
        i=m[0]; bg=Image.new('RGBA',im.size,(90,60,110,255)); bg.alpha_composite(i); L.append((a+m[1],bg.resize((int(w*s),int(h*s)),Image.LANCZOS)))
W=1500;x=y=rh=0;P=[]
for n,i in L:
    if x+i.width>W: x=0;y+=rh+14;rh=0
    P.append((n,i,x,y));x+=i.width+6;rh=max(rh,i.height)
o=Image.new('RGB',(W,y+rh+14));d=ImageDraw.Draw(o)
for n,i,x,y in P: d.text((x,y),n,fill=(255,255,0));o.paste(i,(x,y+12))
o.save('work/v/z.png');print(o.size)
