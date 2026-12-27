from 공 import *
BK2=WS/'백업/15-1/27-0_빛의우물_전/region'
O=np.array(A)
import importlib
A7=C.load_box(BK2,4968-170,5120,3584,3493+171,-64,200)   # r.9.7 원본(12/26)
O[:,3584-3493+170:,:5120-4968+170]=A7; O[:,:,5120-4968+170:]=V[:,:,5120-4968+170:]
A=O; NA=NM[A]; np.save(H/'_옛.npy',A)
D=V!=A; y,z,x=np.nonzero(D); print('바뀐 칸',D.sum(),'x',x.min()-170,x.max()-170,'y',y.min()-64,y.max()-64,'z',z.min()-170,z.max()-170)
airO=NA=='air'; airV=N=='air'
yy=np.arange(264)[:,None,None]-64; r=np.maximum(abs(np.arange(341)-170)[None,:,None],abs(np.arange(341)-170)[None,None,:])
hh=np.array([half(q) for q in range(-64,200)])[:,None,None]
print('옛 겉선: y별 바깥 비탈 반폭', [(q,int(r[0][~airO[q+64]&(r[0]<130)].max())) for q in (4,10,20,26,27,30,50,80,94,97)])
# 바깥 공기 = 하늘에서 내려온 공기 + 그 이웃. 지붕(남문 굴) 안은 뺌
sky=np.logical_and.accumulate(airO[::-1],0)[::-1]; skV=np.logical_and.accumulate(airV[::-1],0)[::-1]
print('하늘 보이는 칸 달라짐',int((sky!=skV).sum()),'맨위 높이 달라진 기둥',int((sky.sum(0)!=skV.sum(0)).sum()))
nb=ndi.binary_dilation(sky,ndi.generate_binary_structure(3,1))&~sky; print('겉에 드러난 칸 가운데 바뀐 것',int((nb&D).sum()))
# 옆으로 드러난 바깥(처마 밑 등): 바깥 공기에서 물채움, 피라미드 안(반폭-0)은 막음
inside=(r<=hh-1)&(yy>=0); ex,_=ndi.label((airO&~inside)); lab=ex[250,0,0]; ext=ex==lab; nb=ndi.binary_dilation(ext,ndi.generate_binary_structure(3,1))&~ext
print('바깥 공기에 닿는 칸 중 바뀐 것',int((nb&D).sum()),[rel(p)+(str(NA[tuple(p)]),str(N[tuple(p)])) for p in np.argwhere(nb&D)[:12]])
dep=hh-np.broadcast_to(r,D.shape); m=D&(yy>=0); print('겉에서 깊이별 바뀐 칸(반폭-거리)',Counter(dep[m].tolist()).__repr__()[:0], sorted(Counter(dep[m].tolist()).items())[:12])
q=np.argwhere(D&(dep<8)&(yy>=0)); print('얕은 데',[ (rel(p),str(NA[tuple(p)]),str(N[tuple(p)])) for p in q[:12]])
# 지하
low=(yy<3)&(r<=98); aV=np.isin(N,['air','cave_air','water','lava']); aA=np.isin(NA,['air','cave_air','water','lava']); print('Y<3 반폭98 안 빈칸·물 지금',int((aV&low).sum()),'옛',int((aA&low).sum()))
l,k=ndi.label(aV&low); s=ndi.find_objects(l); c=np.bincount(l.ravel()); 
for i in np.argsort(-c[1:])[:10]+1: b=s[i-1]; print('  빈곳',c[i],'x',b[2].start-170,b[2].stop-171,'y',b[0].start-64,b[0].stop-65,'z',b[1].start-170,b[1].stop-171,Counter(N[b][l[b]==i].tolist()))
under=(yy<0)&(r<=98); print('Y<0 블록 구성 지금',Counter(N[np.broadcast_to(under,D.shape)].tolist()).most_common(12)); 
# 겉에서 안으로: 하늘 공기와 이어진 구멍
airish=airV|np.isin(N,['ladder','lantern','iron_chain','soul_lantern','candle']); l,k=ndi.label(airish); main=l[250,0,0]; print('방 안 공기가 바깥과 한 덩어리?',l[I(0,20,5)]==main); w=airish&~((abs(np.arange(341)-170)<=6)[None,None,:]&(np.arange(341)-170>=86)[None,:,None]&(yy<20)&(yy>0)); l2,_=ndi.label(w); print('남문 굴을 막으면 안과 밖 이어짐?',l2[I(0,20,5)]==l2[250,0,0])
s1=l2[I(0,20,5)]; cc=np.bincount(l2[(r<=90)[0][None].repeat(264,0)&(yy>=0)&(yy<98)&w&(l2!=l2[250,0,0])]); print('따로 갇힌 빈 덩어리', [(int(i),int(cc[i]),rel(np.argwhere(l2==i)[0])) for i in np.argsort(-cc)[:12] if cc[i]>0])
# 옛 미로/구덩이 재료 흔적
print('안 블록 종류', Counter(N[60:165,72:269,72:269].ravel().tolist()).most_common(70))
