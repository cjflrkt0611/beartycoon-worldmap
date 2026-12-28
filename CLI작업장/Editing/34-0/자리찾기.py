from 공 import *
for x,y,z in((1472,1,4196),(1592,-12,4672),(4316,-7,1974),(5346,-1,2252)):
    r=14; b=(x-r,x+r+1,z-r,z+r+1,y-6,y+30); V=rdw(*b); e=(TT['air']|TT['plant'])[V]; f=TT['fluid'][V]; o=[]
    st=np.zeros(e.shape,bool); st[1:-1]=e[1:-1]&e[2:]&~e[:-2]&~f[:-2]&~TT['tree'][V[:-2]]
    for q in np.argwhere(st):
        o.append((abs(q[0]-6)*1.0+np.hypot(q[1]-r,q[2]-r),(int(q[2]+b[0]),int(q[0]+b[4]),int(q[1]+b[2])),bool(e[q[0]:,q[1],q[2]].all()),nx(V[q[0]-1,q[1],q[2]])))
    o.sort(); print((x,y,z)); [print('   ',*a) for a in o[:4]]; print('    하늘 보임',*[a[1:] for a in o if a[2]][:4])
