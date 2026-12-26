import struct,numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import gxtex
def parse(d):
    n,t=struct.unpack_from('>II',d,4);r=[]
    for i in range(n):
        h,p=struct.unpack_from('>II',d,t+i*8);H,W,f,o=struct.unpack_from('>HHII',d,h);e=dict(w=W,h=H,fmt=f,off=o,pal=None,mip=d[h+0x22])
        if p: pn,_,pf,po=struct.unpack_from('>HHII',d,p);e.update(pn=pn,pf=pf,pal=po)
        r.append(e)
    return r
def img(d,e):
    pal=gxtex.palette(d[e['pal']:],e['pf'],e['pn']) if e['pal'] else None
    if pal is not None and len(pal)<256: pal=np.vstack([pal,np.zeros((256-len(pal),4),int)])
    return gxtex.decode(d[e['off']:],e['fmt'],e['w'],e['h'],pal)
