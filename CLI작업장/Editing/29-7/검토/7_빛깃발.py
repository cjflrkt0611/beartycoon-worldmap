from 공 import *; import 빛 as LI, 걷기 as K
V,O=load(12); A,_=load(12,'전'); T=tabs(); N=names(); d=np.load('_걷기.npz'); st,F,B,h=d['st'],d['F'],d['B'],d['h']; ok=F&B; ch=A!=V
L=LI.light(V); PP=np.load('_길.npy')
lp=[int(L[tuple(p)]) for p in PP]; print('길 빛',lp,'최소',min(lp))
full=T['full']; pas=T['pas']; sp=np.zeros(V.shape,bool); 
tops=full|tab(lambda n,p:n.endswith('_slab') and p.get('type') in('top','double')); sp[1:-1]=tops[V[:-2]]&pas[V[1:-1]]&pas[V[2:]]; sp&=~tab(lambda n,p:n.endswith('_leaves'))[np.roll(V,1,0)]
zz,xx=np.mgrid[O[2]:O[2]+V.shape[1],O[0]:O[0]+V.shape[2]]; D=np.hypot(xx-4938,zz-1938)
for t,m in(('꼭대기 바닥',(D<6)[None]&(np.arange(V.shape[0])[:,None,None]+O[1]==183)),('돌무지 반지름25',(D<25)[None])):
    q=sp&m; print(t,'설 자리',int(q.sum()),'빛0',int((q&(L==0)).sum()),'최소',int(L[q].min()),'평균',round(float(L[q].mean()),1))
q=sp&(L==0)&(D<22)[None]&F; print('닿는 빛0',int(q.sum()),[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(q)][:30])
print('불가 둘레 빛',[int(L[165-O[1],z-O[2],x-O[0]]) for x,z in((4911,1945),(4908,1945),(4915,1941),(4906,1941))])
lan=[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(tab(lambda n,p:n in('lantern','campfire'))[V])]; print('등',len(lan),lan)
# 깃발·천 아래 틈
wo=tab(lambda n,p:n.endswith('_wool'))[V]; gsol=~pas[V]&~wo; G=np.where(gsol.any(0),V.shape[0]-1-np.argmax(gsol[::-1],0),0)
low=np.where(wo.any(0),np.argmax(wo,0),999); gap=low-G-1; 
# 땅 위 0~1칸(몸에 닿음), 2칸(머리 스침)
m=(gap>=0)&(gap<=2)&(low<999); print('천 밑 틈 0/1/2칸 열',[int(((gap==k)&(low<999)).sum()) for k in(0,1,2,3)]); l,k=ND.label(m,np.ones((3,3)))
for i in range(1,k+1): q=np.argwhere(l==i); print('  낮은 천',len(q),'칸',[(int(x+O[0]),int(low[z,x]+O[1]),int(z+O[2]),int(gap[z,x])) for z,x in q[:8]])
inn=wo.any(0)&(low<=G); print('천이 땅/돌 위쪽보다 낮음(기둥·돌에 겹침)',int(inn.sum()),[(int(x+O[0]),int(low[z,x]+O[1]),int(z+O[2]),str(N[V[G[z,x],z,x]])) for z,x in np.argwhere(inn)][:20])
# 천이 옛 나무나 돌담에 닿나
tr=tab(lambda n,p:n.endswith(('_leaves','_log','_wood')) and not n.startswith('stripped'))[V]; print('천이 나무에 맞닿은 칸',int((wo&ND.binary_dilation(tr)).sum()),[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(wo&ND.binary_dilation(tr))][:10])
# 길 위 머리틈: 길 칸들 위 천
# 끝기둥
po=tab(lambda n,p:n=='stripped_spruce_log' and p.get('axis')=='y')[V]&ch
l,k=ND.label(po)
for i,o in enumerate(ND.find_objects(l),1):
    y,z,x=o; zz_,xx_=z.start,x.start; b=y.start; print('기둥',(xx_+O[0],b+O[1],zz_+O[2]),'길이',y.stop-y.start,'밑',N[V[b-1,zz_,xx_]],'밑둘레 돌',int(sum(not pas[V[b,zz_+i,xx_+j]] for i in(-1,0,1) for j in(-1,0,1))-1),'위',N[V[y.stop,zz_,xx_]],'거리',round(float(D[zz_,xx_]),1),'각',round(float(np.degrees(np.arctan2(zz_+O[2]-1938,xx_+O[0]-4938)))))
