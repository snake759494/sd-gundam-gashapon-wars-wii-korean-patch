"""AFS 읽기"""
import struct
class AFS:
    def __init__(s,p):
        s.f=open(p,'rb');h=s.f.read(8);n=struct.unpack('<I',h[4:])[0];t=s.f.read(n*8+8)
        s.e=[struct.unpack_from('<II',t,i*8) for i in range(n)];s.dir=struct.unpack_from('<II',t,n*8);s.names=None
        s.f.seek(s.e[0][0]-8);a,b=struct.unpack('<II',s.f.read(8)); 
        if s.dir==(0,0): s.dir=(a,b)
        if s.dir[1]>=n*0x30:
            s.f.seek(s.dir[0]);d=s.f.read(s.dir[1]);s.names=[d[i*48:i*48+32].split(b'\0')[0].decode('latin1') for i in range(n)]
    def get(s,i): s.f.seek(s.e[i][0]);return s.f.read(s.e[i][1])
