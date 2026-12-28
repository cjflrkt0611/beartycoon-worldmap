"""31-0 잎새 마을 상자 읽기(읽기만) → 지금_잎새.npz (v,keys,o), 고목.npy(고목 칸)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
B=(820,1260,2660,3080,-30,170); V=C.load_box(Path(L.AR),*B); u,i=np.unique(V,return_inverse=True); np.savez_compressed('지금_잎새.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]),o=np.array([B[0],B[4],B[2]]))
N=np.array(io.REG.names); dk=np.isin(V,np.flatnonzero(np.isin(N,['dark_oak_wood','dark_oak_log','stripped_dark_oak_wood','stripped_dark_oak_log','spruce_wood','brown_mushroom_block'])))
lb,n=ndi.label(dk); j=np.bincount(lb[30:60,190:220,190:225].ravel())[1:].argmax()+1; K=lb==j; np.save('고목.npy',np.packbits(K)); print(V.shape,'고목 칸',K.sum(),collections.Counter(N[V[K]].tolist()) if 0 else {str(a):int(b) for a,b in zip(*np.unique(N[V[K]],return_counts=True))})
g=ground(V)-30; k_=K[:75]; rt=np.where(k_.any(0),74-np.argmax(k_[::-1],0)-30,-99); print('땅',np.percentile(g,[1,25,50,75,99]))
for y in(-5,0,5,10,15,20,30,40,60,80): 
    q=np.argwhere(K[y+30]); d=np.hypot(q[:,0]+2660-2864,q[:,1]+820-1028); print(y,len(q),np.percentile(d,[5,50,90,99]).round() if len(q) else '')
# 지도: 땅 높이(회색 등고선) + 뿌리 높이(갈색) + 다른 나무(초록 옅게) + 건물/유리
h=g.astype(float); im=np.zeros(g.shape+(3,)); im[:]=(90,140,70); im*=(.6+.03*(h[...,None]+14)).clip(.4,1.3); lo=(h.astype(int)%2==0)&(ndi.maximum_filter(h,3)>h); im[lo]*=.8
m=rt>-99; im[m]=np.stack([90+rt[m]*2.2,60+rt[m]*1.6,30+rt[m]],1).clip(0,255)
T=C.tables(); O_=np.isin(V,np.flatnonzero([ (n.endswith(('_log','_wood'))) for n in N]))&~K; ot=O_[10:50].any(0)&~m; im[ot]=(200,170,90)
gl=np.isin(V,np.flatnonzero([n.endswith('stained_glass') for n in N])); im[gl[:90].any(0)&~m]=(90,230,240)
pt=np.isin(N[V[g+30,np.arange(420)[:,None],np.arange(440)[None]]],['mossy_cobblestone','cobblestone','mossy_stone_bricks','stone_bricks','gravel','dirt_path']); im[pt&~m]=(190,190,190)
w=np.isin(N,['water'])[V][:40].any(0); im[w&~m]=(50,90,200)
I=Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((1320,1260),0); D=ImageDraw.Draw(I)
for x in range(840,1260,20): D.line(((x-820)*3,0,(x-820)*3,1260),fill=(0,0,0) if x%100==0 else (60,60,60)); x%40==0 and D.text(((x-820)*3+2,2),str(x),font=F(13),fill='white')
for z in range(2680,3080,20): D.line((0,(z-2660)*3,1320,(z-2660)*3),fill=(0,0,0) if z%100==0 else (60,60,60)); z%40==0 and D.text((2,(z-2660)*3+2),str(z),font=F(13),fill='white')
import json
for e in json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; w_,h_,l_=e['크기']
    if 820<x<1260 and 2660<z<3080: D.rectangle([(x-w_/2-820)*3,(z-l_/2-2660)*3,(x+w_/2-820)*3,(z+l_/2-2660)*3],outline='red',width=2); D.text(((x-820)*3,(z-2660)*3),str(e['번호']),font=F(14),fill='red')
I.save(WS/'Preview/31-0/_자리.png'); np.savez('땅.npz',g=g,rt=rt)
