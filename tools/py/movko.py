"""필살기 영상 속 일본어 글자를 지우고 같은 자리에 한글을 넣는다. movko.py [번호…] / --view 번호 프레임…"""
import sys,os,json,glob,struct,numpy as np,cv2; sys.path.insert(0,'tools/py'); import thp,movsp; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); FT='NanumSquareNeo-eHv.ttf'; SKIP={('504',330),('504',558),('501',441),('702',441),('523',417),('704',384)}
YM={('006',270):(138,323,488,373),('701',315):(104,314,567,366),('705',234):(104,313,562,365)}; E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); dil=lambda m,r:cv2.dilate(m.astype(np.uint8),E(r))>0
path=lambda n:glob.glob(f'work/mv/**/mov_fin_{n}.thp',recursive=True)[0]
def clusters(core):
    """붙어 있는 글자 줄로 묶음 -> 상자 목록(위에서 아래)"""
    k=cv2.dilate(core.astype(np.uint8),np.ones((3,41),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(k); r=[]
    for i in range(1,n):
        m=core&(l==i)
        if m.sum()<350: continue
        ys,xs=np.nonzero(m); y0,y1=np.percentile(ys,[1,99]); 
        if y1-y0<14 or xs.max()-xs.min()<60: continue
        r.append((m,(int(xs.min()),int(y0),int(xs.max())+1,int(y1)+1)))
    return sorted(r,key=lambda c:c[1][1])
def layer(t,box,col,lim=600):
    """한글 글자층 RGBA(float, 640x480) : 굵은 원색 + 어두운 테 + 노랑 테 + 흰빛. 원문 너비에 맞춰 자간을 벌린다"""
    Z=3; x0,y0,x1,y1=box; h=(y1-y0)*1.0; f=ImageFont.truetype(FT,int(h*Z/.92)); w=f.getlength(t); sl=.2; av=min(x1-x0+60,lim)-sl*h; s=min(1.02,av*Z/w); want=(x1-x0-sl*h)*Z/s; n=len(t)-1; sp=min(max(0,(want-w)/n),h*Z*.16); rest=max(0,want-w-sp*n); ns=t.count(' '); ss=min(rest/ns,h*Z*.35) if ns else 0
    w+=sp*n+ss*ns; tw=w*s/Z+sl*h; cx=min(max((x0+x1)/2,tw/2+16),624-tw/2)
    im=Image.new('L',(int(w)+40,int(h*Z*1.6))); D=ImageDraw.Draw(im); bb=f.getbbox('가힣',anchor='ls'); X=20.
    for c in t: D.text((X,10-bb[1]),c,font=f,fill=255,anchor='ls'); X+=f.getlength(c)+sp+(ss if c==' ' else 0)
    gh=bb[3]-bb[1]; X=(cx-tw/2)*Z; top=(y0+y1)/2*Z-gh/2
    M=np.float32([[s,-sl,X-20*s+sl*(10+gh)],[0,1,top-10]]); g=cv2.warpAffine(np.array(im),M,(640*Z,480*Z),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR)
    d=cv2.distanceTransform((g<128).astype(np.uint8),cv2.DIST_L2,5)/Z; ds=lambda v:cv2.resize(v.astype(np.float32),(640,480),interpolation=cv2.INTER_AREA); big=h>30
    o1,o2=(1.5,5.2) if big else (1.3,4.2); o3=o2+(6 if big else 5); out=np.zeros((480,640,4),np.float32)
    def over(a,c): a=a[...,None]; out[...,:3]=np.array(c,np.float32)*a+out[...,:3]*(1-a); out[...,3:]=a+out[...,3:]*(1-a)
    over(ds(np.clip((o3-d)/(o3-o2),0,1))*.75,(190,250,255)); over(ds(np.clip(o2-d+.5,0,1)),(70,226,255)); over(ds(np.clip(o1-d+.5,0,1)),(10,24,96) if col=='o' else (70,20,60)); over(ds(g/255.),(8,72,255) if col=='o' else (250,48,216))
    return out
def ncc(a,b): a=a-a.mean(); b=b-b.mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)),float((a*b).sum()/((b*b).sum()+1e-6))
class Cap:
    def __init__(s,T,a,b,texts,fix=None):
        I=np.linspace(a+(6 if b-a>40 else 3),b-4,14).astype(int); S=np.array([T.frame(i) for i in I]).astype(np.float32); med=np.median(S,0); dev=np.median(np.abs(S-med),0).max(-1)
        B,G,R=med[...,0],med[...,1],med[...,2]; org=(R>150)&(G<135)&(B<95)&(R-G>75); mag=(R>140)&(B>140)&(G<130)&(R-G>60)&(B-G>60); near=dil((G>195)&(R>215)&(B<205)&(R-B>35),6)
        y=np.arange(480)[:,None]; st=(dev<14)&(y>235)&(y<440); c1,c2=org&st&near,mag&st&near; s.col='o' if c1.sum()>=c2.sum()*.8 else 'm'; core=c1 if s.col=='o' else c2; s.C=clusters(core)
        if fix: X0,Y0,X1,Y1=fix; k=np.zeros_like(st); k[Y0-1:Y1+1,X0-1:X1+1]=True; s.C=[(org&st&k,fix)]; s.col='o'
        s.med=med; s.a,s.b=a,b; s.t0={270:260,234:222}.get(a) if fix else None; s.texts=texts; s.ok=len(s.C)==len(texts)
        if len(s.C)>2: hh=int(np.median([c[1][3]-c[1][1] for c in s.C])); s.C=[(m,(b0[0],b0[1],b0[2],b0[1]+hh)) for m,b0 in s.C]
        s.items=[]
        for (m,box),t in zip(s.C,texts):
            M=np.zeros((480,640),bool); x0,y0,x1,y1=box; q=dil(m,17 if y1-y0>30 else 14); top=y0-(16 if y1-y0<30 else 21); q[:max(0,top)]=False; rb=np.zeros_like(q); wh=(med.min(-1)>205)&(dev<14); wh[:max(0,y0-20)]=False; wh[y0:]=False; wh[:,:x0-5]=False; wh[:,x1+5:]=False; rk=cv2.dilate(wh.astype(np.uint8),np.ones((1,11),np.uint8))>0; rk[:max(0,y0-20)]=False; rk[y0:]=False; q|=dil(rk,9 if y1-y0<30 else 10); s.items.append((m,dil(m,5),q,layer(t,box,s.col,x1-x0+14 if len(texts)>2 else 600),box))
    def scaled(s,k,pv,im): return cv2.warpAffine(im,np.float32([[k,0,pv[0]*(1-k)],[0,k,pv[1]*(1-k)]]),(640,480))
    def state(s,f,it):
        m,p,q,L,box=it; v=f[...,1].astype(np.float32)[p]; return ncc(v,s.med[...,1][p])
    def draw(s,f,it,al,w,k=1.,pv=None,pas=None):
        m,p,q,L,box=it
        if k!=1: q=s.scaled(k,pv,q.astype(np.uint8)*255)>100; L=s.scaled(k,pv,L)
        y,x=np.nonzero(q); 
        if pas!=1 and len(y): y0,y1,x0,x1=max(0,y.min()-6),y.max()+7,max(0,x.min()-6),x.max()+7; f[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1].copy(),q[y0:y1,x0:x1].astype(np.uint8),4,cv2.INPAINT_TELEA)
        if pas==0: return
        a=L[...,3:]*al; c=L[...,:3]/np.maximum(L[...,3:],1e-3); c=c*(1-w)+np.array([255*w**.7,255,255],np.float32)*w; f[:]=np.clip(f*(1-a)+c*a+.5,0,255).astype(np.uint8)
