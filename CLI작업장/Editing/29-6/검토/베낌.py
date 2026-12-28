"""베낀 가구류(절벽 속), 같은 모양 되풀이(천막·집·나무), 운석 줄무늬 방향"""
from 공검 import *
N0=None
def box(x0,x1,z0,z1,y0,y1): return ld('후',x0,x1,z0,z1,y0,y1),ld('전',x0,x1,z0,z1,y0,y1)
FUR=['barrel','chest','hay_block','acacia_fence','acacia_slab','acacia_planks','acacia_log','stripped_acacia_log','clay','white_wool','orange_wool','yellow_wool','cyan_wool','red_wool','brown_wool','sandstone_slab','crafting_table','decorated_pot','melon','pumpkin','jungle_log','jungle_wood','lantern','farmland','ladder','mud_brick_wall','smooth_sandstone','cut_sandstone','chiseled_sandstone','mud_bricks','mud_brick_slab','smooth_sandstone_slab']
for n,b in dict(길1=(5180,5380,2940,3110,-24,66),길2=(4290,4510,3680,3900,-24,72),길3=(4360,4600,2740,2940,-24,66)).items():
    V,A=box(*b); N=names(); ter=np.char.endswith(N,'terracotta')|np.isin(N,['stone','red_sand','sand','sandstone']); air=N=='air'; tc=ND.uniform_filter(ter[V].astype(np.float32),5); ac=ND.uniform_filter(air[V].astype(np.float32),3); m=np.isin(N,FUR)[V]&(A!=V); bur=m&(ac<.02); q=np.argwhere(bur&~np.isin(N,['smooth_sandstone','cut_sandstone','mud_bricks','mud_brick_slab','smooth_sandstone_slab'])[V]); print(n,'새 가구류 중 사방이 막힌 것',len(q),[((int(p[2])+b[0],int(p[0])+b[4],int(p[1])+b[2]),str(N[V[tuple(p)]])) for p in q[:12]]); q=np.argwhere(m&(tc>.5)&~np.isin(N,['smooth_sandstone','cut_sandstone','mud_bricks','mud_brick_slab','smooth_sandstone_slab'])[V]); print('   바위에 박힌(5칸 안 바위 50%↑)',len(q),[((int(p[2])+b[0],int(p[0])+b[4],int(p[1])+b[2]),str(N[V[tuple(p)]])) for p in q[:14]])
    q=np.argwhere(m&(tc>.55)&np.isin(N,['smooth_sandstone','cut_sandstone','mud_bricks','mud_brick_slab','smooth_sandstone_slab'])[V]); print('   바위 속 벽돌·사암',len(q),[((int(p[2])+b[0],int(p[0])+b[4],int(p[1])+b[2]),str(N[V[tuple(p)]])) for p in q[::max(1,len(q)//12)][:12]])
# 되풀이: 바람 천막
def shapes(b,nm,mn):
    V,A=box(*b); N=names(); m=np.isin(N,nm)[V]&(A!=V); l,k=ND.label(m,np.ones((3,3,3))); L_=[]
    for i,s in enumerate(ND.find_objects(l),1):
        g=l[s]==i
        if g.sum()<mn: continue
        forms=[np.ascontiguousarray(f).tobytes()+bytes(str(f.shape),'utf8') for r in range(4) for f in (np.rot90(g,r,(1,2)),np.rot90(g,r,(1,2))[:,:,::-1])]; L_.append((min(forms),int(g.sum()),g.shape,(s[2].start+b[0],s[0].start+b[4],s[1].start+b[2])))
    return L_
R=[]
for b in((4310,4710,1750,2130,118,175),(4580,4860,1330,1660,125,185),(5260,5600,1340,1730,120,185),(5240,5600,1930,2310,118,180),(4880,5270,2090,2400,100,170),(4730,5440,1540,2050,140,215)): R+=shapes(b,['white_wool','light_gray_wool','light_blue_wool','orange_wool','yellow_wool','light_blue_wool'],60)
c=collections.Counter(r[0] for r in R); print('바람 천 덩이(60칸↑)',len(R),'서로 다른 모양',len(c),'되풀이',sorted(c.values(),reverse=True)[:8]); print([(r[1],r[2],r[3]) for r in R][:40])
V,A=box(2640,2960,1420,1700,-60,30); 
# 나무 모양 되풀이(황혼): 새 나무 = 새 줄기+잎 덩이
R=[]
for b in((1970,2160,890,1540,-20,60),(1970,2580,1520,2060,-20,60),(2560,3470,1880,2060,-20,80)):
    V,A=box(*b); N=names(); wd=np.char.endswith(N,'_wood')|np.char.endswith(N,'_log'); m=wd[V]&~wd[A]; l,k=ND.label(m,np.ones((3,3,3)))
    for i,s in enumerate(ND.find_objects(l),1):
        g=l[s]==i
        if g.sum()<20: continue
        R.append((min(np.ascontiguousarray(f).tobytes()+bytes(str(f.shape),'utf8') for r in range(4) for f in (np.rot90(g,r,(1,2)),np.rot90(g,r,(1,2))[:,:,::-1])),int(g.sum()),(s[2].start+b[0],s[1].start+b[2])))
c=collections.Counter(r[0] for r in R); print('황혼 새 줄기 덩이',len(R),'서로 다른 모양',len(c),'많이 되풀이',sorted(c.values(),reverse=True)[:12]); 
P=np.array([r[2] for r in R]); from scipy.spatial import cKDTree; dd=cKDTree(P).query(P,2)[0][:,1]; same=collections.defaultdict(list); [same[r[0]].append(r[2]) for r in R]; print('가장 가까운 같은 나무 거리',sorted(round(float(cKDTree(np.array(v)).query(np.array(v),2)[0][:,1].min()),1) for v in same.values() if len(v)>1)[:12])
