"""글자 그림 다시 그리기 공용. 원본 글자의 자리(세로 가운데·높이)와 글자색·테두리색을 재어 한글로 다시 그린다."""
import numpy as np,sys; sys.path.insert(0,'tools/py')
from PIL import Image,ImageDraw,ImageFont
FB='NanumSquareNeo-dEb.ttf'; SS=8
FC={}
def font(p,s):
    k=(p,s)
    if k not in FC: FC[k]=ImageFont.truetype(p,s)
    return FC[k]
SUB={'Ⅱ':'II'}
def cf(c,fp,s): return font('C:/Windows/Fonts/malgunbd.ttf',int(s*.95)) if c in 'ναζΖ∞' else font(fp,s)
def mask(txt,h,maxw,fp=FB,ls=0,minsx=.62,wsp=.8):
    """세로 잉크 높이 h(px) 한글 한 줄 마스크(SS배). 폭이 maxw를 넘으면 가로만 좁힘. → (L 배열, SS배 잉크 폭)"""
    for a,b in SUB.items(): txt=txt.replace(a,b)
    f=font(fp,200); bb=f.getbbox('훽'); H=bb[3]-bb[1]
    x=0;xs=[]
    for c in txt:
        xs.append(x); x+=cf(c,fp,200).getlength(c)*(wsp if c==' ' else 1)+ls*H/h
    im=Image.new('L',(int(x)+80,H+80)); d=ImageDraw.Draw(im)
    for c,q in zip(txt,xs): d.text((40+q,40-bb[1]-(cf(c,fp,200) is not f)*42),c,font=cf(c,fp,200),fill=255)
    a=np.asarray(im); cx=np.nonzero(a.max(0))[0]; im=im.crop((int(cx[0]),40-int(H*.12),int(cx[-1])+1,40+H+int(H*.12)))
    s=h*SS/H; w=im.width*s; mw=maxw*SS
    if w>mw: w=mw
    return np.asarray(im.resize((max(1,round(w)),round(im.height*s)),Image.LANCZOS)).astype(float)/255
def dil(m,r):
    import cv2
    r=int(round(r*SS)); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); return cv2.dilate(m,k)
def layers(W,H,lines,ol):
    """lines: [(txt,cx,cy,h,maxw)] → (채움 α, 테두리 α) W×H"""
    F=np.zeros((H*SS,W*SS))
    for t,cx,cy,h,mw in lines:
        m=mask(t,h,mw); y=round(cy*SS-m.shape[0]/2); x=round(cx*SS-m.shape[1]/2)
        x=max(0,min(x,W*SS-m.shape[1]))
        y0=max(0,y); y1=min(H*SS,y+m.shape[0]); x1=min(W*SS,x+m.shape[1]); F[y0:y1,x:x1]=np.maximum(F[y0:y1,x:x1],m[y0-y:y1-y,:x1-x])
    O=dil(F.astype(np.float32),ol) if ol else F
    ds=lambda a:a.reshape(H,SS,W,SS).mean((1,3))
    return ds(F),ds(O)
def to5a3(c,al):
    r,g,b=[int(round(v)) for v in c]
    if al>=7: return 0x8000|(r>>3)<<10|(g>>3)<<5|b>>3
    return al<<12|(r>>4)<<8|(g>>4)<<4|b>>4
def measure(rgba):
    """→ 글자색 F, 테두리색 O, 글자 화소 불리언"""
    a=rgba[...,3]; op=rgba[a>240][:,:3].astype(float); lo=rgba[(a>10)&(a<200)][:,:3].astype(float)
    O=np.median(lo,0) if len(lo) else np.zeros(3); d=np.abs(op-O).sum(1); far=op[d>=np.quantile(d,.90)]; F=np.median(far,0)
    t=np.clip(((rgba[...,:3]-O)@(F-O))/max(1,((F-O)@(F-O))),0,1)*(a>200)
    return F,O,t
