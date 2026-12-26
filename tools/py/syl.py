import glob,re,sys; sys.stdout.reconfigure(encoding='utf8')
from collections import Counter
C=Counter()
for p in glob.glob('tr/*.t*'):
    for l in open(p,encoding='utf8'): C.update(l.rstrip('\n').split('\t',1)[-1] if '\t' in l else '')
H=[c for c in C if '가'<=c<='힣']
if __name__=='__main__':
    print(len(H)); print(''.join(c for c,n in C.items() if not('가'<=c<='힣') and ord(c)>127)); print(''.join(sorted(H,key=lambda c:C[c])[:80]))
