"""opening.bnr: 배너 로고 아래 작은 한글 자막 + 한국어 제목 칸 -> work/patch/files/opening.bnr"""
import sys,struct,hashlib,numpy as np; sys.path.insert(0,'tools/py'); import u8,gx,hintko; from packimg import enc
from sheet import sheet
hintko.ST['cap']=((255,255,255),(255,245,215),(20,20,40),2.0,None,0)
def lz10enc(d):
    o=bytearray(struct.pack('<I',len(d)<<8|0x10)); H={}; p=0; n=len(d)
    while p<n:
        fp=len(o); o.append(0); f=0
        for i in range(8):
            if p>=n: break
            L=0;D=0; k=d[p:p+3]
            for c in reversed(H.get(k,())[-24:] if k in H else ()):
                if p-c>4096: break
                m=3
                while m<18 and p+m<n and d[c+m]==d[p+m]: m+=1
                if m>L: L=m;D=p-c
                if L==18: break
            if L>=3: f|=0x80>>i; o+=struct.pack('>H',(L-3)<<12|(D-1)); e=L
            else: o.append(d[p]); e=1
            for q in range(p,p+e): H.setdefault(d[q:q+3],[]).append(q)
            p+=e
        o[fp]=f
    return bytes(o)
b=open('work/king/o/files/opening.bnr','rb').read(); r=open('work/bnr/banner.bin.u8','rb').read(); G=u8.files(r); K='arc/timg/WTitle_Victory01.tpl'; x=bytearray(G[K]); c,t=struct.unpack_from('>2I',x,4); a,p=struct.unpack_from('>2I',x,t); H,W,f,o=struct.unpack_from('>HHII',x,a); pal=b'';pf=0;po=0
if p: pc=struct.unpack_from('>H',x,p)[0]; pf,po=struct.unpack_from('>II',x,p+4); pal=bytes(x[po:po+2*pc])
im=gx.decode(bytes(x[o:]),W,H,f,*((pal,pf) if p else (None,0))); y=np.nonzero((im[...,3]>40).any(1))[0]; print(W,H,f,pf,y[0],y[-1]); im=hintko.text(im,(int(W*.13),H-19,int(W*.60),H-2),'드래곤 퀘스트  몬스터 배틀로드 빅토리','cap'); L,P=enc(im,f,pal,pf); x[o:o+len(L)]=L
if P: x[po:po+len(P)]=P
sheet([('b',gx.decode(bytes(x[o:]),W,H,f,*((bytes(x[po:po+len(pal)]),pf) if p else (None,0))))],'work/_b%d.png',W=900,maxh=900,mw=800)
n=u8.write(r,{K:bytes(x)}); z=b'LZ77'+lz10enc(n); z+=bytes(-len(z)%16); im5=b'IMD5'+struct.pack('>I',len(z))+bytes(8)+hashlib.md5(z).digest()+z
u=b[0x600:]; w=u8.write(u,{'meta/banner.bin':im5}); h=bytearray(b[:0x600]); struct.pack_into('>I',h,0x50,len(im5)-0x20); s='DQ몬스터 배틀로드 V'.encode('utf-16-be'); h[0x5c+9*84:0x5c+10*84]=s+bytes(84-len(s)); h[0x5f0:0x600]=bytes(16); h[0x5f0:0x600]=hashlib.md5(h).digest(); open('work/patch/files/opening.bnr','wb').write(bytes(h)+w); print(len(b),len(h)+len(w)); F=u8.files(w); print({k:len(v) for k,v in F.items()})
