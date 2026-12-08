import sys; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io
from scipy import ndimage as nd
d=np.load('Editing/15-2/지형/설계.npz'); BX0,BZ0=d['origin']
G,NEW,TREE,ART,hill=d['G'],d['NEW'],d['TREE'],d['ART'],d['hill']
up=(NEW>G); dn=(NEW<G)
print('나무열: 언덕메움',int((TREE&up).sum()),'/',int(up.sum()),' 깎음',int((TREE&dn).sum()),'/',int(dn.sum()))
# 구멍 둘레 인공
a,b,c,e=3150,2250,3310,2400
V,(X0,Z0)=L.read_box(a,b,c,e); nm=io.REG.names
import collections
sub=V[:, b-Z0:e-Z0+1, a-X0:c-X0+1]
art_names=['cobblestone_wall','mossy_cobblestone','cobblestone','stone_bricks','stone_brick_stairs','ochre_froglight','shroomlight','mossy_stone_bricks','cracked_stone_bricks','chain','lantern']
ids=[i for i,n in enumerate(nm) if n in art_names]
m=np.isin(sub,ids)
zz,xx=np.nonzero(m.any(0))
print('구멍 둘레 돌 구조 칸', m.sum(), 'x',xx.min()+a,xx.max()+a,'z',zz.min()+b,zz.max()+b)
ys=np.nonzero(m.any((1,2)))[0]-64; print('Y',ys.min(),ys.max())
# 각도별 분포
ang=np.degrees(np.arctan2(zz+b-2324, xx+a-3230)); r=np.hypot(zz+b-2324, xx+a-3230)
h=np.histogram(ang,bins=12,range=(-180,180))[0]; print('각도 30도별(동=0,남=90)',h.tolist()); print('반지름',np.percentile(r,[5,50,95]).round())
# 구멍 테 높이 각도별
for ang_ in range(-180,180,30):
    t=np.radians(ang_); 
    prof=[int(G[int(2324+rr*np.sin(t))-BZ0, min(int(3230+rr*np.cos(t))-BX0, G.shape[1]-1)]) for rr in range(14,50,4)]
    print(ang_, prof)
