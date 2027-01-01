from 읽기 import *
p=P('6나'); o=np.load('검토/바이옴_6나.npy'); sn=p.T(lambda n,q:n in('snow','snow_block'))[p.V].any(0); z,x=np.nonzero(sn); print('눈 쌓인 열',len(z),'x',x.min()+p.O[0],x.max()+p.O[0],'z',z.min()+p.O[2],z.max()+p.O[2])
from scipy.spatial import cKDTree
w=np.argwhere(p.F['wat']); d,i=cKDTree(np.c_[z,x]).query(w); j=int(np.argmin(d)); print('물에서 눈 쌓인 열까지 가장 가까움',round(float(d[j]),1),'물',(int(w[j][1])+p.O[0],int(w[j][0])+p.O[2]),'눈',(int(x[i[j]])+p.O[0],int(z[i[j]])+p.O[2]))
nn=json.load(open('검토/바이옴이름_6나.json')); k=nn.index('minecraft:snowy_taiga'); m=(o==k)&p.F['wat']; LV=p.F['LV']-p.O[1]; zz,xx=np.nonzero(m); t=p.nm[p.N[LV[zz,xx],zz,xx]]; up=p.nm[p.N[LV[zz,xx]+1,zz,xx]]; print('눈 타이가 수면 재질',{a:int((t==a).sum()) for a in set(t.tolist())},'수면 위',{a:int((up==a).sum()) for a in set(up.tolist())}); print('낚시 자리 바이옴',[(int(a),int(c)) for a,b,c in p.F['PI']],[nn[v] if v>=0 else '-' for v in [o[1680-p.O[2],5535-p.O[0]],o[1692-p.O[2],5498-p.O[0]]]])
