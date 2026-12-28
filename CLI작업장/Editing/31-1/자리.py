import sys; sys.path[:0]=['../26-0']; from 공통 import *
from PIL import Image,ImageDraw,ImageFont
X0,X1,Z0,Z1=1180,1720,2660,3120; V=C.load_box(Path(L.AR),X0,X1,Z0,Z1,-40,200); N=np.array(io.REG.names); T=C.tables(); n=len(N)
np.savez_compressed('_자리.npz',**(lambda u:dict(v=u[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u[0]]),o=np.array([X0,-40,Z0])))(np.unique(V,return_inverse=True)))
so=~(T['air'][:n]|T['plant'][:n]|T['tree'][:n]|T['fluid'][:n])[V]; h=V.shape[0]-1-np.argmax(so[::-1],0)-40; w=(N=='water')[V]; wt=np.where(w.any(0),V.shape[0]-1-np.argmax(w[::-1],0)-40,-99)
s=np.take_along_axis(V,h[None]+40,0)[0]; import collections; dry=(wt<h)
print('높이 분포(물 밖, Y40 아래)',np.percentile(h[dry&(h<40)],[1,10,25,50,75,90,99]))
near=ndi.binary_dilation((wt>=h)&(wt==-14),iterations=30)&dry&(h<40); print('호수 30칸 안 재질',collections.Counter(N[s[near]].tolist()).most_common(12)); tr=T['tree'][:n][V].any(0); print('나무 덮개',round(tr[near].mean(),3),'풀 덮개',round(T['plant'][:n][V].any(0)[near].mean(),3))
# 기울기 작은 평지
g=ndi.maximum_filter(h,9)-ndi.minimum_filter(h,9); flat=(g<=3)&dry&(h<40); l,m=ndi.label(ndi.binary_opening(flat,iterations=3)); 
for i,b in enumerate(ndi.find_objects(l),1):
    a=int((l[b]==i).sum())
    if a>900: print('평지',a,'x',b[1].start+X0,b[1].stop+X0,'z',b[0].start+Z0,b[0].stop+Z0,'높이',np.percentile(h[b][l[b]==i],[5,50,95]).tolist())
lk=(wt>=h)&(wt==-14); L_,k=ndi.label(lk)
print('호수 물 높이',collections.Counter(wt[lk].tolist()).most_common(8),'깊이',np.percentile((wt-h)[lk],[10,50,90]))
import csv
sh=np.gradient(ndi.gaussian_filter(h.astype(float),1)); sh=np.clip(.8-(sh[0]+sh[1])*.12,.35,1.2)[...,None]; PALC={'grass_block':(110,160,70),'sand':(222,206,150),'red_sand':(196,110,50),'terracotta':(160,95,65),'stone':(125,125,125),'gravel':(140,135,130),'coarse_dirt':(125,90,60),'dirt':(130,95,65)}
col=np.zeros(h.shape+(3,)); nm=N[s]
for a in np.unique(nm):
    c=next((v for k,v in PALC.items() if a==k),None) or ((190,150,90) if 'sandstone' in a else (165,100,70) if 'terracotta' in a else (130,130,125) if any(q in a for q in('stone','ande','tuff','cobble','diorite')) else (120,150,80) if 'moss' in a or 'podzol' in a else (170,120,80)); col[nm==a]=c
col=col*sh; col[tr]=col[tr]*.4+np.array([40,95,35])*.6; col[wt>=h]=(60,125,220)
im=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).resize(((X1-X0)*3,(Z1-Z0)*3),0); d=ImageDraw.Draw(im); F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',16)
for x in range(1200,1720,50): d.line(((x-X0)*3,0,(x-X0)*3,1380),fill=(0,0,0,40)); d.text(((x-X0)*3+3,2),str(x),font=F,fill='black')
for z in range(2700,3120,50): d.line((0,(z-Z0)*3,1620,(z-Z0)*3),fill=(0,0,0,40)); d.text((3,(z-Z0)*3+2),f'{z}',font=F,fill='black')
for x in range(1200,1720,40):
    for z in range(2680,3120,40): d.text(((x-X0)*3,(z-Z0)*3),str(int(h[z-Z0,x-X0])),font=F,fill='white')
im.save('../../Preview/31-1/_자리.png'); np.savez_compressed('_자리판.npz',h=h,wt=wt,tr=tr)
