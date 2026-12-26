from ed import *
from scipy import ndimage as nd
def find(T,z,thr=190,ratio=.12):
    """구역 안에 완전히 들어 있는 흰 글자 조각의 가림막과 상자"""
    x,y,w,h=z;a=T.o[...,3]>0;lb,n=nd.label(a,np.ones((3,3)));M=np.zeros_like(a)
    wh=(T.o[...,:3].min(-1)>=thr)&(T.o[...,3]>200)
    for k,s in enumerate(nd.find_objects(lb),1):
        if s[0].start<y or s[0].stop>y+h or s[1].start<x or s[1].stop>x+w:continue
        c=lb[s]==k
        if (wh[s]&c).sum()>=ratio*c.sum():M[s]|=c
    if not M.any():return None
    yy,xx=np.nonzero(M);return M,(xx.min(),yy.min(),xx.max()+1,yy.max()+1)
def swap(T,z,txt,d='h',size=15,anchor='s',col=(255,255,255),out=(20,20,28),ow=1.1,oa=.9,font='E',maxl=None,**k):
    """d: h 가로, v 세로(아래→위). anchor s=글 시작쪽 c=가운데 e=끝쪽"""
    r=find(T,z)
    if not r:return False
    M,(x0,y0,x1,y1)=r;T.p[M]=0;cx,cy=(x0+x1)/2,(y0+y1)/2
    if d=='h':
        L=maxl or max(x1-x0-3,z[0]+z[2]-x0-4);x={'s':x0+1.5,'c':cx,'e':x1-1.5}[anchor];T.text(txt,x,cy,size,col,out,ow,oa,font,{'s':'l','c':'c','e':'r'}[anchor],maxw=L,**k)
    else:
        m=mask(txt,size,font);L=maxl or (y1-y0-3 if anchor=='c' else max(y1-y0-3,y1-z[1]-4));l=min(m.shape[1],L)
        yy={'s':y1-1.5-l/2,'c':cy,'e':y0+1.5+l/2}[anchor];T.text(txt,cx,yy,size,col,out,ow,oa,font,'c',maxw=L,rot=90,**k)
    return True
