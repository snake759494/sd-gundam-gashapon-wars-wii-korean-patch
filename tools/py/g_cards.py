"""작전 카드(uccnd) 그리기"""
import sys;sys.path.insert(0,'tools/py');from ed import *
C=dict(Z='적 전력 제로',S='자기 기체 격파',P='파트너 격파',M='아군 전력 제로',T='작전 시간 종료',O='작전 시간 초과')
L=[l.rstrip('\n').split('|') for l in open('tr/cards.txt',encoding='utf8') if '|' in l]
only=[a for a in sys.argv[1:] if '%' not in a];SH=[a for a in sys.argv[1:] if '%' in a]
if SH:a,b=map(int,SH[0].split('%'));L=L[a::b]
Y=(255,255,0);K=(24,24,36)
for r in L:
    n,ti,v,*de=r
    if only and n not in only:continue
    T=Tex(f'uccnd{n}.pmf',0)
    T.clear(0,8,256,35);T.clear(0,49,110,19);T.clear(0,70,256,18);T.clear(0,89,110,19);T.clear(0,110,256,60)
    T.text(ti,129,29,26,Y,K,1.2,.9,maxw=246)
    T.text('승리 조건',7,60,17,Y,K,1,.9,anchor='l',maxw=72);T.text('패배 조건',7,100,17,Y,K,1,.9,anchor='l',maxw=72)
    for y,t in zip((79,119,139),[v]+de):T.text(C.get(t,t),12,y,14.6,(255,255,255),K,1,.9,'E',anchor='l',maxw=236)
flush()
if only:preview('work/v0.png',cols=2,S=1.5)
