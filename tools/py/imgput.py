"""한글로 다시 그린 그림(imgko)을 게임 파일에 되넣기: run(F, out). 원본 팔레트를 그대로 쓰고 제자리에서 바꾼다"""
import sys,os,struct,pickle,time,hashlib; sys.path.insert(0,'tools/py')
import numpy as np,gxtex,u8,hlh,hsd,tpl,htex,imgko
from concurrent.futures import ProcessPoolExecutor
def quant(P):
    """P=[(팔레트 nx4, 그림 HxWx4)…] 같은 색인을 여러 팔레트가 함께 쓰면 오차 합이 최소인 색인"""
    n=min(len(p) for p,_ in P); H,W=P[0][1].shape[:2]; X=[];Q=[]
    pm=lambda a:np.concatenate([a[...,:3]*(a[...,3:]/255.),a[...,3:]*1.2],-1)
    for p,im in P: X.append(pm(im.reshape(-1,4).astype(np.float32))); Q.append(pm(p[:n].astype(np.float32)))
    X=np.concatenate(X,1);Q=np.concatenate(Q,1); u,inv=np.unique(X.round().astype(np.int16),axis=0,return_inverse=True)
    r=np.empty(len(u),np.int32)
    for i in range(0,len(u),4096): r[i:i+4096]=((u[i:i+4096,None].astype(np.float32)-Q[None])**2).sum(-1).argmin(1)
    return r[inv.reshape(-1)].reshape(H,W)
