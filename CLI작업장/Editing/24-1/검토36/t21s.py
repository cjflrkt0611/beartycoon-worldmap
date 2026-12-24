from rvlib import *
import threading,rvlib
lv=int(sys.argv[1]); s=S2(f'rv_21s{lv}',26140+lv,[21])
try:
    a=s.join('pA'); s.enter(21,a); time.sleep(1.2); m=s.rooms[21]; g=Grid(s,21); a.grid=g; a.solid=1; A,e=m.st[lv-1]; d=m.D[lv-1]; H=d['H']; out=[]; T0=time.time()
    for x in(-2,-1,0,1):
        for y in range(5): g.O[x,y,e+2]=[]
    def sync(x,z):          # 발 둘레 칸을 서버에서 읽음
        L=[(int(x//1)+q,int(z//1)+w) for q in(-1,0,1) for w in(0,1)]; t=s.ask(*[s.IN+f'if block {256+p} 63 {21*256+w} minecraft:air run say 빈_{p}_{w}_' for p,w in L])
        for p,w in re.findall(r'빈_(-?\d+)_(-?\d+)_',t): g.O[int(p),-1,int(w)]=[]
    XS=[round(-6.29+.17*i,2) for i in range(74,-1,-1)]
    for X in XS:
        if time.time()-T0>60: break
        s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st {lv}'); s.put(a,21,0,A+.4); s.ask(s.IN+f'run fill {250} 63 {21*256+A+3} {261} 63 {21*256+A+2+2*H} minecraft:cobbled_deepslate'); g.O={k:v for k,v in g.O.items() if k[1]>=0}; s.put(a,21,X,A+1.2); a.phys=True; a.sprint=True; a.wish=(0,1); T=time.time(); mz=0
        while time.time()-T<5:
            p=rl(a,21)
            if p[1]<-.5: break
            mz=max(mz,p[2]); 
            if p[2]>e-1.2: break
            sync(p[0],p[2])
        a.wish=(0,0); a.phys=False; out.append((X,round(mz-A,1),p[1]>-.5 and p[2]>e-1.2))
    pr(lv,'곧장 달려 건넌 x:',[o for o in out if o[2]],'잰 수',len(out),'가장 멀리',max(o[1] for o in out),'방 끝',e-1.2-A)
finally: s.stop()
