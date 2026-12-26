"""GameCube ISO 읽기: 풀지 않고 ISO에서 바로 읽는다"""
import struct,os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Disc:
    def __init__(s,p=None):
        s.f=open(p or ROOT+'/work/orig.iso','rb');h=s.f.read(0x440);s.dolo,s.fo,s.fs=struct.unpack_from('>III',h,0x420);s.f.seek(s.fo);t=s.f.read(s.fs);n=struct.unpack_from('>I',t,8)[0];st=n*12;s.L={}
        def nm(i): o=struct.unpack_from('>I',t,i*12)[0]&0xffffff;return t[st+o:t.index(b'\0',st+o)].decode('cp932')
        def walk(i,e,p):
            while i<e:
                a,b=struct.unpack_from('>II',t,i*12+4)
                if t[i*12]: walk(i+1,b,p+nm(i)+'/');i=b
                else: s.L[p+nm(i)]=(a,b);i+=1
        walk(1,n,'')
    def rd(s,p): o,z=s.L[p];s.f.seek(o);return s.f.read(z)
    def dol(s):
        s.f.seek(s.dolo);h=s.f.read(0x100);z=max(struct.unpack_from('>I',h,i*4)[0]+struct.unpack_from('>I',h,0x90+i*4)[0] for i in range(18));s.f.seek(s.dolo);return s.f.read(z)
def vsc(d): return bytes(255-c for c in d)[::-1]
