"""지금 동굴의 굴 자리: 두 들머리가 큰 방에 닿는 곳과 높이(읽기만)"""
from 짓기 import *
d=np.load('지금_동굴.npz'); V=ids(d['keys'])[d['v']]; O=(820,-64,780); R=np.unpackbits(d['room'])[:V.size].reshape(V.shape).astype(bool); fl=R[1:]&~R[:-1]
im=[]
for z in list(range(823,1060,16))+list(range(1130,1438,16)):
    s=fl[:,z-780]; q=np.argwhere(s)
    if len(q): print(z,'바닥',sorted({(int(a)-63) for a,b in q}),'x',q[:,1].min()+820,q[:,1].max()+820)
# 산 두께: 가운데서 반지름별 덮개 높이
T=__import__('importlib').import_module('공통').C.tables(); s=~T['air'][V]; top=V.shape[0]-1-np.argmax(s[::-1],0)-64
for r_ in(40,60,80,100,120,140): 
    a=np.radians(np.arange(0,360,15)); print('반지름',r_,'산 윗면 가장 낮은 곳',int(min(top[(1102+r_*np.sin(a)).astype(int)-780,(1070+r_*np.cos(a)).astype(int)-820])))
# 산 안에 다른 빈 곳이 가까운지
oth=(V==AIR)&~R; oth[:,:,:]&=(np.arange(V.shape[0])-64<120)[:,None,None]; Z,X=np.mgrid[0:V.shape[1],0:V.shape[2]]; rr=np.hypot(X+820-1070,Z+780-1102)
for y in(45,60,70,85,100,115): q=oth[y+64]&(rr<140); print(y,'둘레 140 안 다른 빈칸',int(q.sum()),'가장 가까움',round(float(rr[q].min())) if q.any() else None)
