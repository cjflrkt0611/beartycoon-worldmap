from 공 import *
V,O=load(12); N=names(); T=tabs(); wo=tab(lambda n,p:n.endswith('_wool'))[V]; so=~T['pas'][V]&~wo; G=np.where(so.any(0),V.shape[0]-1-np.argmax(so[::-1],0),0)+O[1]
for z in range(1905,1919): print(z,' '.join(f"{G[z-O[2],x-O[0]]-150:2d}{('/'+str(int(np.argmax(wo[:,z-O[2],x-O[0]]))+O[1]-150)) if wo[:,z-O[2],x-O[0]].any() else '   '}" for x in range(4958,4976)))
S=AR.parent
print('다른 파일 바뀐 날', [f.name for d in('region','entities') for f in (S/d).glob('*.mca') if f.stat().st_mtime>(AR/'r.9.3.mca').stat().st_mtime-600])
