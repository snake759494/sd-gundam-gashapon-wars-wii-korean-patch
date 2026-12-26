"""엔딩 동영상 2종(ending 640, endingW 672)의 글을 한글로. movend.py [ending|endingW …]   보기: movend.py --view ending 프레임…
명대사: 멈춘 장면에서 글자 잉크를 떠서 프레임마다 진하기·세로 이동을 재고, 그만큼 지운 뒤 한글을 같은 상태로 얹는다.
스태프: 1.8005픽셀/프레임으로 흐르는 띠. 직책·회사 줄만 바꾸고 사람 이름은 원문 그대로 둔다."""
import sys,os; sys.path.insert(0,'tools/py'); import numpy as np,cv2,thp; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2); V=1.8005; FT='NanumSquareNeo-cBd.ttf'; Z=4
Q=[(200,'웃기지 마!|그깟 돌덩이 하나,|건담으로 밀어내 주겠어!','그 사람을 이기고 싶어…|이기고 싶어, 이기고 싶어…'),
 (300,'헬멧이 없었으면|즉사였다…','맞지 않으면|아무것도 아니다.'),
 (385,'맞지도 않고|어른이 된 녀석이|어디 있나!','좌현 탄막이 얇다!|뭐 하는 거야!'),
 (500,'남자의 체면, 군의 권위,|그것이 상처를 입더라도|지온이 승리하면 그만이다.','장난하지 마라!|전혀 문제없는|플랜입니다.'),
 (585,'감히 말하지,|쓰레기라고!','훗, 농담은 그만둬.'),
 (680,'아직도 저항하겠다면!','폭력은… 안 돼…'),
 (775,'여자 이름인데…|뭐야, 남자인가.','카미유!|네놈은,|나의…'),
 (860,'모두 불타 버려…!','너희들은|나를 괴롭히러 왔어.'),
 (970,'디오, 움직여!|디오, 왜 안 움직이지!?','떨어져라, 모기 녀석!'),
 (1065,'잘도 뻔뻔하게|남의 속에 들어오는군.|부끄러운 줄 알아라, 속물!','추워…|여기서 앞으로 몇 년…'),
 (1155,'그래도!|지키고 싶은 세상이 있어!','그만해 줘.'),
 (1250,'나중에 잘못인 걸 알면,|그때는 그때대로,|울고 화내고…,|그런 다음 또 생각할래요.','발리언트!|쏴ーーー!'),
 (1340,'전쟁에,|명확한 끝의 규칙은 없다.|그럼 어디서 끝내면 되지?','커피가 맛있으니|기분이 좋군.|자,|전쟁을 하러 가 볼까!'),
 (1445,'나에게는 있다!|이 우주에서 단 한 사람,|모든 인류를 심판할 권리가!','또 너냐?|성가신 녀석이군, 너는!'),
 (1550,'당신은 내가 쓰러뜨린다!|오늘!|여기서!','당신이란 사람은!!!')]
C={0:'“게임큐브판 스태프”',1:'■게임 제작 그룹',2:'·디렉션',4:'·프로그램',8:'·2D&이펙트',12:'·유닛&모션',18:'·맵&필드',25:'·미션 스크립트',29:'·유닛 밸런스',31:'·사운드',37:'■아웃소스 그룹',38:'·시나리오',39:None,40:'·캐릭터 일러스트',42:'·CG 무비',43:'주식회사 톰크리에이트  CG팀',46:'·악곡',47:'주식회사 슈퍼스위프',51:'·모델 데이터',52:'주식회사 피라미드',53:'·디버그',54:'폴투윈 주식회사',55:'주식회사 BEC  디버그 팀',56:'■프로덕트 그룹',57:'·어드바이저',60:'·프로모션',64:'·영업',66:'·스페셜 생스',71:'·프로듀스',75:'·프로덕트 매니저',78:'·이그제큐티브 프로듀서'}
def T(s): return thp.THP('work/mov/%s.thp'%s)
gray=lambda a:a.astype(np.float32)@np.float32([.299,.587,.114])
def rows(S):
    ys=np.nonzero(S[:,300:].max(1)>60)[0]; L=[]
    for y in ys:
        if L and y-L[-1][1]<=3: L[-1][1]=int(y)
        else: L.append([int(y),int(y)])
    R=[]
    for a,b in L: xs=np.nonzero(S[a:b+1,300:].max(0)>60)[0]+300; R.append((a,b,int(xs.min()),int(xs.max())))
    return R
