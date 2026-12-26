"""그림 속 일본어 → 한글 (tr/img.txt). 원본의 글자 자리·높이·기울기 색·테두리 두께를 재어 같은 자리에 그린다.
줄: 해시[+해시2종류…] <탭> 글 <탭> 옵션…   종류: s 흰 실루엣, o 색 덧그림(테두리 없음), g 검은 바탕 번짐
옵션: j 통통 튀는 배치 / f=세로 (그 위는 후리가나) / r=x0,y0,x1,y1 (이 구역만) / b=x,y (지울 때 쓸 바탕 화소) / sh=dx,dy 그림자 / h=배율 / w=최대폭 / l=왼쪽맞춤 / R=오른쪽맞춤 / ol=테두리 / y=줄경계,.. / n 테두리 없음 / x=이동 / v=이동"""
import sys,pickle,io,re,struct,glob,hashlib,os; sys.path.insert(0,'tools/py')
import numpy as np,cv2; from PIL import Image,ImageDraw
import kimg,gxtex
SS=6; HV='NanumSquareNeo-eHv.ttf'; EB='NanumSquareNeo-dEb.ttf'
_T=None; WALL=('f2131','87c6f')
def tex():
    global _T
    if _T is None:
        _T={k.hex()[:5]:v for k,v in pickle.load(open('work/tex_info.pkl','rb')).items()}
        for k,v in pickle.load(open('work/tex_hmr.pkl','rb')).items():
            if k.hex()[:5] in WALL: _T[k.hex()[:5]]=v
        for k,v in pickle.load(open('work/tex_nest.pkl','rb')).items():   # 묶음 속 묶음에 있는 같은 그림(이름표 등)
            o=_T.setdefault(k.hex()[:5],v); q={(p,str(i)) for p,_,i in o[3]}; o[3].extend(x for x in v[3] if (x[0],str(x[2])) not in q)
    return _T
