import sys,glob,json,time,collections; sys.path.insert(0,'../../26-0'); from 공통 import *
d=np.load('../합_뜬것.npz'); K=d['keys'].astype(str); L_={tuple(q):(K[b],K[a]) for q,b,a in zip(d['c'].tolist(),d['b'],d['a'])}; print('목록',len(d['c']),'서로 다른 칸',len(L_))
D={}
for f in glob.glob('차이_*_*.npz'):
    e=np.load(f); D.update({tuple(q):(str(b),str(a)) for q,b,a in zip(e['c'].tolist(),e['b'],e['a'])})
print('차이',len(D),'목록 밖',len(set(D)-set(L_)),'빠짐',len(set(L_)-set(D))); nz=lambda s:s
bad=[(k,L_[k],D[k]) for k in L_ if k in D and L_[k]!=D[k]]; print('전후 블록이 다른 칸',len(bad),bad[:5])
print('후',collections.Counter(a for b,a in L_.values())); print('물먹은 전 상태',collections.Counter(b for b,a in L_.values() if 'waterlogged=true' in b))
print('바뀐 목록 밖 예',list(set(D)-set(L_))[:5])
AR=Path(L.AR); now=time.time(); r=sorted(AR.glob('*.mca'),key=lambda p:-p.stat().st_mtime); print('정본 리전',len(r)); 
for p in r[:34]: print(p.name,time.strftime('%m-%d %H:%M:%S',time.localtime(p.stat().st_mtime)),end=' | ')
print(); E=AR.parent/'entities'; r=sorted(E.glob('*.mca'),key=lambda p:-p.stat().st_mtime); print('엔티티',[(p.name,time.strftime('%m-%d %H:%M:%S',time.localtime(p.stat().st_mtime))) for p in r[:6]])
be=[k for k,(b,a) in L_.items() if any(s in b for s in('chest','barrel','sign','banner','head','skull','campfire','lectern','bed[','hive','bee_nest','furnace','spawner','pot','shelf'))]; print('엔티티 있을 블록 지운 것',len(be),[(k,L_[k][0]) for k in be][:10])
n=collections.Counter(b.split(':')[1].split('[')[0] for b,a in L_.values()); print(n)
