"""세계 서쪽 끝: x0에 닿은 바깥(x-1) 물·용암 근원을 돌로, x0에 흘러든 물은 비움 → 합_서끝2.npz"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
AR=Path(L.AR); c=[];b=[];a=[];K={}; k=lambda q:K.setdefault(q,len(K))
for r in range(12):
    if not (AR/f'r.-1.{r}.mca').exists(): continue
    V=C.load_box(AR,0,1,r*512,r*512+512,-17,200)[:,:,0]; W=C.load_box(AR,-1,0,r*512,r*512+512,-17,200)[:,:,0]; T=C.tables(); so=np.array(['level=0' in q for q in io.REG.keys]); fl=T['fluid'][V]&~so[V]; 
    for y,z in np.argwhere(fl): c.append((0,y-17,z+r*512)); b.append(k(io.REG.keys[V[y,z]])); a.append(k('minecraft:air'))
    for y,z in np.argwhere(T['fluid'][W]&(T['air'][V]|fl|T['plant'][V])): c.append((-1,y-17,z+r*512)); b.append(k(io.REG.keys[W[y,z]])); a.append(k('minecraft:stone'))
print('서끝',len(c)); np.savez_compressed('합_서끝2.npz',c=np.array(c,np.int32),b=np.array(b,np.int32),a=np.array(a,np.int32),keys=np.array(list(K)))
