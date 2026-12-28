"""남은 흙·잔디 옆면 무리(넓은 상자), 상자 경계의 이끼·돌 비율, 별 보던 터 발치 흙더미, 구멍·담 밑 자리"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; EV=E_(V); EA=E_(A)
def top(W): s=~(E_(W)|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
gA,gV=top(A),top(V); tV,tA=nv[gV,ii,jj],na[gA,ii,jj]
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol']
def side(a,n): q=np.zeros_like(a); q[:,1:]|=a[:,:-1]; q[:,:-1]|=a[:,1:]; q[:,:,1:]|=a[:,:,:-1]; q[:,:,:-1]|=a[:,:,1:]; return np.isin(n,SOIL)&q
sV=side(EV,nv); s0=side(EA,na); rg=ND.maximum_filter(gV,9)-ND.minimum_filter(gV,9); d=ND.uniform_filter(sV.sum(0).astype(float),9)
R=dict(북둑=(1636,1908,4424,4534),별채언덕=(1770,1900,4534,4640),동물가=(1836,1926,4492,4600),서언덕=(1664,1776,4578,4722))
for k,(x0,x1,z0,z1) in R.items():
    m=sV.any(0)&(rg>=4)&(d>.18); b=np.zeros((Z,X),bool); b[z0-Z0:z1-Z0,x0-X0:x1-X0]=True; m&=b; l,_=ND.label(ND.binary_dilation(m,np.ones((3,3)))); L=[]
    for j,s in enumerate(ND.find_objects(l),1):
        q=(l[s]==j)&m[s]; c=int(sV[(slice(None),)+s][:,q].sum())
        if c>=25: a,e=np.unravel_index(np.argmax(d[s]*q),q.shape); L.append((c,(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'빽빽',(int(e+s[1].start+X0),int(gV[s][a,e]+Y0),int(a+s[0].start+Z0))))
    print(k,'옆면',int(sV[:,b].sum()),'(전',int(s0[:,b].sum()),') 무리',sorted(L,key=lambda a:-a[0])[:6])
# 경계: 턱 가장자리 재질이 상자 안팎에서 뚝 바뀌나
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); lip=(gV-ND.minimum_filter(gV,footprint=FP)>=1); ms=np.isin(tV,['moss_block','stone','andesite','tuff','cobblestone','mossy_cobblestone'])
def ratio(m): c=int((lip&m).sum()); return f'{int((lip&ms&m).sum())}/{c}={(lip&ms&m).sum()/max(c,1):.2f}'
bx=lambda x0,x1,z0,z1: (jj+X0>=x0)&(jj+X0<x1)&(ii+Z0>=z0)&(ii+Z0<z1)
for t,i,o in(('북쪽 z4426~4433',bx(1645,1925,4434,4442),bx(1645,1925,4418,4426)),('서쪽 x1643',bx(1645,1655,4435,4800),bx(1633,1643,4435,4800)),('동쪽 x1928',bx(1918,1928,4435,4800),bx(1930,1940,4435,4800)),('남쪽 z4802',bx(1645,1925,4792,4802),bx(1645,1925,4804,4814))): print('경계',t,'안',ratio(i),'밖',ratio(o))
# 별 보던 터 발치 높이 오른 무리
r=np.hypot(ii+Z0-4436,jj+X0-1746); q=(gV-gA>=1)&(r<34); l,k=ND.label(q,np.ones((3,3))); print('별 보던 터 둘레 높아진 무리',[(int((l[s]==j).sum()),(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'최대',int((gV-gA)[s][l[s]==j].max()),collections.Counter(tV[s][l[s]==j].tolist()).most_common(2)) for j,s in enumerate(ND.find_objects(l),1) if (l[s]==j).sum()>=6])
for x,y,z in((1826,4,4574),(1796,1,4559),(1800,2,4553),(1804,-2,4557)): print((x,y,z),'전',na[y-Y0,z-Z0,x-X0],'후',nv[y-Y0,z-Z0,x-X0],'위',nv[y+1-Y0,z-Z0,x-X0],nv[y+2-Y0,z-Z0,x-X0],'밑',nv[y-1-Y0,z-Z0,x-X0],'옆',[str(nv[y-Y0,z-Z0+b,x-X0+a]) for a,b in((1,0),(-1,0),(0,1),(0,-1))])
# 마당 밑 빈 방 크기: (1858,2,4629)에서 공기 이어짐(y<=2)
c=EV[:3-Y0].copy(); l,k=ND.label(c); j=l[0-Y0,4629-Z0,1858-X0]; w=np.argwhere(l==j); print('마당 밑 빈 곳',len(w),P([w.min(0)]),P([w.max(0)])); a2=EA[:3-Y0]; l2,_=ND.label(a2); j2=l2[0-Y0,4629-Z0,1858-X0]; w2=np.argwhere(l2==j2); print('전에도 빈 곳',len(w2),P([w2.min(0)]),P([w2.max(0)]))
# 마당 3에서 걸어서 구멍 옆까지 닿나
st=np.nonzero((~EV[:-2]&EV[1:-1]&EV[2:])[:,4704-Z0,1840-X0])[0]; y=int(st[np.abs(st+1+Y0).argmin()])+1; D=walk(V,(y,4704-Z0,1840-X0))[0]; print('다리에서 걸어서 구멍 옆 (1857,4,4629)까지',int(D[4-Y0,4629-Z0,1857-X0]),'(1858,4,4630)',int(D[4-Y0,4630-Z0,1858-X0]),'구멍 바닥에서',int(D[-11-Y0,4629-Z0,1858-X0]))
D2=walk(V,(-11-Y0,4629-Z0,1858-X0))[0]; print('구멍 바닥에서 걸어 닿는 칸',int((D2>=0).sum()),'마당으로 나옴',bool(D2[4-Y0,4629-Z0,1857-X0]>=0))
