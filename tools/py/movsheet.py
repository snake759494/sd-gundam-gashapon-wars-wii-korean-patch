"""동영상 훑어보기: movsheet.py 경로(디스크 안) 간격(프레임) 시작 끝 → work/v/mv_*.png. 원본 ISO에서 직접 읽어 work/mov/ 에 저장"""
import sys,os,struct; sys.path.insert(0,'tools/py'); import wbuild,inject; from PIL import Image,ImageDraw; import thp
def extract(names=None):
    S=wbuild.Src('work/original.iso'); boot=S.read(0,0x440); fo,fs=[struct.unpack('>I',boot[a:a+4])[0]<<2 for a in (0x424,0x428)]; fst=S.read(fo,fs); P=inject.fst_entries(fst); os.makedirs('work/mov',exist_ok=True)
    for p,i in P.items():
        if p.lower().endswith('.thp'):
            o,s=struct.unpack('>II',fst[i*12+4:i*12+12]); q='work/mov/'+os.path.basename(p); print(p,s)
            if os.path.exists(q) and os.path.getsize(q)==s: continue
            with open(q,'wb') as f:
                for k in range(0,s,8<<20): f.write(S.read((o<<2)+k,min(8<<20,s-k)))
if __name__=='__main__':
    if sys.argv[1]=='x': extract(); sys.exit()
    t=thp.THP('work/mov/'+sys.argv[1]); st,a,b=map(int,sys.argv[2:5]); b=min(b,t.n) or t.n; F=list(range(a,b,st)); print(t.n,t.fps,len(F)); w,h=t.get(0).size; print(w,h); W=300; H=h*W//w; n=35
    for k in range(0,len(F),n):
        s=Image.new('RGB',(W*5,(H+0)*7))
        for j,i in enumerate(F[k:k+n]): im=t.get(i).resize((W,H)); ImageDraw.Draw(im).text((2,2),str(i),fill=(255,255,0)); s.paste(im,(j%5*W,j//5*H))
        s.save('work/v/mv_%s_%d.png'%(sys.argv[1][:-4],k//n))
