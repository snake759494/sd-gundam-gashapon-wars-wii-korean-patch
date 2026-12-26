"""DOL 뱅크의 이름표·낱말 그림을 한글로 → {뱅크 번호: (팔레트+색인 바이트)}"""
import sys,struct,numpy as np; sys.path.insert(0,'tools/py'); import sheet,htex,gxtex,kimg
from PIL import Image
def items():
    for l in open('tr/bank.txt',encoding='utf8'):
        k,t=l.rstrip('\n').split(' ',1); a,b=(k.split('-')+[k])[:2]; 
        for i in range(int(a,16),int(b,16)+1): yield i,t
def draw(rgba,t):
    H,W=rgba.shape[:2]; F,O,m=kimg.measure(rgba); ink=m>.55; keep=None
    if (W,H)==(88,24): keep=np.ones((H,W),bool); keep[3:-3,3:-3]=False; ink=ink&~keep
    rows=np.nonzero(ink.sum(1)>0)[0]
    if (W,H)==(88,36): rows=rows[rows>=13]          # 후리가나 줄 제외
    ys=[(rows[0],rows[-1]+1)]
    P=t.split('|')
    if len(P)==2: cut=22; ys=[(rows[0],rows[rows<cut][-1]+1),(rows[rows>=cut][0],rows[-1]+1)]
    xs=np.nonzero(ink[ys[0][0]:].any(0))[0]; cx=(xs[0]+xs[-1]+1)/2
    pad=2 if keep is None else 5; ol=1.6; L=[]
    for (y0,y1),s in zip(ys,P):
        h=y1-y0; h=min(h,H-3); cy=(y0+y1)/2; L.append((s,cx if W-2*pad>60 or 1 else W/2,cy,h,W-2*pad))
    f,o=kimg.layers(W,H,L,ol)
    # 색인: 0~6 테두리 α 0..6, 7~15 불투명 테두리→글자
    al=np.clip(np.round(np.maximum(o,f)*7.4-.2),0,7).astype(int); idx=np.where(al<7,al,7+np.round(np.clip(f,0,1)*8).astype(int))
    pal=[kimg.to5a3(O,i) for i in range(7)]+[kimg.to5a3(O+(F-O)*i/8,7) for i in range(9)]
    if keep is not None: idx=np.where(keep,np.where(rgba[...,3]>200,15,0),idx)
    return pal,idx
BG={0x291:('유닛','전멸',(26,11,65,21),(34,22,58,34),46),0x292:('70%','점령',(32,10,65,21),(37,22,61,34),50),0x293:('G폴리스','점령',(28,11,67,22),(36,22,59,34),48)}
def badge(i):
    import cv2; d,q=sheet.dolbank()[i]; e=htex.info(d,q); W,H=e['w'],e['h']; a=htex.img(d,q).astype(np.float32); t1,t2,r1,r2,cx=BG[i]
    n=(e['raw'][6]+15)//16*16; pal=gxtex.palette(d[q+0x40:q+0x40+n*2],2,n); M=np.zeros((H,W),bool)
    for x0,y0,x1,y1 in (r1,r2): M[y0:y1,x0:x1]=True
    rgb=a[...,:3]; dark=(rgb.max(2)<95)&M; lit=(rgb.min(2)>228)&M; M2=cv2.dilate((dark|lit).astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&M
    pure=M&~M2; bg=np.median(rgb[pure],0) if pure.sum()>6 else np.median(rgb[(rgb.max(2)>120)&~lit&M],0); bg=np.array([200,178,228],np.float32) if i==0x292 else bg; a[M2,:3]=bg; a[M2,3]=255
    f,o=kimg.layers(W,H,[(t1,cx,(r1[1]+r1[3])/2+.3,10,40),(t2,cx,(r2[1]+r2[3])/2-.2,10,28)],1.2)
    for m,c in ((np.maximum(o,f),255.),(f,0.)): a[...,:3]=a[...,:3]*(1-m[...,None])+c*m[...,None]; a[...,3]=np.maximum(a[...,3],m*255)
    import imgput; return bytes(d[q+0x40:q+0x40+n*2])+imgput.enc(9,[(pal,np.clip(a,0,255).astype(np.uint8))])
def build(cache={}):
    b=sheet.dolbank(); R={}
    for i,t in items():
        d,q=b[i]; e=htex.info(d,q); im=htex.img(d,q).astype(float); k=(d[q:q+0x60+e['w']*e['h']//2],t)
        if k not in cache:
            pal,idx=draw(im,t); T=gxtex.tile(idx.astype(np.uint8),8,8).reshape(-1); cache[k]=struct.pack('>16H',*pal)+bytes((T[0::2]<<4|T[1::2]).astype(np.uint8))
        assert len(cache[k])==32+gxtex.size(8,e['w'],e['h']); R[i]=cache[k]
    for i in BG: R[i]=badge(i)
    return R
if __name__=='__main__':
    R=build(); b=sheet.dolbank(); L=[];seen=set()
    for i,t in items():
        if t in seen and i<0x1e5: continue
        seen.add(t); d,q=b[i]; e=htex.info(d,q); A=Image.fromarray(htex.img(d,q)).convert('RGBA'); D=d[q:q+0x40]+R[i]; B=Image.fromarray(htex.img(D)).convert('RGBA')
        c=Image.new('RGBA',(A.width*2,A.height*4)); c.paste(A.resize((A.width*2,A.height*2),0),(0,0)); c.paste(B.resize((A.width*2,A.height*2),0),(0,A.height*2)); L.append(('%x'%i,c))
    sheet.sheet(L,'b',cap=400)
