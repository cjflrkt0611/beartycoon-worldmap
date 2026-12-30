from 틀 import *
b=(5010,5115,1725,1835,196,262); O=(b[0],b[4],b[2]); V=rdw(*b); n=names(V); so=TT['air'][V]|TT['plant'][V]
top=np.array([[max((y for y in range(V.shape[0]) if not so[y,z,x]),default=-1) for x in range(V.shape[2])] for z in range(V.shape[1])])+O[1]
print('윗면 높이-200, x',b[0],'부터')
for z in range(1745-O[2],1805-O[2]): print(z+O[2],' '.join('%2d'%(top[z,x]-200) for x in range(5036-O[0],5090-O[0])))
q=n[205-O[1]:240-O[1],1750-O[2]:1800-O[2],5035-O[0]:5090-O[0]]; print(collections.Counter(q.ravel().tolist()).most_common(26))
찍기(V,O,[('남쪽 멀리',(5062.,215.,1815.),(5062.,214.,1772.),75),('북쪽 멀리',(5062.,215.,1737.),(5062.,214.,1772.),75),('위',(5062.,255.,1790.),(5062.,205.,1772.),75),('북동',(5090.,214.,1745.),(5062.,212.,1772.),75)],'_제단5.jpg',None,2,(720,450))