def rgba(h): return np.asarray(Image.open(io.BytesIO(tex()[h][2])).convert('RGBA')).astype(np.float32)
def spec():
    R=[]
    for l in open('tr/img.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        p=l.split('\t'); hs=p[0].split('+'); o={}
        for x in ' '.join(p[2:]).split():
            k,_,v=x.partition('='); o.setdefault(k,[]).append(v)
        R.append((hs[0],[(x[:5],x[5:] or 's') for x in hs[1:]],p[1],o))
    return R
N=lambda o,k,d: float(o[k][0]) if k in o else d
def analyse(a,o):
    """원본에서 글자 채움/테두리 정보"""
    H,W=a.shape[:2]; al=a[...,3]; solid=(al>250).mean()>.985
    if 'b' in o: x,y=map(int,o['b'][0].split(',')); bg=a[y,x].copy()
    elif solid: bg=np.median(np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]),0)
    else: bg=np.zeros(4,np.float32)
    flat=solid or 'b' in o
    D=np.abs(a-bg).max(2); S=(D>min(70,max(12,.4*np.quantile(D,.995)))) if flat else al>140
    if flat:
        q=(D<=6 if 'b' not in o else D<=24).astype(np.uint8); q=np.pad(q,1,constant_values=1); m0=np.zeros((q.shape[0]+2,q.shape[1]+2),np.uint8); cv2.floodFill(q,m0,(0,0),2)
        S=q[1:-1,1:-1]!=2; S&=~cv2.morphologyEx((D<=6).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)
    x0,y0,x1,y1=(map(int,o['r'][0].split(',')) if 'r' in o else (0,0,W,H)); M=np.zeros((H,W),bool); M[y0:y1,x0:x1]=True
    S&=M; f=int(N(o,'f',0)); m=M.copy(); m[:f]=False
    ring=S&~cv2.erode(S.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=1).astype(bool)&m
    inner=ring if (al[ring]>200).sum()<8 or flat else ring&(al>200)
    if flat: d=cv2.distanceTransform(S.astype(np.uint8),cv2.DIST_L2,3); q=S&m&(d>1.3)&(d<2.6); inner=q if q.sum()>10 else inner
    O=np.median(a[inner][:,:3],0) if inner.any() else np.zeros(3)
    px=S&m; oo=N(o,'oo',0); OO=O
    if oo: dt0=cv2.distanceTransform(S.astype(np.uint8),cv2.DIST_L2,5); q=(dt0>oo+.9)&(dt0<oo+2.6)&m; O=np.median(a[q][:,:3],0); px=px&(dt0>oo+1.2)
    d=np.sqrt(((a[...,:3]-O)**2).sum(2))
    cand=d[px]; hi=np.quantile(cand,.97) if len(cand) else 1
    F=px&(d>hi*.6) if hi>34 and 'n' not in o else px
    ol=0
    if hi>34 and 'n' not in o:
        dt=cv2.distanceTransform(S.astype(np.uint8),cv2.DIST_L2,5); e=F&~cv2.erode(F.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&m
        ol=float(np.quantile(dt[e],.35)) if e.any() else 0
    # 행별 채움색
    rows=np.nonzero(F.sum(1)>1)[0]; core=F
    col=np.zeros((H,3),np.float32); ok=[]
    for y in rows:
        c=a[y][core[y]][:,:3]; dd=d[y][core[y]]; col[y]=np.median(c[dd>=np.quantile(dd,.7)],0); ok.append(y)
    for ch in range(3): col[:,ch]=np.interp(np.arange(H),ok,col[ok,ch]) if ok else 255
    if ok:
        mid=col[ok[len(ok)//6]:ok[-1-len(ok)//6]+1]; top=np.median(a[F][d[F]>=np.quantile(d[F],.85)][:,:3],0) if F.any() else np.full(3,255)
        if len(ok)<12 or np.ptp(mid,0).max()<46: col[:]=top
        else: col=cv2.GaussianBlur(col,(1,5),0)
    if 'cc' in o and F.any(): col[:]=np.median(a[F][:,:3],0)
    if 'c' in o: col[:]=[float(v) for v in o['c'][0].split(',')]
    if 'oc' in o: O=np.array([float(v) for v in o['oc'][0].split(',')])
    return dict(OO=OO,oo=oo,bg=bg,flat=flat,S=S,F=F,O=O,ol=N(o,'ol',ol),col=col,rows=rows,M=M,box=(x0,y0,x1,y1),f=f)
def glyphs(t,h,maxw,fp,jig,seed=0):
    """→ 마스크(SS배). jig이면 글자마다 크기·기울기·높이를 조금씩 흔든다"""
    if not jig: return kimg_mask(t,h,maxw,fp)
    f=kimg.font(fp,200); bb=f.getbbox('훽'); G=bb[3]-bb[1]; ims=[];x=0
    ROT=[-4,3,-3,4,-2,3]; DY=[.05,-.04,.03,-.05,.04,-.03]; SC=[1.03,.97,1.0,1.05,.96,1.0]; k=seed
    for c in t:
        if c==' ': x+=36; continue
        r=ROT[k%6];dy=DY[k%6];sc=SC[k%6]; k+=1
        w=int(f.getlength(c)); im=Image.new('L',(w+80,G+80)); ImageDraw.Draw(im).text((40,40-bb[1]),c,font=f,fill=255)
        im=im.rotate(r,Image.BICUBIC); im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
        q=np.asarray(im); xs=np.nonzero(q.max(0)>40)[0]; im=im.crop((xs[0],0,xs[-1]+1,im.height)); ims.append((im,x,int(dy*G-(sc-1)*(G+80)/2))); x+=im.width+6
    L=Image.new('L',(x+20,G+80+40)); arr=np.zeros((G+120,x+20),np.uint8)
    for im,px,dy in ims:
        q=np.asarray(im); y=20+dy; arr[y:y+q.shape[0],px:px+q.shape[1]]=np.maximum(arr[y:y+q.shape[0],px:px+q.shape[1]],q)
    ys=np.nonzero(arr.max(1)>40)[0]; arr=arr[ys[0]:ys[-1]+1,:np.nonzero(arr.max(0)>40)[0][-1]+1]
    s=h*SS/arr.shape[0]; w=min(arr.shape[1]*s,maxw*SS)
    return cv2.resize(arr,(max(1,round(w)),round(h*SS)),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def kimg_mask(t,h,maxw,fp):
    s0=kimg.SS; kimg.SS=SS
    try: m=kimg.mask(t,h,maxw,fp)
    finally: kimg.SS=s0
    ys=np.nonzero(m.max(1)>.1)[0]; return m[ys[0]:ys[-1]+1].astype(np.float32)
def layout(A,t,o,W,H):
    """→ SS배 채움 마스크"""
    P=t.split('|'); rows=A['rows']; F=A['F']; pr=F.sum(1); big=np.zeros((H*SS,W*SS),np.float32); x0,y0,x1,y1=A['box']
    if 'y' in o: cuts=[y0]+[int(v) for v in o['y'][0].split(',')]+[y1]
    else:
        cuts=[rows[0]]
        for k in range(1,len(P)):
            c=rows[0]+(rows[-1]-rows[0])*k/len(P); r=range(int(c-(rows[-1]-rows[0])*.18),int(c+(rows[-1]-rows[0])*.18)+1); cuts.append(min(r,key=lambda y:(pr[y],abs(y-c))))
        cuts.append(rows[-1]+1)
    for k,s in enumerate(P):
        if not s: continue
        rr=[y for y in rows if cuts[k]<=y<cuts[k+1]]
        if not rr and 'at' not in o: continue
        if 'at' in o: cx0,cy0,h0,w0=map(float,o['at'][k].split(',')); a,b=cy0-h0/2,cy0+h0/2; X0,X1=cx0-w0/2,cx0+w0/2
        else: a,b=rr[0],rr[-1]+1; xs=np.nonzero(F[a:b].sum(0)>0)[0]; X0,X1=xs[0],xs[-1]+1
        ol=A['ol']; m=ol+.5
        # 폭은 원본 글자 폭의 1.0배까지(최소 구역 폭의 0.0), 구역을 넘지 않게
        lim=x1-x0-2*m; mw=min(lim,N(o,'w',max((X1-X0)*1.04,min(lim,(b-a)*.95*len(s),(X1-X0)*1.22))))
        h=(b-a)*N(o,'h',.94 if 'j' in o or b-a>40 else 1.0)
        fp=HV if 'j' in o or 'hv' in o else EB
        g=glyphs(s,h,mw,fp,'j' in o,k); gh,gw=g.shape
        if 'sk' in o:
            q=int(gh*.2); g2=np.zeros((gh,gw+q),np.float32)
            g=cv2.warpAffine(g,np.float32([[1,-.2,q],[0,1,0]]),(gw+q,gh)); gw+=q
        cx=(X0+X1)/2+N(o,'x',0); cy=(a+b)/2+N(o,'v',0); px=cx*SS-gw/2
        if 'l' in o: px=X0*SS
        if 'R' in o: px=X1*SS-gw
        px=int(round(max((x0+m)*SS,min(px,(x1-m)*SS-gw)))); py=int(round(cy*SS-gh/2)); py=max(int(m*SS*.6),min(py,H*SS-gh-int(m*SS*.6)))
        ph=min(gh,H*SS-py); pw=min(gw,W*SS-px); big[py:py+ph,px:px+pw]=np.maximum(big[py:py+ph,px:px+pw],g[:ph,:pw])
    return big
def dil(m,r):
    r=int(round(r*SS)); return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))) if r>0 else m
def down(b,W,H): return cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA)
def over(dst,rgb,al):
    """dst RGBA(0~255) 위에 rgb(3 또는 HxWx3), al(0~1)"""
    da=dst[...,3]/255; oa=al+da*(1-al); c=np.broadcast_to(np.asarray(rgb,np.float32),dst.shape[:2]+(3,))
    out=np.where(oa[...,None]>0,(c*al[...,None]+dst[...,:3]*(da*(1-al))[...,None])/np.maximum(oa,1e-6)[...,None],dst[...,:3])
    dst[...,:3]=out; dst[...,3]=oa*255
