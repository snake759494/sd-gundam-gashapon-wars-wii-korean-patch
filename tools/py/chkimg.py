"""되넣은 그림 검증: 원본·한글판 파일을 모두 풀어 장수·크기·바뀐 그림을 비교. 결과 시트 work/v/c_*"""
import sys,os,pickle,glob,io; sys.path.insert(0,'tools/py')
import cat,numpy as np
from concurrent.futures import ProcessPoolExecutor
def job(a):
    p,x,y=a; A=[(q,k,str(i) if k!='hsd' else i['off'],m) for q,k,i,m in cat.walk(p,x)]; B=[(q,k,str(i) if k!='hsd' else i['off'],m) for q,k,i,m in cat.walk(p,y)]
    bad=[] if [z[:3] for z in A]==[z[:3] for z in B] else [(p,'구조',len(A),len(B))]
    return bad,[(q,str(i),n.astype(np.uint8)) for (q,k,i,m),(_,_,_,n) in zip(A,B) if m is not None and n is not None and (m.shape!=n.shape or (m!=n).any())]
if __name__=='__main__':
    import imgko,sheet; from PIL import Image
    C=pickle.load(open('work/img_cache.pkl','rb'))[1]; F=pickle.load(open('work/files.pkl','rb')); T=imgko.tex(); exp=set()
    K={x[0] for x in imgko.spec()}|{h for x in imgko.spec() for h,_ in x[1]}
    for h in K: exp|={(p,str(i['off']) if k=='hsd' else str(i)) for p,k,i in T[h][3]}
    L=sorted([(p,F[p],y) for p,y in C.items()],key=lambda x:-len(x[1])); del F; got=set(); U={}
    with ProcessPoolExecutor(6) as ex:
        for bad,R in ex.map(job,L):
            for b in bad: print(b)
            for q,i,n in R: got.add((q,i)); U.setdefault((n.shape,n.tobytes()),(q,n))
    print('바뀐 자리',len(got),'예정',len(exp),'예정 밖',sorted(got-exp)[:5],'안 바뀜',sorted(exp-got)[:5],'고유',len(U))
    S=[]
    for k,(q,n) in enumerate(sorted(U.values(),key=lambda x:(x[1].shape[0],x[1].shape[1]))): S.append((q.split('|')[0][-9:]+str(k),Image.fromarray(n)))
    sheet.sheet(S,'c',cap=600)
