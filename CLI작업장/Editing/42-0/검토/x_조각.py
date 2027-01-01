from 읽기 import *
p=P('폭'); ox,oy,oz=p.O; ch=p.N!=p.V
for x,z in((5106,2371),(5107,2372),(5108,2374),(5135,2380),(5103,2385)):
    for zz in range(z-1,z+3):
        for xx in range(x-1,x+2):
            q=np.nonzero(ch[:,zz-oz,xx-ox])[0]
            if len(q): print((xx,zz),'Y',q.min()+oy,q.max()+oy,len(q),sorted(set(p.nm[p.N[q,zz-oz,xx-ox]])),'밑',p.nm[p.N[q.min()-1,zz-oz,xx-ox]],'위',p.nm[p.N[q.max()+1,zz-oz,xx-ox]])
    print('--')
# 폭포 못에서 떨어질 때: 폭포 기둥 자리 물 깊이와 못 전체 깊이
w=p.T(WT)[p.N]; H=w.shape[0]; y=22-oy; 
for t,A in(('전',p.V),('후',p.N)):
    f=p.T(lambda n,q:n=='water' and q.get('level')!='0' )[A][40-oy] | p.T(WT)[A][40-oy]; q=np.argwhere(f); print(t,'Y40 폭포 기둥',len(q),[(int(b)+ox,int(a)+oz) for a,b in q][:8]); ww=p.T(WT)[A]; so=p.T(lambda n,q:not(n in AIR or PL(n) or WT(n,q)))[A]
    for a,b in q[:8]:
        h=40-oy
        while h>=0 and not so[h,a,b]: h-=1
        print('   바닥 Y',h+oy,'고인 물 칸',int(((p.T(lambda n,q:n=='water' and q.get('level')=='0')[A])[h+1:24-oy+5,a,b]).sum()),end='')
    print()