def paint(a,t,o,base=None):
    H,W=a.shape[:2]; A=analyse(a,o); r=(a if base is None else base).copy(); M=A['M']; big=layout(A,t,o,W,H) if t else np.zeros((H*SS,W*SS),np.float32)
    if 'k' not in o and 'poly' not in o: r[M]=A['bg'] if A['flat'] else np.array([*A['O'],0],np.float32)
    if 'circ' in o:
        cx,cy,R0=map(float,o['circ'][0].split(',')); yy,xx=np.mgrid[:H,:W]; al=np.clip(R0+.5-np.hypot(xx+.5-cx,yy+.5-cy),0,1); r[:]=0; r[...,:3]=a[int(cy-R0*.7),int(cx),:3]; r[...,3]=al*a[int(cy-R0*.85),int(cx),3]
    if 'poly' in o:   # 랜덤 맵 말풍선 몸통
        for P,c in (([(29,60),(99,60),(93,86),(88,96),(40,96),(35,86)],(255,255,255)),([(34,56),(94,56),(88,84),(84,92),(44,92),(40,84)],tuple(a[28,64,:3]))):
            m=Image.new('L',(W*4,H*4)); ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in P],fill=255); q=np.asarray(m.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; q[:63]=0; q[95:]=0; over(r,c,q)
        for y in range(92,97): pass
    if 'row' in o:
        x0,y0,x1,y1=A['box']; r[y0:y1,x0:x1]=a[int(o['row'][0]),x0:x1]
    f=down(big,W,H); Ob=dil(big,A['ol']); ob=down(Ob,W,H)
    if 'sh' in o:
        dx,dy=map(float,o['sh'][0].split(',')); sh=np.roll(Ob,(int(dy*SS),int(dx*SS)),(0,1)); sh=np.maximum(sh,dil(Ob,.5)); over(r,A['O'],down(sh,W,H)*.55)
    if 'gl' in o:
        g=cv2.GaussianBlur(Ob,(0,0),2.2*SS); g=np.clip(down(g,W,H)*1.15,0,1); over(r,[float(v) for v in o['gl'][0].split(',')],g); over(r,A['col'][:,None,:],f); return r,A,big
    if A['oo']: over(r,A['OO'],ob); ob=down(dil(big,max(.8,A['ol']-A['oo'])),W,H)
    if A['ol']>0: over(r,A['O'],ob)
    over(r,A['col'][:,None,:],f)
    return r,A,big
def side(b,kind,A,big,a,base):
    """짝 그림"""
    H,W=b.shape[:2]; h,w=a.shape[:2]; B=cv2.resize(big,(W*SS,H*SS),interpolation=cv2.INTER_AREA) if (H,W)!=(h,w) else big
    if kind=='s':
        S2=b[...,3]>128; e=A['S']; dt=cv2.distanceTransform(S2.astype(np.uint8),cv2.DIST_L2,5); ed=A['F']&~cv2.erode(A['F'].astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        rad=max(1.,float(np.quantile(dt[ed],.3))); r=(b if base is None else base).copy(); c=np.median(b[S2][:,:3],0); m=down(dil(B,rad),W,H)
        M=cv2.resize(A['M'].astype(np.uint8),(W,H),interpolation=0)>0; r[...,3]=np.where(M,0,r[...,3]); r[...,:3]=c; r[...,3]=np.maximum(r[...,3],m*255); return r
    if kind=='o':
        bg=b[0,0]; d=np.abs(b-bg).max(2)>12; r=np.broadcast_to(bg,b.shape).copy(); rows=np.nonzero(d.sum(1)>2)[0]; col=np.zeros((H,3),np.float32)
        for y in rows: col[y]=np.median(b[y][d[y]][:,:3],0)
        for ch in range(3): col[:,ch]=np.interp(np.arange(H),rows,col[rows,ch])
        over(r,col[:,None,:],down(dil(B,1),W,H)); return r
    if kind=='g':
        r=np.zeros_like(b); r[...,3]=255; m=cv2.GaussianBlur(np.minimum(down(dil(B,A['ol']+3),W,H)*1.0,1),(0,0),2.5); r[...,:3]=np.clip(m*1.25,0,1)[...,None]*255; return r
def one(L):
    F_={}
    for h,sd,t,o in L:
        a=rgba(h)
        try: r,A,big=paint(a,t,o,F_.get(h))
        except Exception as e: raise RuntimeError((h,t,repr(e)))
        F_[h]=r
        for h2,k in sd: F_[h2]=side(rgba(h2),k,A,big,a,F_.get(h2))
    return {k:np.clip(np.round(v),0,255).astype(np.uint8) for k,v in F_.items()}
def strap(h):
    """켤 때 나오는 스트랩 주의 화면 2장: 글자 화소만 지우고 같은 줄·색으로 다시 쓴다"""
    a=rgba(h)[...,:3].astype(np.uint8); H,W=a.shape[:2]; M=np.zeros((H,W),np.uint8); two=h=='f1b12'
    cy=(a[...,0]<200)&(a[...,2]>150); rd=(a[...,0]>180)&(a[...,1]<150)
    q=(cy|rd); q[:348]=False; M|=q.astype(np.uint8); M=cv2.dilate(M,np.ones((5,5),np.uint8)); a=cv2.inpaint(a,M,3,cv2.INPAINT_TELEA); a[364:450]=255
    a[214:314,250:612]=np.where(np.arange(250,612)[None,:,None]>=(290 if two else 250),255,a[214:314,250:612])
    im=Image.fromarray(a); d=ImageDraw.Draw(im); G=(114,113,113);B=(0,160,220);R=(224,0,18)
    def ln(x,y,P,sz,w):
        from PIL import ImageFont
        while True:
            f=ImageFont.truetype('NanumSquareNeo-cBd.ttf',sz); t=sum(f.getlength(s) for s,_ in P)
            if t<=w: break
            sz-=.5
        for s,c in P: d.text((x,y),s,font=f,fill=c,anchor='lm'); x+=f.getlength(s)
    if two:
        for y,P in ((235,[('확장 컨트롤러를 사용할 때는',G)]),(263,[('스트랩 끈을',G)]),(291,[('플러그의 고리',R),('에 걸어 주세요',G)])): ln(298,y,P,22,300)
    else:
        for y,P in ((240,[('주위에 사람이나 물건이 없는지',G)]),(268,[('잘 확인합시다',G)])): ln(257,y,P,22,345)
    for y,P in ((371,[('스트랩을 착용하고 ',B),('스토퍼',R),('를 조여 고정해 주세요',B)]),(398,[('꽉 쥐고, 손에서 놓거나 던지지 마세요',B)]),(426,[('Wii 리모컨 재킷 장착을 권장합니다',B)])): ln(43,y,P,23,555)
    o=np.dstack([np.asarray(im),np.full((H,W),255,np.uint8)]); return o
def wall(h):
    """우주 요새 내부 벽의 붉은 표지 '미사용 구역'"""
    a=rgba(h).astype(np.uint8)[...,:3]; H,W=a.shape[:2]; a[394:508,386:510]=(29,31,41); im=Image.fromarray(a).resize((W*4,H*4),0); d=ImageDraw.Draw(im)
    from PIL import ImageFont
    f=ImageFont.truetype('NanumSquareNeo-cBd.ttf',84); m=Image.new('L',(W*4,H*4)); d=ImageDraw.Draw(m)
    for y in (418.5,445.5,472,499): d.text((449*4,y*4),'미사용 구역',font=f,fill=255,anchor='mm')
    m=np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)[...,None]/255; m[508:]=0; a=a*(1-m)+np.array([72,31,38])*m; return np.dstack([a,np.full((H,W),255.)]).round().astype(np.uint8)
FACE={h:(b,c) for b,L in (('c0c16','fdd79 c59a9 8de5f 0b5bb ca380'),('29836','bce4f a8106 d9641 61182 73ba4')) for h,c in zip(L.split(),'희노한소읍')}
def face(h):
    """표정 자리표시 그림(아무로·기렌): 글자 없는 얼굴 위에 한글 한 자"""
    from PIL import ImageFont
    a=rgba(h); b,c=FACE[h]; r=rgba(b).copy(); H,W=a.shape[:2]; k=(a[...,3]>200)&(a[...,:3].max(2)<6); k[:95]=False; k[:,:85]=False; ys,xs=np.nonzero(k); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; Z=6; f=ImageFont.truetype(HV,92*Z)
    for st,col in ((4*Z,255),(0,0)):
        im=Image.new('L',(W*Z,H*Z)); ImageDraw.Draw(im).text((min(cx,W-50)*Z,min(cy,H-50)*Z),c,font=f,fill=255,anchor='mm',stroke_width=st); over(r,[col]*3,np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)/255)
    return np.clip(np.round(r),0,255).astype(np.uint8)
