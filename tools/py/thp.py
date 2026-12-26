"""THP 읽기/쓰기: 바꾼 프레임만 같은 크기 칸에 다시 넣는다"""
import struct,io
from PIL import Image
class THP:
    def __init__(s,p):
        s.d=bytearray(open(p,'rb').read());d=s.d;assert d[:4]==b'THP\0'
        s.ver,s.maxbuf,s.maxaud=struct.unpack_from('>III',d,4);s.fps=struct.unpack_from('>f',d,16)[0]
        s.n,s.first,s.size,s.comp,s.offt,s.movie,s.last=struct.unpack_from('>IIIIIII',d,20)
        nc=struct.unpack_from('>I',d,s.comp)[0];s.types=list(d[s.comp+4:s.comp+4+nc]);s.F=[];o=s.movie;z=s.first
        for i in range(s.n):
            nx,pv,v=struct.unpack_from('>III',d,o);h=12+4*(1 if 1 in s.types else 0);s.F.append((o,z,o+h,v));o+=z;z=nx
    def jpg(s,i):
        _,_,o,v=s.F[i];b=bytes(s.d[o:o+v]);k=b.index(b'\xff\xda');L=struct.unpack_from('>H',b,k+2)[0];h=b[:k+2+L];e=b[k+2+L:]
        j=e.rfind(b'\xff\xd9');e=e[:j] if j>=0 else e
        return h+e.replace(b'\xff',b'\xff\x00')+b'\xff\xd9'
    def get(s,i,mode='RGB'):
        im=Image.open(io.BytesIO(s.jpg(i)));s.q=im.quantization
        if mode=='YCbCr': im.draft('YCbCr',im.size)
        im.load();return im if im.mode==mode else im.convert(mode)
    def put(s,i,im,q=None):
        """원래 양자화표로 저장하고 칸보다 크면 표를 거칠게 한다. 반환: 배율"""
        o0,z,o,v=s.F[i];q=q or s.q;nxt=o0+z;room=z-(o-o0)
        if 1 in s.types: room-=struct.unpack_from('>I',s.d,o0+12)[0]
        for m in(1,1.1,1.2,1.35,1.5,1.7,2,2.5,3,4):
            b=io.BytesIO();qq={k:[min(255,max(1,int(round(x*m)))) for x in t] for k,t in q.items()};im.save(b,'JPEG',qtables=qq,subsampling='4:2:0');j=b.getvalue()
            k=j.index(b'\xff\xda');L=struct.unpack_from('>H',j,k+2)[0];h=j[:k+2+L];e=j[k+2+L:-2].replace(b'\xff\x00',b'\xff');j=h+e+b'\xff\xd9'
            if len(j)<=v: s.d[o:o+v]=j+bytes(v-len(j));return m
        raise ValueError(i)
if __name__=='__main__':
    import sys
    for m in 'LN':
        t=THP('work/ext/files/A/T/'+m);print(m,hex(t.ver),t.n,t.fps,t.maxbuf,t.types,[f[3] for f in t.F[:6]],t.F[-1][0]+t.F[-1][1],len(t.d))
        b=t.jpg(300);im=t.get(300);print(im.size,b[:4].hex(),[hex(b[k+1]) for k in range(len(b[:700])) if b[k]==255 and b[k+1] in(0xc0,0xc4,0xdb,0xda,0xe0,0xdd)],{k:v[:6] for k,v in t.q.items()})
        k=b.index(b'\xff\xc0');print(b[k:k+19].hex());v=t.F[300][3];y=t.get(300,'YCbCr');print('scale',t.put(300,y),v);r=t.get(300)
        import numpy as np;print('diff',np.abs(np.asarray(r,int)-np.asarray(im,int)).mean())
