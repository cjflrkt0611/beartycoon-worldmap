from 도구 import *; import glob
LS=[np.load(f,allow_pickle=True) for f in sorted(glob.glob('합_*.npz')) if not any(k in f for k in('학원','얼음','숲물길.','입구길.'))]
P=[('1',3114,95,3245),('2a',4230,6,1979),('2b',5312,-5,2318),('2c',5438,34,2260),('3',1080,170,1080),('5서',4381,137,1870),('5북서',4634,156,1545),('5북동',5375,157,1515),('5남동',5365,149,2160),('5남',4990,131,2280),('7',880,31,1095),('8',1407,-5,2745),('8굴',1369,-6,2730),('11',1404,-6,2771),('10가',2280,14,2200),('10나',3700,8,1575),('10다',1240,-6,4300),('10라',2210,8,2622),('10마',3232,-4,3752),('10바',4180,-10,2757),('6',1868,4,4918),('9',3690,70,410)]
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
