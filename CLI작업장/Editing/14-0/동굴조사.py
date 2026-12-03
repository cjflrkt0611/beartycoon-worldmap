import sys, json, numpy as np, collections
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); import b31_io as io, b94_lib as L
V,(X0,Z0)=L.read_box(3104,3024,3599,3359); N=io.REG.names; SY=V.shape[0]
air=np.array([n in('air','cave_air') or n in('short_grass','tall_grass','fern','glow_lichen','vine','moss_carpet','hanging_roots','azalea','flowering_azalea','cave_vines','cave_vines_plant','pointed_dripstone') or n.endswith(('lantern','torch','candle')) for n in N])[V]
solid=~np.array([n in('air','cave_air','water','short_grass','tall_grass','fern','bush','vine','glow_lichen','moss_carpet','leaf_litter','dandelion','poppy','cornflower','oxeye_daisy') or n.endswith(('_leaves','_log','_wood','tulip','_fence','lantern','torch','candle','_slab','_stairs','dirt_path')) for n in N])[V]
yy=np.arange(SY)[:,None,None]; top=SY-1-np.argmax(solid[::-1],0)
under=air&(yy<top[None]-2)
lab,n=nd.label(under,np.ones((3,3,3)))
ids=set()
for x,y,z in [(3228,175,3231),(3531,156,3087),(3398,157,3166),(3337,158,3191)]:
    w=lab[y+64-4:y+64+5, z-Z0-4:z-Z0+5, x-X0-4:x-X0+5]; ids|=set(np.unique(w[w>0]).tolist())
C=np.isin(lab,list(ids))
np.savez_compressed(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\14-0\동굴_지금.npz', C=np.packbits(C), shape=np.array(C.shape), origin=np.array([X0,Z0]), top=top)
# 서쪽(길드 밑) 부분 통계
west=C.copy(); west[:,:, 3290-X0:]=False
ys,zs,xs=np.nonzero(west); print('길드 밑 동굴 칸',len(ys),'x',xs.min()+X0,xs.max()+X0,'z',zs.min()+Z0,zs.max()+Z0,'y',ys.min()-64,ys.max()-64)
# 둘레 블록 구성(길드 밑)
sh=nd.binary_dilation(west,nd.generate_binary_structure(3,1))&~west
c=collections.Counter(N[v] for v in V[sh]); print('벽 재질',c.most_common(14))
inside=collections.Counter(N[v] for v in V[west]); print('안 블록',inside.most_common(12))
# 연못
W_=np.array([n=='water' for n in N])[V]
surfw=W_&(yy>=top[None]-1)
m=surfw.any(0); l2,n2=nd.label(m)
for i in range(1,n2+1):
    zs,xs=np.nonzero(l2==i)
    if len(zs)>30: 
        wy=[int(np.nonzero(W_[:,z,x])[0].max())-64 for z,x in zip(zs[:5],xs[:5])]
        dep=[int(np.nonzero(W_[:,z,x])[0].max()-np.nonzero(W_[:,z,x])[0].min()+1) for z,x in zip(zs,xs)]
        print('연못',len(zs),'x',xs.min()+X0,xs.max()+X0,'z',zs.min()+Z0,zs.max()+Z0,'수면y',wy[:3],'최대깊이',max(dep))
# 방① 위치·천장
for (x,z) in [(3339,3190),(3345,3178),(3340,3172)]:
    col=C[:,z-Z0,x-X0]; ys_=np.nonzero(col)[0]
    print('열',x,z,'동굴y',(ys_.min()-64,ys_.max()-64) if len(ys_) else None,'지표',top[z-Z0,x-X0]-64)
# 위에서 본 동굴 지도(깊이 색) + 표시
h=np.where(C.any(0), SY-1-np.argmax(C[::-1],0)-64, 0)
img=np.zeros(C.shape[1:]+(3,),np.uint8)+30; mm=C.any(0); t=np.clip((h-140)/60,0,1)
img[mm]=np.stack([80+170*t[mm],200-100*t[mm],230-150*t[mm]],-1).astype(np.uint8)
img[m]=(40,80,200)
im=Image.fromarray(img).resize((C.shape[2]*2,C.shape[1]*2),Image.NEAREST); d=ImageDraw.Draw(im); ft=ImageFont.truetype('malgun.ttf',14)
for x in range(0,C.shape[2],50): d.text((x*2,2),str(x+X0),fill=(255,255,0),font=ft)
for z in range(0,C.shape[1],50): d.text((2,z*2),str(z+Z0),fill=(255,255,0),font=ft)
im.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\14-0\수정_동굴_지금.png')
