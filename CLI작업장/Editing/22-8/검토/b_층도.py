"""바뀐 자리 둘레 층별 글자 평면 (전|후). python b_층도.py 번호"""
import sys; from lib import *
def g(w,x,y,z,changed):
    n=w.n(x,y,z); p=w.p(x,y,z)
    if n.endswith('air'): c=' .'
    elif n.endswith('_stairs'): c=('v' if p['half']=='top' else '')+{'north':'↑','south':'↓','east':'→','west':'←'}[p['facing']]; c=c.rjust(2)
    else: c={'ladder':'LL','lantern':'Lt','barrel':'Br','chest':'Ch'}.get(n) or ('Dr' if n.endswith('_door') else 'Td' if n.endswith('trapdoor') else 'Fn' if n.endswith('_fence') else 'Ib' if n.endswith('bars') else 'Gl' if 'glass' in n else 'Sb' if n.endswith('slab') else 'Lg' if n.endswith('_log') else 'Bd' if n.endswith('_bed') else 'Cp' if n.endswith('carpet') else '##' if boxes(w.i(x,y,z))==((0,0,0,1,1,1),) and any(q in n for q in('plank','brick','stone','copper','terracotta','tile','concrete','plaster','calcite','diorite','mud')) else n[:2])
    return c+('*' if (x,y,z) in changed else ' ')
if __name__=='__main__':
    no=int(sys.argv[1]); a,b=World(no,'전'),World(no,'후'); bx=E[no]['box']; ch={q[:3] for q in LIST if bx['x1']<=q[0]<=bx['x2'] and bx['z1']<=q[2]<=bx['z2']}
    if len(sys.argv)>2: x0,x1,z0,z1=map(int,sys.argv[2:6]); ch={c for c in ch if x0<=c[0]<=x1 and z0<=c[2]<=z1}
    xs,ys,zs=zip(*ch); X=range(min(xs)-3,max(xs)+4); ZZ=range(min(zs)-3,max(zs)+4)
    for y in range(min(ys)-1,max(ys)+3):
        print(f'== {no} y={y}  x {X[0]}..{X[-1]}   (전 | 후)')
        for z in ZZ: print(z,''.join(g(a,x,y,z,()) for x in X),'|',''.join(g(b,x,y,z,ch) for x in X))
