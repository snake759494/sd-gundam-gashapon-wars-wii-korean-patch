"""모든 텍스처를 추출·중복 제거해 work/tex 에 저장"""
import sys,os,hashlib,json;sys.path.insert(0,'tools/py');import afs,hsd,gxtex,tpl,numpy as np,numba as nb
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
@nb.njit(cache=True)
def cmpr(d,W,H):
    o=np.zeros((H,W,4),np.uint8);k=0;c=np.zeros((4,4),np.int64)
    for by in range(0,H,8):
        for bx in range(0,W,8):
            for s in range(4):
                sy=(s>>1)*4;sx=(s&1)*4
                a=(np.int64(d[k])<<8)|d[k+1];b=(np.int64(d[k+2])<<8)|d[k+3]
                for q,v in((0,a),(1,b)):
                    r=(v>>11)&31;g=(v>>5)&63;l=v&31
                    c[q,0]=(r<<3)|(r>>2);c[q,1]=(g<<2)|(g>>4);c[q,2]=(l<<3)|(l>>2);c[q,3]=255
                for x in range(3):
                    if a>b:c[2,x]=(2*c[0,x]+c[1,x])//3;c[3,x]=(c[0,x]+2*c[1,x])//3
                    else:c[2,x]=(c[0,x]+c[1,x])//2;c[3,x]=0
                c[2,3]=255;c[3,3]=255 if a>b else 0
                for y in range(4):
                    v=d[k+4+y]
                    for x in range(4):
                        i=(v>>(6-2*x))&3
                        for z in range(4):o[by+sy+y,bx+sx+x,z]=c[i,z]
                k+=8
    return o
def dec(d,e):
    if e['fmt']==14:
        W=(e['w']+7)//8*8;H=(e['h']+7)//8*8
        return cmpr(np.frombuffer(d,np.uint8,W*H//2,e['off']),W,H)[:e['h'],:e['w']]
    return hsd.img(d,e)
def key(d,e):
    n=gxtex.size(e['fmt'],e['w'],e['h']);h=hashlib.md5(d[e['off']:e['off']+n]+b'%d,%d,%d'%(e['fmt'],e['w'],e['h']))
    if e['pal'] is not None:h.update(d[e['pal']:e['pal']+e['pn']*2])
    return h.hexdigest()[:12]
def lst(name,d):
    if name.endswith('.tpl'):
        T=tpl.parse(d)
        for e in T:e.setdefault('pn',0);e.setdefault('pf',0)
        return T
    return hsd.texs(d)
if __name__=='__main__':
    A=afs.AFS('work/ext/files/afs_data.afs');os.makedirs('work/tex',exist_ok=True);R={};bad=0;emp=[]
    for i,n in enumerate(A.names):
        if not n.endswith(('.pmf','.pzz','.tpl','.dat','.ptx')):continue
        d=A.get(i);T=lst(n,d)
        if not T:emp.append(n.split('/')[-1])
        for j,e in enumerate(T):
            k=key(d,e)
            if k not in R:
                R[k]=dict(w=e['w'],h=e['h'],fmt=e['fmt'],pf=e['pf'],pn=e['pn'],mip=e['mip'],use=[])
                try:Image.fromarray(dec(d,e)).save('work/tex/%s.png'%k,compress_level=1)
                except Exception as x:bad+=1;print(n,e,repr(x))
            R[k]['use'].append([n.split('/')[-1],j,e['off'],e['pal']])
    json.dump(R,open('work/tex.json','w'));print(len(R),sum(len(r['use']) for r in R.values()),bad,len(emp),emp[:40])