def strip(t):
    W=t.get(0).width; H=int(V*1590)+480; S=np.zeros((H,W)); N=np.zeros((H,1))
    for f in range(110,1580,9):
        x=255-gray(np.asarray(t.get(f))); x[:,:330]=0; o=V*f; z=cv2.warpAffine(x,np.float32([[1,0,0],[0,1,o-int(o)]]),(W,482)); a=int(o); S[a+4:a+476]+=z[4:476]; N[a+4:a+476]+=1
    return (S/np.maximum(N,1)).astype(np.float32)
def horiz(t,h,x,cy,H,W,ax=1.,al='l'):
    """가로 한 줄 → 잉크(0~1) H×W. h=글자 높이, ax=가로 눌림"""
    f=ImageFont.truetype(FT,int(h*Z*1.08)); w=int(f.getlength(t))+8; im=Image.new('L',(w,int(h*Z*1.6))); ImageDraw.Draw(im).text((4,h*Z*.8),t,font=f,fill=255,anchor='lm')
    if ax!=1: im=im.resize((max(1,int(w*ax)),im.height),Image.LANCZOS)
    c=Image.new('L',(W*Z,H*Z)); xx=x*Z-(4*ax if al=='l' else im.width/2); c.paste(im,(int(xx),int(cy*Z-im.height/2))); return cv2.resize(np.asarray(c),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def cols(m):
    """잉크 → 세로줄 상자 [x0,x1] (오른쪽부터)"""
    xs=np.nonzero(m.max(0)>.35)[0]; L=[]
    for x in xs:
        if L and x-L[-1][1]<=4: L[-1][1]=int(x)
        else: L.append([int(x),int(x)])
    return L[::-1]
VP={'…':'︙','ー':'︱'}
def vert(lines,box,cx,cell,W,ax):
    """세로쓰기: box=(위, 아래 한계), cx=줄마다 가운데 x"""
    c=Image.new('L',(W*Z,480*Z)); d=ImageDraw.Draw(c); y0,y1=box
    n=lambda s:sum(.45 if ch==' ' else .6 if ch in ',.' else 1 for ch in s); st=min(cell,(y1-y0)/max(n(s) for s in lines)); fs=min(st*1.07,cell*1.07)*Z; f=ImageFont.truetype('NanumSquareNeo-dEb.ttf',int(fs))
    for s,x in zip(lines,cx):
        y=y0*Z
        for ch in s:
            a=st*Z*(.45 if ch==' ' else .6 if ch in ',.' else 1); g=Image.new('L',(int(st*Z*1.4),int(st*Z*1.4))); e=ImageDraw.Draw(g); m=g.width/2
            if ch=='…':
                for k in(-1,0,1): e.ellipse((m-Z*.95,m+k*st*Z*.29-Z*.95,m+Z*.95,m+k*st*Z*.29+Z*.95),fill=255)
            elif ch=='ー': e.rectangle((m-Z*.8,m-st*Z*.48,m+Z*.8,m+st*Z*.48),fill=255)
            elif ch in ',.': e.text((m+st*Z*.18,m-st*Z*.02),ch,font=f,fill=255,anchor='ls')
            elif ch!=' ': e.text((m,m),ch,font=f,fill=255,anchor='mm')
            if ax!=1: g=g.resize((int(g.width*ax),g.height),Image.LANCZOS)
            yy=y+a/2-g.height/2 if ch not in ',.' else y+a*.35-g.height/2+st*Z*.1; X=int(x*Z-g.width/2); Y=int(yy); r=c.crop((X,Y,X+g.width,Y+g.height)); c.paste(Image.fromarray(np.maximum(np.asarray(r),np.asarray(g))),(X,Y)); y+=a
    return cv2.resize(np.asarray(c),(W,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def quote(t,s,k,W):
    """멈춘 장면 s 의 잉크와 조각 번호"""
    g=gray(np.asarray(t.get(s))); n,l,st,_=cv2.connectedComponentsWithStats((g<205).astype(np.uint8)); return (l,st),1-g/255
BOX=[(55,130,25,240,202,250,312,474),(72,122,28,188,212,262,328,480),(66,142,50,202,220,267,320,452),(38,116,24,237,210,286,312,442),(84,136,50,167,237,264,318,457),(64,92,26,214,213,241,296,450),(84,134,50,184,230,306,326,412),(107,133,34,230,212,263,296,462),(51,103,48,224,227,253,320,467),(73,151,48,177,259,311,324,460),(93,143,30,220,243,269,326,417),(37,139,28,242,235,285,334,436),(69,145,22,258,215,317,318,462),(49,125,26,247,288,346,318,470),(57,133,24,204,269,294,286,480)]   # 640 화면에서 잰 명대사 자리 (x0,x1,y0,y1)×위·아래. 672 판은 가로 .857배+67
def groups(ok,j,W):
    G=[]
    for k in(0,4):
        x0,x1,y0,y1=BOX[j][k:k+4]
        if W!=640: x0,x1=int(x0*.857+67)-1,int(x1*.857+67)+2
        l,st=ok; m=np.zeros(l.shape,bool)
        for i in np.unique(l[y0:y1,x0:x1]):   # 상자 밖으로 나가는 조각(그림)은 뺀다
            if i and st[i][0]>=x0-1 and st[i][1]>=y0-1 and st[i][0]+st[i][2]<=x1+1 and st[i][1]+st[i][3]<=y1+1: m|=l==i
        ys,xs=np.nonzero(m); G.append((int(ys.min()),int(ys.max())+1,int(xs.min()),int(xs.max())+1,m))
    return G
class Quote:
    def __init__(q,t,s,k,text,W,G,ink):
        q.k=k; y0,y1,x0,x1,m=G; q.box=G[:4]; q.m=ink*cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)); cs=cols(q.m[y0:y1]); lines=text.split('|'); q.cs=cs; ax=1.
        wd=np.median([b-a+1 for a,b in cs]); q.ok=len(cs)==len(lines); cx=[(a+b)/2+.5 for a,b in cs]
        if not q.ok and len(cs)>=2: p=(cx[0]-cx[-1])/(len(cs)-1); cx=[cx[0]-p*i for i in range(len(lines))]
        bot=min(476,y1+((14 if s!=1065 else 52) if k==0 else 6)); q.ko=vert(lines,(y0-1,bot),cx,14.6,W,ax if W==640 else .857); q.s=s
        # 짝맞춤 틀: 위 명대사는 위로, 아래 명대사는 아래로 나가므로 끝까지 남는 쪽 절반을 쓴다
        h=(y1-y0)//2; q.ty=(y1-h-2,y1+2) if k==0 else (y0-2,y0+h+2); q.tx=(max(0,x0-2),x1+2); q.tp=q.m[q.ty[0]:q.ty[1],q.tx[0]:q.tx[1]].astype(np.float32); q.wide=(y0,y1,x0,x1)
    def find(q,g,dx,dy,rx,ry0,ry1):
        """(일치도, dx, dy, 진하기)"""
        I=(1-g/255).astype(np.float32); P=300; I=cv2.copyMakeBorder(I,P,P,P,P,cv2.BORDER_CONSTANT); X=q.tx[0]+P+int(round(dx))-rx; Y=q.ty[0]+P+int(round(dy))+ry0; h,w=q.tp.shape
        R=I[Y:Y+h+ry1-ry0,X:X+w+2*rx]; r=cv2.matchTemplate(R,q.tp,cv2.TM_CCOEFF_NORMED); r[~np.isfinite(r)]=0; r[np.abs(r)>1.01]=0; _,v,_,(px,py)=cv2.minMaxLoc(r)
        par=lambda l,c,u: 0 if l-2*c+u==0 else float(np.clip(.5*(l-u)/(l-2*c+u),-.5,.5))
        sx=par(r[py,px-1],v,r[py,px+1]) if 0<px<r.shape[1]-1 else 0; sy=par(r[py-1,px],v,r[py+1,px]) if 0<py<r.shape[0]-1 else 0
        x,y=int(round(dx))-rx+px+sx,int(round(dy))+ry0+py+sy; return v,x,y,q.alpha(g,x,y)
    def alpha(q,g,x,y):
        m=shift(q.m.astype(np.float32),y,x); n=m>.3; e=float((m[n]**2).sum()); return float(((1-g/255)[n]*m[n]).sum()/e) if e>8 else 0.
def track(q,F,lo,hi):
    """멈춘 장면에서 양쪽으로 따라간다. 프레임 → (진하기, dx, dy)"""
    P={q.s:(1.,0.,0.)}; x=y=0.; vx=vy=0.; low=0
    for f in range(q.s+1,hi):   # 나가는 쪽: 한 프레임에 수십 픽셀까지
        g=F(f); r=q.find(g,x+vx,y+vy,5,-5,5)
        if r[0]<.75:
            r=max(r,q.find(g,x,y,8,-75 if q.k==0 else -6,6 if q.k==0 else 75),key=lambda z:z[0])
            if r[0]<.45 or r[3]<.03: break
        nx,ny,al=r[1],r[2],min(1,r[3]); vx,vy=nx-x,ny-y; x,y=nx,ny; P[f]=(1. if al>.93 else al,x,y)
    x=y=0.; vx=vy=0.; sl=.05; lo=max(lo,max(P)-76)   # 한 명대사는 늘 77프레임 동안 나온다
    for f in range(q.s-1,lo-1,-1):   # 들어오는 쪽: 제자리에서 진해짐
        g=F(f); r=q.find(g,x+vx,y+vy,4,-4,4); pa=P[f+1][0]
        if r[0]<=.78: r=max(r,q.find(g,x,y,14,-14,14),key=lambda z:z[0])
        if r[0]>.7: nx,ny,al=r[1],r[2],min(1,r[3]); vx,vy=(nx-x)*.7+vx*.3,(ny-y)*.7+vy*.3; x,y=nx,ny; al=min(al,pa+.02)
        else: vx,vy=np.clip([vx,vy],-1.2,1.2); x+=vx; y+=vy; al=min(pa-sl,q.alpha(g,x,y))   # 그림이 겹쳐 지나가는 순간: 앞뒤 움직임을 이어 감
        if al<.03: break
        P[f]=(1. if al>.93 else al,x,y)
    return P
def shift(m,d,x=0.): return cv2.warpAffine(m.astype(np.float32),np.float32([[1,0,x],[0,1,d]]),(m.shape[1],480))
def part(a):
    """프레임 [lo,hi) 만 만든다: (번호, 고친 그림 또는 JPEG) 목록"""
    name,lo,hi,want=a; t=T(name); W=t.get(0).width; cache={}; rep=[]; IN=lambda i:lo<=i<hi and (want is None or i in want)
    def raw(i):
        if i not in cache:
            if len(cache)>160: cache.pop(next(iter(cache)))
            cache[i]=np.asarray(t.get(i)).copy()
        return cache[i]
    F=lambda i:gray(raw(i)); ops={}
    # 제목
    if lo<150:
        ink=1-F(80)/255; ys=np.nonzero(ink.max(1)>.3)[0]; L=[]
        for y in ys:
            if L and y-L[-1][1]<=2: L[-1][1]=int(y)
            else: L.append([int(y),int(y)])
        K=np.zeros_like(ink)
        for (a,b),x in zip(L,('SD건담','가샤폰 워즈 제작 스태프')):
            xs=np.nonzero(ink[a:b+1].max(0)>.3)[0]; K=np.maximum(K,horiz(x,(b-a+1)*1.0,(xs.min()+xs.max())/2,(a+b)/2+.5,480,W,1. if W==640 else .857,'c'))
        e=(ink*ink).sum(); yt,yb=L[0][0]-6,L[-1][1]+8
        for i in range(max(lo,20),min(hi,125)):
            if not IN(i): continue
            al=float(((1-F(i)/255)[:yb]*ink[:yb]).sum()/e)
            if al<.02: continue
            def op(f,i,al=min(1,al)): f[yt:yb]=255; f*=1-al*K[...,None]*.99
            ops.setdefault(i,[]).append(op)
    # 명대사
    for j,(s,a,b) in enumerate(Q):
        if s+75<=lo or s-75>=hi: continue
        ok,ink=quote(t,s,0,W); G=groups(ok,j,W)
        for k,x in enumerate((a,b)):
            q=Quote(t,s,k,x,W,G[k],ink); P=track(q,F,s-75,s+75)
            if lo<=s<hi: rep.append((s,'위아래'[k],'ok' if q.ok else ('줄 수',len(q.cs)),min(P),max(P),[round(v,1) for v in P[max(P)]],[round(v,2) for v in P[min(P)]]))
            for i,(al,dx,dy) in P.items():
                if not IN(i): continue
                def op(f,i,q=q,al=al,dx=dx,dy=dy):
                    m=shift(q.m,dy,dx); near=cv2.dilate((m>.04).astype(np.uint8),np.ones((5,5),np.uint8)); y,xx=np.nonzero(near)
                    if len(y):
                        ya,yb,xa,xb=max(0,y.min()-8),y.max()+9,max(0,xx.min()-8),xx.max()+9; r=f[ya:yb,xa:xb]; n=near[ya:yb,xa:xb]
                        if al<.45: z=np.clip(255-(255-r-al*255*m[ya:yb,xa:xb,None])/np.maximum(1-al*m[ya:yb,xa:xb,None],.2),0,255)
                        else: z=cv2.inpaint(np.clip(r,0,255).astype(np.uint8),n,3,cv2.INPAINT_TELEA).astype(np.float32)
                        w=(gray(z)>225)&(n>0); z[w]=255; r[n>0]=z[n>0]
                    f*=1-al*.98*shift(q.ko,dy,dx)[...,None]
                ops.setdefault(i,[]).append(op)
    # 스태프 띠
    sp='work/mov/%s_strip.npy'%name; S=np.load(sp); RW=rows(S); assert len(RW)==81,len(RW); last=np.mean([raw(i).astype(np.float32) for i in range(1780,1796,3)],0); KS=[]
    for j,x in C.items():
        if x is None: continue
        a,b,x0,x1=RW[j]
        if W!=640: x0={43:417,47:417,54:417,55:417,64:401,71:401}.get(j,x0)
        h=14 if j else 18; X=x0-(3 if x[0]=='·' else 0) if j else (317 if W==640 else 357); KS.append((a,b,x0,x1,horiz(x.replace('·','· '),h,X,12+(b-a)/2+.5,b-a+25,W,1. if W==640 else .857),j))
    def credit(f,i):
        o=V*i; v=[z for z in KS if -30<z[0]-o<480 and z[1]-o>-30]; bg=None
        if i>1575 and v: q=raw(i).astype(np.float32)[:,:300]; l=last[:,:300]; al=float(((255-q)*(255-l)).sum()/((255-l)**2).sum()); bg=255-(255-last)*min(1,max(0,al))
        for a,b,x0,x1,k,j in v:
            ya,yb=int(np.floor(a-o))-2,int(np.ceil(b-o))+3; A,B=max(0,ya),min(480,yb); xa,xb=max(312,x0-(22 if j==0 else 4)),min(W,x1+5)
            if B>A: f[A:B,xa:xb]=255 if bg is None else bg[A:B,xa:xb]
            top=a-12-o; H=k.shape[0]; it=int(np.floor(top)); z=cv2.warpAffine(k,np.float32([[1,0,0],[0,1,top-it]]),(W,H+1)); A,B=max(0,it),min(480,it+H+1)
            if B>A: f[A:B]*=1-.98*z[A-it:B-it,:,None]
    out=[]
    for i in range(lo,hi):
        if not IN(i): continue
        O=ops.get(i,[]); cr=i>=100 and any(-30<z[0]-V*i<480 and z[1]-V*i>-30 for z in KS)
        if not O and not cr: continue
        f=raw(i).astype(np.float32).copy()
        if cr: credit(f,i)
        for op in O: op(f,i)
        f=np.clip(f+.5,0,255).astype(np.uint8)
        if want is None: t.get(i); m=t.put(i,Image.fromarray(f)); _,_,o,v=t.F[i]; out.append((i,m,bytes(t.d[o:o+v])))
        else: out.append((i,1,f))
    return out,rep
def run(name,want=None,n=1798,step=300):
    from concurrent.futures import ProcessPoolExecutor
    sp='work/mov/%s_strip.npy'%name
    if not os.path.exists(sp): np.save(sp,strip(T(name)))
    J=[(name,a,min(a+step,n),want) for a in range(0,n,step) if want is None or any(a<=w<a+step for w in want)]
    with ProcessPoolExecutor(6) as ex: L=list(ex.map(part,J))
    return [x for o,_ in L for x in o],[r for _,r in L for r in r]
def save(name):
    O,rep=run(name); t=T(name)
    for i,m,b in O: _,_,o,v=t.F[i]; t.d[o:o+v]=b
    p='work/patch/files/'+PATH[name]; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(t.d); ms=[m for _,m,_ in O]; return name,p,len(O),'양자화 배율 최대 %s 평균 %.2f'%(max(ms),np.mean(ms))
PATH={}
def paths():
    import wbuild,inject,struct; S=wbuild.Src('work/original.iso'); b=S.read(0,0x440); fo,fs=[struct.unpack('>I',b[a:a+4])[0]<<2 for a in(0x424,0x428)]; P=inject.fst_entries(S.read(fo,fs)); return {os.path.basename(p)[:-4]:p for p in P if p.lower().endswith('.thp')}
if __name__=='__main__':
    if sys.argv[1]=='--view':
        n=sys.argv[2]; L=[int(x) for x in sys.argv[3:]]; O,rep=run(n,set(L)); print(*rep,sep='\n'); D={i:f for i,_,f in O}; t=T(n); W=t.get(0).width; c=5; s=Image.new('RGB',(c*W//2,-(-len(L)//c)*240))
        for j,i in enumerate(L): im=Image.fromarray(D[i]) if i in D else t.get(i); s.paste(im.resize((W//2,240),Image.LANCZOS),(j%c*W//2,j//c*240))
        s.save('work/v/me_%s.png'%n)
    else:
        PATH=paths(); print(PATH)
        for n in sys.argv[1:]: print(*save(n),sep='\n')
