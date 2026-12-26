"""포인터 표를 문단 단위로 묶어 번역용 목록을 만든다"""
import re,sys,json,ast;sys.path.insert(0,'tools/py');from dolptr import *
S={}
for l in open('work/dolstr.txt',encoding='utf8'):
    o,r=l.rstrip('\n').split('\t',1);S[int(o,16)]=ast.literal_eval(r)
P={int(k):v for k,v in json.load(open('work/ptr.json')).items()}
# 문자열 주소 -> 포인터 위치
at={}
for a,L in P.items():
    f=off(a)
    if f in S:
        for p in L: at[p]=f
def isstr(p):
    if p in at:return S[at[p]]
    v=struct.unpack_from('>I',D,p)[0]
    f=off(v) if 0x802be360<=v<0x804b3400 or 0x805a82a0<=v<0x805b55e0 else None
    if not f:return None
    if D[f]==0:return ''
    if D[f-1]:return None
    e=D.index(b'\0',f)
    try:t=D[f:e].decode('cp932')
    except Exception:return None
    if len(t)>60 or any(ord(c)<32 or 0xff61<=ord(c)<=0xff9f or 0xe000<=ord(c)<0xf900 for c in t):return None
    if not re.search('[^ -~]',t) and not(v<0x802dbee0):return None
    if f not in S:S[f]=t;NEW.append(f)
    return t
NEW=[];groups=[];done=set()
for p in sorted(at):
    if p in done or p%4:continue
    q=p
    while isstr(q-4)is not None and q-4 not in done and (q-4)>=0x100:q-=4
    s=q;L=[]
    while isstr(q)is not None:
        L.append(isstr(q));done.add(q);q+=4
    groups.append((s,L))
if __name__=='__main__':
    print('추가',len(NEW),[S[f] for f in NEW][:400])
    print(len(groups),sum(len(g[1])for g in groups))
    u={}
    for s,L in groups:u.setdefault(tuple(L),[]).append(s)
    print('고유',len(u),sum(len(k)for k in u),sum(len(x)for k in u for x in k))
    np=[o for o in S if o not in set(at.values())];print('포인터없음',len(np))
    json.dump([[hex(s),L]for s,L in groups],open('work/groups.json','w',encoding='utf8'),ensure_ascii=False)
    with open('work/uniq.txt','w',encoding='utf8')as f:
        for i,(k,v)in enumerate(u.items()):
            f.write(f'#{i} {v[0]:x} x{len(v)} {len(k)}\n'+'\n'.join(k)+'\n')
    with open('work/noptr.txt','w',encoding='utf8')as f:
        for o in np:f.write(f'{o:x}\t{S[o]!r}\n')
