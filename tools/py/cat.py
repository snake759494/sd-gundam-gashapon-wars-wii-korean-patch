"""디스크 전체 텍스처 목록: walk(파일이름, 바이트) → (경로목록, 종류, 정보, 이미지). 결과 work/tex.pkl {해시:(w,h,fmt,PNG바이트,[자리…])}"""
import os,sys,pickle,struct,hashlib,io,time; sys.path.insert(0,'tools/py')
import u8,hlh,hsd,tpl,htex,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def hb(d):
    """LE 위치표 + HLH 묶음 (Info/tex/chrNN.arc)"""
    if len(d)<64: return None
    n=struct.unpack_from('<I',d)[0]
    if n%4 or not 8<=n<=4096 or n>len(d): return None
    o=[x for x in struct.unpack_from('<%dI'%(n//4),d) if x]
    if o!=sorted(o) or o[-1]>len(d) or len(o)<2: return None
    L=[(a,b) for a,b in zip(o,o[1:]+([len(d)] if o[-1]<len(d) else [])) if b>a]
    return L if all(ek(d[a:a+16]) for a,b in L) else None
def ek(h):
    """묶음 속 한 칸의 종류: 확장자"""
    v=struct.unpack_from('>I',h)[0]
    if h[:4]==b'\x00\x20\xaf\x30': return '.tpl'
    if h[:8]==b'@Texture': return None
    if v in(0,0x0d0a0000): return '.nul'
    return '.HLH' if v<4<<20 else None
def walk(p,d):
    if d[:4]==b'\x55\xaa\x38\x2d':
        for nm,i,a,b in u8.parse(d): yield from walk(p+'|'+nm,d[a:a+b])
    elif p.upper().endswith('.HLH'):
        try: x=hlh.dec(d)
        except Exception as e: yield p,'ERR',str(e),None; return
        yield from walk(p+'|hlh',x)
    elif p.endswith('.arc') and not p.startswith('Unit') and hb(d):
        L=hb(d)
        for i,(a,b) in enumerate(L):
            k=ek(d[a:a+16])
            if k!='.nul': yield from walk(p+'|#%d%s'%(i,k),d[a:b])
    elif d[:8]==b'@Texture': yield p,'tex',0,htex.img(d)
    elif d[:4]==b'\x00\x20\xaf\x30':
        for e in tpl.parse(d): yield p,'tpl',e,tpl.img(d,e)
    else:
        n=0
        if len(d)>64 and struct.unpack_from('>I',d)[0] in(len(d),) or p.endswith('.dat'):
            for e in hsd.texs(d): n+=1; yield p,'hsd',e,hsd.img(d,e)
        if not n:
            o=d.find(b'@Texture'); 
            while o>=0 and o%4==0:
                try: yield p,'texo',o,htex.img(d,o)
                except Exception: pass
                o=d.find(b'@Texture',o+8)
def job(a):
    R=[]
    for p,d in a:
        try:
            for q,k,i,im in walk(p,d):
                if im is None: R.append((q,k,i,None,0,0,None)); continue
                h=hashlib.md5(im.tobytes()+bytes(str(im.shape),'ascii')).digest(); b=io.BytesIO(); Image.fromarray(im).save(b,'PNG',compress_level=1); R.append((q,k,i,h,im.shape[1],im.shape[0],b.getvalue()))
        except Exception as e: R.append((p,'ERR',repr(e),None,0,0,None))
    return R
if __name__=='__main__':
    F=pickle.load(open('work/files.pkl','rb')); L=[(k,v) for k,v in F.items() if k.rsplit('.',1)[-1] in('arc','dat','tpl','bnr') and any(k.startswith(x) for x in sys.argv[2:])]
    del F; L.sort(key=lambda x:-len(x[1])); t=time.time(); N=int(os.environ.get('NP','3')); B=[L[i::48] for i in range(48)]; T={};E=[]
    with ProcessPoolExecutor(N) as ex:
        for R in ex.map(job,[b for b in B if b]):
            for q,k,i,h,w,hh,b in R:
                if h is None: E.append((q,k,i)); continue
                T.setdefault(h,(w,hh,b,[]))[3].append((q,k,i))
    pickle.dump(T,open('work/tex_%s.pkl'%sys.argv[1],'wb')); print(len(L),'파일',len(T),'고유',sum(len(v[3]) for v in T.values()),'장 오류',len(E),E[:5],round(time.time()-t),'초')
