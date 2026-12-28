from 도구 import *
b=(3050,3180,3155,3285,60,150); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); s=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,k=ND.label(s,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; m=sz.argmax()
for i,o in enumerate(ND.find_objects(lb),1):
    if i!=m and sz[i]<400: q=lb[o]==i; print(sz[i],'x',o[2].start+O[0],o[2].stop+O[0]-1,'y',o[0].start+O[1],o[0].stop+O[1]-1,'z',o[1].start+O[2],o[1].stop+O[2]-1,dict(collections.Counter(n[o][q].tolist())))
w=np.char.endswith(n,'_wool'); l6,k6=ND.label(w); 
for i,o in enumerate(ND.find_objects(l6),1):
    q=l6[o]==i; 
    if q.sum()<=8:
        r=tuple(slice(max(0,a.start-1),a.stop+1) for a in o); print('작은 양털',int(q.sum()),'x',o[2].start+O[0],'y',o[0].start+O[1],'z',o[1].start+O[2],n[o][q][0],'둘레',sorted(set(n[r].ravel().tolist())-{'air'})[:8])
