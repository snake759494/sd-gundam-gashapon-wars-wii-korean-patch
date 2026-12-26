"""bl/b 호출자 찾기: python callers.py 주소hex ..."""
import sys;sys.path.insert(0,'tools/py');import dolx,numpy as np
D=dolx.DOL();C=[]
for o,b,z,t in D.sec:
    if t:
        w=np.frombuffer(bytes(D.d[o:o+z]),'>u4').astype(np.int64)
        i=np.nonzero(w>>26==18)[0]
        for k in i:
            x=int(w[k]);d=x&0x3fffffc; d-=0x4000000 if d&0x2000000 else 0
            C.append((b+4*int(k)+d if not x&2 else d,b+4*int(k),x&1))
def func(a):
    # 앞쪽 stwu r1 찾기
    while True:
        if D.u(a)>>16==0x9421 : return a
        a-=4
if __name__=='__main__':
    for q in sys.argv[1:]:
        q=int(q,16);r=[(p,l) for t,p,l in C if t==q];print('%x:'%q,len(r),' '.join('%x(in %x)%s'%(p,func(p),'' if l else 'b') for p,l in r[:40]))
