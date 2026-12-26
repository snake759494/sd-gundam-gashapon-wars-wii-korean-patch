"""HLH: BE 크기 4바이트 + (LZSS 4096/3~18, 창 초기 위치 0xFEE) 를 4096심볼마다 허프만 트리와 함께 저장"""
import struct,heapq,numpy as np
from numba import njit
@njit(cache=True)
def _dec(s,p,n):
    out=np.zeros(n,np.uint8);w=np.zeros(4096,np.uint8);r=0xfee;L=np.zeros(1024,np.int32);R=np.zeros(1024,np.int32);bp=p*8;k=0;cnt=4096;root=0
    st=np.zeros(1024,np.int32);sd=np.zeros(1024,np.int32)
    while k<n:
        if cnt==4096:
            cnt=0;nx=0x110;sp=0;root=-1
            while True:
                b=(s[bp>>3]>>(7-(bp&7)))&1;bp+=1
                if b: v=nx;nx+=1;leaf=False
                else:
                    v=0
                    for _ in range(9): v=v*2+((s[bp>>3]>>(7-(bp&7)))&1);bp+=1
                    leaf=True
                if sp==0:
                    root=v
                    if leaf: break
                else:
                    if sd[sp-1]==0: L[st[sp-1]]=v;sd[sp-1]=1
                    else: R[st[sp-1]]=v;sp-=1
                if not leaf: st[sp]=v;sd[sp]=0;sp+=1
                while sp>0 and sd[sp-1]==2: sp-=1
                if sp==0: break
        v=root
        while v>=0x110:
            b=(s[bp>>3]>>(7-(bp&7)))&1;bp+=1;v=R[v] if b else L[v]
        cnt+=1
        if v<256: out[k]=v;w[r]=v;r=(r+1)&4095;k+=1
        else:
            m=v-0xfd;o=0
            for _ in range(12): o=o*2+((s[bp>>3]>>(7-(bp&7)))&1);bp+=1
            for j in range(m):
                c=w[(o+j)&4095]
                if k<n: out[k]=c
                w[r]=c;r=(r+1)&4095;k+=1
    return out,(bp+7)//8
def dec(d,o=0):
    n=struct.unpack_from('>I',d,o)[0];a=np.frombuffer(bytes(d)+bytes(8),np.uint8);r,e=_dec(a,o+4,n);return r.tobytes()
@njit(cache=True)
def _lz(s):
    n=len(s);S=np.zeros(n+1,np.int32);O=np.zeros(n+1,np.int32);k=0;i=0
    H=np.full(65536*16,-1,np.int32);P=np.full(n+1,-1,np.int32)
    def h(i): return (s[i]*4129+s[i+1]*257+s[i+2]*66049)&0xfffff
    def find(i):
        bl=2;bo=0
        if i+2<n:
            j=H[h(i)];t=0
            while j>=0 and i-j<=4078 and t<400:
                m=0
                while m<18 and i+m<n and s[j+m]==s[i+m]: m+=1
                if m>bl: bl=m;bo=j
                if bl==18: break
                j=P[j];t+=1
        return bl,bo
    def ins(i):
        if i+2<n: x=h(i);P[i]=H[x];H[x]=i
    while i<n:
        bl,bo=find(i)
        if bl>=3:
            ins(i)
            if bl<18 and i+1<n:
                b2,_=find(i+1)
                if b2>bl+0: S[k]=s[i];k+=1;i+=1;continue
            S[k]=0xfd+bl;O[k]=(bo+0xfee)&4095;k+=1
            for j in range(1,bl): ins(i+j)
            i+=bl
        else: ins(i);S[k]=s[i];k+=1;i+=1
    return S[:k],O[:k]
@njit(cache=True)
def _emit(S,O,C,N,buf,bp):
    for i in range(len(S)):
        v=S[i];c=C[v]
        for j in range(N[v]-1,-1,-1):
            if (c>>j)&1: buf[bp>>3]|=128>>(bp&7)
            bp+=1
        if v>=256:
            for j in range(11,-1,-1):
                if (O[i]>>j)&1: buf[bp>>3]|=128>>(bp&7)
                bp+=1
    return bp
def enc(d):
    s=np.frombuffer(bytes(d),np.uint8);S,O=_lz(s);buf=np.zeros(len(d)*2+4096,np.uint8);bp=0
    for q in range(0,len(S),4096):
        a=S[q:q+4096];f=np.bincount(a,minlength=0x110);hp=[(int(c),i,i) for i,c in enumerate(f) if c];heapq.heapify(hp);u=0x1000
        if len(hp)==1: hp.append((0,999,0 if hp[0][2] else 1));heapq.heapify(hp)
        while len(hp)>1: x=heapq.heappop(hp);y=heapq.heappop(hp);u+=1;heapq.heappush(hp,(x[0]+y[0],u,(x[2],y[2])))
        C=np.zeros(0x110,np.int64);N=np.zeros(0x110,np.int64);bits=[]
        def walk(t,c,n):
            if isinstance(t,tuple): bits.append(1);walk(t[0],c*2,n+1);walk(t[1],c*2+1,n+1)
            else: bits.append(0);bits.extend((t>>j)&1 for j in range(8,-1,-1));C[t]=c;N[t]=n
        walk(hp[0][2],0,0)
        for b in bits:
            if b: buf[bp>>3]|=128>>(bp&7)
            bp+=1
        bp=_emit(a,O[q:q+4096],C,N,buf,bp)
    return struct.pack('>I',len(d))+buf[:(bp+7)//8].tobytes()