CREDIT={'b1085':[(52,'Wii판 개발 스태프',240,1),(137,'주식회사 벡',240,0),(177,'제작 프로듀스',170,0),(277,'주식회사 나우 프로덕션',240,0),(317,'프로그래머',170,0),(357,'플래너',170,0),(437,'디자이너',170,0),(565,'스페셜 생스',240,1),(627,'코퍼레이트',240,0),(667,'주식회사 소츠',170,0),(797,'주식회사 선라이즈',170,0),(917,'품질 관리',240,0),(957,'주식회사 반다이남코 게임스',150,0)],
 '08974':[(33,'주식회사 벡',170,0),(133,'프로모션',240,0),(343,'세일즈',240,0),(583,'코퍼레이트',240,0),(923,'프로듀서',240,0)],'34f5f':[(19,'치프 프로듀서',240,0),(139,'이그제큐티브 프로듀서',240,0)]}
def credit(h):
    """엔딩 끝 Wii판 스태프: 직책·회사 줄만 검은 바탕에 푸른 빛 번짐으로 다시 쓴다 (사람 이름은 원문)"""
    from PIL import ImageFont
    a=rgba(h); H,W=a.shape[:2]; Z=6; n=a.copy()
    for cy,t,gx,big in CREDIT[h]:
        y0,y1=max(0,cy-(26 if big else 15)),cy+(26 if big else 15); sub=a[y0:y1,:,2]>200; xs=np.nonzero(sub.any(0))[0]; L=[]
        for x in xs:
            if L and x-L[-1][1]<=30: L[-1][1]=int(x)
            else: L.append([int(x),int(x)])
        x0,x1=min(L,key=lambda q:abs((q[0]+q[1])/2-gx)); c=(x0+x1)/2+.5; ys=np.nonzero((a[y0:y1,x0:x1+1,2]>200).sum(1)>2)[0]; m0=y0+(ys[0]+ys[-1])/2+.5; ht=ys[-1]-ys[0]+1
        f=ImageFont.truetype(HV if big else EB,int((ht*1.08 if big else 17.5)*Z)); w=f.getlength(t)/Z; im=Image.new('L',(W*Z,(y1-y0)*Z)); ImageDraw.Draw(im).text((c*Z,(m0-y0)*Z),t,font=f,fill=255,anchor='mm')
        m=np.asarray(im.resize((W,y1-y0),Image.BOX)).astype(np.float32)/255; g=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),2.6)[...,None]*1.1; e=cv2.GaussianBlur(m,(0,0),1.)[...,None]
        e0,e1=int(max(0,min(x0,c-w/2)-12)),int(min(W,max(x1,c+w/2)+12)); r=np.clip(g*np.float32([0,84,124])+e*np.float32([60,50,30]),0,255)
        if big: k=np.linspace(0,1,y1-y0)[:,None,None]; yy=np.clip((np.arange(y0,y1)-(m0-ht/2))/ht,0,1)[:,None,None]; F=np.float32([100,210,255])*(1-yy)+np.float32([247,255,255])*yy
        else: F=np.float32([255,255,255])
        r=r*(1-m[...,None])+F*m[...,None]; n[y0:y1,e0:e1,:3]=r[:,e0:e1]
    return np.clip(np.round(n),0,255).astype(np.uint8)
