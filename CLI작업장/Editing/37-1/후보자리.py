"""일터 블록 곁에 사람이 설 수 있는 칸 찾기. python 후보자리.py <이름> [x z r]  (x z r을 주면 정본에서 그 둘레를 읽음)"""
from 공용 import *
import scipy.ndimage as ND
BAD=('slab','stairs','fence','wall','pane','bars','door','carpet','lantern','chain','rod','candle','banner','sign','button','lever','torch','head','skull','pot','rail','ladder','vine','leaves','bed','path','farmland','campfire','anvil','cauldron','hopper','lectern','stonecutter','grindstone','bell','brewing','chest','coral','fan','egg','dripstone','snow','web','cactus','bamboo','composter','rack','shelf_','light','water','lava','kelp','seagrass','lichen','scaffolding','roots')
WORK=('campfire','furnace','blast_furnace','smoker','crafting_table','anvil','loom','cartography_table','brewing_stand','barrel','chest','lectern','bookshelf','composter','cauldron','water_cauldron','bell','farmland','stonecutter','grindstone','smithing_table','fletching_table','hay_block')
def grid(V,nm):
    full=np.array([not any(b in k for b in BAD) or k in('snow_block','light_gray_concrete') or k.endswith('_leaves')*0 for k in nm]+[False]); T=lambda k:TT[k][V]
    air=(T('air')|T('plant'))&~T('fluid'); sol=np.array(full)[V]&~air&~T('fluid')&~T('tree'); st=np.zeros_like(sol); st[1:-1]=sol[:-2]&air[1:-1]&air[2:]
    return air,sol,st
def load(n,a):
    from 마을읽기 import S
    x,z,r=map(int,a) if a else S[n]; V=rdw(x-r,x+r,z-r,z+r,-64,320); return V,(x-r,-64,z-r),np.array(io.REG.names).astype(str)
if __name__=='__main__':
    n=sys.argv[1]; V,O,nm=load(n,sys.argv[2:]); air,sol,st=grid(V,nm)
    near=ND.uniform_filter(st.astype(np.float32),(3,7,7))*147; sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0)
    nn=np.array(list(nm)+['?']); print('##',n,O)
    for w in WORK:
        P=np.argwhere((nn==w)[V]); R=[]
        for y,z,x in P:
            for dy in (0,-1,1):
                for dz,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    a,b,c=y+dy,z+dz,x+dx
                    if 0<a<V.shape[0]-3 and 4<=b<V.shape[1]-4 and 4<=c<V.shape[2]-4 and st[a,b,c] and near[a,b,c]>=12: R.append((round(float(near[a,b,c])),(int(c)+O[0],int(a)+O[1],int(b)+O[2]),(int(x)+O[0],int(y)+O[1],int(z)+O[2]),'밖' if sky[a,b,c] else '안'))
        R.sort(reverse=True); K=[]
        for r in R:
            if all(max(abs(r[1][i]-k[1][i]) for i in (0,2))>14 for k in K): K.append(r)
        if K: print(w,' '.join(f'{r[1]}→{r[2]}{r[3]}{r[0]}' for r in K[:9]))
