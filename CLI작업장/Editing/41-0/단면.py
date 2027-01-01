from 공 import *
B=(3040,3420,3080,3340,40,175); O=(B[0],B[4],B[2]); V=rdw(*B); np.save('_언덕상자.npy',V); json.dump(io.REG.keys,open('_언덕상자_이름.json','w'))
n=names(V); print(V.shape)
S=lambda x,z:(z-O[2],x-O[0])
g=hmap(V,O)
for t,x,z in(('분수둘레서',3088,3219),('분수둘레동',3146,3219),('분수물',3130,3219),('길드문앞',3205,3231),('길드안뜰',3228,3231),('길드동',3250,3231),('호수',3340,3171),('호수서',3308,3171),('호수남',3340,3190)):
    a,b=S(x,z); c=n[:,a,b]; k=g[a,b]-O[1]; print(t,(x,z),'땅',g[a,b],list(c[max(0,k-3):k+5]))
wat=TT['water'][V]; l,k=ND.label(wat,np.ones((3,3,3))); sz=np.bincount(l.ravel()); 
for i in np.argsort(-sz[1:])[:25]+1:
    p=np.argwhere(l==i); print('물',sz[i],'y',p[:,0].min()+O[1],p[:,0].max()+O[1],'x',p[:,2].min()+O[0],p[:,2].max()+O[0],'z',p[:,1].min()+O[2],p[:,1].max()+O[2])
# 땅속 빈 곳
a=(TT['air']|TT['plant']|TT['water'])[V]; un=a&(np.arange(V.shape[0])[:,None,None]<(g-O[1]-2)[None]); l,k=ND.label(un); sz=np.bincount(l.ravel()); print('땅속 빈곳 덩이',k)
for i in np.argsort(-sz[1:])[:12]+1:
    p=np.argwhere(l==i); print('빈',sz[i],'y',p[:,0].min()+O[1],p[:,0].max()+O[1],'x',p[:,2].min()+O[0],p[:,2].max()+O[0],'z',p[:,1].min()+O[2],p[:,1].max()+O[2])
# 평면: 땅 높이 지도 + 땅속 빈 바닥 깊이
fig=np.stack([g*1.]*3,-1); G=(g-85)/(135-85)*200+30; I=np.repeat(G[...,None],3,2); 
uh=un.any(0); top=un.shape[0]-1-np.argmax(un[::-1],0)+O[1]; lo=np.argmax(un,0)+O[1]
I[uh]=np.stack([255*np.ones(uh.sum()),np.clip((lo[uh]-50)*3,0,255),0*lo[uh]],-1); wh=wat.any(0)&~uh; I[wh]=(30,100,255)
im=Image.fromarray(np.clip(I,0,255).astype(np.uint8)).resize((380*4,260*4),0); d=ImageDraw.Draw(im)
for x in range(3040,3420,20): d.line([((x-3040)*4,0),((x-3040)*4,1040)],fill=(90,90,90)); d.text(((x-3040)*4+2,2),str(x),fill=(255,255,0))
for z in range(3080,3340,20): d.line([(0,(z-3080)*4),(1520,(z-3080)*4)],fill=(90,90,90)); d.text((2,(z-3080)*4+2),str(z),fill=(255,255,0))
for x in range(3050,3420,20):
    for z in range(3090,3340,20): d.text(((x-3040)*4-8,(z-3080)*4),str(g[z-3080,x-3040]),fill=(0,255,255))
im.save(PV/'지금_땅속.png')
