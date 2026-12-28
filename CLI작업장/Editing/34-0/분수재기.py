"""새벽녘 분수: 뜬 블록, 반블록 위에 얹힌 블록, 받침 없는 것 세기(읽기만)"""
from 공 import *
b=(3068,3166,3170,3268,74,150); V=rdw(*b); O=(b[0],b[4],b[2]); K=np.array(io.REG.keys+['?']).astype(str); N_=np.array([k.split('[')[0].replace('minecraft:','') for k in K]); nm=N_[V]; k_=K[V]
if len(sys.argv)>1: V=put(V,O,sys.argv[1].split(',')); K=np.array(io.REG.keys+['?']).astype(str); N_=np.array([k.split('[')[0].replace('minecraft:','') for k in K]); nm=N_[V]; k_=K[V]
air=np.isin(nm,['air','cave_air']); wat=nm=='water'; plant=TT['plant'][V]
ii,jj=np.mgrid[:V.shape[1],:V.shape[2]]; R=np.hypot(jj+O[0]-3117,ii+O[2]-3219); inr=(R<=44)[None]
slab=np.char.find(nm,'_slab')>=0; bot=slab&(np.char.find(k_,'type=bottom')>=0); top=slab&(np.char.find(k_,'type=top')>=0)
ob=np.zeros_like(bot); ob[1:]=bot[:-1]&~air[1:]; ob&=inr
print('반블록(아래쪽) 바로 위에 무언가',int(ob.sum()),collections.Counter(nm[ob].tolist()).most_common(40))
sol=~(air|wat|plant); l,n=ND.label(sol); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); fl=sol&~np.isin(l,e)&inr; l2,n2=ND.label(fl,np.ones((3,3,3)))
print('면으로 안 이어진 블록',int(fl.sum()),'덩이',n2)
for i,s in enumerate(ND.find_objects(l2),1):
    w=l2[s]==i; q=np.argwhere(w)[0]; print('  ',int(w.sum()),'x',s[2].start+O[0],'y',s[0].start+O[1],'z',s[1].start+O[2],'반지름',round(float(R[s[1].start,s[2].start])),collections.Counter(nm[s][w].tolist()).most_common(3))
    if i>45: break
np.savez_compressed('_분수.npz',ob=ob,fl=fl)

# 층별 재질과 벽·울타리류, 반블록 위 난간, 옆만 붙은 블록
print('반블록 위 무언가 자리',[(int(k[2]+O[0]),int(k[0]+O[1]),int(k[1]+O[2]),str(nm[tuple(k)])) for k in np.argwhere(ob)][:80])
und=np.zeros_like(sol); und[1:]=sol[1:]&(air|wat|plant)[:-1]; und&=inr&(R<=30)[None]; print('밑이 빈 블록(반지름 30)',int(und.sum()),collections.Counter(nm[und].tolist()).most_common(40))
