"""고목길 걷기·머리 위·밝기·빈터 검사 (읽기만)"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; from collections import deque,Counter
f=sys.argv[1]; V,O=rd(f); A,_=rd('_고목지금.npz'); X0,Y0,Z0=O; d=np.load('_고목길.npz'); LN=d['LN']; G=d['Gs']; TT=C.tables()
sub=V[:80,2720-Z0:2960-Z0,980-X0:1260-X0]; psb=(TT['air']|TT['plant'])[sub]|np.isin(NM[sub],['moss_carpet','leaf_litter']); H,Z,X=sub.shape
up=0; hd=0; 
for i,j in np.argwhere(LN):
    y=G[i,j]-Y0; up+=psb[y,i,j]; hd+=not psb[y+1:y+3,i,j].all()
print('길 칸',int(LN.sum()),'바닥 없는 칸',up,'머리 막힘(2칸)',hd)
s=(2782-2720,1212-980); e=(2906-2720,1022-980); q=deque([s]); seen={s:0}; W=LN|ND.binary_dilation(LN,iterations=1)
while q:
    c=q.popleft()
    for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
        n=(c[0]+di,c[1]+dj)
        if n in seen or not(0<=n[0]<Z and 0<=n[1]<X) or not LN[n]: continue
        if abs(int(G[n])-int(G[c]))<=1 and psb[G[n]-Y0+1:G[n]-Y0+3,n[0],n[1]].all(): seen[n]=seen[c]+1; q.append(n)
near=min((np.hypot(a-e[0],b-e[1]),a+2720,b+980) for a,b in seen); print('걸어 닿는 길 칸',len(seen),'도착에 가장 가까운',near)
st=Counter(int(G[a+1,b]-G[a,b]) for a,b in np.argwhere(LN[:-1]&LN[1:])); print('턱',st)
l,n=ND.label(LN); print('길 덩이(4방)',n,np.bincount(l.ravel())[1:].tolist())
# 길 둘레 땅까지 넣어 걷기: 실제 바닥(발 디딜 곳)으로
def feet(i,j,y0):
    for y in(y0+1,y0,y0-1):
        if 0<y<H-3 and not psb[y,i,j] and psb[y+1:y+3,i,j].all(): return y
    return None
q=deque([(s[0],s[1],int(G[s]-Y0))]); seen={s:0}; W=ND.binary_dilation(LN,iterations=2)
while q:
    a,b,y=q.popleft()
    for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
        m=(a+di,b+dj)
        if m in seen or not(0<=m[0]<Z and 0<=m[1]<X) or not W[m]: continue
        g=feet(m[0],m[1],y)
        if g is not None: seen[m]=seen[(a,b)]+1; q.append((m[0],m[1],g))
near=min((np.hypot(a-e[0],b-e[1]),a+2720,b+980,seen[(a,b)]) for a,b in seen); print('둘레 두 칸까지 걸어: 닿은 칸',len(seen),'가장 가까운',near)
print('길 가운데 폭(칸)',np.percentile([LN[int(z)-2720-3:int(z)-2720+4,int(x)-980-3:int(x)-980+4].sum()/7 for z,x in d['Q']],[0,10,50,90]).round(1))
