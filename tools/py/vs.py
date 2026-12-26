import pickle,re,sys; sys.stdout.reconfigure(encoding='utf8')
T,S=pickle.load(open('work/corpus.pkl','rb'))
f=lambda s: re.sub(r'\|([^(|]*?)\([^)]*\)',r'\1',s)
if __name__=='__main__':
    for k in sys.argv[1:]:
        for p in T:
            if k in p: print('##',p,len(T[p])); print(f(T[p]).replace('\r',''))
