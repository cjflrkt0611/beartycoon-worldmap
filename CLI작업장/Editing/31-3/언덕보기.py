"""산들바람 언덕: 땅 높이·지붕 있는 빈 곳(동굴) 찾기 → _언덕_땅.npz, _언덕_굴.json, 그림"""
import sys,time,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; t=time.time(); V=np.load('_언덕.npy',mmap_mode='r'); K=json.load(open('_언덕_이름.json')); T_=ids(K); X0,Z0,Y0=2560,2540,-64
TT=C.tables(); nm=NM[T_]; H,Z,X=V.shape
NAT=np.array([n in('grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','stone','andesite','diorite','granite','tuff','deepslate','gravel','sand','sandstone','clay','calcite','mud','packed_mud','dripstone_block','smooth_basalt','basalt','blackstone','terracotta','snow_block','bedrock','mossy_cobblestone','cobblestone','cobbled_deepslate') or n.endswith(('_terracotta','_ore')) for n in nm])
AIRY=(TT['air'][T_]|TT['plant'][T_]|TT['fluid'][T_]); TR=TT['tree'][T_]
nat=NAT[V]; print('nat',round(time.time()-t,1)); top=np.where(nat.any(0),H-1-np.argmax(nat[::-1],0),0)+Y0          # 맨 위 자연 땅(건물 돌 포함될 수 있음)
np.savez_compressed('_언덕_땅.npz',top=top.astype(np.int16)); print('땅',round(time.time()-t,1))
air=(AIRY|TR)[V]; fl=TT['fluid'][T_][V]; Y=np.arange(H)[:,None,None]+Y0
ab=np.zeros((Z,X),np.int16); roof=np.zeros(V.shape,bool)
for y in range(H-1,-1,-1): roof[y]=(ab>=2)&air[y]; ab+=nat[y]                                      # 위에 자연 땅 두 칸 이상
print('지붕',int(roof.sum()),round(time.time()-t,1)); np.save('_언덕_지붕.npy',np.packbits(roof))
lab,n=ND.label(roof); sz=np.bincount(lab.ravel(),minlength=n+1); sl=ND.find_objects(lab); print('덩이',n,round(time.time()-t,1)); R=[]
for i in np.argsort(-sz[1:])[:400]+1:
    if sz[i]<12: break
    s=sl[i-1]; m=lab[s]==i; w=int((fl[s]&m).sum()); c=np.argwhere(m)[len(np.argwhere(m))//2]; ex=int((ND.binary_dilation(m)&~m&air[s]).sum())
    R.append(dict(n=int(sz[i]),x=[int(s[2].start+X0),int(s[2].stop-1+X0)],y=[int(s[0].start+Y0),int(s[0].stop-1+Y0)],z=[int(s[1].start+Z0),int(s[1].stop-1+Z0)],물=w,속=[int(c[2]+s[2].start+X0),int(c[0]+s[0].start+Y0),int(c[1]+s[1].start+Z0)],이웃공기=ex))
json.dump(R,open('_언덕_굴.json','w'),ensure_ascii=False); print('12칸 이상',len(R),round(time.time()-t,1))
for r in R[:60]: print(r)
