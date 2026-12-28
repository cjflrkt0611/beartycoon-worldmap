"""세계 북쪽 끝 z0에 흘러내린 물·용암 기둥을 걷고 바깥(z-1) 옆면의 근원을 돌로 막음 → 합_북끝.npz"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections
AR=Path(L.AR); c=[];b=[];a=[]; K={}; k=lambda q:K.setdefault(io.REG.keys[int(q)],len(K)); AIR,ST=[int(ids(['minecraft:'+n])[0]) for n in('air','stone')]
for rx in range(0,11):
    if not (AR/f'r.{rx}.-1.mca').exists(): continue
    X=rx*512; A=C.load_box(AR,X,X+512,0,6,-17,200); B=C.load_box(AR,X,X+512,-3,0,-17,200); T=C.tables(); f=T['fluid'][A]&np.isin(np.array(io.REG.names),['water','lava'])[A]; so=np.array(['level=0' in q for q in io.REG.keys]); f&=~so[A]
    for y,z,x in np.argwhere(f): c.append((x+X,y-17,z)); b.append(k(A[y,z,x])); a.append(k(AIR))
    g=T['fluid'][B[:,2]]&(T['air'][A[:,0]]|f[:,0])
    for y,x in np.argwhere(g): c.append((x+X,y-17,-1)); b.append(k(B[y,2,x])); a.append(k(ST))
print('칸',len(c),collections.Counter(q[2] for q in c)); np.savez_compressed('합_북끝.npz',c=np.array(c,np.int32),b=np.array(b,np.int32),a=np.array(a,np.int32),keys=np.array(list(K)))
if __name__=='__main__':
    for n,bx in(('서',lambda r:(0,2,r*512,r*512+512)),('동',lambda r:(5998,6000,r*512,min(r*512+512,6000))),('남',lambda r:(r*512,min(r*512+512,6000),5998,6000))):
        t=0
        for r in range(12):
            try: V=C.load_box(AR,*bx(r),-17,120); t+=int(np.isin(np.array(io.REG.names),['water','lava'])[V].sum())
            except Exception as e: pass
        print(n,'끝 바다 위 물·용암',t)
