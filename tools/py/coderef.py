"""코드(lis/addi, r2/r13 상대)에서 참조하는 문자열 찾기"""
import sys,re,json;sys.path.insert(0,'tools/py')
from dolptr import *
def sx(v):return v-65536 if v&0x8000 else v
import struct
r2=r13=None;R={}
for base,n in((0x100,0x24e0),(0x25e0,0x2b8d40)):
    reg={}
    for o in range(base,base+n,4):
        i=struct.unpack_from('>I',D,o)[0];op=i>>26;d=(i>>21)&31;a=(i>>16)&31;im=i&0xffff
        if op==15 and a==0:reg[d]=(im<<16)&0xffffffff;continue
        if op==14 and a in reg:
            v=(reg[a]+sx(im))&0xffffffff;R.setdefault(v,[]).append((o,a,d));
            if a==d:reg[d]=v
            else:reg[d]=v
            continue
        if op==24 and d in reg:
            v=reg[d]|im;R.setdefault(v,[]).append((o,d,a));reg[a]=v
            if a in(2,13):print('r',a,hex(v))
            continue
        if op==14 and a in(2,13):R.setdefault((a,sx(im)),[]).append((o,a,d))
        if i==0x4e800020:reg={}
json.dump({str(k):v for k,v in R.items()},open('work/coderef.json','w'))
if __name__=='__main__':
    print(len(R))