LOGO={'aeddb':(140,22,23,2.2),'4dbf0':(199,17,12.5,1.4),'49f1c':(151,12,9.6,1.2)}
def logo(h):
    """타이틀 로고 위 빈자리에 작은 한글 자막 (가운데 x, y, 크기, 테두리). 원래 로고는 건드리지 않는다"""
    from PIL import ImageFont
    x,y,sz,w=LOGO[h]; a=rgba(h); H,W=a.shape[:2]; Z=8; f=ImageFont.truetype(HV,int(sz*Z)); r=[]
    for k in (0,int(w*Z)): im=Image.new('L',(W*Z,H*Z)); ImageDraw.Draw(im).text((x*Z,y*Z),'SD건담 가샤폰 워즈',font=f,fill=255,anchor='mm',stroke_width=k); r.append(np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)[...,None]/255)
    m,o=r; assert not ((o[...,0]>.1)&(a[...,3]>60)).any(),('로고와 겹침',h,int(((o[...,0]>.1)&(a[...,3]>60)).sum()))
    O=np.array([30,34,60]) if h!='49f1c' else np.array([40,40,40]); q=o>.02; c=O*(1-m)+255*m; n=a.copy(); n[...,:3]=np.where(q,c,a[...,:3]); n[...,3:]=np.where(q,np.maximum(o*255,a[...,3:]),a[...,3:]); return np.clip(np.round(n),0,255).astype(np.uint8)
