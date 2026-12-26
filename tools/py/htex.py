"""@Texture 컨테이너 (HLH 해제본, DOL 뱅크)"""
import struct,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import gxtex
def info(d,o=0):
    assert d[o:o+8]==b'@Texture';f=struct.unpack_from('>I',d,o+8)[0];w,h,n=struct.unpack_from('>III',d,o+0x10);sz=struct.unpack_from('>I',d,o+0x34)[0]
    return dict(fmt=f,w=w,h=h,n=n,size=sz,raw=struct.unpack_from('>16I',d,o))
def bank(d):
    n=struct.unpack_from('<I',d,0)[0]//4;return struct.unpack_from('<%dI'%n,d,0)
def img(d,o=0):
    e=info(d,o);p=o+0x40;pal=None
    if e['fmt'] in(8,9):
        N=(e['raw'][6]+15)//16*16;pal=gxtex.palette(d[p:],2,N);p+=N*2
        if N<256: pal=np.vstack([pal,np.zeros((256-N,4),int)])
    return gxtex.decode(d[p:],e['fmt'],e['w'],e['h'],pal)
