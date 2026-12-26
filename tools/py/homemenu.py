"""HOME 단추 메뉴: 공식 한국어 문구(csv 마지막 칸)·글꼴·단추 그림"""
import sys,struct,csv,io,numpy as np; sys.path.insert(0,'tools/py'); import u8,gx,ktext
from PIL import Image,ImageDraw,ImageFont
F='work/x/DATA/files/HomeButton2/'; FT='NanumSquareNeo-cBd.ttf'; new={}
R={}
for p in('home.csv','home_nosave.csv'):
    t=open(F+p,'rb').read().decode('utf-16'); r=list(csv.reader(io.StringIO(t),delimiter='\t')); R[p]=r
    r2=[[x[-1]]+x[1:] for x in r]
    s='\r\n'.join('\t'.join('"'+c.replace('\r\n','\n').replace('\n','\n')+'"' for c in x) for x in r2)
    if t.endswith('\n'): s+='\r\n'
    raw=open(F+p,'rb').read(); ktext.w('HomeButton2/'+p,raw[:2]+s.encode('utf-16-be' if raw[:2]==b'\xfe\xff' else 'utf-16-le'))
H=sorted({c for r in R.values() for x in r for c in x[-1] if '가'<=c<='힣'}); print(len(H),''.join(H))
b=u8.files(open(F+'homeBtn.arc','rb').read()); fp=next(p for p in b if p.endswith('.brfnt')); f=bytearray(b[fp]); W0,HH,mw=0x1d,0x1f,0x1e   # 칸 29x31
o=0xe270+8+12; n=struct.unpack_from('>H',f,o)[0]; L=[struct.unpack_from('>HH',f,o+2+4*k) for k in range(n)]
keep=[x for x in L if chr(x[0]) in '①②']; free=[g for c,g in L if chr(c) not in '①②']; assert len(free)>=len(H)
base=f[0x30+8+2]; tt=ImageFont.truetype(FT,25); M=[]
cw,ch=f[0x38]+1,f[0x39]+1
for c,g in zip(H,free):
    im=Image.new('L',(cw,ch)); d=ImageDraw.Draw(im); bb=tt.getbbox(c); d.text((2-bb[0],f[0x3a]+1),c,font=tt,fill=255,anchor='ls'); 
    a=np.array(im); s,k=divmod(g,8); x,y=k%4*(cw),k//4*(ch); so=0x60+s*0x1000
    sh=gx.decode(bytes(f[so:so+0x1000]),128,64,0).copy(); 
    sh[y:y+ch,x:x+cw]=np.repeat(a[:sh[y:y+ch].shape[0],:,None],4,2); f[so:so+0x1000]=gx.encode(sh,0)[:0x1000]
    struct.pack_into('bBB',f,0xe060+16+3*g,0,min(cw-1,bb[2]-bb[0]+1),min(cw,bb[2]-bb[0]+3)); M.append((ord(c),g))
A=sorted(M+keep+[(0xffff-i,free[-1]) for i in range(n-len(M)-len(keep))]); struct.pack_into('>H',f,o,n)
for k,(c,g) in enumerate(A): struct.pack_into('>HH',f,o+2+4*k,c,g)
new[fp]=bytes(f)
T={'tx_btn_00':'닫기','tx_btn_L_00':'Wii 메뉴로','tx_btn_L_11':'리셋','tx_cntrl_00':'Wii 리모컨 설정','tx_cntrl_01':'Wii 리모컨 설정 닫기','tx_msgBtn_00':'예','tx_msgBtn_01':'아니오','tx_optnBtn_20':'다시 연결','tx_optn_00':'음량','tx_optn_10':'진동','tx_optn_20':'접속','tx_ttl_wrd_a':'HOME 버튼 메뉴'}
from sheet import sheet; it=[]
for p,d in b.items():
    k=p.split('/')[-1][:-4]
    if k not in T: continue
    ih=struct.unpack_from('>I',d,struct.unpack_from('>I',d,8)[0])[0]; h,w,fm,off=struct.unpack_from('>HHII',d,ih); a=gx.decode(d[off:],w,h,fm); v=a[...,0]; y,x=np.nonzero(v>60); hh=y.max()-y.min()+1; cy=(y.max()+y.min())/2
    sz=8
    while True:
        t=ImageFont.truetype(FT,sz+1); q=t.getbbox(T[k])
        if q[3]-q[1]>hh+1 or q[2]-q[0]>w-6: break
        sz+=1
    t=ImageFont.truetype(FT,sz); q=t.getbbox(T[k]); im=Image.new('L',(w,h)); cx=(x.max()+x.min())/2; left=x.min()<w*.12 and x.max()<w*.8
    X=(x.min() if left else round(cx-(q[2]-q[0])/2))-q[0]; ImageDraw.Draw(im).text((X,round(cy-(q[3]-q[1])/2)-q[1]),T[k],font=t,fill=255)
    e=np.repeat(np.array(im)[...,None],4,2); c=gx.encode(e,fm); r=bytearray(d); r[off:off+len(c)]=c; assert len(r)==len(d); new[p]=bytes(r); it+=[(k,a),('→',gx.decode(bytes(r[off:]),w,h,fm))]
for s in (0,6,10): it.append((f's{s}',gx.decode(bytes(f[0x60+s*0x1000:]),128,64,0)))
ktext.w('HomeButton2/homeBtn.arc',u8.write(open(F+'homeBtn.arc','rb').read(),new)); print(sheet(it,'work/_h%d.png',W=1500,maxh=1500,mw=430))
