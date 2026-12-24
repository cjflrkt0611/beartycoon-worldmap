from rvlib import *
s=S2('rv_21',26106,[21]); K_=21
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
    # 도착한 그대로 앞으로만(W) 걷기
    for sp in(False,True):
        s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st 1'); g.O={k:v for k,v in g.O.items() if k[1]>=0}; a.hole.clear(); a.pend.clear()
        s.ask(s.IN+'run tp pA 256.0 64 5376.0 0 0'); time.sleep(.3); a.v=[0,0,0]; a.sprint=sp; a.phys=True; T=time.time(); a.wish=(0,1); st=[]
        while time.time()-T<26:
            p=rl(a,21); q=s.st(21)
            if not st or st[-1][0]!=q: st.append((q,round(time.time()-T,1),p[2]))
            if p[1]<-3 or q==4: break
            time.sleep(.1)
        a.wish=(0,0); a.phys=False; pr('달리기' if sp else '걷기','앞으로만: 단계 넘어간 때',st,'마지막',rl(a,21),'무너진 칸(흉내)',len(a.hole),'서버',[srv_holes(m.st[l][0],m.D[l]['H']) for l in range(3)],'서버 자리',s.rel(a,21))
    # 견줄 것: 옆으로 비킨 줄
    for lv in(1,2,3):
        A,e=m.st[lv-1]; H=m.D[lv-1]['H']
        for X in(.03,.1,1.,-6.1,-6.25,6.1,-3.98):
            s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st {lv}'); s.put(a,21,0,A+.4); s.ask(s.IN+f'run function bt_shrine:s21/nothing'); g.O={k:v for k,v in g.O.items() if k[1]>=0}; a.hole.clear(); a.pend.clear(); s.ask(s.IN+f'run fill {256-6} 63 {21*256+A+3} {256+5} 63 {21*256+A+2+2*H} minecraft:cobbled_deepslate'); s.put(a,21,X,A+1.2); a.phys=True; a.sprint=False; T=time.time(); a.wish=(0,1); mz=0
            while time.time()-T<6:
                p=rl(a,21); mz=max(mz,p[2]) if p[1]>-.1 else mz
                if p[1]<-2 or s.st(21)!=lv: break
                time.sleep(.05)
            a.wish=(0,0); a.phys=False; pr(lv,f'x={X}','건넘' if s.st(21)==lv+1 else f'떨어짐(z+{mz-A:.1f})','무너진 칸',len(srv_holes(A,H)))
finally: s.stop()
