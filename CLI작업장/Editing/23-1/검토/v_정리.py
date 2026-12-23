"""(읽기만) 고칠 칸 정리: 8호 '막힌 길 열기' 칸, 가문비가 잘못 든 벽 칸(박공 창 밑이 아닌 곳)"""
from cm import *; from scipy import ndimage as ND
c=json.load(open(WS/'Editing/16-0/소재다시/영묘던전_칸.json',encoding='utf8')); c=c['칸'] if isinstance(c,dict) else c
print('무엇',collections.Counter(t['무엇'] for t in c).most_common(60))
q=[t for t in c if t['무엇']=='막힌 길 열기']; g=collections.defaultdict(list)
for t in q: g[t['x']].append((t['y']-80,t['z']))
print('막힌 길 열기',len(q),{x:(len(v),min(v),max(v)) for x,v in sorted(g.items())})
V=C.load_box(L.AR,2917,2918,1302,1303,0,10)[:,0,0]; print('뜬 낙엽 열',[io.REG.keys[i][10:] for i in V])
n0=lambda s:s.split('[')[0][10:]
for no in NOS:
    b=E[no]['box']; S={q[:3] for q in LIST if (n0(q[3]),n0(q[4]))==('dark_oak_planks','spruce_planks') and b['x1']-4<=q[0]<=b['x2']+4 and b['z1']-4<=q[2]<=b['z2']+4}
    y=collections.Counter(p[1] for p in S); print(no,NAMES[no],'가문비',len(S),dict(sorted(y.items())))
    w=World(no,'후'); lab,k=ND.label(np.array([[[ (X+w.o[0],Y+w.o[1],Z_+w.o[2]) in S for X in range(w.sh[2])] for Z_ in range(w.sh[1])] for Y in range(w.sh[0])]),np.ones((3,3,3)))
    for i,s in enumerate(ND.find_objects(lab),1): print('   ',int((lab[s]==i).sum()),(s[2].start+w.o[0],s[0].start+w.o[1],s[1].start+w.o[2]),(s[2].stop-1+w.o[0],s[0].stop-1+w.o[1],s[1].stop-1+w.o[2]))
