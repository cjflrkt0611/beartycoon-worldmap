"""제단4 받침: 넓이, 턱 폭, 잔디 끝까지 여유, 곧은 테두리 길이"""
from 공통 import *
import math
d=np.load(ED/'_단윤곽.npz'); IN=d['a']; LD=d['LD']; x0,x1,z0,z1,y0,y1=BOX['신전']; zz,xx=np.mgrid[z0:z1,x0:x1]; dx,dz=xx-5062,zz-1780; ax=np.minimum(abs(dx),abs(dz))
print('넓이 아래→위', [int(i.sum()) for i in IN])
for k in (0,1):
    e=IN[k+1]&~ndi.binary_erosion(IN[k+1]); w=ndi.distance_transform_edt(IN[k])[e&(ax>20)]; print('턱 폭',k,'최소 %.0f 중간 %.0f 최대 %.0f'%(w.min(),np.median(w),w.max()))
e=IN[0]&~ndi.binary_erosion(IN[0]); print('잔디 끝까지 여유 최소 %.0f'%LD[e].min())
for k in (0,1):   # 곧은 구간: 16칸 현에서 ±1칸 안에 머무는 최장 길이
    a=np.linspace(-math.pi,math.pi,1440,endpoint=False); P=[]
    for t in a:
        r=np.arange(150,20,-.5); X=np.rint(5062+r*math.cos(t)).astype(int)-x0; Z=np.rint(1780+r*math.sin(t)).astype(int)-z0; i=np.argmax(IN[k][Z,X]); P.append((r[i]*math.cos(t),r[i]*math.sin(t)))
    P=np.array(P); P=P[np.minimum(abs(P[:,0]),abs(P[:,1]))>20]; best=(0,None)
    for i in range(len(P)):
        for j in range(i+20,min(len(P),i+260),4):
            v=P[j]-P[i]; L=np.hypot(*v)
            if L<=best[0] or L>90: continue
            q=P[i:j]-P[i]
            if np.abs(q[:,0]*v[1]-q[:,1]*v[0]).max()/L<=1.: best=(L,P[i].round().tolist(),P[j].round().tolist())
    print('큰길 밖 가장 긴 곧은 테두리',k,best)
