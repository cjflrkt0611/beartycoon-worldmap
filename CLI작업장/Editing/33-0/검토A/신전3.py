import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(796,960,1040,1150,0,110); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_신전새얼굴']); n=names(N); nv=names(V); kk=np.array(io.REG.keys+['?'])
y,z,x=40-O[1],1095-O[2],865-O[0]; print('담 전/후',kk[V[y,z,x]],kk[N[y,z,x]]); s=np.s_[y-2:y+3,z-2:z+3,x-2:x+3]; [print(P(O,(p[0]+y-2,p[1]+z-2,p[2]+x-2)),nv[s][tuple(p)],'→',n[s][tuple(p)]) for p in np.argwhere(nv[s]!='air')]
# 신전 밖에서 곰 모양 남은 것: 마을 전체에서 곰 상(뼈·코 장식) 찾기는 이름표로
q=np.isin(n,['bone_block','quartz_slab','black_concrete']); print('상자 안 뼈·검은 콘크리트',int(q.sum()),[P(O,p) for p in np.argwhere(q)][:8])
E=[('성소 정면',(838,34,1095),(816,40,1095),70),('성소 심장 가까이',(827,33.6,1104),(817,38,1095),85),('지붕 뒤쪽',(850,72,1110),(872,58,1095),80),('들머리 계단',(893,30,1084),(872,40,1100),85)]
eyes(N,O,E,'_검토A_7성소.png')
