import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
g=load('ground',False); gn=load('gname',False); f=load('fluid',False); b4=load('biome4',False)
land = f <= g
res={}
for r,(x0,z0,x1,z1) in REG.items():
    s=(slice(z0,z1),slice(x0,x1)); m=land[s]; v=gn[s][m]
    c=np.bincount(v[v>=0],minlength=len(BL)); tot=c.sum()
    top=[(BL[i],round(100*c[i]/tot,1)) for i in np.argsort(-c)[:10] if c[i]>0]
    bb=b4[z0//4:z1//4,x0//4:x1//4]; bc=np.bincount(bb[bb>=0],minlength=len(BI)); bt=bc.sum()
    tb=[(BI[i],round(100*bc[i]/bt,1)) for i in np.argsort(-bc)[:6] if bc[i]>0]
    hh=g[s][m]
    res[r]=dict(land=int(tot), water=round(100*(1-m.mean()),1), blocks=top, biomes=tb, h=[int(np.percentile(hh,p)) for p in (5,50,95)]+[int(hh.max())])
    print(r, res[r])
json.dump(res,open(A/'comp.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
