"""원본 크기 그대로 이어 붙이기: nat.py out 정규식 [열] [배율] [시작] [개수]"""
import sys,re,json;from PIL import Image,ImageDraw
T=json.load(open('work/tex.json'));o,rx=sys.argv[1:3];c=int(sys.argv[3]) if len(sys.argv)>3 else 4;S=float(sys.argv[4]) if len(sys.argv)>4 else 1;a=int(sys.argv[5]) if len(sys.argv)>5 else 0;n=int(sys.argv[6]) if len(sys.argv)>6 else 999
L=sorted(((u[0],u[1],h) for h,v in T.items() for u in v['use'][:1]) if 1 else 0);L=[]
for h,v in T.items():
    for u in v['use']:
        if re.search(rx,u[0]+'#'+str(u[1])):L.append((u[0],u[1],h));break
L.sort();print(len(L));L=L[a:a+n]
ims=[Image.open(f'work/tex/{h}.png').convert('RGBA') for _,_,h in L];ims=[i.resize((max(1,int(i.width*S)),max(1,int(i.height*S))),1 if S<1 else 0) for i in ims]
W=max(i.width for i in ims)+4;rows=[];
for k in range(0,len(ims),c):rows.append(max(i.height for i in ims[k:k+c])+14)
O=Image.new('RGBA',(W*c,sum(rows)),(70,70,110,255));y=0;d=ImageDraw.Draw(O)
for r in range(len(rows)):
    for j,i in enumerate(ims[r*c:r*c+c]):
        O.alpha_composite(i,(j*W,y+12));d.text((j*W,y),f'{L[r*c+j][0][:-4]}#{L[r*c+j][1]} {i.width}x{i.height}',fill='yellow')
    y+=rows[r]
O.convert('RGB').save(o);print(O.size)
