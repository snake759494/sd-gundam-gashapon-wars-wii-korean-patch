import sys; sys.path.insert(0,'tools/py')
from vs import *
def cw(c): return 25 if ord(c)>127 else (12 if c==' ' else 13)
def wrap(t,w):
    L=[];cur=''
    for wd in t.split(' '):
        n=(cur+' '+wd) if cur else wd
        if sum(map(cw,n))<=w: cur=n
        else:
            if cur: L.append(cur)
            cur=wd
            while sum(map(cw,cur))>w:   # 한 낱말이 너무 김
                k=len(cur)
                while sum(map(cw,cur[:k]))>w: k-=1
                L.append(cur[:k]); cur=cur[k:]
    L.append(cur); return L
G=dict(l.rstrip('\n').split('\t') for l in open('tr/gallery.txt',encoding='utf8'))
def lines(name):
    for w in (288,300,312,325):
        L=wrap(' '+G[name] if 0 else G[name],w)
        if len(L)<=8: return L,w
    return L,w
if __name__=='__main__':
    t=T['Kaw/gallery.vsc'].replace('\r','').split('\n'); m=0
    for r in t[2:]:
        c=r.split(',')
        if not any(c[1:]): continue
        if c[0] not in G: print('없음',c[0]); continue
        L,w=lines(c[0])
        if w>288: print(c[0],len(L),w,L[-1])
    print(sum(len(v) for v in G.values()),max(sum(map(cw,x)) for r in t[2:] for x in r.split(',')[1:]))
