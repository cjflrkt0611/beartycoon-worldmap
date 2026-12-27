"""고목 한 그루(줄기+이어진 잎+빛 줄기)를 골라냄(읽기만). → 고목덩이.npz (mask bits), 재료 셈, 둘레와 닿는 것"""
import sys,time; from 그림도구 import *; from collections import Counter; t0=time.time()
d=np.load('지금_고목.npz'); k=ids(d['keys']); V=k[d['v']]; O=(640,-64,2520); NM=np.array(io.REG.names); N=NM[V]
W_=np.unpackbits(np.load('_고목줄기.npy'))[:V.size].reshape(V.shape).astype(bool)
leaf=np.isin(N,['dark_oak_leaves','oak_leaves','spruce_leaves','jungle_leaves','azalea_leaves','flowering_azalea_leaves']); Y=np.arange(V.shape[0])-64
# 잎: 줄기에서 잎을 따라 번짐, 고목 잎은 Y70 위만
L_=leaf&(Y>=62)[:,None,None]; lab,n=ND.label(L_|(W_&(Y>=50)[:,None,None])); c=np.bincount(lab.ravel()); c[0]=0; top=np.unique(lab[W_&(Y>=50)[:,None,None]]); cnt=c[top]; crown=np.isin(lab,top[cnt>2000])&leaf
print('잎',int(crown.sum()),Counter(N[crown]).most_common(5)); p=np.argwhere(crown); print('잎 범위 x',p[:,2].min()+640,p[:,2].max()+640,'z',p[:,1].min()+2520,p[:,1].max()+2520,'y',p[:,0].min()-64,p[:,0].max()-64,round(time.time()-t0))
tree=W_|crown; near=ND.binary_dilation(W_,iterations=2)&~tree; print('줄기 곁 다른 블록',Counter(N[near]).most_common(25))
gl=np.char.find(N,'glass')>=0; gl|=np.isin(N,['glowstone','sea_lantern','ochre_froglight','pearlescent_froglight','verdant_froglight','shroomlight','magma_block','amethyst_block']); lt=near&gl; print('빛',int(lt.sum()))
np.savez_compressed('고목덩이.npz',w=np.packbits(W_),c=np.packbits(crown),l=np.packbits(lt),sh=V.shape)
# 땅 위 뿌리 자리
g=np.load('_땅_엘프.npy'); base=W_[(Y>=-20)&(Y<=0)].any(0); q=np.argwhere(base); print('밑동 범위',q[:,1].min()+640,q[:,1].max()+640,q[:,0].min()+2520,q[:,0].max()+2520,int(base.sum())); cr=crown.any(0)|W_.any(0); print('그늘 칸',int(cr.sum()))
T0=W_[24+64]; q=np.argwhere(T0); print('Y24 줄기',q[:,1].min()+640,q[:,1].max()+640,q[:,0].min()+2520,q[:,0].max()+2520)
D=[(e['번호'],e['이름'],e['자리'],e['크기']) for e in __import__('json').load(open('../../QA/22-8/건물재기.json',encoding='utf8')) if e['번호'] in range(30,38) or e['번호']==44]
for a in D: x,y,z=a[2]; print(a, '나무 안' if 640<=x<1360 and 2520<=z<3180 and cr[z-2520,x-640] else '')
