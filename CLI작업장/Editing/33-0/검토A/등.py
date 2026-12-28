import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(890,1225,950,1320,-10,150); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_등줄이기','합_신전새얼굴','합_용암잇기'],chk=False); M=put(V,O,['합_등줄이기'])
import collections; c,_,_,_=load('합_등줄이기'); print('목록 범위',c.min(0),c.max(0))
G=['shroomlight','lantern','soul_lantern','magma_block','campfire','glowstone','sea_lantern','torch','wall_torch','jack_o_lantern','ochre_froglight','soul_campfire','redstone_lamp','candle','lava']
def z(A,q): n=names(A); return {g:int(((n==g)&q).sum()) for g in G if (n==g).any()}
# 마을: 목록 상자
q=np.zeros(V.shape,bool); lo,hi=c.min(0)-O,c.max(0)-O+1; q[lo[1]:hi[1],lo[2]:hi[2],lo[0]:hi[0]]=1
print('전',z(V,q)); print('후',z(M,q))
yy=np.histogram(c[:,1],bins=range(0,150,10)); print('목록 높이 분포',yy[0].tolist())
def stand(A):
    so=~(TT['air']|TT['plant']|TT['fluid'])[A]; s=np.zeros(A.shape,bool); s[1:-1]=so[:-2]&~so[1:-1]&~so[2:]&~TT['fluid'][A[1:-1]]; return s
W=np.load('_등_걷는칸.npy',allow_pickle=True); print('걷는칸 파일',W.shape,W.dtype,W[:2] if W.ndim==2 else '')
L0,L1=light(V),light(M)
W=W+0; o_=(796,6,976); p=np.c_[W[:,0]+o_[1]-O[1],W[:,1]+o_[2]-O[2],W[:,2]+o_[0]-O[0]]; ok=((p>=0)&(p<V.shape)).all(1); p=p[ok]; a,b1=L0[tuple(p.T)],L1[tuple(p.T)]; print('걷는 칸',len(p),'공기인 비율',float(TT['air'][V[tuple(p.T)]].mean()))
for n,h in(('전',a),('후',b1)): print(n,'평균',round(float(h.mean()),2),'빛0',int((h==0).sum()),'빛<4',round(float((h<4).mean()),3),'빛≥12',round(float((h>=12).mean()),3),'빛 분포',np.bincount(h,minlength=16).tolist())
# 걷기 이어짐이 막혔는지
np.save('검토A/_dummy.npy',0)
# 발광 몰림: 9x9x9 안 발광 블록(용암 빼고) 수
gl=np.isin(names(M),['shroomlight','lantern','magma_block','campfire','glowstone'])&q; d=ND.uniform_filter(gl.astype(np.float32),13)*13**3
for _ in range(12):
    i=np.unravel_index(np.argmax(d),d.shape); print('몰림',P(O,i),round(float(d[i]),0)); d[max(0,i[0]-10):i[0]+10,max(0,i[1]-14):i[1]+14,max(0,i[2]-14):i[2]+14]=0
# 떨어진 사슬·등: 사슬 끝에 아무것도 없는데 남은 것
n=names(M); ch=n=='iron_chain'; lone=ch.copy(); lone[1:-1]&=(TT['air'][M[2:]]) ; print('위가 빈 사슬',int((lone&~((names(V)=='iron_chain')&np.pad(TT['air'][V[2:]],((1,1),(0,0),(0,0))))).sum())); la=(n=='lantern'); hang=np.array(['hanging=true' in k for k in io.REG.keys]+[False])[M]&la; bad=hang.copy(); bad[:-1]&=TT['air'][M[1:]]; print('매달린 등 위가 빔',int(bad.sum())); st=la&~hang; bad=st.copy(); bad[1:]&=TT['air'][M[:-1]]; print('선 등 아래가 빔',int(bad.sum()),[P(O,p) for p in np.argwhere(bad)][:5])
