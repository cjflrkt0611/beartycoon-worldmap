exec(open('검토/검3_공.py',encoding='utf8').read())
V=rdw(1690,1840,4770,4950,-20,95); O=(1690,-20,4770); w=걸(V,O); a,D=w.go((1731,63,4847),99); s,E=w.go((1760,-9,4937),3.5); print(len(D),len(E),'문→밖(아무 낙차)',D.get(s))
DA=np.array(list(D),float); EA=np.array(list(E),float); print('문 쪽 범위',DA.min(0),DA.max(0),'밖 쪽 범위',EA.min(0),EA.max(0))
from scipy.spatial import cKDTree as T; _,D35=w.go((1731,63,4847),3.5); X=np.array(list(D35),float); d,i=T(EA).query(X); o=np.argsort(d)[:12]; print('가장 가까운 두 자리(문 쪽 | 밖 쪽)'); [print('  ',X[j],EA[i[j]],round(d[j],1)) for j in o]
N=names(V); lad=np.argwhere(np.isin(N,['ladder','water','scaffolding','lever','stone_button','oak_door'])|np.char.endswith(N,'_door')|np.char.endswith(N,'_trapdoor')); c=collections.Counter(N[tuple(q)] for q in lad); print(c)
j=o[0]; p=X[j]; print('둘레'); 
for y in range(int(p[2])+3,int(p[2])-4,-1): print(y,[ ''.join('#' if w.hi[y-O[1],z-O[2],x-O[0]]>w.lo[y-O[1],z-O[2],x-O[0]] else '.' for x in range(int(p[0])-5,int(p[0])+6)) for z in range(int(p[1])-3,int(p[1])+4)])
q,_=걷기(V,O,(1760,-9,4937),{'p':(1731,63,4847)}); print('만든 사람 걸음 셈으로',q)
