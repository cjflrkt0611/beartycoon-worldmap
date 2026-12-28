"""고원 둘레 전체에서 한 칸 오르내림만으로 이어지는 서는 칸 덩이. 굴 들머리를 막고 아래↔윗면이 이어지는지, 절벽 중간에 남은 계단 덩이가 있는지"""
from 공통검 import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
X0,X1,Z0,Z1,Y0,Y1=4230,5700,1250,2420,-40,190; H,Z,X=Y1-Y0,Z1-Z0,X1-X0; P=np.zeros((H,Z,X),bool); S=np.zeros_like(P); LD=np.zeros_like(P); t0=time.time()
for x in range(X0,X1,294):
    for z in range(Z0,Z1,293):
        for y,yy in((Y0,75),(75,Y1)):
            x2,z2=min(x+294,X1),min(z+293,Z1); V=rdw(x,x2,z,z2,y,yy); n=np.array(io.REG.names+['?']).astype(str); 
            car=np.char.endswith(n,'_carpet')|np.char.endswith(n,'_door')|np.char.endswith(n,'_fence_gate')|np.char.endswith(n,'_banner')|np.char.endswith(n,'_sign')|np.isin(n,['ladder','vine','lantern','torch','wall_torch','snow','iron_chain','cave_air','glow_lichen','cobweb','hanging_roots'])
            p=E(V)|car[V]; bad=np.isin(n,['water','lava','campfire'])|np.char.endswith(n,'_fence')|np.char.endswith(n,'_wall'); s=~p&~TT['tree'][V]&~bad[V]
            sl=np.s_[y-Y0:yy-Y0,z-Z0:z2-Z0,x-X0:x2-X0]; P[sl]=p; S[sl]=s; LD[sl]=np.isin(n,['ladder'])[V]
print('읽음',round(time.time()-t0)); np.savez_compressed('검토/_칸.npz',P=np.packbits(P),S=np.packbits(S),L=np.packbits(LD),sh=P.shape)
