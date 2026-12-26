"""인물 이름(face_l, face_m), 지도 이름(br_map), 전함 카드(brbs), slms15"""
import sys;sys.path.insert(0,'tools/py');from swap import *
NM='카미유 크와트로 화 에마 레코아 아무로 카츠 포우 제리드 카크리콘 시로코 사라 마우아 야잔 라이라 블랑 블랑 하만 로자미아 에마 레코아 포우 아폴리 로베르토 당켈 람사스 아무로 카이 하야토 류 세이라 슬레거 샤아 람바·랄 가이아 맛슈 오르테가 마·쿠베 라라아 도즐 가르마 류 슬레거 세이라 샤아 크와트로 아폴리 로베르토 야잔 라이라 블랑 라라아 게이츠 쥬도 플 플 플투'.split()
MP='그린 노아 1|자브로|홍콩 시티|킬리만자로 기지|달 표면|콜로니 레이저 내부|위성 궤도|사이드 2 우주|그린 노아 우주|제단의 문 우주|그리프스 우주|케네디 포트|다카르|자브로 지하|오데사|벨파스트|시애틀|그랜드 캐니언|태평양|폰 브라운|액시즈 우주|자브로 2|흑해 남안 삼림 지대|제단의 문 우주 2|액시즈 표면|사이드 7 내부|뉴욕|대서양|타클라마칸 사막|히말라야 산맥|텍사스 콜로니|루나 투|솔로몬|아 바오아 쿠 외부|아 바오아 쿠 내부|위성 궤도 2|사이드 6 우주|솔로몬 우주|아 바오아 쿠 우주|홍콩 시티 2'.split('|')
W=(255,255,255);K=(20,20,28);m=sys.argv[1]
if m=='l':
    fs=sorted(f for f in IDX if f.startswith('face_l'));assert len(fs)==len(NM),(len(fs),len(NM));k,n=map(int,sys.argv[2].split('%'))
    for f,t in list(zip(fs,NM))[k::n]:
        T=Tex(f,0);r=find(T,(0,224,256,32))
        if not r:print('없음',f);continue
        M,b=r;T.p[M]=0;T.text(t.replace('·',' '),(b[0]+b[2])/2,241.5,24,W,K,1.4,.95)
if m=='m':
    T=Tex('face_m.pmf',1);T.p[:]=0;T.p[...,:3]=T.o[-1,-1,:3]
    G=['카미유 크와트로 아폴리 로베르토 에마 아무로 레코아 화 카츠 류 카이 하야토','세이라 슬레거 제리드 라이라 카크리콘 시로코 블랑 로자미아 포우 마우아 야잔 사라','당켈 람사스 게이츠 하만 샤아 가르마 람바_랄 가이아 오르테가 맛슈 마_쿠베 도즐','라라아 쥬도 플 플투']
    for c,g in enumerate(G):
        for r,t in enumerate(g.split()):T.text(t.replace('_',' '),(32,95,159,224)[c],10+20*r,17,W,(0,0,0),1.1,1,maxw=59)
if m=='p':
    k,n=map(int,sys.argv[2].split('%'));L=list(zip(sorted(f for f in IDX if f.startswith('br_map')),MP));assert len(L)==len(MP)==40
    for f,t in L[k::n]:
        T=Tex(f,0);T.p[0:19,0:128]=T.o[0,0]*[1,1,1,0]
        T.text(t,65,10.5,17,W,K,1.2,.95,maxw=122)
if m=='s':
    for f in ('brbs00.pzz','brbs01.pzz','brbs07.pzz','brbs02.pzz','brbs03.pzz'):
        T=Tex(f,0);T.clear(127,0,129,62)
        for y,t in zip((11,32,53),['아가마','살라미스 개','아우둠라'] if f[5] in '017' else ['스도리','살라미스 개']):T.text(t,130,y,17,W,K,1.2,.95,anchor='l')
    for n in('slms150.pzz','slms151.pzz'):
        for j in(0,1):
            T=Tex(n,j)
            if find(T,(0,0,20,125)):T.clear(0,0,20,112);T.text('건담 Mk-II',10,66,15.5,W,K,1.1,.9,rot=90)
flush()
