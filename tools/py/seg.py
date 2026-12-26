import sys;sys.stdout.reconfigure(encoding='utf8')
f,a=sys.argv[1],int(sys.argv[2]);n=int(sys.argv[3]) if len(sys.argv)>3 else 27500
b=open(f,'rb').read(); i=b.find(('\n%d\t'%a).encode())+1; j=b.rfind(b'\n',0,i+n) if i+n<len(b) else len(b)
print(b[i:j].decode('utf8'))
