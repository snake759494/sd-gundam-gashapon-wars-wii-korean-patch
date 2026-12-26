"""흰 글자 조각 상자 보기: zones.py 파일 번호"""
import sys;sys.path.insert(0,'tools/py');from swap import *
for a in sys.argv[1:]:
    n,j=a.split(':');T=Tex(n,int(j));lb,k=nd.label(T.o[...,3]>0,np.ones((3,3)));wh=(T.o[...,:3].min(-1)>=190)&(T.o[...,3]>200);r=[]
    for q,s in enumerate(nd.find_objects(lb),1):
        c=lb[s]==q
        if (wh[s]&c).sum()>=.12*c.sum():r.append((s[1].start,s[0].start,s[1].stop,s[0].stop))
    print(a,r)
