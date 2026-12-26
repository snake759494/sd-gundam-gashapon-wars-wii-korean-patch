"""영상 특수 장면: 504 대사창, 704 말풍선"""
import cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont
def txt(lines,w,h,Z=4,al='l'):
    """lines: (글,글꼴,크기,x,y,너비제한) -> 0~1 (h,w)"""
    im=Image.new('L',(w*Z,h*Z)); d=ImageDraw.Draw(im)
    for t,f,s,x,y in lines: d.text((x*Z,y*Z),t,font=ImageFont.truetype(f,int(s*Z)),fill=255,anchor='lm' if al=='l' else 'mm')
    return cv2.resize(np.array(im),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
X0,Y0,X1,Y1=93,318,505,418
def win504():
    f='NanumSquareNeo-cBd.ttf'; return [txt([(t,f,20,26,y)],X1-X0,Y1-Y0) for t,y in (('클리프트는 자라키를 외쳤다!',36),('하지만 듣지 않았다!!',62))]
def sp504(T,get):
    W=win504(); base=T.frame(354)[Y0:Y1,X0:X1]; g=base.max(-1).astype(np.float32); rows=((27,46),(53,72)); ex=[]
    for a,b in rows: xs=np.nonzero(g[a:b,20:390].max(0)>120)[0]; ex.append((xs.min()+20,xs.max()+20))
    kx=[(np.nonzero(w.max(0)>.3)[0].min(),np.nonzero(w.max(0)>.3)[0].max()) for w in W]
    tm=np.zeros_like(g,np.uint8); tm[20:80,18:392]=(g[20:80,18:392]>60)*255; tm=cv2.dilate(tm,np.ones((5,5),np.uint8)); full=np.clip(W[0]+W[1],0,1); T0=g.copy(); n=0; inner=np.zeros((480,640),bool); inner[Y0+8:Y1-10,X0+8:X1-8]=True; outer=np.zeros((480,640),bool); outer[Y0:Y1,X0:X1]=True
    B=g[1:9].mean()  # 창 테두리
    tr=[dict(a=382,b=404,s=.93,th=90,c=(124,200)),dict(a=416,b=443,s=.87,th=0,c=(540,173)),dict(a=442,b=472,s=.93,th=0,c=(-4,245),R=22),dict(a=472,b=512,s=1.2,th=-14,c=(363,85)),dict(a=478,b=500,s=.8,th=80,c=(213,205),R=40,v=.18)]
    H,Wd=g.shape
    def aff(s,th,c): M=cv2.getRotationMatrix2D((Wd/2,H/2),th,s); M[0,2]+=c[0]-Wd/2; M[1,2]+=c[1]-H/2; return M
    P=300; done=[]; tb=np.zeros_like(tm); tb[22:80,18:392]=255
    for t in tr:
        order=sorted(range(t['a'],t['b']),key=lambda i:abs(i-(t['a']+t['b'])//2)); st=None
        for i in order:
            F=T.frame(i).max(-1).astype(np.float32); F=cv2.copyMakeBorder(F,P,P,P,P,cv2.BORDER_CONSTANT,value=0); best=(0,)
            near=[d for d in done if d[0] is t]; s0,th0,c0=(t['s'],t['th'],t['c']) if not near else min(near,key=lambda d:abs(d[1]-i))[2:]
            R=t.get('R',60) if not near else 26; ss=np.arange(-.09,.1,.03) if not near else (-.02,-.01,0,.01,.02); tt=(-3,-1.5,0,1.5,3) if not near and t['th'] else ((-1,0,1) if t['th'] else (0,))
            for ds in ss:
                for dt in tt:
                    s=s0+ds; th=th0+dt; c,q=np.cos(np.radians(th)),np.sin(np.radians(th)); w2=int(abs(c)*Wd*s+abs(q)*H*s)+4; h2=int(abs(q)*Wd*s+abs(c)*H*s)+4; M=aff(s,th,(w2/2,h2/2)); im=cv2.warpAffine(T0,M,(w2,h2)); mk=cv2.warpAffine(np.full_like(T0,255),M,(w2,h2))
                    x=int(c0[0]-w2/2)+P-R; y=int(c0[1]-h2/2)+P-R; A=F[max(0,y):y+h2+2*R,max(0,x):x+w2+2*R]
                    if A.shape[0]<=h2 or A.shape[1]<=w2: continue
                    # 화면 안·대사창 밖인 부분만 비교
                    r=cv2.matchTemplate(A,im,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r)
                    if v>best[0]: best=(v,s,th,(max(0,x)+p[0]+w2/2-P,max(0,y)+p[1]+h2/2-P),im,mk)
            if best[0]<t.get('v',.33): continue
            done.append((t,i,best[1],best[2],best[3])); f=get(i); M=aff(best[1],best[2],best[3]); q=cv2.warpAffine(tb,M,(640,480))>90; q&=~outer
            tx=cv2.warpAffine(T0,M,(640,480)); hi=(tx>170)&~outer; Fo=T.frame(i).max(-1).astype(np.float32); bg=cv2.inpaint(f,q.astype(np.uint8),4,cv2.INPAINT_TELEA).astype(np.float32); al=float(np.percentile(Fo[hi],75)/255) if hi.sum()>30 else .5; k=cv2.warpAffine(full,M,(640,480),flags=cv2.INTER_AREA)[...,None]*al*(~outer)[...,None]; f[:]=np.clip(bg*(1-k)+240*k,0,255).astype(np.uint8); n+=1
    m=0
    for i in range(300,600):
        F=T.frame(i)[Y0:Y1,X0:X1]; v=F.max(-1).astype(np.float32); ed=cv2.matchTemplate(v[:12],g[:12],cv2.TM_CCOEFF_NORMED)[0,0]
        if ed<.8 or v[14:20,20:390].mean()>25: continue
        amp=min(1,v[2:9].max(0).mean()/max(1,g[2:9].max(0).mean())); pr=[]
        for (a,b),(e0,e1) in zip(rows,ex): xs=np.nonzero(v[a:b,20:390].max(0)>100*amp)[0]; pr.append(0 if len(xs)<2 else min(1,(xs.max()+20-e0+1)/(e1-e0+1)))
        f=get(i); w=f[Y0:Y1,X0:X1]; w[14:86,14:396]=np.minimum(w[14:86,14:396],6); w[14:86,14:396]=0
        for k,p,(k0,k1) in zip(W,pr,kx):
            if p>0: cut=k0+int((k1-k0+1)*p+.5); u=k.copy(); u[:,cut:]=0; w[:]=np.clip(w+u[...,None]*255*amp,0,255).astype(np.uint8)
        m+=1
    return f'대사창 {m} 떠다니는 창 {n}'
def sp704(T,get):
    b0=T.frame(400); x0,y0,x1,y1=280,100,482,222; base=b0[y0:y1,x0:x1]; g=base.mean(-1).astype(np.float32); H,W=g.shape
    lab=cv2.morphologyEx(((base.min(-1)>175)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(lab); inn=cv2.erode((l==1+np.argmax(s[1:,4])).astype(np.uint8),np.ones((9,9),np.uint8)); tm=cv2.dilate(((g<165)&(inn>0)).astype(np.uint8),np.ones((5,5),np.uint8))*255
    f='NanumSquareNeo-eHv.ttf'; k=txt([('호객',f,30,0,0)],8,8); Z=txt([('손님 좀',f,30,W/2-8,H/2-20),('불러 줘!',f,30,W/2+8,H/2+14)],W,H,al='m'); ys,xs=np.nonzero(tm); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; R=cv2.getRotationMatrix2D((W/2,H/2),9,.92); R[0,2]+=cx-W/2; R[1,2]+=cy-H/2+3; Z=cv2.warpAffine(Z,R,(W,H),flags=cv2.INTER_LINEAR); n=0
    for i in range(362,430):
        F=T.frame(i); G=cv2.copyMakeBorder(F.mean(-1).astype(np.float32),60,60,60,60,cv2.BORDER_CONSTANT); best=(0,)
        for s in np.arange(.9,1.7,.02):
            t=cv2.resize(g,None,fx=s,fy=s); r=cv2.matchTemplate(G,t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r)
            if v>best[0]: best=(v,s,p[0]-60,p[1]-60)
        if best[0]<.6: continue
        v,s,x,y=best; M=np.float32([[s,0,x],[0,s,y]]); f=get(i); q=cv2.warpAffine(tm,M,(640,480))>90; bg=cv2.inpaint(f,cv2.dilate(q.astype(np.uint8),np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA); k=cv2.warpAffine(Z,M,(640,480))[...,None]; f[:]=np.clip(bg*(1-k)+np.array([44,40,40])*k,0,255).astype(np.uint8); n+=1
    return f'말풍선 {n}'
SP={'504':sp504,'704':sp704}