def build(only=None):
    from concurrent.futures import ThreadPoolExecutor
    tex(); G={}; R={}
    for x in spec():
        if not only or x[0] in only: G.setdefault(x[0],[]).append(x)
    L=list(G.values())
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(one,L): R.update(r)
    for h in ('1c81d','f1b12'):
        if not only or h in only: R[h]=strap(h)
    for h in LOGO:
        if not only or h in only: R[h]=logo(h)
    if '60a3d' in R:   # 준비 OK 뒤의 흰 실루엣
        b=rgba('60a3d')[...,3]; q=rgba('1988d'); m=cv2.resize(R['60a3d'][...,3],None,fx=SS,fy=SS,interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; o=cv2.resize(b,None,fx=SS,fy=SS,interpolation=cv2.INTER_CUBIC)/255; al=[(np.abs(down(np.clip(dil(o,r),0,1),68,32)*255-q[...,3]).mean(),r) for r in (1.5,2,2.5,3,3.5,4)]; r=min(al)[1]; q=q.copy(); q[...,:3]=255; q[...,3]=np.clip(down(np.clip(dil(m,r),0,1),68,32),0,1)*255; R['1988d']=np.round(q).astype(np.uint8)
    for h in FACE:
        if not only or h in only: R[h]=face(h)
    for h in CREDIT:
        if not only or h in only: R[h]=credit(h)
    for h in WALL:
        if not only or h in only: R[h]=wall(h)
    return R
if __name__=='__main__':
    import sheet
    R=build(set(sys.argv[2:]) or None); L=[]; cap=int(sys.argv[1]) if len(sys.argv)>1 else 300
    for h,im in R.items():
        a=Image.fromarray(rgba(h).astype(np.uint8)); b=Image.fromarray(im); s=max(1,min(3,cap//max(a.width,1))); c=Image.new('RGBA',(a.width*s,a.height*2*s+2)); c.paste(a.resize((a.width*s,a.height*s),0),(0,0)); c.paste(b.resize((a.width*s,a.height*s),0),(0,a.height*s+2)); L.append((h,c))
    print(len(L)); sheet.sheet(L,'k',cap=cap*2)
