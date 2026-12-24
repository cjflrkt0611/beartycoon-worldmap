from rvlib import *
s=S2('rv_21c',26107,[21]); K_=21
class CB(PB):
    bad=(); hole=None; pend=()
    def tick(q):
        now=time.time()
        for c,t in list(q.pend):
            if now>=t: [g.O.__setitem__((x,-1,z),[]) for x in(c[0]-1,c[0]) for z in(c[1]-1,c[1])]; q.pend.remove((c,t))
        x,y,z=q.pos[0]-256,q.pos[1]-64,q.pos[2]-21*256
        if -.1<=y<.1:
            for c in q.bad:
                if math.hypot(x-c[0],z-c[1])<=.98 and c not in q.hole: q.hole.add(c); q.pend.append((c,now+.1))
        super().tick()
import rvlib; rvlib.PB=CB
def srv_holes(A,H): return [(i,r) for r in range(H) for i in range(6) if s.blk(21,-6+2*i,-1,A+3+2*r,'air')]
try:
    a=s.join('pA'); pr('입장',s.enter(21,a)); time.sleep(1.2); m=s.rooms[21]; g=Grid(s,21); a.grid=g; a.solid=1; a.hole=set(); a.pend=[]
    pr('도착 자리',s.rel(a,21),'바라보는 쪽',a.rot)
    a.bad=[(Q3.P2(m.st[l][0],(i,r))[0]+1,Q3.P2(m.st[l][0],(i,r))[1]+1) for l in range(3) for r in range(m.D[l]['H']) for i in range(6) if [i,r] not in m.D[l]['길']]
    for x in(-2,-1,0,1):
        for l in range(3):
            for y in range(5): g.O[x,y,m.st[l][1]+2]=[]
    for lv in(int(sys.argv[1]),):
        A,e=m.st[lv-1]; H=m.D[lv-1]['H']
        for X in(.05,.1,.2,.4,-.1,-.3,-1.9,2.1,-6.1):
            s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st {lv}'); s.put(a,21,0,A+.4); s.ask(s.IN+f'run fill {256-6} 63 {21*256+A+3} {256+5} 63 {21*256+A+2+2*H} minecraft:cobbled_deepslate'); time.sleep(.2); g.O={k:v for k,v in g.O.items() if k[1]>=0}; a.hole.clear(); a.pend.clear(); s.put(a,21,X,A+1.2); a.phys=True; T=time.time(); a.wish=(0,1); mz=0
            while time.time()-T<4.6:
                p=rl(a,21); mz=max(mz,p[2]) if p[1]>-.1 else mz
                if p[1]<-1 or p[2]>e-1.2: break
                time.sleep(.03)
            h=srv_holes(A,H); a.wish=(0,0); time.sleep(.2); a.phys=False; q=s.st(21); pr(lv,f'x={X}','건넘' if q==lv+1 else f'떨어짐(z+{mz-A:.1f})','서버에서 무너진 칸',len(h),'흉내',len(a.hole))
finally: s.stop()
