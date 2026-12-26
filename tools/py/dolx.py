import struct,os,sys,capstone
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class DOL:
    def __init__(s,p=None):
        d=s.d=bytearray(open(p or ROOT+'/work/main.dol','rb').read());v=struct.unpack_from('>18I',d,0);a=struct.unpack_from('>18I',d,0x48);z=struct.unpack_from('>18I',d,0x90)
        s.sec=[(x,y,w,i<7) for i,(x,y,w) in enumerate(zip(v,a,z)) if w]
    def off(s,a):
        for o,b,z,t in s.sec:
            if b<=a<b+z: return o+a-b
    def u(s,a): return struct.unpack_from('>I',s.d,s.off(a))[0]
    def words(s,a,n): o=s.off(a);return struct.unpack_from('>%dI'%n,s.d,o)
    def dis(s,a,b):
        md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN);md.skipdata=True;o=s.off(a);return list(md.disasm(bytes(s.d[o:o+b-a]),a))
    def str(s,a):
        o=s.off(a)
        if o is None: return None
        e=s.d.find(b'\0',o);return bytes(s.d[o:e]).decode('cp932','replace')
if __name__=='__main__':
    D=DOL();a=int(sys.argv[1],16);b=int(sys.argv[2],16)
    r13,r2=0x80356ba0,0
    for i in D.dis(a,b): print('%x %s %s'%(i.address,i.mnemonic,i.op_str))
