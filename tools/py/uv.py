"""HSD 메시의 UV 분석. polys(파일) -> [dict(dat,jobj,dobj,tex,prims=[[(pos,uv,uvloc,posloc)...]])]"""
import struct,sys;sys.path.insert(0,'tools/py');import hsd,numpy as np
U=lambda d,o:struct.unpack_from('>I',d,o)[0]
SZ={0:1,1:1,2:2,3:2,4:4};FM={0:'>B',1:'>b',2:'>H',3:'>h',4:'>f'};CS={0:2,1:2,2:4,3:2,4:3,5:4}
def scan(d,texl):
    out=[]
    for b,fs,ds,nr,_ in hsd.dats(d):
        B=b+0x20;rel=np.frombuffer(d,'>u4',nr,B+ds).tolist();S=set(rel);rev={}
        for p in rel:
            if p+4<=ds:rev.setdefault(U(d,B+p),[]).append(p)
        T={}
        for k,e in enumerate(texl):
            if e.get('dat')==b:
                for p in rev.get(e['desc']-B,[]):T[p-0x4C]=k
        for t,k in T.items():
            sx,sy,sz,tx,ty,tz=struct.unpack_from('>6f',d,B+t+0x1C) if t>=0 else (1,1,1,0,0,0)
            ms={p-8 for p in rev.get(t,[]) if p>=8}
            for m in ms:
                for q in rev.get(m,[]):
                    D=q-8
                    if D<0 or D+12 not in S:continue
                    J=[x-0x10 for x in rev.get(D,[])];po=U(d,B+D+12);prims=[]
                    seen=set()
                    while po not in seen:
                        seen.add(po)
                        if po+8 not in S or po+0x10 not in S:break
                        prims+=pobj(d,B,po,texl[k],(sx,sy,tx,ty));
                        if po+4 in S:po=U(d,B+po+4)
                        else:break
                    out.append(dict(dat=b,B=B,dobj=D,jobj=J,tex=k,tobj=t,tr=(sx,sy,tx,ty),prims=prims,rev=rev,S=S))
    return out
def pobj(d,B,po,e,tr):
    al=B+U(d,B+po+8);fl,nd=struct.unpack_from('>HH',d,B+po+0xC);dl=B+U(d,B+po+0x10);A=[]
    while len(A)<16:
        a,t,c,ct,fr,_,st,pt=struct.unpack_from('>4IBBHI',d,al);al+=0x18
        if a==0xff:break
        A.append((a,t,c,ct,fr,st,pt))
    o=dl;end=dl+nd*32;R=[]
    while o<end:
        op=d[o];
        if op<0x80:break
        n=struct.unpack_from('>H',d,o+1)[0];o+=3;V=[]
        for _ in range(n):
            pos=uv=pl=ul=None
            for a,t,c,ct,fr,st,pt in A:
                if t==0:continue
                if t==1:
                    if a<=8:o+=1;continue
                    if a in(11,12):s=CS[ct]
                    elif a==9:s=SZ[ct]*(3 if c else 2)
                    elif a==10:s=SZ[ct]*(9 if c else 3)
                    else:s=SZ[ct]*(2 if c else 1)
                    loc=o;o+=s
                else:
                    i=d[o] if t==2 else struct.unpack_from('>H',d,o)[0];o+=t-1;loc=B+pt+i*st
                if a==9:
                    pos=tuple(struct.unpack_from(FM[ct],d,loc+q*SZ[ct])[0]/(1<<fr if ct<4 else 1) for q in range(3 if c else 2));pl=(loc,ct,fr)
                if a==13:
                    uv=tuple(struct.unpack_from(FM[ct],d,loc+q*SZ[ct])[0]/(1<<fr if ct<4 else 1) for q in range(2));ul=(loc,ct,fr)
            V.append((pos,uv,pl,ul))
        R.append((op&0xF8,V))
    return R
def quads(r,w,h):
    """[(x0,y0,x1,y1,px0,py0,px1,py1,verts)] 텍셀 좌표"""
    q=[]
    for op,V in r['prims']:
        if any(v[1] is None for v in V):continue
        n={0x80:4,0x90:3}.get(op)
        G=[V[i:i+n] for i in range(0,len(V),n)] if n else [V]
        for g in G:
            u=[v[1][0]*w for v in g];t=[v[1][1]*h for v in g];x=[v[0][0] for v in g];y=[v[0][1] for v in g]
            q.append((min(u),min(t),max(u),max(t),min(x),min(y),max(x),max(y),g))
    return q
if __name__=='__main__':
    import texall;from afs import AFS
    A=AFS('work/ext/files/afs_data.afs');n=sys.argv[1];i=next(k for k,x in enumerate(A.names) if x.split('/')[-1]==n);d=A.get(i);L=texall.lst(n,d)
    for r in scan(d,L):
        e=L[r['tex']];Q=quads(r,e['w'],e['h'])
        if len(sys.argv)>2 and r['tex']!=int(sys.argv[2]):continue
        print(f"dat{r['dat']:x} D{r['dobj']:x} J{[hex(j) for j in r['jobj']]} tex{r['tex']} tr{[round(x,3) for x in r['tr']]} n{len(Q)} op{sorted(set(hex(p[0]) for p in r['prims']))}")
        for q in Q[:40]:print('   uv',*[round(v,1) for v in q[:4]],' pos',*[round(v,2) for v in q[4:8]])