def pivot(cap,f,it):
    """1.84배로 커진 프레임에서 확대 중심을 잰다"""
    x0,y0,x1,y1=it[4]; g=cap.med[...,1][y0-4:y1+4,x0-4:x1+4]; k=1.84; W=int(min(x1-x0+8,600/k)); o=((x1-x0+8)-W)//2; t=cv2.resize(g[:,o:o+W].astype(np.float32),None,fx=k,fy=k); F=cv2.copyMakeBorder(f[...,1].astype(np.float32),100,100,400,400,cv2.BORDER_CONSTANT,value=128)
    _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(F,t,cv2.TM_CCOEFF_NORMED)); return v,((p[0]-400-k*(x0-4+o))/(1-k),(p[1]-100-k*(y0-4))/(1-k))
def plan(T,cap):
    """프레임별 (줄, 진하기, 흰 정도, 배율, 중심)"""
    P={}; lo,hi=max(0,cap.a-50),min(T.n,cap.b+16); F={i:T.frame(i) for i in range(lo,hi)}; cap.rep=[]
    SS=[{i:cap.state(F[i],it) for i in range(lo,hi)} for it in cap.items]; mid=(cap.a+cap.b)//2; t0=None
    for S in SS:
        w=[i for i in range(lo+2,cap.a+4) if abs(S[i][1])<.06 and S[i-1][0]>.5 and S[i-2][0]>.6 and .1<S[i-1][1]<.4]
        if w: t0=w[-1]-2; break
    if cap.t0: t0=cap.t0
    pv=[]
    if t0 is not None and t0-1>=lo:
        pv=[pivot(cap,F[t0-1],it) for it in cap.items]; best=max(pv,key=lambda x:x[0]); best=best if best[0]>.55 else (.6,(320,372)); pv=[p if p[0]>.6 else (best if len(pv)<3 else (.6,((it[4][0]+it[4][2])/2+6,(it[4][1]+it[4][3])/2+12))) for p,it in zip(pv,cap.items)]
    cap.rep=(t0,[(round(v,2),round(p[0]),round(p[1])) for v,p in pv])
    for j,(it,S) in enumerate(zip(cap.items,SS)):
        r={}; i=mid
        if t0 is None:
            while i>=lo and S[i][0]>.55: r[i]=(1,min(1,max(0,1-S[i][1])) if i<cap.a+30 else 0,1,None); i-=1
        else:
            for i in range(t0,mid+1): sl=S[i][1] if S[i][0]>.5 else (0 if i<=t0+3 else 1); r[i]=(1,min(1,max(0,1-sl)) if i<t0+45 else 0,1,None)
            r[t0+2]=(1,1,1,None); r[t0]=(1,.5,1,None); r[t0+1]=(1,.75,1,None)
            if pv and pv[j][0]>.45:
                r[t0-1]=(.9,.3,1.84,pv[j][1])
                if t0-2>=lo: r[t0-2]=(.5,.15,2.68,pv[j][1])
        i=mid+1
        while i<hi and S[i][0]>.5 and S[i][1]>.08: sl=S[i][1]; r[i]=(1 if sl>.85 else sl,0,1,None); i+=1
        for i,v in r.items(): P.setdefault(i,[]).append((j,*v))
    return P,F
