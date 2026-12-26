"""한글 글자표·인코딩. 음절→새 2바이트 코드(선두 0x99~0x9F,0xE0~ / 둘째 0x80~0xFC), 숫자·영문·기호는 전각"""
import re,glob,struct,sys,os
B=0x2A3440; TABF=None
dol0=open('work/main.dol','rb').read()
SECS=[(struct.unpack_from('>I',dol0,i*4)[0],struct.unpack_from('>I',dol0,0x48+i*4)[0],struct.unpack_from('>I',dol0,0x90+i*4)[0]) for i in range(18)]
def fo(a): return next(o+a-v for o,v,s in SECS if s and v<=a<v+s)
TAB=dol0[fo(0x803c30b4):fo(0x803c30b4)+3072]; WT=dol0[fo(0x803c3038):fo(0x803c3038)+124]
SLOT0={}
for i in range(1536):
    c=TAB[i*2:i*2+2].decode('cp932')
    if c!='　' or i==0: SLOT0.setdefault(c,i)
KEEP='ⅡΖνα㍉々'      # 한자 칸에 있는 기호 중 남길 것
KANA_PAGE_ROWS=16     # 0x28C를 16줄로 늘려 80칸 확보
def syllables():
    s=set()
    for p in glob.glob('tr/*.t*'):
        for l in open(p,encoding='utf8'):
            if '\t' in l: s|=set(l.split('\t',1)[1])
    s|=set('한글패치가나다라마바사아자차카타파하')
    return sorted(c for c in s if '가'<=c<='힣')
SY=syllables()
keep={SLOT0[c] for c in KEEP if c in SLOT0}
FREE=[i for i in range(256+176,512)]+[i for i in range(512,512+240)]+[i for i in range(768,768+208)]+list(range(1024,1536))
FREE=[i for i in FREE if i not in keep]
assert len(SY)<=len(FREE),(len(SY),len(FREE))
CODES=[bytes([a,b]) for a in [*range(0x99,0xA0),*range(0xE0,0xEB)] for b in range(0x80,0xFD)]
KO={c:(FREE[i],CODES[i]) for i,c in enumerate(SY)}
def table():
    t=bytearray(TAB)
    for i in range(256+176,1536):
        if i not in keep: t[i*2:i*2+2]=b'\x81\x40'
    for c,(i,k) in KO.items(): t[i*2:i*2+2]=k
    return bytes(t)
TOK=re.compile(r'@(?:[sz]\d|w\d+|i\d+|b.|c.|L)|%[-0-9.]*[dsfxXcu]|\\+n|\n')
FW={c:chr(ord(c)+0xFEE0) for c in map(chr,range(0x21,0x7f))}; FW.update({'·':'・','~':'～',"'":'’','"':'”','-':'－'})
def widen(s):
    o='';p=0
    for m in TOK.finditer(s): o+=''.join(FW.get(c,c) for c in s[p:m.start()])+m.group(0); p=m.end()
    return o+''.join(FW.get(c,c) for c in s[p:])
def raw(s):
    o=b''
    for c in s: o+=KO[c][1] if c in KO else c.encode('cp932')
    return o
def enc(s,wide=True): return raw(widen(s) if wide else s)
SPW=12
def cw(c):
    if c in KO: return 25
    i=SLOT0.get(c)
    if ord(c)<128: return int((WT[ord(c)-32]+1)*.7)+1 if c!=' ' else SPW
    return WT[i]+1 if i is not None and i<124 else 25
def width(s,wide=True):
    s=re.sub(r'@(?:i\d+|b.)','口',s); s=re.sub(r'@(?:c.|w\d+|s.|z.)','',s)
    return max(sum(map(cw,x)) for x in re.split(r'/|\\+n|\n|⏎',widen(s) if wide else s)) if s else 0
