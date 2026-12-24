from 손님 import *
s=Srv('t19',25742,[19])
try:
    a=s.join('pA'); k=19; pr('19',s.enter(k,a)); time.sleep(1.2); D=Q.J(19); m=s.rooms[k]
    for lv,(aa,e_) in enumerate(m.st,1):
        if s.st(k)!=lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv}')
        for i,p in enumerate(D[lv-1]):
            ex,ez=p['눈'];X,Y,Z=p['가운데']; yaw=math.degrees(math.atan2(-(X-ex),Z-ez)); pit=-math.degrees(math.atan2(Y-1.62,math.hypot(X-ex,Z-ez)))
            for off in((0,0),(.5,.4)):
                s.ask(f'execute in bt_shrine:room run tp pA {256+ex+off[0]} 64 {k*256+aa+ez+off[1]} {yaw:.1f} {pit:.1f}'); time.sleep(2.); pr(lv,p['이름'],off,'됨' if '"ok"' in s.ask(f'execute in bt_shrine:room run data get entity @e[type=marker,tag=k19,tag=g{lv},tag=i{i},limit=1,x=256,y=64,z={k*256},distance=..115] Tags') else '안 됨',s.rel(a,k),s.ask('data get entity pA Rotation').strip()[-40:],round(yaw,1),round(pit,1),'단계',s.st(k))
finally: s.stop()
