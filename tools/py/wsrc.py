"""Wii 원본 읽기: F('경로') -> 바이트, L = {경로:(위치,크기)}, dol()"""
import sys,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wbuild,inject
S=wbuild.Src(inject.W+'/original.iso'); _b=S.read(0,0x440); DO,FO,FS=[struct.unpack('>I',_b[a:a+4])[0]<<2 for a in(0x420,0x424,0x428)]
_f=S.read(FO,FS); L={}
for _p,_i in inject.fst_entries(_f).items(): _o,_s=struct.unpack('>II',_f[_i*12+4:_i*12+12]); L[_p]=(_o<<2,_s)
def F(p): return S.read(*L[p])
def dol():
    class P: size=S.size; read=staticmethod(S.read)
    return S.read(DO,inject.dol_len(P,DO))
