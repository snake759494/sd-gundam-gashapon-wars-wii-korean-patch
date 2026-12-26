"""DOL 문자열과 그 포인터 목록"""
import struct,re,json,numpy as np
D=open('work/ext/sys/main.dol','rb').read()
H=struct.unpack_from('>54I',D,0)
SEC=[(H[i],H[18+i],H[36+i]) for i in range(18) if H[36+i]]
def addr(o):
    for f,a,s in SEC:
        if f<=o<f+s:return a+o-f
def off(a):
    for f,b,s in SEC:
        if b<=a<b+s:return f+a-b
if __name__=='__main__':
    for s in SEC:print([hex(x) for x in s])
    print('bss',hex(H[54-0]) if len(H)>54 else [hex(x) for x in struct.unpack_from('>3I',D,0xd8)])
    W=np.frombuffer(D[:len(D)//4*4],'>u4');from collections import defaultdict
    L=[l.rstrip('\n').split('\t') for l in open('work/dolstr.txt')];S={addr(int(a,16)):eval(b) for a,b in L}
    m=defaultdict(list)
    for i in np.nonzero((W>=0x802be360-0x3000)&(W<0x805b0000))[0]:
        if int(W[i]) in S:m[int(W[i])].append(int(i)*4)
    no=[(hex(a),t) for a,t in S.items() if a not in m]
    print(len(S),len(m),len(no));print(no[:400])
    json.dump({str(k):v for k,v in m.items()},open('work/ptr.json','w'))
