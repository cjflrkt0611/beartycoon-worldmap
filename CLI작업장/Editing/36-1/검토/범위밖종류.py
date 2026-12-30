import re
s=open('검토/칸대조.py',encoding='utf8').read()
s=s.split("print('칸',cnt")[0]+"\nC=Counter((a.split(':')[1].split('[')[0]+'→'+b.split(':')[1].split('[')[0]) for p,a,b in out); print(len(out),C.most_common(25)); X=[p for p,a,b in out]; print('X',min(p[0] for p in X),max(p[0] for p in X),'Z',min(p[2] for p in X),max(p[2] for p in X)); print(Counter((p[0]>>9,p[2]>>9) for p in X))\n"
exec(s)
