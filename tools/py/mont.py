"""한 번에 많이 보기: mont.py pkl이름 출력이름 칸크기 [경로 걸러내기]"""
import sys,pickle,io; from PIL import Image,ImageDraw
T=pickle.load(open('work/tex_%s.pkl'%sys.argv[1],'rb')); c=int(sys.argv[3]); f=sys.argv[4] if len(sys.argv)>4 else ''; n=2000//c; L=sorted([(v[3][0][0],h,v) for h,v in T.items() if min(v[0],v[1])>=12 and any(f in x[0] for x in v[3])],key=lambda x:(x[2][0]*x[2][1],x[0]))
for k in range(0,len(L),n*n):
    s=Image.new('RGB',(n*c,n*c),(90,60,110)); d=ImageDraw.Draw(s)
    for j,(p,h,v) in enumerate(L[k:k+n*n]):
        im=Image.open(io.BytesIO(v[2])).convert('RGBA'); q=min((c-4)/im.width,(c-14)/im.height,3); im=im.resize((max(1,int(im.width*q)),max(1,int(im.height*q)))); x,y=j%n*c,j//n*c; s.paste(im,(x,y+11),im); d.text((x,y),h.hex()[:5],fill=(255,255,0))
    s.save('work/v/%s_%d.png'%(sys.argv[2],k//(n*n)))
print(len(L),-(-len(L)//(n*n)))