def caps(n,T):
    W=[l.rstrip('\n').split('|') for l in open('work/tr/movie.txt',encoding='utf-8')]; W={w[0]:[x.split('/') for x in w[1:]] for w in W}; seg=[tuple(x) for x in json.load(open('work/cap1.json'))['fin_'+n] if (n,x[0]) not in SKIP]; assert len(seg)==len(W[n]),(n,seg,W[n]); return [Cap(T,a,b,t,YM.get((n,a))) for (a,b),t in zip(seg,W[n])]
def edits(n):
    T=thp.THP(path(n)); R={}; rep=[]
    for c in caps(n,T):
        if not c.ok: rep.append((c.a,c.b,'줄 수 다름',[x[1] for x in c.C],c.texts)); 
        P,F=plan(T,c)
        for i,L in P.items():
            f=R.get(i); f=F[i].copy() if f is None else f
            for pas in (0,1):
                for j,al,w,k,pv in L: c.draw(f,c.items[j],al,w,k,pv,pas)
            R[i]=f
        ks=sorted(P); rep.append((c.a,c.b,'적용',ks[0] if ks else None,ks[-1] if ks else None,c.rep))
    if n in movsp.SP:
        def get(i):
            if i not in R: R[i]=T.frame(i)
            return R[i]
        rep.append(movsp.SP[n](T,get))
    return n,T,R,rep
def enc(im,lim):
    """원래 프레임 크기를 넘지 않는 가장 좋은 화질로 부호화 (THP 형식: APP0·FF 뒤 00 없음)"""
    def one(q):
        j=cv2.imencode('.jpg',im,[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x221111,cv2.IMWRITE_JPEG_OPTIMIZE,1])[1].tobytes(); i=2; o=j[:2]
        while True:
            n=int.from_bytes(j[i+2:i+4],'big')+2; m=j[i+1]
            if m!=0xE0: o+=j[i:i+n]
            i+=n
            if m==0xDA: break
        return o+j[i:-2].replace(b'\xff\0',b'\xff')+b'\xff\xd9'
    lo,hi,b=20,85,None
    while lo<=hi:
        q=(lo+hi)//2; j=one(q)
        if len(j)<=lim: b=(j,q); lo=q+1
        else: hi=q-1
    return b
def write(p,T,R,dst):
    import shutil; os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copyfile(p,dst); Q=[]
    with open(dst,'r+b') as f:
        for i,im in sorted(R.items()):
            q0,z,v=T.index()[i]; j,q=enc(im,v); Q.append(q); f.seek(q0+8+4*T.nc); f.write(j+b'\0'*(v-len(j)))
    return min(Q),int(np.median(Q))
def dstof(p): return 'work/patch/files/MOVIE/'+os.path.basename(p)
def work(n):
    try: _,T,R,rep=edits(n); return n,len(R),write(path(n),T,R,dstof(path(n))),rep
    except Exception as e: import traceback; return n,0,traceback.format_exc()[-400:],[]
if __name__=='__main__':
    if sys.argv[1:2]==['--view']:
        n=sys.argv[2]; _,T,R,rep=edits(n); print(rep); L=[int(x) for x in sys.argv[3:]] or sorted(R)[::max(1,len(R)//24)][:24]; im=[cv2.resize(np.vstack([T.frame(i)[230:460],R.get(i,T.frame(i))[230:460]]),(480,345),interpolation=cv2.INTER_AREA) for i in L]; im+=[im[0]*0]*(-len(im)%4); cv2.imwrite('work/_c1.png',np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]))
    else:
        from concurrent.futures import ProcessPoolExecutor; N=sys.argv[1:] or [l.split('|')[0] for l in open('work/tr/movie.txt',encoding='utf-8')]
        with ProcessPoolExecutor(3) as ex:
            for r in ex.map(work,N): print(*r,flush=True)
