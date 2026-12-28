from 도구 import *; import glob
LS=[np.load(f,allow_pickle=True) for f in sorted(glob.glob('합_*.npz')) if not any(k in f for k in('학원','얼음','숲물길.','입구길.'))]
P=[('3',1112,172,1072),('3b',1095,170,1125),('8',1407,-6,2740),('8b',1406,-7,2748),('11',1400,-7,2768),('11b',1405,-7,2694),('6',1868,-2,4915),('6b',1870,-6,4925),('9b',3672,55,380)]
for t,x,y,z in P:
    b=(x-6,x+7,z-6,z+7,max(-60,y-30),y+40); V=rdw(*b); O=(b[0],b[4],b[2])
    for d in LS:
        c=d['c']; q=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3])&(c[:,1]>=b[4])&(c[:,1]<b[5])
        if q.any(): K=np.asarray(ids(d['keys'])); V[c[q,1]-O[1],c[q,2]-O[2],c[q,0]-O[0]]=K[d['a'][q]]
    p=(TT['air']|TT['plant'])[V]; best=None
    for r in range(7):
        for dz in range(-r,r+1):
            for dx in range(-r,r+1):
                if max(abs(dx),abs(dz))!=r: continue
                for yy in sorted(range(b[4]+1,b[5]-2),key=lambda q:abs(q-y)):
                    i=yy-O[1]
                    if abs(yy-y)<=12 and p[i,dz+6,dx+6] and p[i+1,dz+6,dx+6] and not p[i-1,dz+6,dx+6] and not TT['fluid'][V[i-1,dz+6,dx+6]] and not TT['tree'][V[i-1,dz+6,dx+6]]: best=(x+dx,yy,z+dz,nx(V[i-1,dz+6,dx+6])); break
                if best: break
            if best: break
        if best: break
    print(t,(x,y,z),'→',best)
