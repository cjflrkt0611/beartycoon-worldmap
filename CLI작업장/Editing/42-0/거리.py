"""낚시 자리까지 거리: 41-1까지 들어간 지금과 42-0 뒤(계산값)"""
import numpy as np,자리
from scipy import ndimage as ND
b=np.load('../41-0/_방안.npz'); fs=(b['fs']|b['cave']).copy(); F=np.load('../41-1/_평면.npz'); r=np.zeros((6000,6000),bool); r[2500:3900,2400:4000]=ND.minimum_filter((F['wat']&(F['dep']>=2)).astype(np.uint8),5)>0; now=fs|(ND.uniform_filter(r.astype(np.float32),4)[::4,::4]>.3)
n=np.zeros((6000,6000),bool); tot=0
for k,s in 자리.S.items():
    B=s['box']; P=np.load(f'_면{k}.npz'); w=P['wat']&(P['dep']>=2); tot+=int(P['wat'].sum())
    if 'holes' in s:
        N=np.load(f'_N{k}.npy'); import json; K=json.load(open(f'_이름{k}.json')); ice=np.array(['ice' in q for q in K]); w&=~ice[N].any(0)
    n[B[2]:B[3],B[0]:B[1]]|=ND.minimum_filter(w.astype(np.uint8),5)>0
new=now|(ND.uniform_filter(n.astype(np.float32),4)[::4,::4]>.3); land=~b['wet']&(np.load('../41-0/_흐름.npz')['g']>-40); land[4150//4:,2700//4:4200//4]=0
for t,f in(('지금',now),('42-0 뒤',new)): D=ND.distance_transform_edt(~f)*4; print(t,'가운데값',round(float(np.median(D[land]))),'200칸 넘는 땅',round(100*float((D[land]>200).mean())),'%')
print('새 물 칸',tot)
