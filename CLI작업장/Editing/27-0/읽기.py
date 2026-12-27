"""27-0 피라미드: 정본에서 읽어(읽기만) 지금_피라미드.npz, 상자·불·물·스포너 자리와 방별 크기"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections
ED2=Path(__file__).resolve().parent; CX,CZ=4968,3493; b=(CX-170,CX+171,CZ-170,CZ+171,-64,200)
V=C.load_box(Path(L.AR),*b); u,i=np.unique(V,return_inverse=True); np.savez_compressed(ED2/'지금_피라미드.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
N=np.array(io.REG.names); G=N[V]
for n in ('chest','trapped_chest','barrel','spawner','trial_spawner','ladder','soul_lantern','lantern','soul_campfire','campfire','water','cobweb','gold_block','skeleton_skull','command_block','redstone_wire','oak_sign','stone_pressure_plate','lever','iron_door'):
    q=np.argwhere(G==n)
    if len(q): print(n,len(q),[(int(x-170),int(y-64),int(z-170)) for y,z,x in q[:16]])
T=C.tables(); air=T['air'][V]
print('가운데 세로줄(0,z=0)',[ (int(y)-64) for y in np.nonzero(np.diff(air[:,170,170].astype(int)))[0]]); print('남문 앞 땅', int(np.nonzero(~air[:,170+165,170])[0].max())-64)
print(collections.Counter(G[:, 100:240,100:240][~air[:,100:240,100:240]].ravel().tolist()).most_common(25))
