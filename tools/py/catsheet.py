import sys,pickle,io; sys.path.insert(0,'tools/py'); from sheet import sheet; from PIL import Image
T=pickle.load(open('work/tex_%s.pkl'%sys.argv[1],'rb')); pre=sys.argv[2]; cap=int(sys.argv[3]) if len(sys.argv)>3 else 200; L=[]
for h,(w,hh,b,S) in sorted(T.items(),key=lambda x:x[1][3][0][0]):
    s=[x for x in S if x[0].startswith(pre)]
    if not s or min(w,hh)<10: continue
    q=s[0][0].replace(pre,'').replace('.HLH|hlh','').replace('.arc','').replace('.dat',''); L.append((h.hex()[:5]+' '+q.split('/')[-1][:18],Image.open(io.BytesIO(b)).convert('RGBA')))
print(len(L)); sheet(L,sys.argv[4] if len(sys.argv)>4 else 'c',cap=cap)
