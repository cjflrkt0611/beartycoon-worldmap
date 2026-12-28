import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; import collections
V,O=rd('안_고목숲길.npz'); A,_=rd('_고목지금.npz'); ch=V!=A; NA,NV=Nm(A),Nm(V); X0,Y0,Z0=O
TT=C.tables(); a=A[ch]; v=V[ch]; nat=(TT['air']|TT['plant']|TT['tree'])[a]|np.isin(NM[a],['grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt','leaf_litter','moss_carpet','vine','stone','mossy_cobblestone','cobblestone'])
print('바뀐',int(ch.sum()),'자연물 아닌 것 바뀜',collections.Counter(NM[a[~nat]].tolist())); P_=np.argwhere(ch)[~nat][:12]; print([(int(x+X0),int(y+Y0),int(z+Z0),NM[A[y,z,x]],NM[V[y,z,x]]) for y,z,x in P_])
tr=(NA.end(('_log','_wood'))&ch); print('줄기 바뀜',collections.Counter(zip(NM[A[tr]].tolist(),NM[V[tr]].tolist())).most_common(6))
print('자작',int(NV.isin(['birch_log','birch_leaves','birch_wood']).sum()),'유리·조명 늘어남',{k:int((V==i).sum()-(A==i).sum()) for i,k in enumerate(NM) if ('glass' in k or 'froglight' in k or k in('glowstone','sea_lantern','lantern','shroomlight')) and (V==i).sum()!=(A==i).sum()})
S8=np.ones((3,3,3)); l,n=ND.label(solidmask(V),S8); z=np.bincount(l.ravel()); z[0]=0; m=z.argmax(); fl=(l>0)&(l!=m); print('안 이어진 덩이',n-1,'칸',int(fl.sum()),'그중 이번에 바뀐 칸',int((fl&ch).sum()))
wl=NV.end(('_leaves','_log','_wood')); lb,k=ND.label(wl,S8); hw=np.zeros(k+1,bool); hw[np.unique(lb[NV.end(('_log','_wood'))])]=1; print('줄기 없는 잎(바뀐 칸)',int((wl&~hw[lb]&ch).sum()))
six,k6=ND.label(solidmask(V)); z6=np.bincount(six.ravel()); z6[0]=0; q=(six>0)&(six!=z6.argmax())&ch&NV.end(('_log','_wood')); print('6방으로 떨어진 줄기 칸(바뀐 칸)',int(q.sum()))
