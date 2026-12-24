import re
src=open('t21b.py',encoding='utf8').read(); i=src.index('    # 도착한 그대로'); j=src.index('finally:'); 
new='''
    for lv in(int(sys.argv[1]),):
        A,e=m.st[lv-1]; H=m.D[lv-1]['H']
        for X in(.05,.1,.2,.4,-.1,-.3,-1.9,2.1,-6.1):
            s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st {lv}'); s.put(a,21,0,A+.4); s.ask(s.IN+f'run fill {256-6} 63 {21*256+A+3} {256+5} 63 {21*256+A+2+2*H} minecraft:cobbled_deepslate'); time.sleep(.2); g.O={k:v for k,v in g.O.items() if k[1]>=0}; a.hole.clear(); a.pend.clear(); s.put(a,21,X,A+1.2); a.phys=True; T=time.time(); a.wish=(0,1); mz=0
            while time.time()-T<4.6:
                p=rl(a,21); mz=max(mz,p[2]) if p[1]>-.1 else mz
                if p[1]<-1 or p[2]>e-1.2: break
                time.sleep(.03)
            h=srv_holes(A,H); a.wish=(0,0); time.sleep(.2); a.phys=False; q=s.st(21); pr(lv,f'x={X}','건넘' if q==lv+1 else f'떨어짐(z+{mz-A:.1f})','서버에서 무너진 칸',len(h),'흉내',len(a.hole))
'''
open('t21c.py','w',encoding='utf8').write(src[:i]+new.lstrip('\n')+src[j:])
