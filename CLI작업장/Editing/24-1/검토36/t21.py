from rvlib import *
s=S2('rv_21',26106,[21]); K_=21
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(21,a,b)); time.sleep(1.2); m=s.rooms[21]; g=Grid(s,21); a.grid=b.grid=g; a.solid=b.solid=1
    def reset(): g.O.clear()
    # 세 방: 답을 모르고 곧장·모서리·칸 경계선으로 걷기/달리기
    for lv in(1,2):
        s.lvl(21,lv); A,e=m.st[lv-1]; d=m.D[lv-1]; H=d['H']; path={tuple(c) for c in d['길']}
        # (가) 거짓 칸 둘 사이 경계선(x=-6+2i)을 따라 걷기
        for i in range(0,7):
            X=-6+2*i
            if i in(0,6): X+=.0
            s.put(a,21,0,A+.5); time.sleep(.25); s.put(a,21,X,A+1.2); a.phys=True; a.trace=[]; r=walk(a,21,[(X,A+3+2*H+.7)],t=6,tol=.1); p=rl(a,21); mz=max((q[2]-21*256 for q in a.trace if q[1]>63.9),default=0); a.trace=None; time.sleep(.3); pr(lv,f'경계선 x={X} 곧장 걷기: 건넘' if r and p[1]>-.1 and p[2]>e-3 else f'경계선 x={X}: 떨어짐, 가장 멀리 z+{mz-A:.1f}',p)
            if s.st(21)!=lv: pr('  단계 넘어감!',s.st(21)); s.ask(s.IN+f'run scoreboard players set {s.core(21)} bt_st {lv}')
    # 두 사람 소리: 1번 방에서 A 는 첫 칸, B 는 다섯째 칸
finally: s.stop()
