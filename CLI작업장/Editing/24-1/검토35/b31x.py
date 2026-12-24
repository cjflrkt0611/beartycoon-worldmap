from 손님 import *; import 사당퍼즐2 as Q2
s=Srv('b31x',25765,[31]); k=31; IN='execute in bt_shrine:room '
try:
    a=s.join('pA'); pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    for lv,(d,(A,e)) in enumerate(zip(m.D,m.st),1):
        if s.st(k)!=lv: s.ask(IN+f'run scoreboard players set {s.core(k)} bt_st {lv}')
        h=d['W']//2; s.to(a,k,0,0,A); time.sleep(.8); ID={tuple(c):(a.ids(256+c[0]-h+.5,64,k*256+A+4.5+c[1]) or [None])[-1] for c in d['바위']}; r=[]
        for b,q in d['답']:
            b=tuple(b); dx,dz=Q.D4[q]; t=(b[0]+dx,b[1]+dz); s.to(a,k,b[0]-dx-h+.5,0,A+4.5+b[1]-dz); a.bar.clear(); a.hit(ID[b]); time.sleep(.45); X,Z=t[0]-h,A+4+t[1]; mv=s.blk(k,X,0,Z,'mossy_cobblestone'); sk=s.blk(k,X,-1,Z,'cobblestone') and t[1] in d['용암'] and not mv; r.append(mv or sk); pr(lv,b,q,'설 자리',(b[0]-dx,b[1]-dz),'용암줄',d['용암'],'뒤 자리',s.rel(a,k))
            if not r[-1]: pr(lv,b,q,'안 움직임',s.rel(a,k),b' '.join(a.bar).decode('utf8','replace')[-80:],s.ask(IN+f'run data get entity @e[type=interaction,tag=q31,tag=g{lv},limit=1,sort=nearest,x=256,y=64,z={k*256+A+4}]')[-400:]); break
            if mv: ID[t]=ID.pop(b)
            else: ID.pop(b)
        pr('통과' if all(r) else '실패',lv,'바위 밀기',len(r))
finally: s.stop()
