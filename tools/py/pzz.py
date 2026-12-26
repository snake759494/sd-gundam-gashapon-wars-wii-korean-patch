"""PZZ 묶음과 압축 (16비트 단위 LZ, 빅엔디언)"""
import struct,numba as nb,numpy as np
@nb.njit(cache=True)
def _dec(b,out):
    n=len(b)//2*2;i=0;o=0;cb=0;bit=-1
    while i<n:
        if bit<0:
            cb=(b[i]<<8)|b[i+1];bit=15;i+=2;continue
        f=(cb>>bit)&1;bit-=1
        if f:
            c=(np.int64(b[i])<<8)|b[i+1];off=(c&0x7ff)*2
            if off==0: return o,i+2
            k=(c>>11)*2
            if k==0:
                i+=2;k=((np.int64(b[i])<<8)|b[i+1])*2
            if off>o or o+k>len(out): return -1,i
            for j in range(k): out[o]=out[o-off];o+=1
        else:
            if o+2>len(out): return -2,i
            out[o]=b[i];out[o+1]=b[i+1];o+=2
        i+=2
    return -3,i
def dec(d):
    out=np.zeros(1<<24,np.uint8);n,e=_dec(np.frombuffer(d,np.uint8),out)
    if n<0: raise ValueError((n,e,len(d)))
    return out[:n].tobytes(),e
@nb.njit(cache=True)
def _enc(w,out):
    n=len(w);HS=1<<16;head=np.full(HS,-1,np.int64);prev=np.full(n+1,-1,np.int64)
    o=0;ci=0;cb=0;nb_=16;p=0;ctl=-1
    while True:
        if nb_==16:
            if ctl>=0: out[ctl]=cb
            ctl=o;o+=1;cb=0;nb_=0
        if p>=n:
            cb=(cb<<1)|1;nb_+=1;out[o]=0;o+=1
            cb<<=16-nb_;out[ctl]=cb;return o
        best=0;bo=0
        if p+1<n:
            h=(np.int64(w[p])*31+np.int64(w[p+1])*40503)&(HS-1);q=head[h];t=0
            while q>=0 and p-q<=2047 and t<256:
                k=0
                while p+k<n and k<65535 and w[q+k]==w[p+k]: k+=1
                if k>best: best=k;bo=p-q
                q=prev[q];t+=1
        if best>=2 :
            cb=(cb<<1)|1
            if best<32: out[o]=(best<<11)|bo;o+=1;L=best
            else: out[o]=bo;out[o+1]=best;o+=2;L=best
        else: cb=cb<<1;out[o]=w[p];o+=1;L=1
        nb_+=1
        for x in range(p,min(p+L,n-1)):
            h=(np.int64(w[x])*31+np.int64(w[x+1])*40503)&(HS-1);prev[x]=head[h];head[h]=x
        p+=L
def enc(d):
    if len(d)&1:d+=b'\0'
    w=np.frombuffer(d,'>u2').astype(np.int64);out=np.zeros(len(w)*2+64,np.int64);n=_enc(w,out)
    return out[:n].astype('>u2').tobytes()
def split(d):
    n=struct.unpack_from('>I',d)[0];o=0x800;r=[]
    for i in range(n):
        v=struct.unpack_from('>I',d,4+i*4)[0];s=(v&0x3fffffff)*0x800;r.append((bool(v&0x40000000),d[o:o+s],v));o+=s
    return r
def join(L):
    """L: [(압축여부,원자료)]"""
    h=struct.pack('>I',len(L));b=b''
    for c,x in L:
        if c:x=enc(x)
        x+=bytes(-len(x)%0x800);h+=struct.pack('>I',(0x40000000 if c else 0)|len(x)//0x800);b+=x
    return h+bytes(0x800-len(h))+b
