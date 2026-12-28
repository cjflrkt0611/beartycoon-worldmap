import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(3050,3190,3155,3290,60,150); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_분수깃발'])
nn=names(N); w=np.char.endswith(nn,'_wool')|np.char.endswith(nn,'_banner')
for lab,A in(('전',V),('후',N)):
    q=names(A); w=np.char.endswith(q,'_wool')|np.char.endswith(q,'_banner'); l,k=ND.label(w,np.ones((3,3,3))); print(lab,'양털·깃발 칸',int(w.sum()),'덩이',k)
    if lab=='후':
        for i,s in enumerate(ND.find_objects(l)):
            m=l[s]==i+1; print('  ',int(m.sum()),'x',s[2].start+O[0],s[2].stop+O[0]-1,'y',s[0].start+O[1],s[0].stop+O[1]-1,'z',s[1].start+O[2],s[1].stop+O[2]-1,sorted(set(q[s][m].tolist())))
