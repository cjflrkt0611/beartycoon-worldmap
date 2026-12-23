"""문마다 걸어 닿는 칸: 전/후 층별 칸 수와 잃은 칸·새로 생긴 칸"""
from cm import *; import c_걷기 as c,time
for no in map(int,sys.argv[1:]):
    t=time.time(); b=E[no]['box']; r=[]
    for wh in('전','후'): w=World(no,wh); k,S,F,d=c.run(no,w); r.append((S,d))
    A,B=r[0][0],r[1][0]; print('##',no,NAMES[no],b); print(' 문',r[0][1],'→ 같음' if [str(q) for q in r[0][1]]==[str(q) for q in r[1][1]] else r[1][1]); print(' 층 전',c.lv(A,b)); print(' 층 후',c.lv(B,b))
    f=lambda S:{(x//4,int(np.floor(h+.01)),z//4) for x,z,h in S}
    for nm,q in(('잃음',f(A)-f(B)),('새로',f(B)-f(A))):
        print(' ',nm,len(q),sorted((p,w.k(*p),w.k(p[0],p[1]-1,p[2])) for p in q)[:14])
    # 문 앞뒤 2칸·계단 위에 새 블록
    n=0
    for x,y,z,p,q in LIST:
        if not(b['x1']-4<=x<=b['x2']+4 and b['z1']-4<=z<=b['z2']+4) or not p.split('[')[0].endswith('air'): continue
        for a in range(-2,3):
            for e in range(-2,3):
                if abs(a)+abs(e)<=2 and any(w.n(x+a,y+dy,z+e).endswith('_door') for dy in(0,)): print('  문 2칸 안 새 블록',(x,y,z),q[10:40],'문',(x+a,y,z+e)); n+=1
    print(' 초',round(time.time()-t))
