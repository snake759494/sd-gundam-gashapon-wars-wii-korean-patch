"""글꼴 페이지 다시 그리기: NanumSquareNeo Bold, 24칸/간격25, 원본 한자 크기(세로 22)·8단계 알파"""
import sys,struct,numpy as np; sys.path.insert(0,'tools/py')
import ko,gxtex,htex
from PIL import Image,ImageDraw,ImageFont
FONT='NanumSquareNeo-cBd.ttf'; SS=4
def glyph(c,size=23.0,w=24,h=24,dy=0):
    f=ImageFont.truetype(FONT,int(size*SS)); im=Image.new('L',(w*SS,h*SS)); d=ImageDraw.Draw(im)
    # 모든 글자를 같은 기준선에: '한' 기준 가운데
    x0,y0,x1,y1=f.getbbox('훽'); d.text(((w*SS-(x0+x1))/2,(h*SS-(y0+y1))/2+dy*SS),c,font=f,fill=255)
    return np.asarray(im.resize((w,h),Image.BOX))
KANA=dict(zip('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわゐゑをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽゔ','아이우에오카키쿠케코사시스세소타치츠테토나니누네노하히후헤호마미무메모야유요라리루레로와위웨워응가기구게고자지즈제조다디두데도바비부베보파피푸페포뷰'))
SMALL=dict(zip('ぁぃぅぇぉっゃゅょゎゕゖ','아이우에오츠야유요와카케'))
def page(i,rows,kana=False):
    """원본 페이지 → 색인 배열(rows줄로 확장) → 한글 덮어쓰기"""
    B=ko.B; o=struct.unpack_from('<I',ko.dol0,B+i*4)[0]; e=htex.info(ko.dol0,B+o); p=B+o+0x40
    b=np.frombuffer(ko.dol0[p+32:p+32+gxtex.size(8,e['w'],e['h'])],np.uint8); v=np.stack([b>>4,b&15],1).reshape(-1)
    a=gxtex.untile(v,e['w'],e['h'],8,8); h=max(e['h'],rows*25); A=np.zeros((h,400),np.uint8); A[:a.shape[0]]=a
    A[A==8]=0; base=(i-0x28b)*256
    def put(sl,g):
        r,c=divmod(sl-base,16); A[r*25:r*25+25,c*25:c*25+25]=0
        q=np.round(g/255*7).astype(np.uint8); A[r*25:r*25+24,c*25:c*25+24]=q
    for sl in range(base,base+256):
        if (sl-base)//16*25<h and sl>=432 and sl not in ko.keep: 
            r,c=divmod(sl-base,16); A[r*25:r*25+25,c*25:c*25+25]=0
    for ch,(sl,k) in ko.KO.items():
        if base<=sl<base+256: put(sl,glyph(ch))
    if kana and i==0x28c:
        for ch,sl in ko.SLOT0.items():
            if 256<=sl<432:
                hi=chr(ord(ch)-0x60) if 'ァ'<=ch<='ヶ' else ch
                if hi in KANA: put(sl,glyph(KANA[hi]))
                elif hi in SMALL: put(sl,glyph(SMALL[hi],17,dy=2))
    t=gxtex.tile(A,8,8).reshape(-1); d=bytes((t[0::2]<<4|t[1::2]).astype(np.uint8))
    hd=bytearray(ko.dol0[B+o:B+o+0x40+32]); struct.pack_into('>I',hd,0x14,h); struct.pack_into('>I',hd,0x34,len(d))
    return bytes(hd)+d,e['h']==h,A
if __name__=='__main__':
    for i in (0x28c,0x28d):
        d,s,A=page(i,16 if i==0x28c else 0,True); Image.fromarray(A[(200 if i==0x28c else 0):][:200]*36).resize((1200,600),0).save('work/v/k%x.png'%i); print(hex(i),len(d),s)
    print(len(ko.SY),len(ko.FREE))
