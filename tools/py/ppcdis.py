import sys,struct,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import capstone
d=open('work/ext/sys/main.dol','rb').read()
md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN);md.skipdata=True
a=int(sys.argv[1],16);b=int(sys.argv[2],16)
print('\n'.join('%x %08x %s %s'%(i.address,int.from_bytes(i.bytes,'big'),i.mnemonic,i.op_str) for i in md.disasm(d[a-0x80003000:b-0x80003000],a)))
