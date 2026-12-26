"""오프닝 끝 로고 위 빈자리에 작은 한글 자막. movop2.py [보기]"""
import sys,os; sys.path.insert(0,'tools/py'); import numpy as np,cv2,thp,movend; from PIL import Image,ImageDraw,ImageFont
def cap(text='SD건담 가샤폰 워즈',size=23,xy=(196,70),W=640,H=480,Z=4):
    f=ImageFont.truetype('NanumSquareNeo-eHv.ttf',size*Z); r=[]
    for w in(0,int(2.2*Z)): im=Image.new('L',(W*Z,H*Z)); ImageDraw.Draw(im).text((xy[0]*Z,xy[1]*Z),text,font=f,fill=255,anchor='mm',stroke_width=w); r.append(cv2.resize(np.asarray(im),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255)
    return r
def put(f,a,o,k): f=f*(1-o*k)+np.float32([30,34,60])*o*k; return np.clip(f*(1-a*k)+255*a*k+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    t=thp.THP('work/mov/opening.thp'); a,o=cap(); R={}
    for i in ([4060,4070,4100,4135,4145,4199] if len(sys.argv)>1 else range(4062,t.n)): R[i]=put(np.asarray(t.get(i),np.float32),a,o,min(1,max(0,i-4061)/12))
    if len(sys.argv)>1: s=np.vstack([np.hstack([R[i] for i in k]) for k in((4060,4070,4100),(4135,4145,4199))]); Image.fromarray(s).resize((1440,720)).save('work/v/q.png'); sys.exit()
    ms=[]
    for i,f in R.items(): t.get(i); ms.append(t.put(i,Image.fromarray(f)))
    p='work/patch/files/'+movend.paths()['opening']; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(t.d); print(p,len(R),max(ms),np.mean(ms))
