from 도구 import *
V=rdw(820,1310,960,1250,-10,250); O=(820,-10,960); np.savez_compressed('_화산.npz',v=V,keys=np.array(io.REG.keys)); topmap(V,O,'_화산_위.png',2,50)
a=TT['air'][V]; 
# 산 속 빈 곳: 하늘 안 보이는 빈칸
sky=np.logical_and.accumulate(a[::-1],0)[::-1]; r=a&~sky; print('속 빈칸',int(r.sum())); 
I=[]
for y in(0,20,40,54,62,72,84,100): I.append((y,int(r[y+10].sum())))
print(I); m=r.any(0); f=np.where(m,np.argmax(r,0)-10,0); im=np.zeros(m.shape+(3,),np.uint8); im[m]=np.stack([np.clip(f[m]*2,0,255)]*3,-1); 
lv=np.isin(names(np.arange(len(io.REG.names))),['lava'])[V]&~sky; lm=lv[:80].any(0); im[lm]=(255,120,20); J=Image.fromarray(im).resize((980,580),0); d=ImageDraw.Draw(J)
for x in range(850,1310,50): d.line([((x-820)*2,0),((x-820)*2,580)],fill=(60,60,120)); d.text(((x-820)*2+2,2),str(x),fill=(255,255,0))
for z in range(1000,1250,50): d.line([(0,(z-960)*2),(980,(z-960)*2)],fill=(60,60,120)); d.text((2,(z-960)*2+2),str(z),fill=(255,255,0))
J.save(PV/'_화산_속.png'); h=hmap(V,O); print('산 높이',[(x,z,int(h[z-960,x-820])) for x,z in((950,1100),(1068,1100),(1180,1100),(1068,1200),(1068,1000),(1230,1100),(880,1100),(1000,1180),(1140,1180))])
