"""SPB 미션 스크립트: parse(d)->[(위치,op,끝)], 문자열 위치/재배치"""
import struct
SIZE={7:12,0xb:8,0xc:12,0xa:4,0xf:12,5:8,9:16,0xd:16}
def parse(d,p=0x10,size=SIZE):
    o=[]
    while p<len(d):
        op=struct.unpack_from('<H',d,p)[0]
        if op==8: n=struct.unpack_from('<H',d,p+4)[0]; q=(p+6+n+3)&~3
        elif op in size: q=p+size[op]
        else: return o,p
        o.append((p,op,q)); p=q
    return o,p
