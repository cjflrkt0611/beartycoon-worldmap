"""폭포 굴 안쪽 끝(1240,-5,2804)에서 고목 밑동까지 지금 땅으로 걸어지는가"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('../31-0/숲_깨끗.npz'); X0,Y0,Z0=O; print(O,V.shape); V=V[:90]
ys=[y for y in range(1,60) if NM[V[y-1,2804-Z0,1240-X0]] not in('air','water') and NM[V[y,2804-Z0,1240-X0]] in PLN and NM[V[y+1,2804-Z0,1240-X0]] in PLN]; print('시작 높이',[y+Y0 for y in ys]); D,st=walk(V,(ys[0],2804-Z0,1240-X0))
g=np.load('../31-0/고목.npy') if __import__('os').path.exists('../31-0/고목.npy') else None
print('닿은 칸',int((D>=0).sum()),'서쪽 끝 x',X0+int(np.nonzero((D>=0).any((0,1)))[0].min()))
for x,z in((1200,2850),(1150,2880),(1100,2900),(1060,2910),(1026,2930),(1022,2914),(1000,2950)):
    q=D[:,z-Z0-3:z-Z0+4,x-X0-3:x-X0+4]; print((x,z),'걸음',int(q[q>=0].min()) if (q>=0).any() else '못 감')
