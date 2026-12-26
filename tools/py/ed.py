"""그림 편집 틀. T=Tex('이름.pmf',번호); T.clear(x,y,w,h); T.text(...); T.save()  -> work/new/<AFS번호>.bin"""
import sys,os,json,struct;sys.path.insert(0,'tools/py')
import numpy as np,gxtex,hsd,texall
from PIL import Image,ImageDraw,ImageFont
from afs import AFS
A=AFS('work/ext/files/afs_data.afs');IDX={n.split('/')[-1]:i for i,n in enumerate(A.names)}
FN={c:f'NanumSquareNeo-{k}.ttf' for c,k in dict(L='aLt',R='bRg',B='cBd',E='dEb',H='eHv').items()};FN['S']='SeoulHangangEB.ttf';FN['M']='SeoulHangangB.ttf'
_f={}
def ft(w,s):
    k=(w,s)
    if k not in _f:_f[k]=ImageFont.truetype(FN.get(w,w),s)
    return _f[k]
FILES={}
class File:
    def __init__(s,n):s.n=n;s.i=IDX[n];s.d=bytearray(A.get(s.i));s.L=texall.lst(n,bytes(s.d));s.t={}
    def write(s):
        os.makedirs('work/new',exist_ok=True)
        for t in s.t.values():t._enc()
        open(f'work/new/{s.i}.bin','wb').write(s.d)
def mask(txt,size,font='E',sx=1.0,sp=0,ital=0,S=4,vert=False):
    """글자 가림막(여백 없는 크기) float HxW, 배율 1"""
    f=ft(font,int(round(size*S)))
    if vert:
        cs=[mask(c,size,font,sx,0,0,S)if c!=' ' else np.zeros((max(1,int(size*.35)),1)) for c in txt]
        W=max(c.shape[1] for c in cs);out=[]
        for k,c in enumerate(cs):
            p=(W-c.shape[1])//2;out.append(np.pad(c,((0,max(0,int(round(sp)))+1 if k<len(cs)-1 else 0),(p,W-c.shape[1]-p))))
        return np.concatenate(out)
    x=0;im=Image.new('L',(int(size*S*(len(txt)+2)*1.3+abs(sp)*S*len(txt))+64,int(size*S*2)),0);d=ImageDraw.Draw(im)
    if sp:
        for c in txt:d.text((32+x,int(size*S*.5)),c,font=f,fill=255);x+=d.textlength(c,font=f)+sp*S
    else:d.text((32,int(size*S*.5)),txt,font=f,fill=255)
    if ital:im=im.transform(im.size,Image.AFFINE,(1,ital,-ital*size*S,0,1,0),Image.BICUBIC)
    b=im.getbbox()
    if not b:return np.zeros((1,1))
    # 세로 기준선 유지를 위해 위아래는 글꼴 전체 높이 대신 실제 상자를 쓴다
    im=im.crop(b);w=max(1,round(im.width/S*sx));h=max(1,round(im.height/S))
    w4=w;im=im.resize((w4,h),Image.BOX if im.width>=w4*2 else Image.LANCZOS)
    return np.clip(np.asarray(im).astype(float)/255*1.18,0,1)
def dil(a,r):
    """r 픽셀 부드러운 팽창"""
    if r<=0:return a
    n=int(np.ceil(r));P=np.pad(a,n);o=np.zeros_like(a)
    for y in range(-n,n+1):
        for x in range(-n,n+1):
            q=np.hypot(x,y);k=np.clip(r+.5-q,0,1)
            if k>0:o=np.maximum(o,k*P[n+y:n+y+a.shape[0],n+x:n+x+a.shape[1]])
    return o
def over(bg,col,al):
    """bg HxWx4(0~255) 위에 col(3 또는 HxWx3), al 0~1"""
    a0=bg[...,3]/255;a=al+a0*(1-al);c=np.asarray(col,float)
    if c.ndim==1:c=np.broadcast_to(c,bg.shape[:2]+(3,))
    rgb=(c*al[...,None]+bg[...,:3]*(a0*(1-al))[...,None])/np.maximum(a,1e-6)[...,None]
    o=np.concatenate([np.where(a[...,None]>0,rgb,0),a[...,None]*255],-1);return o