def enc(fmt,L):
    """L=[(팔레트 또는 None, 새 그림)]"""
    im=L[0][1].astype(np.int32); bw,bh=gxtex.BLK[fmt]
    if fmt==14: return gxtex.encode_cmpr(im.astype(np.uint8))
    if fmt==5: return gxtex.encode_rgb5a3(im)
    if fmt in(8,9): v=gxtex.tile(quant(L),bw,bh)
    else:
        t=gxtex.tile(im,bw,bh).astype(np.int32); g=(t[:,:3].sum(1)+1)//3; a=t[:,3]
        if fmt==0: v=(g+8)//17
        elif fmt==1: v=g
        elif fmt==2: v=((a+8)//17<<4)|((g+8)//17)
        elif fmt==3: return np.stack([a,g],1).astype(np.uint8).tobytes()
        elif fmt==6:
            t=t.reshape(-1,16,4); return np.concatenate([t[:,:,[3,0]].reshape(-1,32),t[:,:,[1,2]].reshape(-1,32)],1).astype(np.uint8).tobytes()
        else: raise SystemExit('fmt %d'%fmt)
    if fmt in(0,8): v=(v[0::2]<<4)|v[1::2]
    return v.astype(np.uint8).tobytes()
def cmpr(d,p,im,mip):
    """바뀐 4x4 칸만 새로 누르고, 밉맵 단계도 같은 방식으로"""
    h,w=im.shape[:2]; im=im.astype(np.float32)
    while True:
        n=gxtex.size(14,w,h); old=gxtex.decode(bytes(d[p:p+n]),14,w,h); new=np.clip(im.round(),0,255).astype(np.uint8)
        df=np.abs(old.astype(int)[...,:3]-new[...,:3]).max(2)>10
        k=0
        for by in range(0,(h+7)//8*8,8):
            for bx in range(0,(w+7)//8*8,8):
                for sy,sx in ((0,0),(0,4),(4,0),(4,4)):
                    y,x=by+sy,bx+sx
                    if y<h and x<w and df[y:y+4,x:x+4].any():
                        b=np.zeros((4,4,4),np.uint8); c=new[y:y+4,x:x+4]; b[:c.shape[0],:c.shape[1]]=c; d[p+k:p+k+8]=gxtex._enc_block(b.reshape(16,4))
                    k+=8
        if not mip or w<=16: return
        p+=n; im=im.reshape(h//2,2,w//2,2,4).mean((1,3)); w//=2; h//=2
def leaf(d,J):
    d=bytearray(d); G={}
    for k,i,im in J:
        if k=='hsd' and i['fmt']==14 and i['mip']: cmpr(d,i['off'],im,1); continue
        if k in('tex','texo'):
            e=htex.info(d,i);p=i+0x40;pal=None;f=e['fmt']
            if f in(8,9): n=e['raw'][6]; pal=gxtex.palette(bytes(d[p:p+n*2]),2,n); p+=(n+15)//16*32
            w,h=e['w'],e['h']
        else:
            f,p,w,h=i['fmt'],i['off'],i['w'],i['h']; pal=gxtex.palette(bytes(d[i['pal']:i['pal']+i['pn']*2]),i['pf'],i['pn']) if i['pal'] is not None and f in(8,9,10) else None
        assert im.shape[:2]==(h,w),(k,i,im.shape); G.setdefault((p,f),[]).append((pal,im))
    for (p,f),L in G.items():
        b=enc(f,L); assert len(b)==gxtex.size(f,L[0][1].shape[1],L[0][1].shape[0]); d[p:p+len(b)]=b
    return bytes(d)
def build(p,d,J):
    """J={전체 경로:[(종류,정보,새 그림)]} 가운데 p 아래 것만 적용"""
    if p in J: return leaf(d,J[p])
    if d[:4]==b'\x55\xaa\x38\x2d':
        N={}
        for nm,i,a,b in u8.parse(d):
            q=p+'|'+nm
            if any(x==q or x.startswith(q+'|') for x in J): N[nm]=build(q,d[a:a+b],J)
        return u8.repack(d,N)
    if p.upper().endswith('.HLH'): return hlh.enc(build(p+'|hlh',hlh.dec(d),J))
    n=struct.unpack_from('<I',d)[0]//4; O=list(struct.unpack_from('<%dI'%n,d)); nz=[x for x in O if x]; o=bytearray(d[:n*4]); o+=d[len(o):nz[0]]; mp={}
    import cat
    for i,(a,b) in enumerate(cat.hb(d)):
        x=d[a:b]; q=p+'|#%d%s'%(i,cat.ek(x[:16]))
        if any(y==q or y.startswith(q+'|') for y in J): x=build(q,x,J); x+=bytes(-len(x)%32)
        mp[a]=len(o); o+=x
    if len(d) in nz: mp[len(d)]=len(o)
    struct.pack_into('<%dI'%n,o,0,*[mp[x] if x else 0 for x in O]); return bytes(o)
def job(a): return a[0],build(*a)
def key(): return hashlib.md5(b''.join(open(x,'rb').read() for x in ('tr/img.txt','tools/py/imgko.py','tools/py/imgput.py','tools/py/kimg.py','work/tex_info.pkl','work/tex_hmr.pkl','work/tex_nest.pkl'))).hexdigest()
def run(F,out):
    t=time.time(); C='work/img_cache.pkl'
    if os.path.exists(C):
        c=pickle.load(open(C,'rb'))
        if c[0]==key(): [out(f,d) for f,d in c[1].items()]; print('그림(저장본) 파일',len(c[1])); return
    R={}; K=imgko.build(); T=imgko.tex(); T={k.hex()[:5]:v for k,v in T.items()} if isinstance(next(iter(T)),bytes) else T; J={}
    for h,im in K.items():
        for p,k,i in T[h][3]: J.setdefault(p.split('|')[0],{}).setdefault(p,[]).append((k,i,im))
    L=sorted(((f,F[f],j) for f,j in J.items()),key=lambda x:-len(x[1]))
    with ProcessPoolExecutor(int(os.environ.get('NP','6'))) as ex:
        for f,d in ex.map(job,L): out(f,d); R[f]=d
    pickle.dump((key(),R),open(C+'.t','wb')); os.replace(C+'.t',C)
    print('그림',len(K),'파일',len(L),round(time.time()-t),'초')
if __name__=='__main__':
    def out(p,d): p='work/patch/files/'+p; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
    run(pickle.load(open('work/files.pkl','rb')),out)
