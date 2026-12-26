import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import iso
I=iso.ISO('work/orig.iso');print(len(I.entries),hex(I.fo),I.fs)
for p in I.entries:
    o,s=I.info(p);q='work/ext/files/'+p;os.makedirs(os.path.dirname(q),exist_ok=True)
    I.f.seek(o);open(q,'wb').write(I.f.read(s))
os.makedirs('work/ext/sys',exist_ok=True)
I.f.seek(0x420);d=struct.unpack('>I',I.f.read(4))[0];I.f.seek(d);h=I.f.read(0x100)
sz=max(struct.unpack_from('>I',h,i*4)[0]+struct.unpack_from('>I',h,0x90+i*4)[0] for i in range(18))
I.f.seek(d);open('work/ext/sys/main.dol','wb').write(I.f.read(sz));print('dol',hex(d),hex(sz))
g=I.gaps();print('gaps',[(hex(a),b-a) for a,b in g if b-a>4096][:20])
I.f.close()
