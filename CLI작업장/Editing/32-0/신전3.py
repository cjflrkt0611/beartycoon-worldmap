"""신전 마무리·검사: 이음·받침·뜬 것·용암·걷기·빛 → 합_용암신전.npz"""
from 도구 import *; t0=time.time()
V,O=rd('_신전_다.npz'); H,Z,X=V.shape; A=rdw(O[0],O[0]+X,O[2],O[2]+Z,O[1],O[1]+H); ch=V!=A
print('울타리 이음',connect(V,ch)); print('용암 막음',lava(V,A)); print('받침 없는 것',support(V,V!=A)); print('뜬 덩이',loose(V,V!=A))
xx0=np.arange(X)+O[0]; yy0=(np.arange(H)+O[1])[:,None,None]; keep=np.broadcast_to((xx0[None,None,:]>=981)|(yy0>=96),V.shape)|(TT['art'][A]&(V!=A)); V[keep]=A[keep]
src=lut(lambda i:io.REG.names[i]=='lava' and io.REG.props[i].get('level')=='0',V)&(V!=A); 
for ax in(1,2):
    for sg in(1,-1): V[np.roll(src,sg,ax)&TT['air'][V]]=io.REG.get('smooth_basalt')
connect(V,V!=A)
n=names(V); 
lv=n=='lava'; src=lut(lambda i:io.REG.names[i]=='lava' and io.REG.props[i].get('level')=='0',V); a=n=='air'; sp=np.zeros_like(a)
for ax in(1,2):
    for sg in(1,-1): sp|=np.roll(src,sg,ax)&a
dn=np.zeros_like(a); dn[:-1]=src[1:]&a[:-1]; chg=V!=A; print('용암 옆 빈칸',int((sp&ND.binary_dilation(chg)).sum()),'용암 아래 빈칸',int((dn&ND.binary_dilation(chg)).sum()),[tuple(int(q) for q in (c+O[0],y+O[1],z+O[2])) for y,z,c in np.argwhere((sp|dn)&ND.binary_dilation(chg))[:12]])
# 걷기: 대장간굴 (985,1106) 에서
P0=(985,1106); k=[y for y in range(1,H-2) if V[y,P0[1]-O[2],P0[0]-O[0]]==AIR and V[y-1,P0[1]-O[2],P0[0]-O[0]]!=AIR][0]; D,st=walk(V,(k,P0[1]-O[2],P0[0]-O[0]))
def dist(x,y,z,r=2):
    s=np.s_[max(0,y-O[1]-r):y-O[1]+r+1,z-O[2]-r:z-O[2]+r+1,x-O[0]-r:x-O[0]+r+1]; q=D[s]; return int(q[q>=0].min()) if (q>=0).any() else -1
for t,x,y,z in(('돌문 안',974,63,1115),('전망턱',921,42,1126),('다리 앞',925,25,1095),('섬',890,26,1095),('신전 입',878,31,1095),('홀',862,31,1095),('다리 건너',842,31,1095),('성소',832,31,1095),('제단 둘레',824,31,1101)): print(t,dist(x,y,z),end=' | ')
print()
E_=(xx:=np.arange(X)+O[0])
def glow(V,D):
    # 어두운 걷는 칸 둘레 바닥에 빛나는 돌(불씨 틈)을 드문드문 박음
    nat=np.isin(names(V),['stone','smooth_basalt','basalt','blackstone','tuff','andesite','deepslate','dripstone_block','magma_block','cobbled_deepslate','polished_blackstone_bricks','cracked_polished_blackstone_bricks','polished_blackstone','deepslate_tiles','red_nether_bricks','polished_deepslate']); r=np.random.default_rng(9); tot=0
    for it in range(14):
        L=light(V); w=(D>=0)&(xx[None,None,:]<978)&(L==0); q=np.argwhere(w)
        if not len(q): break
        r.shuffle(q); keep=[]
        for p in q:
            if all(np.abs(p-k).sum()>15 for k in keep): keep.append(p)
        for y,z,x in keep:
            best=None
            for dz in range(-2,3):
                for dx in range(-2,3):
                    zz_,xx_=z+dz,x+dx
                    if D[y,zz_,xx_]>=0 and nat[y-1,zz_,xx_]:
                        edge=int((~TT['air'][V[y,zz_-1:zz_+2,xx_-1:xx_+2]]).sum()); c=(-edge,abs(dz)+abs(dx))
                        if best is None or c<best[0]: best=(c,zz_,xx_)
            if best: V[y-1,best[1],best[2]]=io.REG.get('shroomlight'); tot+=1
    print('불씨 돌',tot)
glow(V,D)
L=light(V); w=(D>=0)&(xx[None,None,:]<978)
print('걷는 칸',int(w.sum()),'어두운(빛 0)',int((w&(L==0)).sum()),'빛 1~3',int((w&(L>0)&(L<4)).sum())); q=np.argwhere(w&(L==0)); np.save('_신전_어둠.npy',q+[O[1],O[2],O[0]]); print([tuple(int(v) for v in (c+O[0],y+O[1],z+O[2])) for y,z,c in q[::max(1,len(q)//12)]])
from 신전거죽 import crust; crust(V,O,A); yq,zq,xq=np.nonzero(TT['art'][A]&(V!=A)); print('인공 자리',[(int(c+O[0]),int(y+O[1]),int(z+O[2]),nx(A[y,z,c]),nx(V[y,z,c])) for y,z,c in zip(yq,zq,xq)])
np.savez_compressed('_신전_라.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); listing('합_용암신전',V,O); print(round(time.time()-t0,1))