class Tex:
    def __new__(c,n,j):
        if n not in FILES:FILES[n]=File(n)
        F=FILES[n]
        if j in F.t:return F.t[j]
        s=object.__new__(c);s.F=F;s.e=F.L[j];s.o=texall.dec(bytes(F.d),s.e).astype(float);s.p=s.o.copy();s.w=s.e['w'];s.h=s.e['h'];F.t[j]=s;return s
    def __init__(s,n,j):pass
    def clear(s,x,y,w,h,c=(0,0,0,0)):s.p[y:y+h,x:x+w]=c
    def fillcol(s,x,y,w,h,sx=None):
        """글자 지우기: 각 행을 sx 열(글자 없는 열) 값으로 채움"""
        s.p[y:y+h,x:x+w]=s.p[y:y+h,sx:sx+1]
    def fillrow(s,x,y,w,h,sy):s.p[y:y+h,x:x+w]=s.p[sy:sy+1,x:x+w]
    def text(s,txt,x,y,size,col=(255,255,255),out=(0,0,0),ow=1,oa=.85,font='E',anchor='c',maxw=None,sp=0,ital=0,rot=0,vert=False,sx=1.0,grad=None,shadow=None,cy=True):
        """x,y: anchor 'c'=가운데 'l'=왼쪽 'r'=오른쪽(세로는 항상 가운데)"""
        m=mask(txt,size,font,sx,sp,ital,vert=vert)
        L=maxw
        if L and (m.shape[0] if vert else m.shape[1])>L:
            if vert:im=Image.fromarray((m*255).astype(np.uint8)).resize((m.shape[1],int(L)),Image.LANCZOS);m=np.asarray(im)/255.
            else:m=mask(txt,size,font,sx*L/m.shape[1],sp,ital)
        if rot==90:m=np.rot90(m)     # 반시계(아래→위)
        if rot==-90:m=np.rot90(m,-1)
        h,w=m.shape;n=int(np.ceil(ow))+2;m=np.pad(m,n)
        X=int(round({'c':x-w/2,'l':x,'r':x-w}[anchor]))-n;Y=int(round(y-h/2))-n
        x0,y0=max(X,0),max(Y,0);x1,y1=min(X+m.shape[1],s.w),min(Y+m.shape[0],s.h)
        c=(slice(y0-Y,y1-Y),slice(x0-X,x1-X));R=s.p[y0:y1,x0:x1]
        if (X+n<0 or Y+n<0 or X+n+w>s.w or Y+n+h>s.h):print('넘침',s.F.n,txt,X+n,Y+n,w,h,s.w,s.h)
        if shadow:
            dx,dy,sc,sa=shadow;q=np.roll(np.roll(dil(m,ow),dy,0),dx,1);R=over(R,sc,(q*sa)[c])
        if out is not None and ow>0:R=over(R,out,(np.clip(dil(m,ow),0,1)*oa)[c])
        if grad:
            t=np.clip((np.arange(m.shape[0])-n)/max(1,h-1),0,1)[:,None,None];cc=(np.array(grad[0])*(1-t)+np.array(grad[1])*t)*np.ones((1,m.shape[1],1));cc=cc[c]
        else:cc=np.array(col,float)
        s.p[y0:y1,x0:x1]=over(R,cc,np.clip(m,0,1)[c]);return X+n,Y+n,w,h
    def img(s):return Image.fromarray(s.p.round().clip(0,255).astype(np.uint8))
    def org(s):return Image.fromarray(s.o.astype(np.uint8))
    def _enc(s):
        d=s.F.d;e=s.e;f=e['fmt'];q=s.p.round().clip(0,255).astype(np.int32);ch=(np.abs(q-s.o)>0).any(-1)
        if not ch.any():return
        n=gxtex.size(f,s.w,s.h);bw,bh=gxtex.BLK[f];off=e['off']
        if f==14:
            raw=bytearray(d[off:off+n]);W=(s.w+7)//8;P=np.zeros(((s.h+7)//8*8,W*8,4),np.uint8);P[:s.h,:s.w]=q
            C=np.zeros(P.shape[:2],bool);C[:s.h,:s.w]=ch
            for by in range(0,P.shape[0],8):
                for bx in range(0,P.shape[1],8):
                    for k in range(4):
                        yy=by+(k>>1)*4;xx=bx+(k&1)*4
                        if C[yy:yy+4,xx:xx+4].any():
                            o=(by//8*W+bx//8)*32+k*8;raw[o:o+8]=gxtex._enc_block(P[yy:yy+4,xx:xx+4].reshape(16,4))
            d[off:off+n]=raw
        elif f in(8,9):
            K=16 if f==8 else 256;pn=min(e['pn'],K);pal=gxtex.palette(bytes(d[e['pal']:]),e['pf'],pn).astype(float)
            b=np.frombuffer(bytes(d[off:off+n]),np.uint8);v=np.stack([b>>4,b&15],1).reshape(-1) if f==8 else b
            ix=gxtex.untile(v,s.w,s.h,bw,bh).copy().astype(int)
            pm=lambda c:np.concatenate([c[...,:3]*c[...,3:]/255,c[...,3:]],-1)
            P=pm(q[ch].astype(float));u,inv=np.unique(P.round(),axis=0,return_inverse=True);inv=inv.reshape(-1)
            cnt=np.bincount(inv)
            def near(pl):
                r=np.zeros(len(u),int);er=np.zeros(len(u));pp=pm(pl)
                for a in range(0,len(u),2048):
                    D=((u[a:a+2048,None]-pp[None])**2).sum(-1);r[a:a+2048]=D.argmin(1);er[a:a+2048]=D.min(1)
                return r,er
            r,er=near(pal)
            # 남는 팔레트 칸을 오차 큰 색에 배정
            use=set(ix[~ch].tolist())
            for z,t in enumerate(s.F.L):
                if t is not e and t.get('pal')==e['pal']:
                    use|=set(range(pn))
            free=[k for k in range(pn) if k not in use]
            if free and e['pf']==2:
                C=[];w=cnt.copy().astype(float);ee=er.copy();
                need=u;cl=[]
                for k in range(len(free)):
                    j=(ee*w).argmax()
                    if ee[j]<=30:break
                    cl.append(u[j]);ee=np.minimum(ee,((u-u[j])**2).sum(1))
                if cl:
                    cl=np.array(cl)
                    for _ in range(6):
                        base=pm(pal[[k for k in range(pn) if k in use]]) if use else np.zeros((0,4));allc=np.concatenate([cl,base]);a=np.zeros(len(u),int)
                        for z in range(0,len(u),2048):a[z:z+2048]=((u[z:z+2048,None]-allc[None])**2).sum(-1).argmin(1)
                        for k in range(len(cl)):
                            m=a==k
                            if m.any():cl[k]=(u[m]*cnt[m][:,None]).sum(0)/cnt[m].sum()
                    for k,c in zip(free,cl):
                        al=c[3];rgb=np.clip(c[:3]*255/max(al,1),0,255);val=enc5a3(rgb,al);struct.pack_into('>H',d,e['pal']+k*2,val)
                    pal=gxtex.palette(bytes(d[e['pal']:]),e['pf'],pn).astype(float);r,er=near(pal)
            s.err=float(np.sqrt((er*cnt).sum()/cnt.sum()));ix[ch]=r[inv]
            t=gxtex.tile(ix.astype(np.uint8),bw,bh).reshape(-1)
            if f==8:t=(t[0::2]<<4)|t[1::2]
            d[off:off+n]=t.astype(np.uint8).tobytes()[:n]
        elif f==5:
            v=np.vectorize(lambda *c:enc5a3(c[:3],c[3]),otypes=[int])(q[...,0],q[...,1],q[...,2],q[...,3]);t=gxtex.tile(v.astype('>u2'),bw,bh);d[off:off+n]=t.tobytes()[:n]
        elif f==3:
            t=gxtex.tile(np.stack([q[...,3],q[...,:3].mean(-1)],-1).astype(np.uint8),bw,bh);d[off:off+n]=t.tobytes()[:n]
        elif f==6:
            t=gxtex.tile(q.astype(np.uint8),4,4).reshape(-1,16,4);d[off:off+n]=np.concatenate([t[:,:,[3,0]].reshape(-1,32),t[:,:,[1,2]].reshape(-1,32)],1).tobytes()[:n]
        else:raise Exception('형식 %d'%f)
def enc5a3(rgb,a):
    r,g,b=(int(x) for x in rgb)
    if a>=240:return 0x8000|(round(r*31/255)<<10)|(round(g*31/255)<<5)|round(b*31/255)
    return (round(a*7/255)<<12)|(round(r*15/255)<<8)|(round(g*15/255)<<4)|round(b*15/255)
def flush(show=None):
    for F in FILES.values():F.write()
def preview(out,L=None,bg=(70,70,110),cols=4,S=1,org=True):
    """원본/새 그림 나란히(저장 결과를 다시 풀어서)"""
    ims=[]
    for F in FILES.values():
        for j,t in sorted(F.t.items(),key=lambda x:x[1].e['off']):
            if L and F.n not in L:continue
            n=texall.dec(bytes(F.d),t.e);a=Image.fromarray(np.asarray(n).astype(np.uint8));o=t.org()
            W=Image.new('RGBA',((o.width*2+4) if org else o.width,o.height),bg+(255,))
            if org:W.alpha_composite(o);W.alpha_composite(a,(o.width+4,0))
            else:W.alpha_composite(a)
            ims.append(W)
    w=max(i.width for i in ims)+4;rows=[max(i.height for i in ims[k:k+cols])+4 for k in range(0,len(ims),cols)];O=Image.new('RGB',(w*cols,sum(rows)),(30,30,30));y=0
    for r,h in enumerate(rows):
        for c,i in enumerate(ims[r*cols:r*cols+cols]):O.paste(i.convert('RGB'),(c*w,y))
        y+=h
    if S!=1:O=O.resize((int(O.width*S),int(O.height*S)),0)
    O.save(out);print(O.size)
