from 손님 import *
s=Srv('t12',25712,[12]);k=12;J=Q.J(12)
try:
    a=s.join('pA'); pr('입장',s.enter(k,a)); time.sleep(1.5); m=s.rooms[k]
    for lv in(1,2,3):
        if s.st(k)!=lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv}')
        d=J[lv-1]; aa,e=m.st[lv-1]; h=d['n']//2; P=lambda c:(c[0]-h+.5,aa+3.5+c[1]); s.to(a,k,0,0,aa); time.sleep(.8)
        ID={tuple(c):(a.ids(256+P(c)[0],64,k*256+P(c)[1]) or [None])[-1] for c in d['덩이']}; pr(lv,'누름 상자',ID)
        B=set(map(tuple,d['덩이'])); W=set(map(tuple,d['벽']))
        for n,(c,q) in enumerate(d['답']):
            c=tuple(c); dx,dz=Q.D4[q]; x,z=P((c[0]-dx,c[1]-dz)); s.to(a,k,x,0,z); a.bar.clear(); a.hit(ID[c]); time.sleep(.3); s.wait(lambda:'passed' not in s.ask('execute in bt_shrine:room if entity @e[type=interaction,tag=q12,tag=mv]').lower(),4)
            t=c
            while (t[0]+dx,t[1]+dz) not in W|(B-{c}) and 0<=t[0]+dx<d['n'] and 0<=t[1]+dz<d['n']: t=(t[0]+dx,t[1]+dz)
            mv=s.blk(k,P(t)[0],1,P(t)[1],'packed_ice'); pr(lv,n,c,q,'→',t,'옮겨짐',mv,'| 화면 글',b' '.join(a.bar).decode('utf8','replace')[-60:])
            if not mv: break
            B=B-{c}|{t}; ID[t]=ID.pop(c)
        time.sleep(.4); pr(lv,'단계 상태',s.st(k))
finally: s.stop()
