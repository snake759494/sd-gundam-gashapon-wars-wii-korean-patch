import struct
def parse(d):
    """[(경로, 노드번호, 시작, 크기)]"""
    assert d[:4]==b'\x55\xaa\x38\x2d';r=struct.unpack_from('>I',d,4)[0];n=struct.unpack_from('>I',d,r+8)[0];s=r+n*12;R=[];st=[(n,'')]
    for i in range(1,n):
        while i>=st[-1][0]: st.pop()
        w,a,b=struct.unpack_from('>III',d,r+i*12);o=s+(w&0xffffff);nm=d[o:d.index(b'\0',o)].decode('cp932')
        if w>>24: st.append((b,st[-1][1]+nm+'/'))
        else: R.append((st[-1][1]+nm,i,a,b))
    return R
def repack(d,new):
    """new={경로:바이트}. 크기가 바뀌면 뒤쪽을 다시 배치 (32바이트 정렬)"""
    R=parse(d);r=struct.unpack_from('>I',d,4)[0];ho=struct.unpack_from('>I',d,12)[0];o=bytearray(d[:ho]);p=ho
    for nm,i,a,b in sorted(R,key=lambda x:x[2]):
        x=new.get(nm,d[a:a+b]);p=(len(o)+31)//32*32;o+=bytes(p-len(o));o+=x;struct.pack_into('>II',o,r+i*12+4,p,len(x))
    o+=bytes(-len(o)%32);return bytes(o)
