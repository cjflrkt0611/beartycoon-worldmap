"""화산 속 동굴: 빈 공간 덩어리·높이별 넓이(읽기만)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from collections import Counter
x0,x1,z0,z1=820,1360,780,1440; V=C.load_box(Path(L.AR),x0,x1,z0,z1,-64,200); NM=np.array(io.REG.names+['?']); T=C.tables(); a=T['air'][V]; N=NM[V]
sky=np.logical_and.accumulate((a|T['plant'][V])[::-1],0)[::-1]; u=a&~sky; lab,n=ndi.label(u); c=np.bincount(lab.ravel()); c[0]=0
for k in np.argsort(c)[::-1][:6]:
    p=np.argwhere(lab==k); print('빈 덩어리',c[k],'x',p[:,2].min()+x0,p[:,2].max()+x0,'z',p[:,1].min()+z0,p[:,1].max()+z0,'y',p[:,0].min()-64,p[:,0].max()-64)
k=c.argmax(); R=lab==k; H=R[1:]&~a[:-1]; 
for y in range(20,190,10): print(y,int(R[y+64].sum()),'용암',int((N[y+64]=='lava').sum()))
import json; hist=[(y-63,int(H[y].sum())) for y in range(H.shape[0]) if H[y].sum()>300]; print('바닥 높이별',hist)
nearm=ndi.binary_dilation(R)&~a; print('벽·바닥 재질',Counter(N[nearm]).most_common(24))
np.savez_compressed('지금_동굴.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[j] for j in np.unique(V)]),room=np.packbits(R),o=np.array([x0,-64,z0]))
# 평면: 바닥 높이색, 단면
col=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)
ims=[]
for y in (55,60,70,85,100):
    s=V[y+64]; im=col[s]*.35; im[R[y+64]]=(235,225,200); im[N[y+64]=='lava']=(255,110,10); im[a[y+64]&~R[y+64]]=(140,185,235); ims.append(label(Image.fromarray(im.astype(np.uint8)),f'Y{y} 수평 자름 (밝은 곳=동굴)',20))
c1=V[:,1102-z0]; im=col[c1]*.5; im[R[:,1102-z0]]=(235,225,200); im[N[:,1102-z0]=='lava']=(255,110,10); im[sky[:,1102-z0]]=(140,185,235); ims.append(label(Image.fromarray(im[::-1].astype(np.uint8)).crop((0,0,540,264)),'동서 단면 z1102',20))
W=Image.new('RGB',(540*3,660*2)); [W.paste(m,(i%3*540,i//3*660)) for i,m in enumerate(ims)]; W.save(PV.parent/'28-0/_동굴_지금.png')
