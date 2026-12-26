"""PMF 안의 HSD DAT 를 찾아 텍스처 목록을 만든다"""
import struct,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import gxtex,numpy as np
U=lambda d,o:struct.unpack_from('>I',d,o)[0]
def dats(d):
    o=0;n=len(d);r=[]
    while o+0x20<n:
        fs,ds,nr,nroot,nx=struct.unpack_from('>5I',d,o)
        if 0x20<fs<=n-o and 0<ds<fs and nr<ds//4+1 and 0<nroot<64 and nx<64 and 0x20+ds+nr*4+(nroot+nx)*8<=fs and fs-(0x20+ds+nr*4+(nroot+nx)*8)<4096:
            r.append((o,fs,ds,nr,nroot+nx));o+=(fs+31)//32*32
        else:o+=32
    return r
def texs(d):
    """[(dat시작, 그림위치(절대), w,h,fmt,mip, tlut위치 or None, tlutfmt, n, desc위치)]"""
    R=[]
    for b,fs,ds,nr,_ in dats(d):
        B=b+0x20;rel=np.frombuffer(d,'>u4',nr,B+ds).tolist();S=set(rel);desc={}
        for p in rel:
            if p+24>ds: continue
            v=U(d,B+p);w,h,f,m=struct.unpack_from('>HHII',d,B+p+4)
            if f in gxtex.BPP and 1<=w<=1024 and 1<=h<=1024 and m<=1 and v+gxtex.size(f,w,h)<=ds and v%32==0: desc[p]=(v,w,h,f,m)
        used=set()
        # 텍스처 애니메이션 표: 그림표 p, 팔레트표 p+4, 개수 p+8/p+10
        for p in rel:
            if p+12>ds or p+4 not in S: continue
            a,c=U(d,B+p),U(d,B+p+4); ni,nt=struct.unpack_from('>HH',d,B+p+8)
            if not(1<=ni<=200 and 1<=nt<=200) or a+ni*4>ds or c+nt*4>ds or a not in S or c not in S: continue
            I=[U(d,B+a+4*k) for k in range(ni)]; L=[U(d,B+c+4*k) for k in range(nt)]
            if any(x not in desc for x in I) or any(x not in S or x in desc or x+14>ds for x in L): continue
            for k,x in enumerate(I):
                v,w,h,f,m=desc[x]
                if f not in(8,9,10): continue
                q=L[min(k,nt-1)]; tl=B+U(d,B+q); key=(B+v,tl)
                if key in used: continue
                used.add(key);R.append(dict(dat=b,off=B+v,w=w,h=h,fmt=f,mip=m,pal=tl,pf=U(d,B+q+4),pn=struct.unpack_from('>H',d,B+q+12)[0],desc=B+x))
        for p in rel:
            if p+8>ds: continue
            t=U(d,B+p)
            if t in desc:
                v,w,h,f,m=desc[t];tl=None;tf=tn=0
                if f in(8,9,10):
                    if p+4 not in S: continue
                    q=U(d,B+p+4)
                    if q not in S or q in desc: continue
                    tl=U(d,B+q);tf=U(d,B+q+4);tn=struct.unpack_from('>H',d,B+q+12)[0]
                    if tf>2 or tn>16384: continue
                    tl+=B
                k=(B+v,tl)
                if k in used: continue
                used.add(k);R.append(dict(dat=b,off=B+v,w=w,h=h,fmt=f,mip=m,pal=tl,pf=tf,pn=tn,desc=B+t))
    return R
def img(d,e):
    pal=None
    if e['pal'] is not None:
        pal=gxtex.palette(d[e['pal']:],e['pf'],e['pn'])
        if len(pal)<256: pal=np.vstack([pal,np.zeros((256-len(pal),4),int)])
    return gxtex.decode(d[e['off']:],e['fmt'],e['w'],e['h'],pal)
