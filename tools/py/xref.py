"""lis/addi(ori,lwz..) 로 만들어지는 주소 참조 찾기. python xref.py 주소hex [...]  (범위 a-b 가능)"""
import sys,os,struct;sys.path.insert(0,'tools/py');import dolx
import numpy as np
def scan(D):
    R=[]
    for o,b,z,t in D.sec:
        if not t: continue
        w=np.frombuffer(bytes(D.d[o:o+z]),'>u4').tolist();hi={}
        for i,x in enumerate(w):
            op=x>>26;rd=(x>>21)&31;ra=(x>>16)&31;im=x&0xffff;s=im-65536 if im&0x8000 else im
            if op==15 and ra==0: hi[rd]=(im<<16,i)
            elif op in(14,24,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55) and op!=24:
                if ra in hi and i-hi[ra][1]<40:
                    R.append(((hi[ra][0]+s)&0xffffffff,b+4*i,op))
                if op==14 and rd in hi: hi.pop(rd,0)
            elif op==18 and x&1: 
                for r in list(range(3,13)): hi.pop(r,0)
    return R
if __name__=='__main__':
    D=dolx.DOL();R=scan(D)
    for q in sys.argv[1:]:
        a,_,b=q.partition('-');a=int(a,16);b=int(b,16) if b else a
        for t,p,op in R:
            if a<=t<=b: print('%x <- %x op%d'%(t,p,op))
