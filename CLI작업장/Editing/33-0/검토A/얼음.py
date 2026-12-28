import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(3590,3780,300,420,20,170); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_얼음칼날_가']); n=names(N); nv=names(V)
ice=lambda q:np.isin(q,['ice','packed_ice','blue_ice','frosted_ice'])
for lab,q in(('전',nv),('후',n)):
    I=ice(q); l,k=ND.label(I,np.ones((3,3,3))); z=ND.sum(I,l,range(1,k+1)); S=ND.find_objects(l); print(lab,'얼음 칸',int(I.sum()),'덩이',k)
    for i in np.argsort(-z)[:14]: s=S[i]; print('   ',int(z[i]),'x',s[2].start+O[0],s[2].stop-1+O[0],'y',s[0].start+O[1],s[0].stop-1+O[1],'z',s[1].start+O[2],s[1].stop-1+O[2])
    if lab=='후': print('  작은 덩이(20칸 이하)',int((z<=20).sum()),[ (P(O,np.argwhere(l==i+1)[0]),int(z[i])) for i in np.nonzero(z<=20)[0][:12]])
topmap(V,O,'_검토A_9위전.png',scale=4,grid=20); topmap(N,O,'_검토A_9위후.png',scale=4,grid=20)
E=[('남쪽에서',(3690,62,415),(3690,90,360),85),('서쪽에서',(3600,70,380),(3690,90,360),80),('동쪽에서',(3775,70,370),(3690,90,358),80),('밑동 가까이',(3665,55,395),(3690,58,362),85)]
h=hmap(N,O)
E=[(a,(e[0],max(e[1],int(h[min(e[2]-O[2],h.shape[0]-1),e[0]-O[0]])+3),e[2]),l_,f) for a,e,l_,f in E]
eyes(V,O,[('전 '+e[0],)+e[1:] for e in E],'_검토A_9전.png'); eyes(N,O,[('후 '+e[0],)+e[1:] for e in E],'_검토A_9후.png')
