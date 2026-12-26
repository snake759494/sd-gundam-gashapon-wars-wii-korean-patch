"""오프닝 끝 로고 아래에 작은 한글 자막"""
import sys,numpy as np,cv2; sys.path.insert(0,'tools/py'); import thp,movko as M; from PIL import Image,ImageDraw,ImageFont
p='work/mv/files/MOVIE/Heroes_OP.thp'; T=thp.THP(p); Z=4; f=ImageFont.truetype('NanumSquareNeo-cBd.ttf',19*Z); im=Image.new('L',(640*Z,480*Z)); ImageDraw.Draw(im).text((320*Z,403*Z),'드래곤 퀘스트  몬스터 배틀로드 빅토리',font=f,fill=255,anchor='mm'); a=cv2.resize(np.array(im),(640,480),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
sh=cv2.GaussianBlur(cv2.dilate(a[...,0],np.ones((3,3))),(0,0),1.2)[...,None]; R={}
for i in range(4300,T.n): k=min(1,(i-4299)/14); g=T.frame(i)*(1-sh*k*.8); R[i]=np.clip(g*(1-a*k)+np.array([235,240,245])*a*k,0,255).astype(np.uint8)
print(len(R),M.write(p,T,R,M.dstof(p))); U=thp.THP(M.dstof(p)); cv2.imwrite('work/_c1.png',np.hstack([U.frame(i) for i in (4306,4330,4434)]))
