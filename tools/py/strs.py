import re,os,sys
rx=re.compile(rb'[\x20-\x7e\x01\x0a]{12,}')
def text(b): 
    w=re.findall(rb'\b[A-Za-z][a-z]{2,}\b',b);return len(w)>=3
res=[]
for base in('work/dec','work/ext/files','work/ext/sys'):
    for r,_,fs in os.walk(base):
        for f in fs:
            p=os.path.join(r,f)
            if os.path.getsize(p)>3e7: continue
            d=open(p,'rb').read();m=[x for x in rx.finditer(d) if text(x.group())]
            if m: res.append((len(m),p,m[0].group()[:60],m[-1].group()[:60]))
for x in sorted(res,reverse=True)[:60]: print(x)
